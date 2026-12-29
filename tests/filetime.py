#!/usr/bin/env python3
"""Tests for the FILETIME timestamp implementation."""

import decimal
import unittest

from dfdatetime import filetime


class FiletimeTest(unittest.TestCase):
    """Tests for the FILETIME timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)
        self.assertEqual(filetime_object.timestamp, 0x01CB3A623D0A17CE)

        filetime_object = filetime.Filetime()
        self.assertIsNone(filetime_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281647191.546875"))

        filetime_object = filetime.Filetime(
            time_zone_offset=60, timestamp=0x01CB3A623D0A17CE
        )
        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546875"))

        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)
        filetime_object.time_zone_offset = 60

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546875"))

        filetime_object = filetime.Filetime(timestamp=0x0000000000000000)

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("-11644473600.0"))

        filetime_object = filetime.Filetime(timestamp=0x0000000000008000)

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("-11644473599.9967232"))

        filetime_object = filetime.Filetime(timestamp=0x1FFFFFFFFFFFFFFFF)

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        filetime_object = filetime.Filetime()

        normalized_timestamp = filetime_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        filetime_object = filetime.Filetime()

        filetime_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(filetime_object._timestamp, 0x1CB39B14E8C4000)
        self.assertIsNone(filetime_object._time_zone_offset)

        filetime_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(filetime_object._timestamp, 0x1CB3A623CB6A580)
        self.assertIsNone(filetime_object._time_zone_offset)

        filetime_object.CopyFromDateTimeString("2010-08-12 21:06:31.5468751")
        self.assertEqual(filetime_object._timestamp, 0x01CB3A623D0A17CF)
        self.assertIsNone(filetime_object._time_zone_offset)

        filetime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(filetime_object._timestamp, 0x01CB3A623D0A17CE)
        self.assertIsNone(filetime_object._time_zone_offset)

        filetime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(filetime_object._timestamp, 0x01CB3A623D0A17CE)
        self.assertEqual(filetime_object._time_zone_offset, -60)

        filetime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(filetime_object._timestamp, 0x01CB3A623D0A17CE)
        self.assertEqual(filetime_object._time_zone_offset, 60)

        filetime_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(filetime_object._timestamp, 86400 * 10000000)
        self.assertIsNone(filetime_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("1601-01-01 00:00:00.0000000", 0),
            ("1601-01-01 00:00:00.0000001", 1),
            ("1601-01-01 00:07:09.4967295", 4294967295),
            ("1601-01-01 00:07:09.4967296", 4294967296),
            ("1899-12-30 00:00:00.0000000", 94353120000000000),
            ("1900-02-28 23:59:59.9999999", 94405823999999999),
            ("1900-03-01 00:00:00.0000000", 94405824000000000),
            ("1969-12-31 23:59:59.9999999", 116444735999999999),
            ("1970-01-01 00:00:00.0000000", 116444736000000000),
            ("1980-01-01 00:00:00.0000000", 119600064000000000),
            ("2000-02-29 12:34:56.7890123", 125963012967890123),
            ("2024-02-29 23:59:59.9999999", 133537247999999999),
            ("2038-01-19 03:14:07.0000000", 137919572470000000),
            ("2100-03-01 00:00:00.0000000", 157520160000000000),
            ("9999-12-31 23:59:59.9999999", 2650467743999999999),
            ("10000-01-01 00:00:00.0000000", 2650467744000000000),
            ("30827-12-31 23:59:59.9999999", 9223149887999999999),
        ):
            with self.subTest(time_string=time_string):
                filetime_object.CopyFromDateTimeString(time_string)
                self.assertEqual(filetime_object._timestamp, expected_timestamp)
                self.assertIsNone(filetime_object._time_zone_offset)

        with self.assertRaises(ValueError):
            filetime_object.CopyFromDateTimeString("1500-01-02 00:00:00")

        with self.assertRaises(ValueError):
            filetime_object.CopyFromDateTimeString("60057-01-01 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (0, "1601-01-01 00:00:00.0000000"),
            (1, "1601-01-01 00:00:00.0000001"),
            (4294967295, "1601-01-01 00:07:09.4967295"),
            (4294967296, "1601-01-01 00:07:09.4967296"),
            (864000000000, "1601-01-02 00:00:00.0000000"),
            (94353120000000000, "1899-12-30 00:00:00.0000000"),
            (94405823999999999, "1900-02-28 23:59:59.9999999"),
            (94405824000000000, "1900-03-01 00:00:00.0000000"),
            (116444735999999999, "1969-12-31 23:59:59.9999999"),
            (116444736000000000, "1970-01-01 00:00:00.0000000"),
            (119600064000000000, "1980-01-01 00:00:00.0000000"),
            (125963012967890123, "2000-02-29 12:34:56.7890123"),
            (0x01CB3A623D0A17CE, "2010-08-12 21:06:31.5468750"),
            (133537247999999999, "2024-02-29 23:59:59.9999999"),
            (137919572470000000, "2038-01-19 03:14:07.0000000"),
            (157520160000000000, "2100-03-01 00:00:00.0000000"),
            (2650467743999999999, "9999-12-31 23:59:59.9999999"),
            (2650467744000000000, "10000-01-01 00:00:00.0000000"),
            (9223149887999999999, "30827-12-31 23:59:59.9999999"),
        ):
            with self.subTest(timestamp=timestamp):
                filetime_object = filetime.Filetime(timestamp=timestamp)
                self.assertEqual(
                    filetime_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        filetime_object = filetime.Filetime()

        date_time_string = filetime_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        date_time_string = filetime_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T21:06:31.5468750+00:00")

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        posix_timestamp, fraction_of_second = (
            filetime_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281647191)
        self.assertEqual(fraction_of_second, 5468750)

        filetime_object = filetime.Filetime(timestamp=0x0000000000000000)

        posix_timestamp, fraction_of_second = (
            filetime_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644473600)
        self.assertEqual(fraction_of_second, 0)

        filetime_object = filetime.Filetime(timestamp=0x0000000000008000)

        posix_timestamp, fraction_of_second = (
            filetime_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644473599)
        self.assertEqual(fraction_of_second, 9967232)

        filetime_object = filetime.Filetime()

        posix_timestamp, fraction_of_second = (
            filetime_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        expected_serializable_dict = {
            "__class_name__": "Filetime",
            "__type__": "DateTimeValues",
            "timestamp": 0x01CB3A623D0A17CE,
        }
        serializable_dict = filetime_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        date_tuple = filetime_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        filetime_object = filetime.Filetime()

        date_tuple = filetime_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        date_with_time_of_day_tuple = filetime_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 21, 6, 31))

        filetime_object = filetime.Filetime()

        date_with_time_of_day_tuple = filetime_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        filetime_object = filetime.Filetime(timestamp=0x01CB3A623D0A17CE)

        time_of_day_tuple = filetime_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (21, 6, 31))

        filetime_object = filetime.Filetime()

        time_of_day_tuple = filetime_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
