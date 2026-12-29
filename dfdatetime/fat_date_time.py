"""FAT date time implementation."""

import decimal

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class FATDateTime(interface.DateTimeValues):
    """FAT date time.

    The FAT date time is mainly used in DOS/Windows file formats and FAT.

    The FAT date and time is a 32-bit value containing two 16-bit values:
      * The date (lower 16-bit).
        * bits 0 - 4: day of month, where 1 represents the first day
        * bits 5 - 8: month of year, where 1 represents January
        * bits 9 - 15: year since 1980
      * The time of day (upper 16-bit).
        * bits 0 - 4: seconds (in 2 second intervals)
        * bits 5 - 10: minutes
        * bits 11 - 15: hours

    The supported date range is 1980-01-01 00:00:00 through
    2107-12-31 23:59:58 (sometimes 2099-12-31 23:59:58 is defined as the
    upper bound of DOS date and time).

    The FAT date time has no time zone information and is typically stored
    in the local time of the computer.

    Also see:
      https://en.wikipedia.org/wiki/File_Allocation_Table
      https://en.wikipedia.org/wiki/Time_formatting_and_storage_bugs#2100
      https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-dosdatetimetofiletime

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_2_SECONDS

    _EPOCH = interface.DateTimeEpoch(1980, 1, 1)

    _MAXIMUM_YEAR = 1980 + 0x7F
    _MINIMUM_YEAR = 1980

    # The difference between January 1, 1980 and January 1, 1970 in seconds.
    _FAT_DATE_TO_POSIX_BASE = 315532800

    def __init__(self, fat_date_time=None, precision=None, time_zone_offset=None):
        """Initializes a FAT date time.

        Args:
          fat_date_time (Optional[int]): FAT date time.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
        """
        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        self._fat_date_time = fat_date_time
        self._number_of_seconds = None

        if fat_date_time is not None:
            self._number_of_seconds = self._GetNumberOfSeconds(fat_date_time)

    @property
    def fat_date_time(self):
        """int: FAT date time or None if not set."""
        return self._fat_date_time

    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: normalized timestamp, which contains the number of
              seconds since January 1, 1970 00:00:00 and a fraction of second used
              for increased precision, or None if the normalized timestamp cannot be
              determined.
        """
        if self._normalized_timestamp is None:
            if self._number_of_seconds is not None and self._number_of_seconds >= 0:
                self._normalized_timestamp = (
                    decimal.Decimal(self._number_of_seconds)
                    + self._FAT_DATE_TO_POSIX_BASE
                )
                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def _GetNumberOfSeconds(self, fat_date_time):
        """Retrieves the number of seconds from a FAT date time.

        Args:
          fat_date_time (int): FAT date time.

        Returns:
          int: number of seconds since January 1, 1980 00:00:00.

        Raises:
          ValueError: if the month, day of month, hours, minutes or seconds
              value is out of bounds.
        """
        if fat_date_time < 0 or fat_date_time > definitions.UINT32_MAX:
            raise ValueError("FAT date time value out of bounds.")

        day_of_month = fat_date_time & 0x1F
        month = (fat_date_time >> 5) & 0x0F
        year = 1980 + ((fat_date_time >> 9) & 0x7F)

        if month not in range(1, 13):
            raise ValueError("Month value out of bounds.")

        days_per_month = self._GetDaysPerMonth(year, month)
        if day_of_month < 1 or day_of_month > days_per_month:
            raise ValueError("Day of month value out of bounds.")

        fat_date_time >>= 16

        seconds = (fat_date_time & 0x1F) * 2
        minutes = (fat_date_time >> 5) & 0x3F
        hours = (fat_date_time >> 11) & 0x1F

        number_of_seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        return number_of_seconds - self._FAT_DATE_TO_POSIX_BASE

    def CopyFromDateTimeString(self, time_string):
        """Copies a FAT date time from a date and time string.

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
        time_zone_offset = date_time_values.get("time_zone_offset")

        if year < self._MINIMUM_YEAR or year > self._MAXIMUM_YEAR:
            raise ValueError(f"Year value not supported: {year!s}.")

        seconds -= seconds % 2

        number_of_seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        number_of_seconds -= self._FAT_DATE_TO_POSIX_BASE

        fat_date = day_of_month | (month << 5) | ((year - 1980) << 9)
        fat_time = (seconds // 2) | (minutes << 5) | (hours << 11)

        self._fat_date_time = (fat_time << 16) | fat_date
        self._normalized_timestamp = None
        self._number_of_seconds = number_of_seconds
        self._time_zone_offset = time_zone_offset

    def CopyToDateTimeString(self):
        """Copies the FAT date time to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss" or None
              if number of seconds is missing.
        """
        if self._number_of_seconds is None:
            return None

        date_time_string = self._FormatTimestamp(self._number_of_seconds, self._EPOCH)
        if date_time_string is None:
            return None

        time_zone_offset_string = self._FormatTimeZoneOffset()
        return f"{date_time_string:s}{time_zone_offset_string:s}"

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()

        serializable_dict["fat_date_time"] = self._fat_date_time

        return serializable_dict


class FATTimestamp(interface.IntegerTimestamp):
    """FAT timestamp.

    The FAT timestamp is an unsigned integer that contains the number of
    10-millisecond intervals since 1980-01-01 00:00:00 (also known as
    the FAT date time epoch).

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_10_MILLISECONDS
    _EPOCH = interface.DateTimeEpoch(1980, 1, 1)
    _FRACTION_DIGITS = 2
    _MAXIMUM_YEAR = 1980 + 0x7F
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 1980
    # The difference between January 1, 1980 and January 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = -315532800
    _TICKS_PER_SECOND = definitions.CENTISECONDS_PER_SECOND


factory.Factory.RegisterDateTimeValues(FATDateTime)
factory.Factory.RegisterDateTimeValues(FATTimestamp)
