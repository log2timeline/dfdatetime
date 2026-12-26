#!/usr/bin/env python3
"""Tests for the HFS time implementation."""

import decimal
import unittest

from dfdatetime import hfs_time


class HFSTimeTest(unittest.TestCase):
    """Tests for the HFS timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)
        self.assertEqual(hfs_time_object.timestamp, 3458215528)

        hfs_time_object = hfs_time.HFSTime()
        self.assertIsNone(hfs_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1375370728.0"))

        hfs_time_object = hfs_time.HFSTime(time_zone_offset=60, timestamp=3458215528)

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1375367128.0"))

        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)
        hfs_time_object.time_zone_offset = 60

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1375367128.0"))

        hfs_time_object = hfs_time.HFSTime(timestamp=0x1FFFFFFFF)

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        hfs_time_object = hfs_time.HFSTime(timestamp=-0x1FFFFFFFF)

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        hfs_time_object = hfs_time.HFSTime()

        normalized_timestamp = hfs_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        hfs_time_object = hfs_time.HFSTime()

        hfs_time_object.CopyFromDateTimeString("2013-08-01")
        self.assertEqual(hfs_time_object._timestamp, 3458160000)
        self.assertIsNone(hfs_time_object._time_zone_offset)

        hfs_time_object.CopyFromDateTimeString("2013-08-01 15:25:28")
        self.assertEqual(hfs_time_object._timestamp, 3458215528)
        self.assertIsNone(hfs_time_object._time_zone_offset)

        hfs_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875")
        self.assertEqual(hfs_time_object._timestamp, 3458215528)
        self.assertIsNone(hfs_time_object._time_zone_offset)

        hfs_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875-01:00")
        self.assertEqual(hfs_time_object._timestamp, 3458215528)
        self.assertEqual(hfs_time_object._time_zone_offset, -60)

        hfs_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875+01:00")
        self.assertEqual(hfs_time_object._timestamp, 3458215528)
        self.assertEqual(hfs_time_object._time_zone_offset, 60)

        hfs_time_object.CopyFromDateTimeString("1904-01-02 00:00:00")
        self.assertEqual(hfs_time_object._timestamp, 86400)
        self.assertIsNone(hfs_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("1904-01-01 00:00:00", 0),
            ("1904-01-01 00:00:01", 1),
            ("1904-02-29 12:00:00", 5140800),
            ("1969-12-31 23:59:59", 2082844799),
            ("1970-01-01 00:00:00", 2082844800),
            ("1972-01-20 03:14:07", 2147570047),
            ("1972-01-20 03:14:08", 2147570048),
            ("2000-02-29 12:34:56", 3034672496),
            ("2001-01-01 00:00:00", 3061152000),
            ("2013-07-08 21:30:45", 3456163845),
            ("2024-02-29 23:59:59", 3792095999),
            ("2038-01-19 03:14:07", 4230328447),
            ("2038-01-19 03:14:08", 4230328448),
            ("2040-02-06 06:28:14", 4294967294),
            ("2040-02-06 06:28:15", 4294967295),
        ):
            with self.subTest(time_string=time_string):
                hfs_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(hfs_time_object._timestamp, expected_timestamp)
                self.assertIsNone(hfs_time_object._time_zone_offset)

        with self.assertRaises(ValueError):
            hfs_time_object.CopyFromDateTimeString("1600-01-02 00:00:00")

        with self.assertRaises(ValueError):
            hfs_time_object.CopyFromDateTimeString("2040-02-06 06:28:16")

        with self.assertRaises(ValueError):
            hfs_time_object.CopyFromDateTimeString("2040-12-31 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (0, "1904-01-01 00:00:00"),
            (1, "1904-01-01 00:00:01"),
            (86400, "1904-01-02 00:00:00"),
            (5140800, "1904-02-29 12:00:00"),
            (2082844799, "1969-12-31 23:59:59"),
            (2082844800, "1970-01-01 00:00:00"),
            (2147570047, "1972-01-20 03:14:07"),
            (2147570048, "1972-01-20 03:14:08"),
            (3034672496, "2000-02-29 12:34:56"),
            (3061152000, "2001-01-01 00:00:00"),
            (3456163845, "2013-07-08 21:30:45"),
            (3458215528, "2013-08-01 15:25:28"),
            (3792095999, "2024-02-29 23:59:59"),
            (4230328447, "2038-01-19 03:14:07"),
            (4230328448, "2038-01-19 03:14:08"),
            (4294967294, "2040-02-06 06:28:14"),
            (4294967295, "2040-02-06 06:28:15"),
        ):
            with self.subTest(timestamp=timestamp):
                hfs_time_object = hfs_time.HFSTime(timestamp=timestamp)
                self.assertEqual(
                    hfs_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        hfs_time_object = hfs_time.HFSTime()

        date_time_string = hfs_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        date_time_string = hfs_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2013-08-01T15:25:28+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        expected_serializable_dict = {
            "__class_name__": "HFSTime",
            "__type__": "DateTimeValues",
            "timestamp": 3458215528,
        }
        serializable_dict = hfs_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        date_tuple = hfs_time_object.GetDate()
        self.assertEqual(date_tuple, (2013, 8, 1))

        hfs_time_object = hfs_time.HFSTime()

        date_tuple = hfs_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        date_with_time_of_day_tuple = hfs_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2013, 8, 1, 15, 25, 28))

        hfs_time_object = hfs_time.HFSTime()

        date_with_time_of_day_tuple = hfs_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        hfs_time_object = hfs_time.HFSTime(timestamp=3458215528)

        time_of_day_tuple = hfs_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (15, 25, 28))

        hfs_time_object = hfs_time.HFSTime()

        time_of_day_tuple = hfs_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
