"""Delphi TDateTime implementation."""

import math

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface
from dfdatetime import ole_automation_date


class DelphiDateTime(ole_automation_date.OLEAutomationDate):
    """Delphi TDateTime timestamp.

    The Delphi TDateTime timestamp is a floating point value that contains
    the number of days since 1899-12-30 00:00:00 (also known as the epoch).
    Negative values represent date and times predating the epoch.

    The maximal correct date supported by TDateTime values is limited to:
    9999-12-31 23:59:59.999

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MILLISECOND

    # The difference between December 30, 1899 and January 1, 1970 in days.
    _DELPHI_TO_POSIX_BASE = 25569

    _EPOCH = interface.DateTimeEpoch(1899, 12, 30)
    _MAX_YEAR = 9999
    _MIN_YEAR = 1

    def CopyToDateTimeString(self):
        """Copies the Delphi TDateTime timestamp to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss.######" or
              None if the timestamp is missing or out of range.
        """
        if self._timestamp is None or not math.isfinite(self._timestamp):
            return None

        number_of_seconds = (
            ole_automation_date.GetNumberOfDaysFromTimestamp(self._timestamp)
            * definitions.SECONDS_PER_DAY
        )
        if not math.isfinite(number_of_seconds):
            return None

        whole_seconds = math.floor(number_of_seconds)
        microseconds = int(
            (number_of_seconds - whole_seconds) * definitions.MICROSECONDS_PER_SECOND
        )
        if microseconds >= definitions.MICROSECONDS_PER_SECOND:
            whole_seconds += 1
            microseconds = 0

        number_of_days, hours, minutes, seconds = self._GetTimeValues(whole_seconds)
        # The maximum date supported by TDateTime values is limited to:
        # 9999-12-31 23:59:59.999 (approximate 2958465 days since epoch).
        # The minimum date is unknown hence assuming it is limited to:
        # 0001-01-01 00:00:00.000 (approximate -693593 days since epoch).
        if number_of_days < -693593 or number_of_days > 2958465:
            return None

        year, month, day_of_month = self._GetDateValuesWithEpoch(
            number_of_days, self._EPOCH
        )
        return (
            f"{year:04d}-{month:02d}-{day_of_month:02d} "
            f"{hours:02d}:{minutes:02d}:{seconds:02d}.{microseconds:06d}"
        )


factory.Factory.RegisterDateTimeValues(DelphiDateTime)
