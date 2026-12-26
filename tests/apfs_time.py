#!/usr/bin/env python3
"""Tests for the APFS timestamp implementation."""

import decimal
import unittest

from dfdatetime import apfs_time


class APFSTimeTest(unittest.TestCase):
    """Tests for the APFS timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1281643591987654321)
        self.assertEqual(apfs_time_object.timestamp, 1281643591987654321)

        apfs_time_object = apfs_time.APFSTime()
        self.assertIsNone(apfs_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1281643591987654321)

        normalized_timestamp = apfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.987654321"))

        apfs_time_object = apfs_time.APFSTime(
            time_zone_offset=60, timestamp=1281643591987654321
        )
        normalized_timestamp = apfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.987654321"))

        apfs_time_object = apfs_time.APFSTime(timestamp=1281643591987654321)
        apfs_time_object.time_zone_offset = 60

        normalized_timestamp = apfs_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.987654321"))

        for timestamp, expected_normalized in (
            (-9223372036854775808, decimal.Decimal("-9223372036.854775808")),
            (-1, decimal.Decimal("-0.000000001")),
            (0, decimal.Decimal("0")),
            (1, decimal.Decimal("0.000000001")),
            (9223372036854775807, decimal.Decimal("9223372036.854775807")),
        ):
            with self.subTest(timestamp=timestamp):
                apfs_time_object = apfs_time.APFSTime(timestamp=timestamp)
                self.assertEqual(
                    apfs_time_object._GetNormalizedTimestamp(), expected_normalized
                )

        apfs_time_object = apfs_time.APFSTime()

        normalized_timestamp = apfs_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        for out_of_bounds in (-9223372036854775809, 9223372036854775810):
            with self.subTest(timestamp=out_of_bounds):
                apfs_time_object = apfs_time.APFSTime(timestamp=out_of_bounds)
                self.assertIsNone(apfs_time_object._GetNormalizedTimestamp())

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        apfs_time_object = apfs_time.APFSTime()

        for time_string, expected_timestamp in (
            ("1677-09-21 00:12:43.145224192", -9223372036854775808),
            ("1677-09-21 00:12:43.145224193", -9223372036854775807),
            ("1900-03-01 00:00:00.000000000", -2203891200000000000),
            ("1901-12-13 20:45:52.000000000", -2147483648000000000),
            ("1969-12-31 23:59:59.000000000", -1000000000),
            ("1969-12-31 23:59:59.000000001", -999999999),
            ("1969-12-31 23:59:59.999999999", -1),
            ("1970-01-01 00:00:00.000000000", 0),
            ("1970-01-01 00:00:00.000000001", 1),
            ("2000-02-29 12:34:56.789012345", 951827696789012345),
            ("2019-10-07 17:00:00.123456789", 1570467600123456789),
            ("2024-02-29 23:59:59.999999999", 1709251199999999999),
            ("2038-01-19 03:14:07.000000000", 2147483647000000000),
            ("2038-01-19 03:14:08.000000000", 2147483648000000000),
            ("2100-03-01 00:00:00.000000000", 4107542400000000000),
            ("2262-04-11 23:47:16.854775806", 9223372036854775806),
            ("2262-04-11 23:47:16.854775807", 9223372036854775807),
        ):
            with self.subTest(time_string=time_string):
                apfs_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(apfs_time_object.timestamp, expected_timestamp)
                self.assertIsNone(apfs_time_object._time_zone_offset)

        apfs_time_object.CopyFromDateTimeString("2019-10-07 17:00:00.123456789+02:00")
        self.assertEqual(apfs_time_object.timestamp, 1570467600123456789)
        self.assertEqual(apfs_time_object._time_zone_offset, 120)

        apfs_time_object = apfs_time.APFSTime(timestamp=1000)
        for out_of_bounds in (
            "1677-09-21 00:12:43.145224191",
            "2262-04-11 23:47:16.854775808",
            "2554-07-21 23:34:34.000000",
            "1600-01-01 00:00:00",
        ):
            with self.subTest(time_string=out_of_bounds):
                with self.assertRaises(ValueError):
                    apfs_time_object.CopyFromDateTimeString(out_of_bounds)
                self.assertEqual(apfs_time_object.timestamp, 1000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-9223372036854775808, "1677-09-21 00:12:43.145224192"),
            (-9223372036854775807, "1677-09-21 00:12:43.145224193"),
            (-2203891200000000000, "1900-03-01 00:00:00.000000000"),
            (-2147483648000000000, "1901-12-13 20:45:52.000000000"),
            (-1000000000, "1969-12-31 23:59:59.000000000"),
            (-999999999, "1969-12-31 23:59:59.000000001"),
            (-854775808, "1969-12-31 23:59:59.145224192"),
            (-854775807, "1969-12-31 23:59:59.145224193"),
            (-1, "1969-12-31 23:59:59.999999999"),
            (0, "1970-01-01 00:00:00.000000000"),
            (1, "1970-01-01 00:00:00.000000001"),
            (951827696789012345, "2000-02-29 12:34:56.789012345"),
            (1281643591987654321, "2010-08-12 20:06:31.987654321"),
            (1570467600123456789, "2019-10-07 17:00:00.123456789"),
            (1709251199999999999, "2024-02-29 23:59:59.999999999"),
            (2147483647000000000, "2038-01-19 03:14:07.000000000"),
            (2147483648000000000, "2038-01-19 03:14:08.000000000"),
            (4107542400000000000, "2100-03-01 00:00:00.000000000"),
            (9223372036854775806, "2262-04-11 23:47:16.854775806"),
            (9223372036854775807, "2262-04-11 23:47:16.854775807"),
        ):
            with self.subTest(timestamp=timestamp):
                apfs_time_object = apfs_time.APFSTime(timestamp=timestamp)
                self.assertEqual(
                    apfs_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        for out_of_bounds in (-9223372036854775809, 9223372036854775808):
            with self.subTest(timestamp=out_of_bounds):
                apfs_time_object = apfs_time.APFSTime(timestamp=out_of_bounds)
                self.assertIsNone(apfs_time_object.CopyToDateTimeString())

        apfs_time_object = apfs_time.APFSTime()

        date_time_string = apfs_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1570467600123456789)

        date_time_string = apfs_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2019-10-07T17:00:00.123456789+00:00")

        apfs_time_object = apfs_time.APFSTime(timestamp=-1)

        date_time_string = apfs_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "1969-12-31T23:59:59.999999999+00:00")

    def testCopyToSerializableDict(self):
        """Tests the CopyToSerializableDict function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1570467600123456789)

        expected_serializable_dict = {
            "__class_name__": "APFSTime",
            "__type__": "DateTimeValues",
            "timestamp": 1570467600123456789,
        }
        serializable_dict = apfs_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1570467600123456789)

        date_tuple = apfs_time_object.GetDate()
        self.assertEqual(date_tuple, (2019, 10, 7))

        apfs_time_object = apfs_time.APFSTime()

        date_tuple = apfs_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1570467600123456789)

        date_with_time_of_day_tuple = apfs_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2019, 10, 7, 17, 0, 0))

        apfs_time_object = apfs_time.APFSTime()

        date_with_time_of_day_tuple = apfs_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        apfs_time_object = apfs_time.APFSTime(timestamp=1570467600123456789)

        time_of_day_tuple = apfs_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (17, 0, 0))

        apfs_time_object = apfs_time.APFSTime()

        time_of_day_tuple = apfs_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
