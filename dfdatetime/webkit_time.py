"""WebKit time implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class WebKitTime(interface.IntegerTimestamp):
    """WebKit timestamp.

    The WebKit timestamp is a signed 64-bit integer that contains the number of
    microseconds since 1601-01-01 00:00:00. The time zone is externally
    represented, typically UTC.

    Also see:
      https://chromium.googlesource.com/chromium/src/base/+/refs/heads/main/time/time.h#5

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_MICROSECOND
    _EPOCH = interface.DateTimeEpoch(1601, 1, 1)
    _FRACTION_DIGITS = 6
    _MAXIMUM_TIMESTAMP = definitions.INT64_MAX
    _MINIMUM_TIMESTAMP = definitions.INT64_MIN
    # The difference between January 1, 1601 and January 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = 11644473600
    _TICKS_PER_SECOND = definitions.MICROSECONDS_PER_SECOND


factory.Factory.RegisterDateTimeValues(WebKitTime)
