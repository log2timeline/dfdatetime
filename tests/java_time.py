#!/usr/bin/env python3
"""Tests for the Java java.util.Date timestamp implementation."""

import decimal
import unittest

from dfdatetime import java_time


class JavaTimeTest(unittest.TestCase):
    """Tests for the Java java.util.Date timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)
        self.assertEqual(java_time_object.timestamp, 1281643591546)

        java_time_object = java_time.JavaTime()
        self.assertIsNone(java_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)

        normalized_timestamp = java_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546"))

        java_time_object = java_time.JavaTime(
            time_zone_offset=60, timestamp=1281643591546
        )

        normalized_timestamp = java_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546"))

        java_time_object = java_time.JavaTime(timestamp=1281643591546)
        java_time_object.time_zone_offset = 60

        normalized_timestamp = java_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546"))

        java_time_object = java_time.JavaTime()

        normalized_timestamp = java_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        java_time_object = java_time.JavaTime()

        java_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(java_time_object._timestamp, 1281571200000)
        self.assertIsNone(java_time_object._time_zone_offset)

        java_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(java_time_object._timestamp, 1281647191000)
        self.assertIsNone(java_time_object._time_zone_offset)

        java_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(java_time_object._timestamp, 1281647191546)
        self.assertIsNone(java_time_object._time_zone_offset)

        java_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(java_time_object._timestamp, 1281647191546)
        self.assertEqual(java_time_object._time_zone_offset, -60)

        java_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(java_time_object._timestamp, 1281647191546)
        self.assertEqual(java_time_object._time_zone_offset, 60)

        java_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(java_time_object._timestamp, -11644387200000)
        self.assertIsNone(java_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.000", -62135596800000),
            ("1582-10-14 23:59:59.999", -12219292800001),
            ("1582-10-15 00:00:00.000", -12219292800000),
            ("1601-01-01 00:00:00.000", -11644473600000),
            ("1900-01-01 00:00:00.000", -2208988800000),
            ("1900-02-28 23:59:59.999", -2203891200001),
            ("1901-12-13 20:45:52.000", -2147483648000),
            ("1969-12-31 23:59:59.000", -1000),
            ("1969-12-31 23:59:59.001", -999),
            ("1969-12-31 23:59:59.999", -1),
            ("1970-01-01 00:00:00.000", 0),
            ("1970-01-01 00:00:00.001", 1),
            ("1970-01-25 20:31:23.647", 2147483647),
            ("1970-01-25 20:31:23.648", 2147483648),
            ("2000-02-29 12:34:56.789", 951827696789),
            ("2024-02-29 23:59:59.999", 1709251199999),
            ("2038-01-19 03:14:07.000", 2147483647000),
            ("2038-01-19 03:14:08.000", 2147483648000),
            ("2100-03-01 00:00:00.000", 4107542400000),
            ("9999-12-31 23:59:59.999", 253402300799999),
            ("10000-01-01 00:00:00.000", 253402300800000),
        ):
            with self.subTest(time_string=time_string):
                java_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(java_time_object._timestamp, expected_timestamp)
                self.assertIsNone(java_time_object._time_zone_offset)

        with self.assertRaises(ValueError):
            java_time_object.CopyFromDateTimeString("292278995-01-01 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-62135596800000, "0001-01-01 00:00:00.000"),
            (-12219292800001, "1582-10-14 23:59:59.999"),
            (-12219292800000, "1582-10-15 00:00:00.000"),
            (-11644473600000, "1601-01-01 00:00:00.000"),
            (-2208988800000, "1900-01-01 00:00:00.000"),
            (-2203891200001, "1900-02-28 23:59:59.999"),
            (-2147483648000, "1901-12-13 20:45:52.000"),
            (-1000, "1969-12-31 23:59:59.000"),
            (-999, "1969-12-31 23:59:59.001"),
            (-1, "1969-12-31 23:59:59.999"),
            (0, "1970-01-01 00:00:00.000"),
            (1, "1970-01-01 00:00:00.001"),
            (2147483647, "1970-01-25 20:31:23.647"),
            (2147483648, "1970-01-25 20:31:23.648"),
            (951827696789, "2000-02-29 12:34:56.789"),
            (1281643591546, "2010-08-12 20:06:31.546"),
            (1281647191546, "2010-08-12 21:06:31.546"),
            (1709251199999, "2024-02-29 23:59:59.999"),
            (2147483647000, "2038-01-19 03:14:07.000"),
            (2147483648000, "2038-01-19 03:14:08.000"),
            (4107542400000, "2100-03-01 00:00:00.000"),
            (253402300799999, "9999-12-31 23:59:59.999"),
            (253402300800000, "10000-01-01 00:00:00.000"),
            ((1 << 63) - 1, "292278994-08-17 07:12:55.807"),
        ):
            with self.subTest(timestamp=timestamp):
                java_time_object = java_time.JavaTime(timestamp=timestamp)
                self.assertEqual(
                    java_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        java_time_object = java_time.JavaTime()

        date_time_string = java_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        java_time_object = java_time.JavaTime(timestamp=-(1 << 63))
        self.assertIsNone(java_time_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)

        date_time_string = java_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.546+00:00")

    def testGetDate(self):
        """Tests the GetDate function."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)

        date_tuple = java_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        java_time_object = java_time.JavaTime()

        date_tuple = java_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)

        date_with_time_of_day_tuple = java_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        java_time_object = java_time.JavaTime()

        date_with_time_of_day_tuple = java_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        java_time_object = java_time.JavaTime(timestamp=1281643591546)

        time_of_day_tuple = java_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        java_time_object = java_time.JavaTime()

        time_of_day_tuple = java_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
