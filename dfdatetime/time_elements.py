"""Time elements implementation."""

import decimal
import math

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface
from dfdatetime import precisions
from dfdatetime import time_string_parsers


def _ValidateFractionOfSecond(fraction_of_second):
    """Validates that a fraction of second value is finite and in [0, 1).

    Args:
      fraction_of_second (decimal.Decimal|float): fraction of second value.

    Raises:
      ValueError: if the fraction of second value is not finite or out of bounds.
    """
    try:
        is_valid = math.isfinite(fraction_of_second) and 0 <= fraction_of_second < 1
    except (decimal.InvalidOperation, TypeError, ValueError):
        is_valid = False

    if not is_valid:
        raise ValueError(
            f"Fraction of second value: {fraction_of_second!s} out of bounds."
        )


class TimeElements(interface.DateTimeValues):
    """Time elements.

    Time elements contain separate values for year, month, day of month,
    hours, minutes and seconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_SECOND

    def __init__(
        self,
        is_delta=False,
        precision=None,
        time_elements_tuple=None,
        time_zone_offset=None,
    ):
        """Initializes time elements.

        Args:
          is_delta (Optional[bool]): True if the date and time value is relative to
              another date and time value.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_elements_tuple (Optional[tuple[int, int, int, int, int, int]]):
              time elements, contains year, month, day of month, hours, minutes and
              seconds.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.

        Raises:
          ValueError: if the time elements tuple is invalid.
        """
        super().__init__(
            is_delta=is_delta,
            precision=precision,
            time_zone_offset=time_zone_offset,
        )
        self._number_of_seconds = None
        self._time_elements_tuple = time_elements_tuple

        if time_elements_tuple:
            number_of_elements = len(time_elements_tuple)
            if number_of_elements < 6:
                raise ValueError(
                    (
                        f"Invalid time elements tuple at least 6 elements required,"
                        f"got: {number_of_elements:d}"
                    )
                )

            self._number_of_seconds = self._GetNumberOfSecondsFromElements(
                time_elements_tuple[0],
                time_elements_tuple[1],
                time_elements_tuple[2],
                time_elements_tuple[3],
                time_elements_tuple[4],
                time_elements_tuple[5],
            )

    @property
    def day_of_month(self):
        """int: day of month or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[2]

    @property
    def hours(self):
        """int: number of hours or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[3]

    @property
    def minutes(self):
        """int: number of minutes or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[4]

    @property
    def month(self):
        """int: month or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[1]

    @property
    def seconds(self):
        """int: number of seconds or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[5]

    @property
    def year(self):
        """int: year or None if not set."""
        if not self._time_elements_tuple:
            return None
        return self._time_elements_tuple[0]

    def _CopyDateTimeFromStringISO8601(self, time_string):
        """Copies a date and time from an ISO 8601 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DDThh:mm:ss.######[+-]##:##

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, nanoseconds, time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseDateTimeStringISO8601(
            time_string, self._CopyDateFromString
        )

    def _CopyDateTimeFromStringRFC1123(self, time_string):
        """Copies a date and time from a RFC 1123 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YYYY hh:mm:ss ZONE

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseDateTimeStringRFC822Or1123(time_string, 4)

    def _CopyDateTimeFromStringRFC2822(self, time_string):
        """Copies a date and time from a RFC 2822 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YYYY hh:mm:ss ZONE (COMMENT)

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseDateTimeStringRFC2822(time_string)

    def _CopyDateTimeFromStringRFC822(self, time_string):
        """Copies a date and time from a RFC 822 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YY hh:mm:ss ZONE

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseDateTimeStringRFC822Or1123(time_string, 2)

    def _CopyFromDateTimeValues(self, date_time_values):
        """Copies time elements from date and time values.

        Args:
          date_time_values (dict[str, int]): date and time values, such as year,
              month, day of month, hours, minutes, seconds, nanoseconds, time zone
              offset in minutes.
        """
        year = date_time_values.get("year", 0)
        month = date_time_values.get("month", 0)
        day_of_month = date_time_values.get("day_of_month", 0)
        hours = date_time_values.get("hours", 0)
        minutes = date_time_values.get("minutes", 0)
        seconds = date_time_values.get("seconds", 0)
        time_zone_offset = date_time_values.get("time_zone_offset")

        self._normalized_timestamp = None
        self._number_of_seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        self._time_elements_tuple = (year, month, day_of_month, hours, minutes, seconds)
        self._time_zone_offset = time_zone_offset

    def _CopyTimeFromStringISO8601(self, time_string):
        """Copies a time from an ISO 8601 time string.

        Args:
          time_string (str): time value formatted as:
              hh:mm:ss.######[+-]##:##

        Returns:
          tuple[int, int, int, int, int]: hours, minutes, seconds, nanoseconds,
              time zone offset in minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseTimeStringISO8601(time_string)

    def _CopyTimeFromStringRFC(self, time_string, time_zone_string):
        """Copies a time from a RFC 822, RFC 1123 or RFC 2822 time string.

        Args:
          time_string (str): time value formatted as: hh:mm[:ss], where seconds (ss)
              are optional.
          time_zone_string (str): time zone value formatted as predefined time zone
              indicator or [+-]HHMM.

        Returns:
          tuple[int, int, int, int]: hours, minutes, seconds, time zone offset in
              minutes.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return time_string_parsers.ParseTimeStringRFC(time_string, time_zone_string)

    def _CreateFromDeltaTuple(self, time_elements_tuple):
        """Creates a new instance from a resolved delta time elements tuple.

        Args:
          time_elements_tuple (tuple[int, int, int, int, int, int]): resolved
              year, month, day of month, hours, minutes, and seconds.

        Returns:
          TimeElements: resolved time elements instance.
        """
        return TimeElements(
            precision=self._precision,
            time_elements_tuple=time_elements_tuple,
            time_zone_offset=self._time_zone_offset,
        )

    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: normalized timestamp, which contains the number of
              seconds since January 1, 1970 00:00:00 and a fraction of second used
              for increased precision, or None if the normalized timestamp cannot be
              determined.
        """
        if self._normalized_timestamp is None:
            if self._number_of_seconds is not None:
                self._normalized_timestamp = decimal.Decimal(self._number_of_seconds)

                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def CopyFromDateTimeString(self, time_string):
        """Copies time elements from a date and time string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DD hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be either 3, 6 or 9 digits. The time of day, seconds
              fraction and time zone offset are optional. The default time zone
              is UTC.
        """
        date_time_values = self._CopyDateTimeFromString(time_string)

        self._CopyFromDateTimeValues(date_time_values)

    def CopyFromDatetime(self, datetime_object):
        """Copies time elements from a Python datetime object.

        A naive datetime object is considered in local time.

        Args:
          datetime_object (datetime.datetime): Python datetime object.
        """
        year, month, day_of_month, hours, minutes, seconds, _, _, _ = (
            datetime_object.utctimetuple()
        )
        date_time_values = {
            "year": year,
            "month": month,
            "day_of_month": day_of_month,
            "hours": hours,
            "minutes": minutes,
            "seconds": seconds,
        }
        self._CopyFromDateTimeValues(date_time_values)

        self.is_local_time = bool(datetime_object.tzinfo is None)

    def CopyFromStringISO8601(self, time_string):
        """Copies time elements from an ISO 8601 date and time string.

        Currently not supported:
        * Duration notation: "P..."
        * Week notation "2016-W33"
        * Date with week number notation "2016-W33-3"
        * Date without year notation "--08-17"
        * Ordinal date notation "2016-230"

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DDThh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be either 3, 6 or 9 digits. The time of day, seconds
              fraction and time zone offset are optional. The default time zone
              is UTC.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        date_time_values = self._CopyDateTimeFromStringISO8601(time_string)

        self._CopyFromDateTimeValues(date_time_values)

    def CopyFromStringRFC1123(self, time_string):
        """Copies time elements from a RFC 1123 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YYYY hh:mm:ss ZONE

              Where weekday (DAY) and seconds (ss) are optional and day of
              month (D) can consist of 1 or 2 digits.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        date_time_values = self._CopyDateTimeFromStringRFC1123(time_string)

        self._CopyFromDateTimeValues(date_time_values)

    def CopyFromStringRFC2822(self, time_string):
        """Copies time elements from a RFC 2822 date and time string.

        Currently not supported:
        * Comments other than a single comment after the time zone
        * Leap seconds, a seconds value of 60

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YYYY hh:mm:ss ZONE (COMMENT)

              Where weekday (DAY), seconds (ss) and comment (COMMENT) are
              optional, day of month (D) can consist of 1 or 2 digits and year
              (YYYY) can consist of 2, 3 or 4 or more digits. Elements can be
              separated by folding white space.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        date_time_values = self._CopyDateTimeFromStringRFC2822(time_string)

        self._CopyFromDateTimeValues(date_time_values)

    def CopyFromStringRFC822(self, time_string):
        """Copies time elements from a RFC 822 date and time string.

        Args:
          time_string (str): date and time value formatted as:
              DAY, D MONTH YY hh:mm:ss ZONE

              Where weekday (DAY) and seconds (ss) are optional and day of
              month (D) can consist of 1 or 2 digits.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        date_time_values = self._CopyDateTimeFromStringRFC822(time_string)

        self._CopyFromDateTimeValues(date_time_values)

    def CopyFromStringTuple(self, time_elements_tuple):
        """Copies time elements from string-based time elements tuple.

        Args:
          time_elements_tuple (Optional[tuple[str, str, str, str, str, str]]):
              time elements, contains year, month, day of month, hours, minutes and
              seconds.

        Raises:
          ValueError: if the time elements tuple is invalid.
        """
        number_of_elements = len(time_elements_tuple)
        if number_of_elements < 6:
            raise ValueError(
                (
                    f"Invalid time elements tuple at least 6 elements required,"
                    f"got: {number_of_elements:d}"
                )
            )

        year_string = time_elements_tuple[0]
        month_string = time_elements_tuple[1]
        day_of_month_string = time_elements_tuple[2]
        hours_string = time_elements_tuple[3]
        minutes_string = time_elements_tuple[4]
        seconds_string = time_elements_tuple[5]

        try:
            year = int(year_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid year value: {year_string!s}")

        try:
            month = int(month_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid month value: {month_string!s}")

        try:
            day_of_month = int(day_of_month_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid day of month value: {day_of_month_string!s}")

        try:
            hours = int(hours_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid hours value: {hours_string!s}")

        try:
            minutes = int(minutes_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid minutes value: {minutes_string!s}")

        try:
            seconds = int(seconds_string, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid seconds value: {seconds_string!s}")

        self._normalized_timestamp = None
        self._number_of_seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        self._time_elements_tuple = (year, month, day_of_month, hours, minutes, seconds)
        self._time_zone_offset = None

    def CopyToDateTimeString(self):
        """Copies the time elements to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss" or None
              if time elements are missing.
        """
        if self._number_of_seconds is None:
            return None

        year, month, day_of_month, hours, minutes, seconds = self._time_elements_tuple

        return (
            f"{year:04d}-{month:02d}-{day_of_month:02d} "
            f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        )

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()

        serializable_dict["time_elements_tuple"] = self._time_elements_tuple

        if self._is_delta:
            serializable_dict["is_delta"] = True

        return serializable_dict

    def NewFromDeltaAndDate(self, year, month, day_of_month):
        """Creates a new time elements instance from a date time delta and a date.

        Args:
          year (int): year.
          month (int): month, where 1 represents January and 0 if not set.
          day_of_month (int): day of month, where 1 represents the first day and 0
              if not set.

        Returns:
          TimeElements: time elements or None if time elements are missing.

        Raises:
          ValueError: if the instance is not a date time delta.
        """
        if not self._is_delta:
            raise ValueError("Not a date time delta.")

        if self._time_elements_tuple is None:
            return None

        delta_year, delta_month, delta_day_of_month, hours, minutes, seconds = (
            self._time_elements_tuple
        )
        time_elements_tuple = (
            year + delta_year,
            month + delta_month,
            day_of_month + delta_day_of_month,
            hours,
            minutes,
            seconds,
        )
        date_time = self._CreateFromDeltaTuple(time_elements_tuple)
        date_time.is_local_time = self.is_local_time

        return date_time

    def NewFromDeltaAndYear(self, year):
        """Creates a new time elements instance from a date time delta and a year.

        Args:
          year (int): year.

        Returns:
          TimeElements: time elements or None if time elements are missing.

        Raises:
          ValueError: if the instance is not a date time delta.
        """
        return self.NewFromDeltaAndDate(year, 0, 0)


class TimeElementsWithFractionOfSecond(TimeElements):
    """Time elements with a fraction of second interface.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    def __init__(
        self,
        fraction_of_second=None,
        is_delta=False,
        precision=None,
        time_elements_tuple=None,
        time_zone_offset=None,
    ):
        """Initializes time elements.

        Args:
          fraction_of_second (Optional[decimal.Decimal]): fraction of second, which
              must be a value between 0.0 and 1.0.
          is_delta (Optional[bool]): True if the date and time value is relative to
              another date and time value.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_elements_tuple (Optional[tuple[int, int, int, int, int, int]]):
              time elements, contains year, month, day of month, hours, minutes and
              seconds.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.

        Raises:
          ValueError: if the time elements tuple is invalid or fraction of second
              value is out of bounds.
        """
        if fraction_of_second is not None:
            _ValidateFractionOfSecond(fraction_of_second)

        super().__init__(
            is_delta=is_delta,
            precision=precision,
            time_elements_tuple=time_elements_tuple,
            time_zone_offset=time_zone_offset,
        )
        self._fraction_of_second = fraction_of_second

    @property
    def fraction_of_second(self):
        """decimal.Decimal: fraction of second between 0.0 and 1.0, or None."""
        return self._fraction_of_second

    @fraction_of_second.setter
    def fraction_of_second(self, fraction_of_second):
        """Sets the fraction of second value.

        Args:
          fraction_of_second (Optional[decimal.Decimal]): fraction of second,
              which must be a value between 0.0 and 1.0, or None.

        Raises:
          ValueError: if the fraction of second value is out of bounds.
        """
        if fraction_of_second is not None:
            _ValidateFractionOfSecond(fraction_of_second)

        self._normalized_timestamp = None
        self._fraction_of_second = fraction_of_second

    def _CopyFromDateTimeValues(self, date_time_values):
        """Copies time elements from date and time values.

        Args:
          date_time_values (dict[str, int]): date and time values, such as year,
              month, day of month, hours, minutes, seconds, nanoseconds, time zone
              offset in minutes.

        Raises:
          ValueError: if no helper can be created for the current precision.
        """
        year = date_time_values.get("year", 0)
        month = date_time_values.get("month", 0)
        day_of_month = date_time_values.get("day_of_month", 0)
        hours = date_time_values.get("hours", 0)
        minutes = date_time_values.get("minutes", 0)
        seconds = date_time_values.get("seconds", 0)
        nanoseconds = date_time_values.get("nanoseconds", 0)
        time_zone_offset = date_time_values.get("time_zone_offset")

        precision_helper = precisions.PrecisionHelperFactory.CreatePrecisionHelper(
            self._precision
        )
        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            nanoseconds
        )
        self._normalized_timestamp = None
        self._number_of_seconds = self._GetNumberOfSecondsFromElements(
            year, month, day_of_month, hours, minutes, seconds
        )
        self._time_elements_tuple = (year, month, day_of_month, hours, minutes, seconds)
        self._time_zone_offset = time_zone_offset
        self._fraction_of_second = fraction_of_second

    def _CreateFromDeltaTuple(self, time_elements_tuple):
        """Creates a new instance from a resolved delta time elements tuple.

        Args:
          time_elements_tuple (tuple[int, int, int, int, int, int]): resolved
              year, month, day of month, hours, minutes, and seconds.

        Returns:
          TimeElementsWithFractionOfSecond: resolved time elements instance.
        """
        return TimeElementsWithFractionOfSecond(
            fraction_of_second=self._fraction_of_second,
            precision=self._precision,
            time_elements_tuple=time_elements_tuple,
            time_zone_offset=self._time_zone_offset,
        )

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
                and self._fraction_of_second is not None
            ):
                self._normalized_timestamp = (
                    decimal.Decimal(self._number_of_seconds) + self._fraction_of_second
                )
                if self._time_zone_offset:
                    self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def CopyFromDatetime(self, datetime_object):
        """Copies time elements from a Python datetime object.

        A naive datetime object is considered in local time.

        Args:
          datetime_object (datetime.datetime): Python datetime object.
        """
        super().CopyFromDatetime(datetime_object)

        precision_helper = precisions.PrecisionHelperFactory.CreatePrecisionHelper(
            self._precision
        )
        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            datetime_object.microsecond * definitions.NANOSECONDS_PER_MICROSECOND
        )
        self.fraction_of_second = fraction_of_second

    def CopyFromStringTuple(self, time_elements_tuple):
        """Copies time elements from string-based time elements tuple.

        Args:
          time_elements_tuple (Optional[tuple[str, str, str, str, str, str, str]]):
              time elements, contains year, month, day of month, hours, minutes,
              seconds and fraction of seconds.

        Raises:
          ValueError: if the time elements tuple is invalid.
        """
        number_of_elements = len(time_elements_tuple)
        if number_of_elements < 7:
            raise ValueError(
                f"Invalid time elements tuple at least 7 elements required,"
                f"got: {number_of_elements:d}"
            )

        fraction_of_second_string = time_elements_tuple[6]

        try:
            fraction_of_second = decimal.Decimal(fraction_of_second_string)
        except (decimal.InvalidOperation, TypeError, ValueError):
            raise ValueError(
                f"Invalid fraction of second value: {fraction_of_second_string!s}"
            )

        _ValidateFractionOfSecond(fraction_of_second)

        super().CopyFromStringTuple(time_elements_tuple)

        self.fraction_of_second = fraction_of_second

    def CopyToDateTimeString(self):
        """Copies the time elements to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss" or
              "YYYY-MM-DD hh:mm:ss.######" or None if time elements are missing.

        Raises:
          ValueError: if the precision value is unsupported.
        """
        if self._number_of_seconds is None or self._fraction_of_second is None:
            return None

        precision_helper = precisions.PrecisionHelperFactory.CreatePrecisionHelper(
            self._precision
        )
        return precision_helper.CopyToDateTimeString(
            self._time_elements_tuple, self._fraction_of_second
        )

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = super().CopyToSerializableDict()
        serializable_dict["fraction_of_second"] = self._fraction_of_second
        return serializable_dict


class _TimeElementsInSubseconds(TimeElementsWithFractionOfSecond):
    """Shared implementation for sub-second time elements."""

    _DEFAULT_PRECISION = None
    _SUBSECOND_NAME = None
    _SUBSECOND_SCALE = None

    def __init__(
        self,
        is_delta=False,
        precision=None,
        time_elements_tuple=None,
        time_zone_offset=None,
    ):
        """Initializes time elements.

        Args:
          is_delta (Optional[bool]): True if the date and time value is relative to
              another date and time value.
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_elements_tuple (Optional[tuple[int, int, int, int, int, int, int]]):
              time elements, contains year, month, day of month, hours, minutes,
              seconds and sub-second units.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.

        Raises:
          ValueError: if the time elements tuple is invalid.
        """
        fraction_of_second = None
        if time_elements_tuple:
            number_of_elements = len(time_elements_tuple)
            if number_of_elements < 7:
                raise ValueError(
                    (
                        f"Invalid time elements tuple at least 7 elements required,"
                        f"got: {number_of_elements:d}"
                    )
                )

            subseconds = time_elements_tuple[6]
            time_elements_tuple = time_elements_tuple[:6]

            if subseconds < 0 or subseconds >= self._SUBSECOND_SCALE:
                raise ValueError(f"Invalid number of {self._SUBSECOND_NAME:s}s.")

            fraction_of_second = decimal.Decimal(subseconds) / self._SUBSECOND_SCALE

        super().__init__(
            fraction_of_second=fraction_of_second,
            is_delta=is_delta,
            precision=precision,
            time_elements_tuple=time_elements_tuple,
            time_zone_offset=time_zone_offset,
        )

    def _CreateFromDeltaTuple(self, time_elements_tuple):
        """Creates a new instance from a resolved delta time elements tuple.

        Args:
          time_elements_tuple (tuple[int, int, int, int, int, int]): resolved
              year, month, day of month, hours, minutes, and seconds.

        Returns:
          _TimeElementsInSubseconds: resolved time elements instance.
        """
        return type(self)(
            precision=self._precision,
            time_elements_tuple=(*time_elements_tuple, self._GetSubseconds()),
            time_zone_offset=self._time_zone_offset,
        )

    def _GetSubseconds(self):
        """Retrieves the number of sub-second units.

        Returns:
          int: number of sub-second units or None if not set.
        """
        if self._fraction_of_second is None:
            return None
        return int(self._fraction_of_second * self._SUBSECOND_SCALE)

    def CopyFromStringTuple(self, time_elements_tuple):
        """Copies time elements from string-based time elements tuple.

        Args:
          time_elements_tuple (Optional[tuple[str, str, str, str, str, str, str]]):
              time elements, contains year, month, day of month, hours, minutes,
              seconds and sub-second units.

        Raises:
          ValueError: if the time elements tuple is invalid.
        """
        number_of_elements = len(time_elements_tuple)
        if number_of_elements < 7:
            raise ValueError(
                (
                    f"Invalid time elements tuple at least 7 elements required,"
                    f"got: {number_of_elements:d}"
                )
            )

        year, month, day_of_month, hours, minutes, seconds, subseconds = (
            time_elements_tuple[:7]
        )
        try:
            subseconds = int(subseconds, 10)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid {self._SUBSECOND_NAME:s} value: {subseconds!s}")

        if subseconds < 0 or subseconds >= self._SUBSECOND_SCALE:
            raise ValueError(f"Invalid number of {self._SUBSECOND_NAME:s}s.")

        fraction_of_second = decimal.Decimal(subseconds) / self._SUBSECOND_SCALE
        time_elements_tuple = (
            year,
            month,
            day_of_month,
            hours,
            minutes,
            seconds,
            str(fraction_of_second),
        )
        super().CopyFromStringTuple(time_elements_tuple)

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        serializable_dict = self._CreateSerializableDict()

        if self._time_elements_tuple is None:
            serializable_dict["time_elements_tuple"] = None
        else:
            serializable_dict["time_elements_tuple"] = (
                *self._time_elements_tuple,
                self._GetSubseconds(),
            )

        if self._is_delta:
            serializable_dict["is_delta"] = True

        return serializable_dict


class TimeElementsInMilliseconds(_TimeElementsInSubseconds):
    """Time elements in milliseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
      precision (str): precision of the date of the date and time value, that
          represents 1 millisecond (PRECISION_1_MILLISECOND).
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MILLISECOND
    _SUBSECOND_NAME = "millisecond"
    _SUBSECOND_SCALE = definitions.MILLISECONDS_PER_SECOND

    @property
    def milliseconds(self):
        """int: number of milliseconds."""
        return self._GetSubseconds()


class TimeElementsInMicroseconds(_TimeElementsInSubseconds):
    """Time elements in microseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
      precision (str): precision of the date of the date and time value, that
          represents 1 microsecond (PRECISION_1_MICROSECOND).
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MICROSECOND
    _SUBSECOND_NAME = "microsecond"
    _SUBSECOND_SCALE = definitions.MICROSECONDS_PER_SECOND

    @property
    def microseconds(self):
        """int: number of microseconds."""
        return self._GetSubseconds()


class TimeElementsInNanoseconds(_TimeElementsInSubseconds):
    """Time elements in nanoseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
      precision (str): precision of the date of the date and time value, that
          represents 1 nanosecond (PRECISION_1_NANOSECOND).
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_NANOSECOND
    _SUBSECOND_NAME = "nanosecond"
    _SUBSECOND_SCALE = definitions.NANOSECONDS_PER_SECOND

    @property
    def nanoseconds(self):
        """int: number of nanoseconds."""
        return self._GetSubseconds()


factory.Factory.RegisterDateTimeValues(TimeElements)
factory.Factory.RegisterDateTimeValues(TimeElementsWithFractionOfSecond)
factory.Factory.RegisterDateTimeValues(TimeElementsInMilliseconds)
factory.Factory.RegisterDateTimeValues(TimeElementsInMicroseconds)
factory.Factory.RegisterDateTimeValues(TimeElementsInNanoseconds)
