"""POSIX timestamp implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class PosixTime(interface.IntegerTimestamp):
    """POSIX timestamp.

    The POSIX timestamp is a signed integer that contains the number of
    seconds since 1970-01-01 00:00:00 (also known as the POSIX epoch).
    Negative values represent date and times predating the POSIX epoch.

    The POSIX timestamp was initially 32-bit though 64-bit variants
    are known to be used.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_SECOND
    _EPOCH = interface.DateTimeEpoch(1970, 1, 1)


class PosixTimeInMilliseconds(PosixTime):
    """POSIX timestamp in milliseconds.

    Variant of the POSIX timestamp in milliseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MILLISECOND
    _FRACTION_DIGITS = 3
    _TICKS_PER_SECOND = definitions.MILLISECONDS_PER_SECOND


class PosixTimeInMicroseconds(PosixTime):
    """POSIX timestamp in microseconds.

    Variant of the POSIX timestamp in microseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MICROSECOND
    _FRACTION_DIGITS = 6
    _TICKS_PER_SECOND = definitions.MICROSECONDS_PER_SECOND


class PosixTimeInNanoseconds(PosixTime):
    """POSIX timestamp in nanoseconds.

    Variant of the POSIX timestamp in nanoseconds.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_NANOSECOND
    _FRACTION_DIGITS = 9
    _TICKS_PER_SECOND = definitions.NANOSECONDS_PER_SECOND


factory.Factory.RegisterDateTimeValues(PosixTime)
factory.Factory.RegisterDateTimeValues(PosixTimeInMilliseconds)
factory.Factory.RegisterDateTimeValues(PosixTimeInMicroseconds)
factory.Factory.RegisterDateTimeValues(PosixTimeInNanoseconds)
