"""OLE automation date (or Floatingtime or Application time) implementation."""

import decimal
import math

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


def GetNumberOfDaysFromTimestamp(timestamp):
    """Retrieves the number of days since the epoch from an OLE/Delphi date.

    Args:
      timestamp (decimal.Decimal|float): OLE Automation or Delphi date.

    Returns:
      decimal.Decimal|float: number of days since the epoch, negative before the
          epoch, where -1.25 becomes -0.75.
    """
    if timestamp >= 0:
        return timestamp

    number_of_days = math.ceil(timestamp)
    return number_of_days - (timestamp - number_of_days)


def GetTimestampFromNumberOfDays(number_of_days):
    """Retrieves an OLE/Delphi date from the number of days since the epoch.

    Args:
      number_of_days (float): number of days since the epoch, negative before the
          epoch.

    Returns:
      float: OLE Automation or Delphi date, where -0.75 becomes -1.25.
    """
    if number_of_days >= 0:
        return number_of_days

    whole_days = math.floor(number_of_days)
    return whole_days - (number_of_days - whole_days)


class OLEAutomationDate(interface.DateTimeValues):
    """OLE Automation date.

    The OLE Automation date (also known as Floatingtime or Application time) is
    a floating point value that contains the number of days since 1899-12-30
    (also known as the OLE Automation date epoch), and the fractional part
    represents the fraction of a day since midnight. Negative values represent
    date and times predating the OLE Automation date epoch, where the integral
    part counts the days before the epoch and the fractional part is still the
    time of day, for example -1.25 is 1899-12-29 06:00.

    Also see:
      https://learn.microsoft.com/en-us/dotnet/api/system.datetime.tooadate?view=net-8.0

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MICROSECOND

    _EPOCH = interface.DateTimeEpoch(1899, 12, 30)
    _MAXIMUM_YEAR = None
    _MINIMUM_YEAR = None

    # The difference between December 30, 1899 and January 1, 1970 in days.
    _OLE_AUTOMATION_DATE_TO_POSIX_BASE = 25569

    def __init__(self, precision=None, time_zone_offset=None, timestamp=None):
        """Initializes an OLE Automation date.

        Args:
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
          timestamp (Optional[float]): OLE Automation date.
        """
        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        self._timestamp = timestamp

    @property
    def timestamp(self):
        """float: OLE Automation date timestamp or None if not set."""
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
                    GetNumberOfDaysFromTimestamp(decimal.Decimal(self._timestamp))
                    - self._OLE_AUTOMATION_DATE_TO_POSIX_BASE
                )
                self._normalized_timestamp *= definitions.SECONDS_PER_DAY

                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def CopyFromDateTimeString(self, time_string):
        """Copies an OLE Automation date from a date and time string.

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

        if (self._MINIMUM_YEAR is not None and year < self._MINIMUM_YEAR) or (
            self._MAXIMUM_YEAR is not None and year > self._MAXIMUM_YEAR
        ):
            raise ValueError(f"Unsupported year value: {year:d}.")

        timestamp = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )

        timestamp = float(timestamp)
        timestamp += float(nanoseconds) / definitions.NANOSECONDS_PER_SECOND

        timestamp /= definitions.SECONDS_PER_DAY
        timestamp += self._OLE_AUTOMATION_DATE_TO_POSIX_BASE

        self._normalized_timestamp = None
        self._timestamp = GetTimestampFromNumberOfDays(timestamp)
        self._time_zone_offset = time_zone_offset

    def CopyToDateTimeString(self):
        """Copies the OLE Automation date to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss.######" or
              None if the timestamp is missing.
        """
        if self._timestamp is None or not math.isfinite(self._timestamp):
            return None

        timestamp = (
            GetNumberOfDaysFromTimestamp(self._timestamp) * definitions.SECONDS_PER_DAY
        )
        if not math.isfinite(timestamp):
            return None

        whole_seconds = math.floor(timestamp)
        microseconds = int(
            (timestamp - whole_seconds) * definitions.MICROSECONDS_PER_SECOND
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


factory.Factory.RegisterDateTimeValues(OLEAutomationDate)
