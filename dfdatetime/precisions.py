"""Date and time precision helpers."""

import decimal
import math

from dfdatetime import definitions


def NormalizeFractionOfSecond(fraction_of_second):
    """Validates and normalizes a fraction of second value to Decimal in [0, 1).

    Args:
      fraction_of_second (decimal.Decimal|float|int): fraction of second value.

    Returns:
      decimal.Decimal: validated fraction of second value.

    Raises:
      ValueError: if the fraction of second value is not finite or out of bounds.
    """
    if isinstance(fraction_of_second, bool):
        raise ValueError(
            f"Fraction of second value: {fraction_of_second!s} out of bounds."
        )

    try:
        is_valid = math.isfinite(fraction_of_second) and 0 <= fraction_of_second < 1
    except (decimal.InvalidOperation, TypeError, ValueError):
        is_valid = False

    if not is_valid:
        raise ValueError(
            f"Fraction of second value: {fraction_of_second!s} out of bounds."
        )

    if not isinstance(fraction_of_second, decimal.Decimal):
        fraction_of_second = decimal.Decimal(str(fraction_of_second))

    return fraction_of_second


class DateTimePrecisionHelper:
    """Date time precision helper interface.

    This is the super class of different date and time precision helpers.

    Time precision helpers provide functionality for converting date and time values
    between different precisions.
    """

    _FRACTION_DIGITS = None
    _NANOSECONDS_PER_UNIT = None
    _UNITS_PER_SECOND = None

    @classmethod
    def CopyNanosecondsToFractionOfSecond(cls, nanoseconds):
        """Copies the number of nanoseconds to a fraction of second value.

        Args:
          nanoseconds (int): number of nanoseconds.

        Returns:
          decimal.Decimal: fraction of second, which must be a value between 0.0 and
              1.0.

        Raises:
          NotImplementedError: if the precision helper is not configured.
          ValueError: if the number of nanoseconds is out of bounds.
        """
        if cls._NANOSECONDS_PER_UNIT is None or cls._UNITS_PER_SECOND is None:
            raise NotImplementedError()

        if nanoseconds < 0 or nanoseconds >= definitions.NANOSECONDS_PER_SECOND:
            raise ValueError(
                f"Number of nanoseconds value: {nanoseconds:d} out of bounds."
            )

        units, _ = divmod(nanoseconds, cls._NANOSECONDS_PER_UNIT)
        return decimal.Decimal(units) / cls._UNITS_PER_SECOND

    @classmethod
    def CopyToDateTimeString(cls, time_elements_tuple, fraction_of_second):
        """Copies the time elements and fraction of second to a string.

        Args:
          time_elements_tuple (tuple[int, int, int, int, int, int]):
              time elements, contains year, month, day of month, hours, minutes and
              seconds.
          fraction_of_second (decimal.Decimal): fraction of second, which must be a
              value between 0.0 and 1.0.

        Returns:
          str: date and time value formatted as: YYYY-MM-DD hh:mm:ss with fraction
              of second part that corresponds to the precision.

        Raises:
          NotImplementedError: if the precision helper is not configured.
          ValueError: if the fraction of second is out of bounds.
        """
        if cls._FRACTION_DIGITS is None or cls._UNITS_PER_SECOND is None:
            raise NotImplementedError()

        fraction_of_second = NormalizeFractionOfSecond(fraction_of_second)

        year, month, day_of_month, hours, minutes, seconds = time_elements_tuple
        date_time_string = (
            f"{year:04d}-{month:02d}-{day_of_month:02d} "
            f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        )
        if cls._FRACTION_DIGITS:
            fraction_units = int(fraction_of_second * cls._UNITS_PER_SECOND)
            date_time_string = (
                f"{date_time_string:s}.{fraction_units:0{cls._FRACTION_DIGITS:d}d}"
            )

        return date_time_string


class SecondsPrecisionHelper(DateTimePrecisionHelper):
    """Seconds precision helper."""

    _FRACTION_DIGITS = 0
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_SECOND
    _UNITS_PER_SECOND = 1


class DecisecondsPrecisionHelper(DateTimePrecisionHelper):
    """Deciseconds (100 ms) precision helper."""

    _FRACTION_DIGITS = 1
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_DECISECOND
    _UNITS_PER_SECOND = definitions.DECISECONDS_PER_SECOND


class CentisecondsPrecisionHelper(DateTimePrecisionHelper):
    """Centiseconds (10 ms) precision helper."""

    _FRACTION_DIGITS = 2
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_CENTISECOND
    _UNITS_PER_SECOND = definitions.CENTISECONDS_PER_SECOND


class MillisecondsPrecisionHelper(DateTimePrecisionHelper):
    """Milliseconds precision helper."""

    _FRACTION_DIGITS = 3
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_MILLISECOND
    _UNITS_PER_SECOND = definitions.MILLISECONDS_PER_SECOND


class DecimillisecondsPrecisionHelper(DateTimePrecisionHelper):
    """Decimilliseconds (100 microseconds) precision helper."""

    _FRACTION_DIGITS = 4
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_DECIMILLISECOND
    _UNITS_PER_SECOND = definitions.DECIMILLISECONDS_PER_SECOND


class TenMicrosecondsPrecisionHelper(DateTimePrecisionHelper):
    """Ten microseconds precision helper."""

    _FRACTION_DIGITS = 5
    _NANOSECONDS_PER_UNIT = 10000
    _UNITS_PER_SECOND = 100000


class MicrosecondsPrecisionHelper(DateTimePrecisionHelper):
    """Microseconds precision helper."""

    _FRACTION_DIGITS = 6
    _NANOSECONDS_PER_UNIT = definitions.NANOSECONDS_PER_MICROSECOND
    _UNITS_PER_SECOND = definitions.MICROSECONDS_PER_SECOND


class HundredNanosecondsPrecisionHelper(DateTimePrecisionHelper):
    """Hundred nanoseconds precision helper."""

    _FRACTION_DIGITS = 7
    _NANOSECONDS_PER_UNIT = 100
    _UNITS_PER_SECOND = 10000000


class TenNanosecondsPrecisionHelper(DateTimePrecisionHelper):
    """Ten nanoseconds precision helper."""

    _FRACTION_DIGITS = 8
    _NANOSECONDS_PER_UNIT = 10
    _UNITS_PER_SECOND = 100000000


class NanosecondsPrecisionHelper(DateTimePrecisionHelper):
    """Nanoseconds precision helper."""

    _FRACTION_DIGITS = 9
    _NANOSECONDS_PER_UNIT = 1
    _UNITS_PER_SECOND = definitions.NANOSECONDS_PER_SECOND


class PrecisionHelperFactory:
    """Date time precision helper factory."""

    _PRECISION_CLASSES = {
        definitions.PRECISION_1_DAY: SecondsPrecisionHelper,
        definitions.PRECISION_1_HOUR: SecondsPrecisionHelper,
        definitions.PRECISION_1_MINUTE: SecondsPrecisionHelper,
        definitions.PRECISION_2_SECONDS: SecondsPrecisionHelper,
        definitions.PRECISION_1_SECOND: SecondsPrecisionHelper,
        definitions.PRECISION_100_MILLISECONDS: DecisecondsPrecisionHelper,
        definitions.PRECISION_10_MILLISECONDS: CentisecondsPrecisionHelper,
        definitions.PRECISION_1_MILLISECOND: MillisecondsPrecisionHelper,
        definitions.PRECISION_100_MICROSECONDS: DecimillisecondsPrecisionHelper,
        definitions.PRECISION_10_MICROSECONDS: TenMicrosecondsPrecisionHelper,
        definitions.PRECISION_1_MICROSECOND: MicrosecondsPrecisionHelper,
        definitions.PRECISION_100_NANOSECONDS: HundredNanosecondsPrecisionHelper,
        definitions.PRECISION_10_NANOSECONDS: TenNanosecondsPrecisionHelper,
        definitions.PRECISION_1_NANOSECOND: NanosecondsPrecisionHelper,
    }

    @classmethod
    def CreatePrecisionHelper(cls, precision):
        """Creates a precision helper.

        Args:
          precision (str): precision of the date and time value, which should
              be one of the PRECISION_VALUES in definitions.

        Returns:
          class: date time precision helper class.

        Raises:
          ValueError: if the precision value is unsupported.
        """
        precision_helper_class = cls._PRECISION_CLASSES.get(precision)
        if not precision_helper_class:
            raise ValueError(f"Unsupported precision: {precision!s}")

        return precision_helper_class
