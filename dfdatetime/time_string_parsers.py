"""C ctime, ISO 8601 and RFC 822/1123/2822 date and time string parsers."""

import decimal

from dfdatetime import definitions

# The C (POSIX) locale abbreviated weekday names, where the index represents
# the number of days since Sunday.
_CTIME_WEEKDAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")

_RFC_MONTH_MAPPINGS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}

_RFC_TIME_ZONE_MAPPINGS = {
    "UT": 0,
    "GMT": 0,
    "EST": -5,
    "EDT": -4,
    "CST": -6,
    "CDT": -5,
    "MST": -7,
    "MDT": -6,
    "PST": -8,
    "PDT": -7,
    "A": -1,
    "B": -2,
    "C": -3,
    "D": -4,
    "E": -5,
    "F": -6,
    "G": -7,
    "H": -8,
    "I": -9,
    "K": -10,
    "L": -11,
    "M": -12,
    "N": 1,
    "O": 2,
    "P": 3,
    "Q": 4,
    "R": 5,
    "S": 6,
    "T": 7,
    "U": 8,
    "V": 9,
    "W": 10,
    "X": 11,
    "Y": 12,
    "Z": 0,
}

_RFC_WEEKDAYS = frozenset(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])


def _GetDayOfWeek(year, month, day_of_month):
    """Determines the day of week of a date in the proleptic Gregorian calendar.

    Args:
      year (int): year.
      month (int): month, where 1 represents January.
      day_of_month (int): day of month.

    Returns:
      int: day of week, where 0 represents Sunday.
    """
    month_offsets = (0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4)
    if month < 3:
        year -= 1

    return (
        year
        + (year // 4)
        - (year // 100)
        + (year // 400)
        + month_offsets[month - 1]
        + day_of_month
    ) % 7


def _ParseTimeZoneOffsetISO8601(time_zone_string):
    """Parses an ISO 8601 time zone offset string into minutes.

    Supports extended ([+-]hh:mm), basic ([+-]hhmm), and hour-only ([+-]hh)
    offset notations.

    Args:
      time_zone_string (str): ISO 8601 time zone offset string.

    Returns:
      int: time zone offset in minutes from UTC.

    Raises:
      ValueError: if the time zone offset string is invalid or out of bounds.
    """
    time_zone_string_length = len(time_zone_string)
    if time_zone_string_length == 3:
        time_zone_string = f"{time_zone_string:s}:00"
    elif time_zone_string_length == 5:
        hours_part = time_zone_string[:3]
        minutes_part = time_zone_string[3:5]
        time_zone_string = f"{hours_part:s}:{minutes_part:s}"

    return ParseTimeZoneOffset(time_zone_string)


def _ValidateDayOfMonth(year, month, day_of_month, day_of_month_string):
    """Validates day of month against the calendar length of the month.

    Args:
      year (int): year.
      month (int): month, where 1 represents January.
      day_of_month (int): day of month.
      day_of_month_string (str): original day of month string for error reporting.

    Raises:
      ValueError: if the day of month is out of bounds for the month and year.
    """
    days_per_month = definitions.DAYS_PER_MONTH[month - 1]
    if month == 2 and ((year % 4 == 0 and year % 100 != 0) or year % 400 == 0):
        days_per_month += 1

    if day_of_month < 1 or day_of_month > days_per_month:
        raise ValueError(f"Invalid day of month: {day_of_month_string:s}.")


def ParseDigits(value_string, error_message):
    """Parses a string of ASCII digits into an integer.

    Args:
      value_string (str): string containing only ASCII digits.
      error_message (str): error message if parsing fails.

    Returns:
      int: parsed integer value.

    Raises:
      ValueError: if the string does not consist solely of ASCII digits.
    """
    if (
        not isinstance(value_string, str)
        or not value_string.isascii()
        or not value_string.isdigit()
    ):
        raise ValueError(error_message)

    return int(value_string, 10)


def ParseTimeZoneOffset(time_zone_string):
    """Parses a [+-]hh:mm time zone offset string into minutes.

    Args:
      time_zone_string (str): time zone offset string formatted as [+-]hh:mm.

    Returns:
      int: time zone offset in minutes from UTC.

    Raises:
      ValueError: if the time zone offset string is invalid or out of bounds.
    """
    if (
        len(time_zone_string) != 6
        or time_zone_string[0] not in ("+", "-")
        or time_zone_string[3] != ":"
    ):
        raise ValueError("Invalid time string.")

    hours_from_utc = ParseDigits(
        time_zone_string[1:3], "Unable to parse time zone hours offset."
    )

    if hours_from_utc not in range(0, 15):
        raise ValueError("Time zone hours offset value out of bounds.")

    minutes_from_utc = ParseDigits(
        time_zone_string[4:6], "Unable to parse time zone minutes offset."
    )

    if minutes_from_utc not in range(0, 60):
        raise ValueError("Time zone minutes offset value out of bounds.")

    time_zone_offset = (hours_from_utc * 60) + minutes_from_utc

    if time_zone_string[0] == "-":
        time_zone_offset = -time_zone_offset

    return time_zone_offset


def ParseTimeStringISO8601(time_string):
    """Parses a time from an ISO 8601 time string.

    Args:
      time_string (str): time value formatted as:
          hh:mm:ss.######[+-]##:## (extended) or hhmmss.######[+-]#### (basic).

          Where # are numeric digits ranging from 0 to 9. Minutes, seconds,
          fraction of the least significant time component, and time zone
          offset (Z, [+-]hh:mm, [+-]hhmm, or [+-]hh) are optional.

    Returns:
      tuple[int, int, int, int, int]: hours, minutes, seconds, nanoseconds,
          time zone offset in minutes.

    Raises:
      ValueError: if the time string is invalid or not supported.
    """
    if time_string.endswith("Z"):
        time_string = "".join([time_string[:-1], "+00:00"])

    time_string_length = len(time_string)

    # The time string should at least contain 'hh'.
    if time_string_length < 2:
        raise ValueError("Time string too short.")

    hours = ParseDigits(time_string[0:2], "Unable to parse hours.")

    if hours not in range(0, 24):
        raise ValueError(f"Hours value: {hours:d} out of bounds.")

    minutes = None
    seconds = None
    nanoseconds = None
    time_zone_offset = None

    time_string_index = 2

    # Minutes are either specified as 'hhmm', 'hh:mm' or as a fractional part
    # 'hh[.,]###'.
    has_colon = False
    if time_string_index + 1 < time_string_length and time_string[
        time_string_index
    ] not in (".", ",", "+", "-"):
        if time_string[time_string_index] == ":":
            has_colon = True
            time_string_index += 1

        if time_string_index + 2 > time_string_length:
            raise ValueError("Time string too short.")

        minutes = ParseDigits(
            time_string[time_string_index : time_string_index + 2],
            "Unable to parse minutes.",
        )

        time_string_index += 2

    # Seconds are either specified as 'hhmmss', 'hh:mm:ss' or as a fractional
    # part 'hh:mm[.,]###' or 'hhmm[.,]###'.
    if time_string_index + 1 < time_string_length and time_string[
        time_string_index
    ] not in (".", ",", "+", "-"):
        if has_colon:
            if time_string[time_string_index] != ":":
                raise ValueError("Invalid time string.")
            time_string_index += 1
        elif time_string[time_string_index] == ":":
            raise ValueError("Invalid time string.")

        if time_string_index + 2 > time_string_length:
            raise ValueError("Time string too short.")

        seconds = ParseDigits(
            time_string[time_string_index : time_string_index + 2],
            "Unable to parse day of seconds.",
        )

        time_string_index += 2

    time_zone_string_index = time_string_index
    while time_zone_string_index < time_string_length:
        if time_string[time_zone_string_index] in ("+", "-"):
            break

        time_zone_string_index += 1

    # The calculations that follow rely on the time zone string index
    # to point beyond the string in case no time zone offset was defined.
    if time_zone_string_index == time_string_length - 1:
        time_zone_string_index += 1

    if time_string_length > time_string_index and time_string[time_string_index] in (
        ".",
        ",",
    ):
        time_string_index += 1
        time_fraction_string = time_string[time_string_index:time_zone_string_index]
        if not time_fraction_string.isascii() or not time_fraction_string.isdigit():
            raise ValueError("Unable to parse time fraction.")

        if minutes is not None and seconds is not None:
            nanoseconds = int(time_fraction_string[:9].ljust(9, "0"), 10)
        else:
            truncated_fraction = time_fraction_string[:18]
            time_fraction = decimal.Decimal(
                int(truncated_fraction, 10)
            ) / decimal.Decimal(10 ** len(truncated_fraction))

            if minutes is None:
                time_fraction *= 60
                minutes = int(time_fraction)
                time_fraction -= minutes

            if seconds is None:
                time_fraction *= 60
                seconds = int(time_fraction)
                time_fraction -= seconds

            time_fraction *= definitions.NANOSECONDS_PER_SECOND
            nanoseconds = int(time_fraction)
    elif time_string_index != time_zone_string_index:
        raise ValueError("Invalid time string.")

    if minutes is not None and minutes not in range(0, 60):
        raise ValueError(f"Minutes value: {minutes:d} out of bounds.")

    # TODO: support a leap second?
    if seconds is not None and seconds not in range(0, 60):
        raise ValueError(f"Seconds value: {seconds:d} out of bounds.")

    if time_zone_string_index < time_string_length:
        time_zone_offset = _ParseTimeZoneOffsetISO8601(
            time_string[time_zone_string_index:]
        )

    return hours, minutes, seconds, nanoseconds, time_zone_offset


def ParseDateTimeStringCtime(time_string, weekdays=None):
    """Parses a date and time from a C ctime (or asctime) date and time string.

    Args:
      time_string (str): date and time value formatted as:
          DAY MONTH DD hh:mm:ss YYYY

          Where weekday (DAY) is one of the weekday names, month (MONTH) is
          the C locale abbreviation and day of month (DD) consists of 2
          characters, where a single digit day of month is padded with a
          space or a 0.
      weekdays (Optional[list[str]]): 7 weekday names, starting with
          Sunday, such as localized weekday names, which can contain
          spaces. If not provided the C locale (US English) abbreviated
          weekday names are used.

    Returns:
      dict[str, int]: date and time values, such as year, month, day of month,
          hours, minutes, seconds.

    Raises:
      ValueError: if the time string or weekday names are invalid or not
          supported.
    """
    if weekdays is None:
        weekdays = _CTIME_WEEKDAYS
    elif len(weekdays) != 7:
        raise ValueError("Unsupported number of weekday names.")

    if not time_string:
        raise ValueError("Invalid time string.")

    # The month, day of month, time of day and year have a fixed size, where
    # a (localized) weekday name can contain spaces.
    if len(time_string) < 22 or time_string[-21] != " ":
        raise ValueError("Unsupported time string length.")

    weekday_string, date_time_string = time_string[:-21], time_string[-20:]

    if (
        date_time_string[3] != " "
        or date_time_string[6] != " "
        or date_time_string[15] != " "
    ):
        raise ValueError("Invalid time string - missing separator.")

    month_string = date_time_string[0:3]

    month = _RFC_MONTH_MAPPINGS.get(month_string)
    if not month:
        raise ValueError(f"Invalid month: {month_string:s}.")

    day_of_month_string = date_time_string[4:6]

    day_of_month = ParseDigits(
        day_of_month_string.lstrip(" "),
        f"Invalid day of month: {day_of_month_string:s}.",
    )

    time_of_day_string = date_time_string[7:15]
    if time_of_day_string[2] != ":" or time_of_day_string[5] != ":":
        raise ValueError(f"Invalid time of day: {time_of_day_string:s}.")

    hours = ParseDigits(time_of_day_string[0:2], "Unable to parse hours.")

    if hours not in range(0, 24):
        raise ValueError(f"Hours value: {hours:d} out of bounds.")

    minutes = ParseDigits(time_of_day_string[3:5], "Unable to parse minutes.")

    if minutes not in range(0, 60):
        raise ValueError(f"Minutes value: {minutes:d} out of bounds.")

    seconds = ParseDigits(time_of_day_string[6:8], "Unable to parse seconds.")

    if seconds not in range(0, 60):
        raise ValueError(f"Seconds value: {seconds:d} out of bounds.")

    year_string = date_time_string[16:20]

    year = ParseDigits(year_string, f"Invalid year: {year_string:s}.")

    _ValidateDayOfMonth(year, month, day_of_month, day_of_month_string)

    weekday = weekdays[_GetDayOfWeek(year, month, day_of_month)]
    if weekday_string != weekday:
        raise ValueError(
            f"Weekday: {weekday_string:s} does not match date, expected: {weekday:s}."
        )

    return {
        "year": year,
        "month": month,
        "day_of_month": day_of_month,
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds,
    }


def ParseDateTimeStringISO8601(time_string, parse_date):
    """Parses a date and time from an ISO 8601 date and time string.

    Supports extended (YYYY-MM-DD) and basic (YYYYMMDD) calendar dates with an
    optional "T"-separated time of day and time zone designator. Ordinal dates
    (YYYY-DDD, YYYYDDD) and week dates (YYYY-Www, YYYY-Www-D, YYYYWww,
    YYYYWwwD) are currently not supported.

    Args:
      time_string (str): date and time value formatted as:
          YYYY-MM-DDThh:mm:ss.######[+-]##:## or YYYYMMDDThhmmss.######[+-]####
      parse_date (Callable[[str], tuple[int, int, int]]): callable that parses
          the YYYY-MM-DD date prefix.

    Returns:
      dict[str, int]: date and time values, such as year, month, day of month,
          hours, minutes, seconds, nanoseconds, time zone offset in minutes.

    Raises:
      ValueError: if the time string is invalid or not supported.
    """
    if not time_string:
        raise ValueError("Invalid time string.")

    date_string, separator, time_part_string = time_string.partition("T")

    if "-" in date_string:
        year, month, day_of_month = parse_date(date_string)
        date_length = date_string.find("-") + 6
        if len(date_string) != date_length:
            raise ValueError("Invalid time string - missing date and time separator.")
    else:
        if (
            len(date_string) != 8
            or not date_string.isascii()
            or not date_string.isdigit()
        ):
            raise ValueError("Invalid date string.")

        year_string = date_string[0:4]
        month_string = date_string[4:6]
        day_of_month_string = date_string[6:8]
        extended_date_string = (
            f"{year_string:s}-{month_string:s}-{day_of_month_string:s}"
        )
        year, month, day_of_month = parse_date(extended_date_string)

    if not separator:
        return {"year": year, "month": month, "day_of_month": day_of_month}

    hours, minutes, seconds, nanoseconds, time_zone_offset = ParseTimeStringISO8601(
        time_part_string
    )
    date_time_values = {
        "year": year,
        "month": month,
        "day_of_month": day_of_month,
        "hours": hours,
    }
    if minutes is not None:
        date_time_values["minutes"] = minutes
    if seconds is not None:
        date_time_values["seconds"] = seconds
    if nanoseconds is not None:
        date_time_values["nanoseconds"] = nanoseconds
    if time_zone_offset is not None:
        date_time_values["time_zone_offset"] = time_zone_offset

    return date_time_values


def ParseTimeStringRFC(time_string, time_zone_string):
    """Parses a time from a RFC 822, RFC 1123 or RFC 2822 time string.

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
    time_string_length = len(time_string)

    # The time string should at least contain 'hh:mm'.
    if time_string_length < 5:
        raise ValueError("Time string too short.")

    if time_string_length > 8:
        raise ValueError("Time string too long.")

    if time_string[2] != ":":
        raise ValueError("Invalid hours and minutes separator.")

    hours = ParseDigits(time_string[0:2], "Unable to parse hours.")

    if hours not in range(0, 24):
        raise ValueError(f"Hours value: {hours:d} out of bounds.")

    minutes = ParseDigits(time_string[3:5], "Unable to parse minutes.")

    if minutes not in range(0, 60):
        raise ValueError(f"Minutes value: {minutes:d} out of bounds.")

    seconds = None

    if time_string_length > 5:
        if time_string_length < 8:
            raise ValueError("Time string too short.")

        if time_string[5] != ":":
            raise ValueError("Invalid minutes and seconds separator.")

        seconds = ParseDigits(time_string[6:8], "Unable to parse seconds.")

        if seconds not in range(0, 60):
            raise ValueError(f"Seconds value: {seconds:d} out of bounds.")

    time_zone_string_length = len(time_zone_string)
    if time_zone_string_length > 5:
        raise ValueError("Time zone string too long.")

    if time_zone_string_length < 5:
        hours_from_utc = _RFC_TIME_ZONE_MAPPINGS.get(time_zone_string)
        minutes_from_utc = 0
        if hours_from_utc is None:
            raise ValueError(f"Invalid time zone: {time_zone_string:s}.")

    else:
        if time_zone_string[0] not in ("+", "-"):
            raise ValueError(f"Invalid time zone: {time_zone_string:s}.")

        hours_from_utc = ParseDigits(
            time_zone_string[1:3], "Unable to parse time zone hours offset."
        )

        if hours_from_utc not in range(0, 15):
            raise ValueError("Time zone hours offset value out of bounds.")

        minutes_from_utc = ParseDigits(
            time_zone_string[3:5], "Unable to parse time zone minutes offset."
        )

        if minutes_from_utc not in range(0, 60):
            raise ValueError("Time zone minutes offset value out of bounds.")

    time_zone_offset = (hours_from_utc * 60) + minutes_from_utc
    if time_zone_string[0] == "-":
        time_zone_offset = -time_zone_offset

    return hours, minutes, seconds, time_zone_offset


def _ParseRFCDateTimeSegments(string_segments, parse_year):
    """Parses the 5 date/time/zone segments of an RFC 822/1123/2822 timestamp.

    Args:
      string_segments (list[str]): segments [day, month, year, time, zone].
      parse_year (Callable[[str], int]): callable that parses the year segment.

    Returns:
      dict[str, int]: date and time values, such as year, month, day of month,
          hours, minutes, seconds, time zone offset in minutes.

    Raises:
      ValueError: if any segment is invalid or out of bounds.
    """
    if len(string_segments) != 5:
        raise ValueError("Unsupported number of time string segments.")

    day_of_month_string = string_segments[0]

    if len(day_of_month_string) not in (1, 2):
        raise ValueError(f"Invalid day of month: {day_of_month_string:s}.")

    day_of_month = ParseDigits(
        day_of_month_string, f"Invalid day of month: {day_of_month_string:s}."
    )
    if day_of_month == 0:
        raise ValueError(f"Invalid day of month: {day_of_month_string:s}.")

    month_string = string_segments[1]

    month = _RFC_MONTH_MAPPINGS.get(month_string)
    if not month:
        raise ValueError(f"Invalid month: {month_string:s}.")

    year = parse_year(string_segments[2])

    _ValidateDayOfMonth(year, month, day_of_month, day_of_month_string)

    hours, minutes, seconds, time_zone_offset = ParseTimeStringRFC(
        string_segments[3], string_segments[4]
    )
    date_time_values = {
        "year": year,
        "month": month,
        "day_of_month": day_of_month,
        "hours": hours,
        "minutes": minutes,
        "time_zone_offset": time_zone_offset,
    }
    if seconds is not None:
        date_time_values["seconds"] = seconds

    return date_time_values


def ParseDateTimeStringRFC822Or1123(time_string, year_string_length):
    """Parses a date and time from a RFC 822 or RFC 1123 date and time string.

    Args:
      time_string (str): date and time value formatted as:
          DAY, D MONTH YY[YY] hh:mm:ss ZONE

          Where weekday (DAY) and seconds (ss) are optional and day of
          month (D) can consist of 1 or 2 digits.
      year_string_length (int): expected number of digits in the year (2 or 4).

    Returns:
      dict[str, int]: date and time values, such as year, month, day of month,
          hours, minutes, seconds, time zone offset in minutes.

    Raises:
      ValueError: if the time string is invalid or not supported.
    """
    if not time_string:
        raise ValueError("Invalid time string.")

    string_segments = time_string.split(" ")

    if len(string_segments) not in (5, 6):
        raise ValueError("Unsupported number of time string segments.")

    weekday_string = string_segments[0]
    if weekday_string.endswith(","):
        weekday_string = weekday_string[:-1]
        if weekday_string not in _RFC_WEEKDAYS:
            raise ValueError(f"Invalid weekday: {weekday_string:s}.")

        string_segments.pop(0)

    def _ParseYear(year_string):
        if len(year_string) != year_string_length:
            raise ValueError(f"Invalid year: {year_string:s}.")
        year = ParseDigits(year_string, f"Invalid year: {year_string:s}.")
        if year_string_length == 2:
            year += 1900
        return year

    return _ParseRFCDateTimeSegments(string_segments, _ParseYear)


def ParseDateTimeStringRFC2822(time_string):
    """Parses a date and time from a RFC 2822 date and time string.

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

    Returns:
      dict[str, int]: date and time values, such as year, month, day of month,
          hours, minutes, seconds, time zone offset in minutes.

    Raises:
      ValueError: if the time string is invalid or not supported.
    """
    if not time_string:
        raise ValueError("Invalid time string.")

    time_string = time_string.strip()

    if time_string.endswith(")"):
        comment_index = time_string.find("(")
        if (
            comment_index < 0
            or time_string.find(")") != len(time_string) - 1
            or time_string.rfind("(") != comment_index
        ):
            raise ValueError("Invalid comment.")

        time_string = time_string[:comment_index]

    weekday_string, separator, date_time_string = time_string.partition(",")
    if separator:
        weekday_string = weekday_string.strip()
        if weekday_string not in _RFC_WEEKDAYS:
            raise ValueError(f"Invalid weekday: {weekday_string:s}.")

        time_string = date_time_string

    def _ParseYear(year_string):
        year_string_length = len(year_string)
        if year_string_length < 2:
            raise ValueError(f"Invalid year: {year_string:s}.")
        year = ParseDigits(year_string, f"Invalid year: {year_string:s}.")
        # Obsolete 2-digit and 3-digit years are interpreted as defined in
        # RFC 2822 section 4.3.
        if year_string_length == 2 and year < 50:
            year += 2000
        elif year_string_length in (2, 3):
            year += 1900
        return year

    return _ParseRFCDateTimeSegments(time_string.split(), _ParseYear)
