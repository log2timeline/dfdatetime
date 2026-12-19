"""HFS time implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class HFSTime(interface.IntegerTimestamp):
    """HFS timestamp.

    The HFS timestamp is an unsigned 32-bit integer that contains the number of
    seconds since 1904-01-01 00:00:00 (supported date range: 1904-01-01 00:00:00
    through 2040-02-06 06:28:15). In HFS the timestamp is typically in local
    time and in HFS+/HFSX in UTC, depending on the context in which it is used.

    An empty (or unset) HFS timestamp can be represented by 0, depending on
    context.

    Also see:
      https://en.wikipedia.org/wiki/HFS_Plus
      https://developer.apple.com/library/archive/technotes/tn/tn1150.html

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_SECOND
    _EPOCH = interface.DateTimeEpoch(1904, 1, 1)
    _MAXIMUM_TIMESTAMP = definitions.UINT32_MAX
    _MAXIMUM_YEAR = 2040
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 1904
    # The difference between Jan 1, 1904 and Jan 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = 2082844800
    _VALIDATE_TIMESTAMP_BOUNDS_ON_PARSE = True


factory.Factory.RegisterDateTimeValues(HFSTime)
