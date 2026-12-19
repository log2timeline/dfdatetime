"""Golang time.Time timestamp implementation."""

import decimal
import struct

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class GolangTime(interface.DateTimeValues):
    """Golang time.Time timestamp.

    A Golang time.Time timestamp contains the number of nanoseconds since
    January 1, 1 UTC. Depending on the version of the timestamp, the time
    zone is stored in minutes or seconds relative to UTC.

    A serialized version 1 Golang time.Time timestamp is a 15 byte value
    that consists of:

    * byte 0 - version as an 8-bit integer.
    * bytes 1-8 - number of seconds since January 1, 1 as a big-endian signed
        integer.
    * bytes 9-12 - fraction of second, number of nanoseconds as a big-endian
        signed integer.
    * bytes 13-14 - time zone offset in minutes as a 16-bit big-endian integer,
        where -1 represents UTC.

    A serialized version 2 Golang time.Time timestamp is a 16 byte value
    that consists of:

    * byte 0 - version as an 8-bit integer.
    * bytes 1-8 - number of seconds since January 1, 1 as a big-endian signed
        integer.
    * bytes 9-12 - fraction of second, number of nanoseconds as a big-endian
        signed integer.
    * bytes 13-14 - time zone offset in minutes as a 16-bit big-endian integer,
        where -1 represents UTC.
    * byte 15 - time zone offset in seconds as an 8-bit integer.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_NANOSECOND

    # The delta between January 1, 1970 (unix epoch) and January 1, 1
    # (Golang epoch).
    _GOLANG_TO_POSIX_BASE = (
        (1969 * 365) + (1969 // 4) - (1969 // 100) + (1969 // 400)
    ) * definitions.SECONDS_PER_DAY

    _EPOCH = interface.DateTimeEpoch(1, 1, 1)

    def __init__(self, golang_timestamp=None, precision=None):
        """Initializes a Golang time.Time timestamp.

        Args:
          golang_timestamp (Optional[bytes]): the Golang time.Time timestamp.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
        """
        number_of_seconds, nanoseconds, time_zone_offset, offset_seconds = (
            None,
            None,
            None,
            0,
        )
        if golang_timestamp is not None:
            number_of_seconds, nanoseconds, time_zone_offset, offset_seconds = (
                self._ParseGolangTimestamp(golang_timestamp)
            )

        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        # Go stores UTC seconds and a separate offset for the local time.
        # Keep the original offset in case the caller overrides it.
        self._encoded_time_zone_offset = time_zone_offset or 0
        self._encoded_time_zone_offset_seconds = offset_seconds
        self._golang_timestamp = golang_timestamp
        self._nanoseconds = nanoseconds
        self._number_of_seconds = number_of_seconds

    @property
    def golang_timestamp(self):
        """bytes: Golang time.Time timestamp or None if not set."""
        return self._golang_timestamp

    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: normalized timestamp, which contains the number of
              seconds since January 1, 1970 00:00:00 and a fraction of second used
              for increased precision, or None if the normalized timestamp cannot be
              determined.
        """
        if self._normalized_timestamp is None:
            if (
                self._number_of_seconds is not None
                and self._nanoseconds is not None
                and 0 <= self._nanoseconds < definitions.NANOSECONDS_PER_SECOND
            ):
                offset_change = (
                    self._time_zone_offset or 0
                ) - self._encoded_time_zone_offset
                utc_seconds = self._number_of_seconds - (offset_change * 60)

                if utc_seconds >= self._GOLANG_TO_POSIX_BASE:
                    self._normalized_timestamp = decimal.Decimal(
                        utc_seconds - GolangTime._GOLANG_TO_POSIX_BASE
                    ) + (
                        decimal.Decimal(self._nanoseconds)
                        / definitions.NANOSECONDS_PER_SECOND
                    )

        return self._normalized_timestamp

    def _GetNumberOfSeconds(self, golang_timestamp):
        """Retrieves the number of seconds from a Golang time.Time timestamp.

        Args:
          golang_timestamp (bytes): the Golang time.Time timestamp.

        Returns:
          tuple[int, int, int]: number of seconds since January 1, 1 00:00:00,
              fraction of second in nanoseconds and time zone offset in minutes.

        Raises:
          ValueError: if the Golang time.Time timestamp could not be parsed.
        """
        number_of_seconds, nanoseconds, time_zone_offset, _ = (
            self._ParseGolangTimestamp(golang_timestamp)
        )
        return number_of_seconds, nanoseconds, time_zone_offset

    def _ParseGolangTimestamp(self, golang_timestamp):
        """Parses a serialized Golang time.Time timestamp.

        Args:
          golang_timestamp (bytes): the Golang time.Time timestamp.

        Returns:
          tuple[int, int, int, int]: number of seconds since January 1, 1 00:00:00,
              fraction of second in nanoseconds, time zone offset in minutes, and
              sub-minute time zone offset in seconds.

        Raises:
          ValueError: if the Golang time.Time timestamp could not be parsed.
        """
        byte_size = len(golang_timestamp)
        if byte_size < 15:
            raise ValueError("Unsupported Golang time.Time timestamp.")

        version = golang_timestamp[0]
        if version not in (1, 2):
            raise ValueError(
                f"Unsupported Golang time.Time timestamp version: {version:d}."
            )

        if (version == 1 and byte_size != 15) or (version == 2 and byte_size != 16):
            raise ValueError("Unsupported Golang time.Time timestamp.")

        try:
            number_of_seconds, nanoseconds, time_zone_offset = struct.unpack(
                ">qih", golang_timestamp[1:15]
            )
            offset_seconds = 0
            if version == 2 and time_zone_offset != -1:
                (offset_seconds,) = struct.unpack(">b", golang_timestamp[15:16])

        except (TypeError, struct.error) as exception:
            raise ValueError(
                f"Unable to unpacked Golang time.Time timestamp with error: "
                f"{exception!s}"
            )

        if nanoseconds < 0 or nanoseconds >= definitions.NANOSECONDS_PER_SECOND:
            raise ValueError(f"Nanoseconds value: {nanoseconds:d} out of bounds.")

        if offset_seconds < -59 or offset_seconds > 59:
            raise ValueError(
                f"Time zone offset seconds value: {offset_seconds:d} out of bounds."
            )

        # A time zone offset of -1 minute is a special representation for UTC.
        if time_zone_offset == -1:
            time_zone_offset = 0

        return number_of_seconds, nanoseconds, time_zone_offset, offset_seconds

    def CopyFromDateTimeString(self, time_string):
        """Copies a date time value from a date and time string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DD hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be either 3, 6 or 9 digits. The time of day, seconds
              fraction and time zone offset are optional. The default time zone
              is UTC.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        date_time_values = self._CopyDateTimeFromString(time_string)
        year = date_time_values.get("year", 0)
        month = date_time_values.get("month", 0)
        day_of_month = date_time_values.get("day_of_month", 0)
        hours = date_time_values.get("hours", 0)
        minutes = date_time_values.get("minutes", 0)
        seconds = date_time_values.get("seconds", 0)
        nanoseconds = date_time_values.get("nanoseconds", 0)
        time_zone_offset = date_time_values.get("time_zone_offset")

        if year < 1:
            raise ValueError(f"Year value not supported: {year!s}.")

        seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        seconds += self._GOLANG_TO_POSIX_BASE

        utc_seconds = seconds - ((time_zone_offset or 0) * 60)
        if time_zone_offset == -1:
            raise ValueError("Unsupported time zone offset: -1.")

        encoded_offset = -1 if time_zone_offset is None else time_zone_offset
        golang_timestamp = struct.pack(
            ">Bqih", 1, utc_seconds, nanoseconds, encoded_offset
        )

        # A date and time string already represents local time.
        self._encoded_time_zone_offset = 0
        self._encoded_time_zone_offset_seconds = 0
        self._golang_timestamp = golang_timestamp
        self._normalized_timestamp = None
        self._number_of_seconds = seconds
        self._nanoseconds = nanoseconds
        self._time_zone_offset = time_zone_offset

    def CopyToDateTimeString(self):
        """Copies the Golang time value to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss.######" or
              None if the timestamp cannot be copied to a date and time string.
        """
        if (
            self._number_of_seconds is None
            or self._nanoseconds is None
            or self._nanoseconds < 0
            or self._nanoseconds >= definitions.NANOSECONDS_PER_SECOND
        ):
            return None

        local_seconds = (
            self._number_of_seconds
            + (self._encoded_time_zone_offset * 60)
            + self._encoded_time_zone_offset_seconds
        )
        if local_seconds < 0:
            return None

        date_time_string = self._FormatTimestamp(local_seconds, self._EPOCH)
        if date_time_string is None:
            return None

        return f"{date_time_string:s}.{self._nanoseconds:09d}"

    def CopyToDateTimeStringISO8601(self):
        """Copies the Golang time value to an ISO 8601 date and time string.

        Returns:
          str: date and time value formatted as an ISO 8601 date and time string or
              None if the timestamp cannot be copied to a date and time string.
        """
        if not self._encoded_time_zone_offset_seconds:
            return super().CopyToDateTimeStringISO8601()

        if (
            self._number_of_seconds is None
            or self._nanoseconds is None
            or self._nanoseconds < 0
            or self._nanoseconds >= definitions.NANOSECONDS_PER_SECOND
        ):
            return None

        offset_change = (self._time_zone_offset or 0) - self._encoded_time_zone_offset
        utc_seconds = self._number_of_seconds - (offset_change * 60)
        if utc_seconds < 0:
            return None

        date_time_string = self._FormatTimestamp(utc_seconds, self._EPOCH)
        if date_time_string is None:
            return None

        date_time_string = date_time_string.replace(" ", "T")
        return f"{date_time_string:s}.{self._nanoseconds:09d}+00:00"

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()
        serializable_dict.pop("time_zone_offset", None)

        if self._golang_timestamp is not None and self._time_zone_offset is not None:
            (encoded_offset,) = struct.unpack(">h", self._golang_timestamp[13:15])
            if encoded_offset == -1:
                encoded_offset = 0
            if self._time_zone_offset != encoded_offset:
                serializable_dict["time_zone_offset"] = self._time_zone_offset

        serializable_dict["golang_timestamp"] = self._golang_timestamp
        return serializable_dict


factory.Factory.RegisterDateTimeValues(GolangTime)
