"""UUID version 1 time implementation."""

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface


class UUIDTime(interface.IntegerTimestamp):
    """UUID version 1 timestamp.

    The UUID version 1 timestamp is an unsigned 60-bit value that contains
    the number of 100-nanosecond intervals since 1582-10-15 00:00:00. The
    time zone is externally represented, typically UTC.

    Also see:
      https://en.wikipedia.org/wiki/Universally_unique_identifier

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_100_NANOSECONDS
    _EPOCH = interface.DateTimeEpoch(1582, 10, 15)
    _FRACTION_DIGITS = 7
    _MAXIMUM_TIMESTAMP = definitions.UINT60_MAX
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 1582
    # The difference between October 15, 1582 and January 1, 1970 in seconds.
    _POSIX_OFFSET_SECONDS = 12219292800
    _TICKS_PER_SECOND = definitions.HUNDRED_NANOSECONDS_PER_SECOND
    _VALIDATE_TIMESTAMP_BOUNDS_ON_PARSE = True

    def __init__(self, precision=None, time_zone_offset=None, timestamp=None):
        """Initializes an UUID version 1 timestamp.

        Args:
          precision (Optional[str]): precision of the date and time value, which
              should be one of the PRECISION_VALUES in definitions.
          time_zone_offset (Optional[int]): time zone offset in number of minutes
              from UTC or None if not set.
          timestamp (Optional[int]): UUID version 1 timestamp.

        Raises:
          ValueError: if the UUID version 1 timestamp is invalid.
        """
        if timestamp and not self._IsTimestampInBounds(timestamp):
            raise ValueError("Invalid UUID version 1 timestamp.")

        super().__init__(
            precision=precision,
            time_zone_offset=time_zone_offset,
            timestamp=timestamp,
        )


factory.Factory.RegisterDateTimeValues(UUIDTime)
