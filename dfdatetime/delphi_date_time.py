"""Delphi TDateTime implementation."""

import decimal
import math

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface
from dfdatetime import ole_automation_date


class DelphiDateTime(ole_automation_date.OLEAutomationDate):
    """Delphi TDateTime timestamp.

    The Delphi TDateTime timestamp is a floating point value that contains
    the number of days since 1899-12-30 00:00:00 (also known as the epoch),
    where the fractional part represents the fraction of a day since midnight.
    Negative values represent date and times predating the epoch. The time
    zone is externally represented, typically UTC.

    The supported date range is 0001-01-01 00:00:00.000 through
    9999-12-31 23:59:59.999.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MILLISECOND

    _EPOCH = interface.DateTimeEpoch(1899, 12, 30)
    # 0001-01-01 00:00:00.000 through 9999-12-31 23:59:59.999 relative to epoch.
    _MAXIMUM_NUMBER_OF_DAYS = 2958465
    _MAXIMUM_YEAR = 9999
    _MINIMUM_NUMBER_OF_DAYS = -693593
    _MINIMUM_YEAR = 1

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
                number_of_days = ole_automation_date.GetNumberOfDaysFromTimestamp(
                    decimal.Decimal(self._timestamp)
                )
                if (
                    self._MINIMUM_NUMBER_OF_DAYS
                    <= number_of_days
                    < self._MAXIMUM_NUMBER_OF_DAYS + 1
                ):
                    self._normalized_timestamp = (
                        number_of_days - self._OLE_AUTOMATION_DATE_TO_POSIX_BASE
                    ) * definitions.SECONDS_PER_DAY

                    if self._time_zone_offset:
                        self._normalized_timestamp -= self._time_zone_offset * 60

        return self._normalized_timestamp

    def CopyToDateTimeString(self):
        """Copies the Delphi TDateTime timestamp to a date and time string.

        Returns:
          str: date and time value formatted as: "YYYY-MM-DD hh:mm:ss.######" or
              None if the timestamp is missing or out of range.
        """
        if self._timestamp is None or not math.isfinite(self._timestamp):
            return None

        number_of_days = ole_automation_date.GetNumberOfDaysFromTimestamp(
            self._timestamp
        )
        if (
            number_of_days < self._MINIMUM_NUMBER_OF_DAYS
            or number_of_days >= self._MAXIMUM_NUMBER_OF_DAYS + 1
        ):
            return None

        return super().CopyToDateTimeString()


factory.Factory.RegisterDateTimeValues(DelphiDateTime)
