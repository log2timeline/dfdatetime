"""Cocoa timestamp implementation."""

import decimal
import math

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class CocoaTime(interface.DateTimeValues):
    """Cocoa timestamp.

    The Cocoa timestamp is a 32-bit or 64-bit floating point value that
    contains the number of seconds since 2001-01-01 00:00:00 (also known as
    the Cocoa epoch). Negative values represent date and times predating the
    Cocoa epoch. The time zone is externally represented, typically UTC.

    Also see:
      https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/DatesAndTimes/Articles/dtDates.html
      https://developer.apple.com/documentation/foundation/nsdate

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_SECOND

    # The difference between January 1, 2001 and January 1, 1970 in seconds.
    _COCOA_TO_POSIX_BASE = -978307200

    _EPOCH = interface.DateTimeEpoch(2001, 1, 1)

    def __init__(self, precision=None, time_zone_offset=None, timestamp=None):
        """Initializes a Cocoa timestamp.

        Args:
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
          timestamp (Optional[float]): Cocoa timestamp.
        """
        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        self._timestamp = timestamp

    @property
    def timestamp(self):
        """float: Cocoa timestamp or None if not set."""
        return self._timestamp

    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: normalized timestamp, which contains the number of
              seconds since January 1, 1970 00:00:00 and a fraction of second used
              for increased precision, or None if the normalized timestamp cannot be
              determined.
        """
        if self._normalized_timestamp is None:
            if self._timestamp is not None and math.isfinite(self._timestamp):
                self._normalized_timestamp = (
                    decimal.Decimal(self._timestamp) - self._COCOA_TO_POSIX_BASE
                )

                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def CopyFromDateTimeString(self, time_string):
        """Copies a Cocoa timestamp from a date and time string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DD hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be 1 to 9 digits. The time of day, seconds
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

        timestamp = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        timestamp += self._COCOA_TO_POSIX_BASE

        timestamp = float(timestamp)
        timestamp += float(nanoseconds) / definitions.NANOSECONDS_PER_SECOND

        self._normalized_timestamp = None
        self._timestamp = timestamp
        self._time_zone_offset = time_zone_offset

    def CopyToDateTimeString(self):
        """Copies the Cocoa timestamp to a date and time string.

        Returns:
          str: date and time value formatted as: YYYY-MM-DD hh:mm:ss.###### or
              None if the timestamp cannot be copied to a date and time string.
        """
        if self._timestamp is None or not math.isfinite(self._timestamp):
            return None

        whole_seconds = math.floor(self._timestamp)
        microseconds = int(
            (self._timestamp - whole_seconds) * definitions.MICROSECONDS_PER_SECOND
        )
        if microseconds >= definitions.MICROSECONDS_PER_SECOND:
            whole_seconds += 1
            microseconds = 0

        date_time_string = self._FormatTimestamp(whole_seconds, self._EPOCH)
        if date_time_string is None:
            return None

        time_zone_offset_string = self._FormatTimeZoneOffset()
        return f"{date_time_string:s}.{microseconds:06d}" f"{time_zone_offset_string:s}"

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()

        serializable_dict["timestamp"] = self._timestamp

        return serializable_dict


factory.Factory.RegisterDateTimeValues(CocoaTime)
