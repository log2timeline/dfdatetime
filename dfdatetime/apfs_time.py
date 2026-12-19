"""Apple File System (APFS) time implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import posix_time


class APFSTime(posix_time.PosixTimeInNanoseconds):
    """Apple File System (APFS) timestamp.

    The APFS timestamp is a signed 64-bit integer that contains the number of
    nanoseconds since 1970-01-01 00:00:00 (supported date range:
    1677-09-21 00:12:43.145224192 through 2262-04-11 23:47:16.854775807).
    The time zone is externally represented, typically UTC.

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _MINIMUM_TIMESTAMP = definitions.INT64_MIN
    _MAXIMUM_TIMESTAMP = definitions.INT64_MAX
    _VALIDATE_TIMESTAMP_BOUNDS_ON_PARSE = True


factory.Factory.RegisterDateTimeValues(APFSTime)
