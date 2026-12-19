"""FILETIME timestamp implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class Filetime(interface.IntegerTimestamp):
    """FILETIME timestamp.

    The FILETIME timestamp is a 64-bit integer that contains the number
    of 100-nanosecond intervals since 1601-01-01 00:00:00. The time zone
    is externally represented, typically UTC.

    Do not confuse this with the FILETIME structure that consists of
    2 x 32-bit integers and is presumed to be unsigned.

    An empty (or unset) FILETIME timestamp can be represented by 0, and
    values such as {0xffffffff, 0xffffffff} can carry special meaning
    depending on the context in which the timestamp is used.

    Also see:
      https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_100_NANOSECONDS
    _EPOCH = interface.DateTimeEpoch(1601, 1, 1)
    _FRACTION_DIGITS = 7
    _MAXIMUM_TIMESTAMP = definitions.UINT64_MAX
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 1601
    # The difference between January 1, 1601 and January 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = 11644473600
    _TICKS_PER_SECOND = definitions.HUNDRED_NANOSECONDS_PER_SECOND


factory.Factory.RegisterDateTimeValues(Filetime)
