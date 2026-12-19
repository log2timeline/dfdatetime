"""Date and time interfaces."""

import abc
import decimal
import math

from dfdatetime import definitions
from dfdatetime import time_string_parsers


class DateTimeEpoch:
    """Date and time epoch interface.

    This is the super class of different epoch representations.

    Attributes:
      day_of_month (int): day of the month that is the start of the epoch,
          where 1 represents the first day.
      month (int): month that is the start of the epoch, where 1 represents
          January.
      year (int): year that is the start of the epoch, such as 1970.
    """

    def __init__(self, year, month, day_of_month):
        """Initializes a date time epoch.

        Args:
          year (int): year that is the start of the epoch, such as 1970.
          month (int): month that is the start of the epoch, where 1 represents
              January.
          day_of_month (int): day of the month that is the start of the epoch,
              where 1 represents the first day.
        """
        super().__init__()
        self.day_of_month = day_of_month
        self.month = month
        self.year = year


class DateTimeValues:
    """Date and time values interface.

    This is the super class of different date and time representations.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
      time_zone_hint (str): time zone hint, such as "Europe/Amsterdam", "CET" or
          "UTC+1", or None if not set.
    """

    # pylint: disable=redundant-returns-doc

    _DEFAULT_PRECISION = None

    _EPOCH_NORMALIZED_TIME = DateTimeEpoch(1970, 1, 1)

    # The number of days in 400 years of the Gregorian calendar.
    _DAYS_PER_GREGORIAN_CYCLE = 146097

    # Days from proleptic Gregorian 0000-01-01 to 1970-01-01.
    _DAYS_BEFORE_POSIX_EPOCH = (
        (1970 * 365) + (1969 // 4) - (1969 // 100) + (1969 // 400) + 1
    )

    _100_MILLISECONDS_PER_SECOND = 10
    _10_MILLISECONDS_PER_SECOND = 100
    _1_MILLISECOND_PER_SECOND = 1000
    _100_MICROSECONDS_PER_SECOND = 10000
    _10_MICROSECONDS_PER_SECOND = 100000
    _1_MICROSECOND_PER_SECOND = 1000000
    _100_NANOSECONDS_PER_SECOND = definitions.HUNDRED_NANOSECONDS_PER_SECOND
    _10_NANOSECONDS_PER_SECOND = 100000000
    _1_NANOSECOND_PER_SECOND = definitions.NANOSECONDS_PER_SECOND

    _INT64_MIN = definitions.INT64_MIN
    _INT64_MAX = definitions.INT64_MAX

    _UINT32_MAX = definitions.UINT32_MAX
    _UINT60_MAX = definitions.UINT60_MAX
    _UINT64_MAX = definitions.UINT64_MAX

    _REMAINDER_MULTIPLIER = {
        definitions.PRECISION_1_MILLISECOND: _1_MILLISECOND_PER_SECOND,
        definitions.PRECISION_10_MILLISECONDS: _10_MILLISECONDS_PER_SECOND,
        definitions.PRECISION_100_MILLISECONDS: _100_MILLISECONDS_PER_SECOND,
        definitions.PRECISION_1_MICROSECOND: _1_MICROSECOND_PER_SECOND,
        definitions.PRECISION_10_MICROSECONDS: _10_MICROSECONDS_PER_SECOND,
        definitions.PRECISION_100_MICROSECONDS: _100_MICROSECONDS_PER_SECOND,
        definitions.PRECISION_1_NANOSECOND: _1_NANOSECOND_PER_SECOND,
        definitions.PRECISION_10_NANOSECONDS: _10_NANOSECONDS_PER_SECOND,
        definitions.PRECISION_100_NANOSECONDS: _100_NANOSECONDS_PER_SECOND,
    }

    def __init__(self, is_delta=False, precision=None, time_zone_offset=None):
        """Initializes date time values.

        Args:
          is_delta (Optional[bool]): True if the date and time value is relative to
              another date and time value.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
        """
        super().__init__()
        self._cached_date_time_values = None
        self._is_delta = is_delta
        self._normalized_timestamp = None
        self._precision = precision or self._DEFAULT_PRECISION
        self._time_zone_offset = time_zone_offset

        self.is_local_time = False
        self.time_zone_hint = None

    def __eq__(self, other):
        """Determines if the date time values are equal to other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are equal to other.
        """
        if not isinstance(other, DateTimeValues):
            return False

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None and other_normalized_timestamp is not None:
            return False

        if normalized_timestamp is not None and other_normalized_timestamp is None:
            return False

        return normalized_timestamp == other_normalized_timestamp

    def __ge__(self, other):
        """Determines if the date time values are greater than or equal to other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are greater than or equal to other.

        Raises:
          ValueError: if other is not an instance of DateTimeValues.
        """
        if not isinstance(other, DateTimeValues):
            raise ValueError("Other not an instance of DateTimeValues")

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None:
            return other_normalized_timestamp is None

        if other_normalized_timestamp is None:
            return True

        return normalized_timestamp >= other_normalized_timestamp

    def __gt__(self, other):
        """Determines if the date time values are greater than other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are greater than other.

        Raises:
          ValueError: if other is not an instance of DateTimeValues.
        """
        if not isinstance(other, DateTimeValues):
            raise ValueError("Other not an instance of DateTimeValues")

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None:
            return False

        if other_normalized_timestamp is None:
            return True

        return normalized_timestamp > other_normalized_timestamp

    def __le__(self, other):
        """Determines if the date time values are greater than or equal to other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are greater than or equal to other.

        Raises:
          ValueError: if other is not an instance of DateTimeValues.
        """
        if not isinstance(other, DateTimeValues):
            raise ValueError("Other not an instance of DateTimeValues")

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None:
            return True

        if other_normalized_timestamp is None:
            return False

        return normalized_timestamp <= other_normalized_timestamp

    def __lt__(self, other):
        """Determines if the date time values are less than other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are less than other.

        Raises:
          ValueError: if other is not an instance of DateTimeValues.
        """
        if not isinstance(other, DateTimeValues):
            raise ValueError("Other not an instance of DateTimeValues")

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None:
            return other_normalized_timestamp is not None

        if other_normalized_timestamp is None:
            return False

        return normalized_timestamp < other_normalized_timestamp

    def __ne__(self, other):
        """Determines if the date time values are not equal to other.

        Args:
          other (DateTimeValues): date time values to compare against.

        Returns:
          bool: True if the date time values are not equal to other.
        """
        if not isinstance(other, DateTimeValues):
            return True

        if getattr(other, "_SORT_ORDER", None) is not None:
            return NotImplemented

        normalized_timestamp = self._GetNormalizedTimestamp()
        other_normalized_timestamp = (
            other._GetNormalizedTimestamp()
        )  # pylint: disable=protected-access

        if normalized_timestamp is None and other_normalized_timestamp is not None:
            return True

        if normalized_timestamp is not None and other_normalized_timestamp is None:
            return True

        return normalized_timestamp != other_normalized_timestamp

    @property
    def is_delta(self):
        """bool: True if the date and time is relative to another."""
        return self._is_delta

    @property
    def precision(self):
        """str: precision of the date and time value."""
        return self._precision

    @property
    def time_zone_offset(self):
        """int: time zone offset in minutes from UTC."""
        return self._time_zone_offset

    @time_zone_offset.setter
    def time_zone_offset(self, time_zone_offset):
        """Sets the time zone offset.

        Args:
          time_zone_offset (int): time zone offset in number of minutes from UTC or
              None if not set.
        """
        self._normalized_timestamp = None
        self._time_zone_offset = time_zone_offset

    def _CopyDateFromString(self, date_string):
        """Copies a date from a string.

        Args:
          date_string (str): date value formatted as: YYYY-MM-DD

        Returns:
          tuple[int, int, int]: year, month, day of month.

        Raises:
          ValueError: if the date string is invalid or not supported.
        """
        date_string_length = len(date_string)

        # The date string should at least contain 'YYYY-MM-DD'.
        if date_string_length < 10:
            raise ValueError("Date string too short.")

        if date_string[4] != "-" or date_string[7] != "-":
            raise ValueError("Invalid date string.")

        year = self._ParseDigits(date_string[0:4], "Unable to parse year.")
        month = self._ParseDigits(date_string[5:7], "Unable to parse month.")
        day_of_month = self._ParseDigits(
            date_string[8:10], "Unable to parse day of month."
        )

        days_per_month = self._GetDaysPerMonth(year, month)
        if month == 2 and self._is_delta:
            days_per_month = 29

        if day_of_month < 1 or day_of_month > days_per_month:
            raise ValueError("Day of month value out of bounds.")

        return year, month, day_of_month

    def _CopyDateTimeFromString(self, time_string):
        """Copies a date and time from a string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DD hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be either 3, 6 or 9 digits. The time of day, seconds
              fraction and time zone offset are optional. The default time zone
              is UTC.

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, nanoseconds, time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        if not time_string:
            raise ValueError("Invalid time string.")

        time_string_length = len(time_string)

        year, month, day_of_month = self._CopyDateFromString(time_string)

        if time_string_length <= 10:
            return {"year": year, "month": month, "day_of_month": day_of_month}

        # If a time of day is specified the time string it should at least
        # contain 'YYYY-MM-DD hh:mm:ss'.
        if time_string[10] != " ":
            raise ValueError(
                "Invalid time string - space missing as date and time separator."
            )

        hours, minutes, seconds, nanoseconds, time_zone_offset = (
            self._CopyTimeFromString(time_string[11:])
        )

        date_time_values = {
            "year": year,
            "month": month,
            "day_of_month": day_of_month,
            "hours": hours,
            "minutes": minutes,
            "seconds": seconds,
        }

        if nanoseconds is not None:
            date_time_values["nanoseconds"] = nanoseconds
        if time_zone_offset is not None:
            date_time_values["time_zone_offset"] = time_zone_offset

        return date_time_values

    def _CopyTimeFromString(self, time_string):
        """Copies a time from a string.

        Args:
          time_string (str): time value formatted as:
              hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be either 3, 6 or 9 digits. The seconds fraction and
              time zone offset are optional.

        Returns:
          tuple[int, int, int, int, int]: hours, minutes, seconds, nanoseconds,
              time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        time_string_length = len(time_string)

        # The time string should at least contain 'hh:mm:ss'.
        if time_string_length < 8:
            raise ValueError("Time string too short.")

        if time_string[2] != ":" or time_string[5] != ":":
            raise ValueError("Invalid time string.")

        hours = self._ParseDigits(time_string[0:2], "Unable to parse hours.")

        if hours not in range(0, 24):
            raise ValueError(f"Hours value: {hours:d} out of bounds.")

        minutes = self._ParseDigits(time_string[3:5], "Unable to parse minutes.")

        if minutes not in range(0, 60):
            raise ValueError(f"Minutes value: {minutes:d} out of bounds.")

        seconds = self._ParseDigits(time_string[6:8], "Unable to parse day of seconds.")

        # TODO: support a leap second?
        if seconds not in range(0, 60):
            raise ValueError(f"Seconds value: {seconds:d} out of bounds.")

        nanoseconds = None
        time_zone_offset = None

        time_zone_string_index = 8
        while time_zone_string_index < time_string_length:
            if time_string[time_zone_string_index] in ("+", "-"):
                break

            time_zone_string_index += 1

        # The calculations that follow rely on the time zone string index
        # to point beyond the string in case no time zone offset was defined.
        if time_zone_string_index == time_string_length - 1:
            time_zone_string_index += 1

        if time_string_length > 8 and time_string[8] == ".":
            time_fraction_length = time_zone_string_index - 9
            if time_fraction_length not in (3, 6, 9):
                raise ValueError("Invalid time string.")

            time_fraction = self._ParseDigits(
                time_string[9:time_zone_string_index], "Unable to parse time fraction."
            )

            if time_fraction_length == 3:
                time_fraction *= 1000000
            elif time_fraction_length == 6:
                time_fraction *= 1000

            nanoseconds = time_fraction
        elif time_string_length > 8 and time_zone_string_index != 8:
            raise ValueError("Invalid time string.")

        if time_zone_string_index < time_string_length:
            time_zone_offset = self._ParseTimeZoneOffset(
                time_string[time_zone_string_index:]
            )

        return hours, minutes, seconds, nanoseconds, time_zone_offset

    def _CreateSerializableDict(self):
        """Creates a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = {
            "__class_name__": type(self).__name__,
            "__type__": "DateTimeValues",
        }
        if self.is_local_time:
            serializable_dict["is_local_time"] = True
        if self._precision and self._precision != self._DEFAULT_PRECISION:
            serializable_dict["precision"] = self._precision
        if self._time_zone_offset:
            serializable_dict["time_zone_offset"] = self._time_zone_offset
        if self.time_zone_hint:
            serializable_dict["time_zone_hint"] = self.time_zone_hint

        return serializable_dict

    def _FormatTimestamp(self, whole_seconds, date_time_epoch):
        """Formats whole seconds since an epoch as YYYY-MM-DD hh:mm:ss.

        Args:
          whole_seconds (int): number of whole seconds since the epoch.
          date_time_epoch (DateTimeEpoch): date and time of the epoch.

        Returns:
          str: date and time string formatted as "YYYY-MM-DD hh:mm:ss" or
              None if the resulting year is negative.

        Raises:
          ValueError: if the epoch itself is invalid.
        """
        number_of_days, hours, minutes, seconds = self._GetTimeValues(whole_seconds)
        try:
            year, month, day_of_month = self._GetDateValuesWithEpoch(
                number_of_days, date_time_epoch
            )
        except ValueError as exception:
            if str(exception).startswith("Year value:"):
                return None
            raise

        return (
            f"{year:04d}-{month:02d}-{day_of_month:02d} "
            f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        )

    def _GetDateValues(
        self, number_of_days, epoch_year, epoch_month, epoch_day_of_month
    ):
        """Determines date values.

        Args:
          number_of_days (int): number of days since epoch.
          epoch_year (int): year that is the start of the epoch, such as 1970.
          epoch_month (int): month that is the start of the epoch, where
              1 represents January.
          epoch_day_of_month (int): day of month that is the start of the epoch,
              where 1 represents the first day.

        Returns:
           tuple[int, int, int]: year, month, day of month.

        Raises:
          ValueError: if the epoch year, month or day of month values or
              the resulting year value are out of bounds.
        """
        if epoch_year < 0:
            raise ValueError(f"Epoch year value: {epoch_year:d} out of bounds.")

        if epoch_month not in range(1, 13):
            raise ValueError(f"Epoch month value: {epoch_month:d} out of bounds.")

        epoch_days_per_month = self._GetDaysPerMonth(epoch_year, epoch_month)
        if epoch_day_of_month < 1 or epoch_day_of_month > epoch_days_per_month:
            raise ValueError(
                f"Epoch day of month value: {epoch_day_of_month:d} out of bounds."
            )

        # The Gregorian calendar repeats every 400 years (146097 days). Fold any
        # large positive or negative day offset into a single 400-year cycle so
        # the loops below run in constant time.
        number_of_cycles = 0
        if number_of_days < 0 or number_of_days >= self._DAYS_PER_GREGORIAN_CYCLE:
            number_of_cycles, number_of_days = divmod(
                number_of_days, self._DAYS_PER_GREGORIAN_CYCLE
            )

        year = epoch_year
        month = epoch_month

        number_of_days += epoch_day_of_month

        # Align with the start of the year.
        while month > 1:
            days_per_month = self._GetDaysPerMonth(year, month)
            if number_of_days < days_per_month:
                break

            month += 1
            if month > 12:
                month = 1
                year += 1

            number_of_days -= days_per_month

        # Align with the start of the next century.
        _, remainder = divmod(year, 100)
        for _ in range(remainder, 100):
            days_in_year = self._GetNumberOfDaysInYear(year)
            if number_of_days < days_in_year:
                break

            year += 1
            number_of_days -= days_in_year

        days_in_century = self._GetNumberOfDaysInCentury(year)
        while number_of_days > days_in_century:
            year += 100
            number_of_days -= days_in_century
            days_in_century = self._GetNumberOfDaysInCentury(year)

        days_in_year = self._GetNumberOfDaysInYear(year)
        while number_of_days > days_in_year:
            year += 1
            number_of_days -= days_in_year
            days_in_year = self._GetNumberOfDaysInYear(year)

        days_per_month = self._GetDaysPerMonth(year, month)
        while number_of_days > days_per_month:
            month += 1
            if month > 12:
                month = 1
                year += 1

            number_of_days -= days_per_month
            days_per_month = self._GetDaysPerMonth(year, month)

        # A remainder of 0 days represents the last day of the previous month.
        if number_of_days == 0:
            month -= 1
            if month == 0:
                month = 12
                year -= 1

            number_of_days = self._GetDaysPerMonth(year, month)

        year += number_of_cycles * 400
        if year < 0:
            raise ValueError(f"Year value: {year:d} out of bounds.")

        return year, month, number_of_days

    def _GetDateValuesWithEpoch(self, number_of_days, date_time_epoch):
        """Determines date values.

        Args:
          number_of_days (int): number of days since epoch.
          date_time_epoch (DateTimeEpoch): date and time of the epoch.

        Returns:
           tuple[int, int, int]: year, month, day of month.
        """
        return self._GetDateValues(
            number_of_days,
            date_time_epoch.year,
            date_time_epoch.month,
            date_time_epoch.day_of_month,
        )

    def _GetDateWithTimeOfDay(self):
        """Retrieves the date with time of day.

        Note that the date and time are adjusted to UTC.

        Returns:
           tuple[int, int, int, int, int, int]: year, month, day of month, hours,
               minutes, seconds or (None, None, None, None, None, None)
               if the date and time values do not represent a date or time of day.
        """
        normalized_timestamp = self._GetNormalizedTimestamp()
        if normalized_timestamp is None:
            return None, None, None, None, None, None

        if (
            not self._cached_date_time_values
            or self._cached_date_time_values[0] != normalized_timestamp
        ):
            number_of_days, hours, minutes, seconds = self._GetTimeValues(
                normalized_timestamp
            )

            try:
                year, month, day_of_month = self._GetDateValuesWithEpoch(
                    number_of_days, self._EPOCH_NORMALIZED_TIME
                )

            except ValueError:
                return None, None, None, None, None, None

            self._cached_date_time_values = (
                normalized_timestamp,
                year,
                month,
                day_of_month,
                hours,
                minutes,
                seconds,
            )

        return self._cached_date_time_values[1:]

    def _GetDaysPerMonth(self, year, month):
        """Retrieves the number of days in a month of a specific year.

        Args:
          year (int): year, such as 1970.
          month (int): month, where 1 represents January.

        Returns:
          int: number of days in the month.

        Raises:
          ValueError: if the month value is out of bounds.
        """
        if month not in range(1, 13):
            raise ValueError("Month value out of bounds.")

        days_per_month = definitions.DAYS_PER_MONTH[month - 1]
        if month == 2 and self._IsLeapYear(year):
            days_per_month += 1

        return days_per_month

    @abc.abstractmethod
    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: normalized timestamp, which contains the number of
              seconds since January 1, 1970 00:00:00 and a fraction of second used
              for increased precision, or None if the normalized timestamp cannot be
              determined.
        """

    def _GetNumberOfDaysInCentury(self, year):
        """Retrieves the number of days in a century.

        Args:
          year (int): year in the century, such as 1970.

        Returns:
          int: number of (remaining) days in the century.

        Raises:
          ValueError: if the year value is out of bounds.
        """
        if year < 0:
            raise ValueError("Year value out of bounds.")

        year, _ = divmod(year, 100)
        year *= 100

        if self._IsLeapYear(year):
            return 36525
        return 36524

    def _GetNumberOfDaysInYear(self, year):
        """Retrieves the number of days in a specific year.

        Args:
          year (int): year, such as 1970.

        Returns:
          int: number of days in the year.
        """
        if self._IsLeapYear(year):
            return 366
        return 365

    def _GetNumberOfSecondsFromElements(
        self, year, month, day_of_month, hours, minutes, seconds
    ):
        """Retrieves the number of seconds from the date and time elements.

        Args:
          year (int): year, such as 1970.
          month (int): month, where 1 represents January.
          day_of_month (int): day of the month, where 1 represents the first day.
          hours (int): hours.
          minutes (int): minutes.
          seconds (int): seconds.

        Returns:
          int: number of seconds since January 1, 1970 00:00:00 or None if year,
              month or day of month are not set.

        Raises:
          ValueError: if the time elements are invalid.
        """
        if not month or not day_of_month:
            return None

        if hours is None:
            hours = 0
        elif hours not in range(0, 24):
            raise ValueError(f"Hours value: {hours!s} out of bounds.")

        if minutes is None:
            minutes = 0
        elif minutes not in range(0, 60):
            raise ValueError(f"Minutes value: {minutes!s} out of bounds.")

        # TODO: support a leap second?
        if seconds is None:
            seconds = 0
        elif seconds not in range(0, 60):
            raise ValueError(f"Seconds value: {seconds!s} out of bounds.")

        if not isinstance(year, int):
            raise ValueError(f"Year value: {year!s} out of bounds.")

        previous_year = year - 1
        days_before_year = (
            (year * 365)
            + (previous_year // 4)
            - (previous_year // 100)
            + (previous_year // 400)
            + 1
        )
        number_of_days = days_before_year - self._DAYS_BEFORE_POSIX_EPOCH

        if month not in range(1, 13):
            raise ValueError("Month value out of bounds.")

        number_of_days += sum(
            definitions.DAYS_PER_MONTH[index] for index in range(month - 1)
        )
        if month > 2 and self._IsLeapYear(year):
            number_of_days += 1

        days_per_month = self._GetDaysPerMonth(year, month)
        if month == 2 and self._is_delta:
            days_per_month = 29

        if day_of_month < 1 or day_of_month > days_per_month:
            raise ValueError(f"Day of month value: {day_of_month:d} out of bounds.")

        number_of_days += day_of_month - 1
        number_of_hours = (number_of_days * 24) + hours
        number_of_minutes = (number_of_hours * 60) + minutes
        number_of_seconds = (number_of_minutes * 60) + seconds

        return number_of_seconds

    def _GetTimeValues(self, number_of_seconds):
        """Determines time values.

        Args:
          number_of_seconds (int|decimal.Decimal): number of seconds.

        Returns:
           tuple[int, int, int, int]: days, hours, minutes, seconds.
        """
        number_of_seconds = math.floor(number_of_seconds)
        number_of_minutes, seconds = divmod(number_of_seconds, 60)
        number_of_hours, minutes = divmod(number_of_minutes, 60)
        number_of_days, hours = divmod(number_of_hours, 24)
        return number_of_days, hours, minutes, seconds

    def _IsLeapYear(self, year):
        """Determines if a year is a leap year.

        Args:
          year (int): year, such as 1970.

        Returns:
          bool: True if the year is a leap year.
        """
        # pylint: disable=consider-using-ternary
        return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0

    @classmethod
    def _ParseDigits(cls, value_string, error_message):
        """Parses a string of ASCII digits into an integer.

        Args:
          value_string (str): string containing only ASCII digits.
          error_message (str): error message if parsing fails.

        Returns:
          int: parsed integer value.

        Raises:
          ValueError: if the string does not consist solely of ASCII digits.
        """
        return time_string_parsers.ParseDigits(value_string, error_message)

    def _ParseTimeZoneOffset(self, time_zone_string):
        """Parses a [+-]hh:mm time zone offset string into minutes.

        Args:
          time_zone_string (str): time zone offset string formatted as [+-]hh:mm.

        Returns:
          int: time zone offset in minutes from UTC.

        Raises:
          ValueError: if the time zone offset string is invalid or out of bounds.
        """
        return time_string_parsers.ParseTimeZoneOffset(time_zone_string)

    @abc.abstractmethod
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

    @abc.abstractmethod
    def CopyToDateTimeString(self):
        """Copies the date time value to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss.######" or
              None if the timestamp cannot be copied to a date and time string.
        """

    def CopyToDateTimeStringISO8601(self):
        """Copies the date time value to an ISO 8601 date and time string.

        Returns:
          str: date and time value formatted as an ISO 8601 date and time string or
              None if the timestamp cannot be copied to a date and time string.
        """
        date_time_string = self.CopyToDateTimeString()
        if date_time_string:
            date_time_string = date_time_string.replace(" ", "T")

            if self._time_zone_offset is not None or not self.is_local_time:
                time_zone_offset = self._time_zone_offset or 0
                time_zone_offset_sign = "-" if time_zone_offset < 0 else "+"
                time_zone_offset_hours, time_zone_offset_minutes = divmod(
                    abs(time_zone_offset), 60
                )

                date_time_string = (
                    f"{date_time_string:s}{time_zone_offset_sign:s}"
                    f"{time_zone_offset_hours:02d}:{time_zone_offset_minutes:02d}"
                )

        return date_time_string

    def CopyToPosixTimestamp(self):
        """Copies the date time value to a POSIX timestamp.

        Returns:
          int: a POSIX timestamp in seconds or None if no timestamp is available.
        """
        normalized_timestamp = self._GetNormalizedTimestamp()
        if normalized_timestamp is None:
            return None

        return int(normalized_timestamp)

    def CopyToPosixTimestampWithFractionOfSecond(self):
        """Copies the date time value to a POSIX timestamp with fraction of second.

        Returns:
          tuple[int, int]: a POSIX timestamp in seconds with fraction of second or
              None, None if no timestamp is available.
        """
        normalized_timestamp = self._GetNormalizedTimestamp()
        if normalized_timestamp is None:
            return None, None

        posix_timestamp = int(normalized_timestamp)

        remainder_multiplier = self._REMAINDER_MULTIPLIER.get(self._precision)
        if not remainder_multiplier:
            remainder = None
        else:
            remainder = int((abs(normalized_timestamp) % 1) * remainder_multiplier)
            if normalized_timestamp < 0 and posix_timestamp == 0:
                remainder = -remainder

        return posix_timestamp, remainder

    @abc.abstractmethod
    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """

    def GetDate(self):
        """Retrieves the date represented by the date and time values.

        Note that the date is adjusted to UTC.

        Returns:
           tuple[int, int, int]: year, month, day of month or (None, None, None)
               if the date and time values do not represent a date.
        """
        year, month, day_of_month, _, _, _ = self._GetDateWithTimeOfDay()
        return year, month, day_of_month

    def GetDateWithTimeOfDay(self):
        """Retrieves the date with time of day.

        Note that the date and time are adjusted to UTC.

        Returns:
           tuple[int, int, int, int, int, int]: year, month, day of month, hours,
               minutes, seconds or (None, None, None, None, None, None)
               if the date and time values do not represent a date or time of day.
        """
        return self._GetDateWithTimeOfDay()

    # TODO: remove this method when there is no more need for it in Plaso.
    def GetPlasoTimestamp(self):
        """Retrieves a timestamp that is compatible with Plaso.

        Returns:
          int: a POSIX timestamp in microseconds or None if no timestamp is
              available.

        Raises:
          ValueError: if the timestamp cannot be determined.
        """
        normalized_timestamp = self._GetNormalizedTimestamp()
        if normalized_timestamp is None:
            return None

        normalized_timestamp *= definitions.MICROSECONDS_PER_SECOND

        try:
            normalized_timestamp = normalized_timestamp.quantize(
                1, rounding=decimal.ROUND_HALF_UP
            )
        except decimal.InvalidOperation as exception:
            raise ValueError(
                f"Unable to round normalized timestamp with error: {exception!s}"
            )

        return int(normalized_timestamp)

    def GetTimeOfDay(self):
        """Retrieves the time of day represented by the date and time values.

        Note that the time is adjusted to UTC.

        Returns:
           tuple[int, int, int]: hours, minutes, seconds or (None, None, None)
               if the date and time values do not represent a time of day.
        """
        _, _, _, hours, minutes, seconds = self._GetDateWithTimeOfDay()
        return hours, minutes, seconds


class IntegerTimestamp(DateTimeValues):
    """Shared base class for integer-tick timestamps relative to an epoch."""

    _EPOCH = None
    _FRACTION_DIGITS = 0
    _MAX_TIMESTAMP = None
    _MAX_YEAR = None
    _MIN_TIMESTAMP = None
    _MIN_YEAR = None
    _POSIX_OFFSET_SECONDS = 0
    _TICKS_PER_SECOND = 1
    _VALIDATE_TIMESTAMP_BOUNDS_ON_PARSE = False

    def __init__(self, precision=None, time_zone_offset=None, timestamp=None):
        """Initializes an integer-tick timestamp.

        Args:
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
          timestamp (Optional[int]): integer timestamp value.
        """
        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        self._timestamp = timestamp

    @property
    def timestamp(self):
        """int: timestamp value or None if not set."""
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
            if self._IsTimestampInBounds(self._timestamp):
                self._normalized_timestamp = decimal.Decimal(self._timestamp)
                if self._TICKS_PER_SECOND != 1:
                    self._normalized_timestamp /= self._TICKS_PER_SECOND
                if self._POSIX_OFFSET_SECONDS:
                    self._normalized_timestamp -= self._POSIX_OFFSET_SECONDS
                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    @classmethod
    def _IsTimestampInBounds(cls, timestamp):
        """Checks whether a timestamp value is within the class bounds.

        Args:
          timestamp (Optional[int]): timestamp value to check.

        Returns:
          bool: True if timestamp is set and within bounds.
        """
        if timestamp is None:
            return False
        if cls._MIN_TIMESTAMP is not None and timestamp < cls._MIN_TIMESTAMP:
            return False
        if cls._MAX_TIMESTAMP is not None and timestamp > cls._MAX_TIMESTAMP:
            return False
        return True

    def CopyFromDateTimeString(self, time_string):
        """Copies a timestamp from a date and time string.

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

        if (self._MIN_YEAR is not None and year < self._MIN_YEAR) or (
            self._MAX_YEAR is not None and year > self._MAX_YEAR
        ):
            raise ValueError(f"Year value not supported: {year!s}.")

        timestamp = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        timestamp += self._POSIX_OFFSET_SECONDS
        if self._TICKS_PER_SECOND != 1:
            nanoseconds_per_tick = (
                definitions.NANOSECONDS_PER_SECOND // self._TICKS_PER_SECOND
            )
            subseconds, _ = divmod(nanoseconds, nanoseconds_per_tick)
            timestamp = (timestamp * self._TICKS_PER_SECOND) + subseconds

        if self._VALIDATE_TIMESTAMP_BOUNDS_ON_PARSE and not self._IsTimestampInBounds(
            timestamp
        ):
            raise ValueError("Date time value not supported.")

        self._normalized_timestamp = None
        self._timestamp = timestamp
        self._time_zone_offset = time_zone_offset

    def CopyToDateTimeString(self):
        """Copies the timestamp to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss" with an
              optional fractional part, or None if the timestamp is missing or
              invalid.
        """
        if not self._IsTimestampInBounds(self._timestamp):
            return None

        if self._TICKS_PER_SECOND == 1:
            return self._FormatTimestamp(self._timestamp, self._EPOCH)

        timestamp, subseconds = divmod(self._timestamp, self._TICKS_PER_SECOND)
        date_time_string = self._FormatTimestamp(timestamp, self._EPOCH)
        if date_time_string is None:
            return None

        return f"{date_time_string:s}.{subseconds:0{self._FRACTION_DIGITS:d}d}"

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()

        serializable_dict["timestamp"] = self._timestamp

        return serializable_dict
