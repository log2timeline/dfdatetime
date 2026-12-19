""".NET DateTime implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class DotNetDateTime(interface.IntegerTimestamp):
    """.NET DateTime ticks.

    The .NET DateTime timestamp is a 64-bit integer that contains the date and
    time as the number of 100-nanosecond intervals since 0001-01-01 00:00:00
    in the proleptic Gregorian Calendar. The .NET DateTime range is
    0001-01-01 00:00:00.0000000 through 9999-12-31 23:59:59.9999999. The time
    zone is externally represented, typically UTC.

    Also see:
      https://learn.microsoft.com/en-us/dotnet/api/system.datetime?view=net-8.0
      https://learn.microsoft.com/en-us/dotnet/api/system.datetime.ticks?view=net-8.0
    """

    _DEFAULT_PRECISION = definitions.PRECISION_100_NANOSECONDS
    _EPOCH = interface.DateTimeEpoch(1, 1, 1)
    _FRACTION_DIGITS = 7
    _MAXIMUM_TIMESTAMP = definitions.UINT64_MAX
    _MAXIMUM_YEAR = 9999
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 1
    # The difference between January 1, 1 and January 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = (
        (1969 * 365) + (1969 // 4) - (1969 // 100) + (1969 // 400)
    ) * definitions.SECONDS_PER_DAY
    _TICKS_PER_SECOND = definitions.HUNDRED_NANOSECONDS_PER_SECOND


factory.Factory.RegisterDateTimeValues(DotNetDateTime)
