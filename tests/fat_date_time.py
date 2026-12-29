#!/usr/bin/env python3
"""Tests for the FAT date time implementation."""

import decimal
import unittest

from dfdatetime import fat_date_time


class FATDateTime(unittest.TestCase):
    """Tests for the FAT date time."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)
        self.assertEqual(fat_date_time_object.fat_date_time, 0xA8D03D0C)

        fat_date_time_object = fat_date_time.FATDateTime()
        self.assertIsNone(fat_date_time_object.fat_date_time)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        normalized_timestamp = fat_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281647192.0"))
        self.assertEqual(
            fat_date_time_object._GetNormalizedTimestamp(),
            decimal.Decimal("1281647192.0"),
        )

        fat_date_time_object = fat_date_time.FATDateTime(
            fat_date_time=0xA8D03D0C, time_zone_offset=60
        )

        normalized_timestamp = fat_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643592.0"))

        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)
        fat_date_time_object.time_zone_offset = 60

        normalized_timestamp = fat_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643592.0"))

        fat_date_time_object = fat_date_time.FATDateTime()

        normalized_timestamp = fat_date_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        fat_date_time_object = fat_date_time.FATDateTime()

        fat_date_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(fat_date_time_object._fat_date_time, 0x00003D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966038400)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        fat_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xA8CF3D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966114390)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        fat_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xA8CF3D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966114390)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        fat_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xA8CF3D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966114390)
        self.assertEqual(fat_date_time_object._time_zone_offset, -60)

        fat_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xA8CF3D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966114390)
        self.assertEqual(fat_date_time_object._time_zone_offset, 60)

        fat_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:32")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xA8D03D0C)
        self.assertEqual(fat_date_time_object._number_of_seconds, 966114392)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        fat_date_time_object.CopyFromDateTimeString("1980-01-02 00:00:00")
        self.assertEqual(fat_date_time_object._fat_date_time, 0x00000022)
        self.assertEqual(fat_date_time_object._number_of_seconds, 86400)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        fat_date_time_object.CopyFromDateTimeString("2107-12-31 23:59:58")
        self.assertEqual(fat_date_time_object._fat_date_time, 0xBF7DFF9F)
        self.assertEqual(fat_date_time_object._number_of_seconds, 4039286398)
        self.assertIsNone(fat_date_time_object._time_zone_offset)

        for time_string, expected_fat_date_time in (
            ("1980-01-01 00:00:00", 0x00000021),
            ("1980-01-01 00:00:02", 0x00010021),
            ("2000-02-29 12:34:56", 0x645C285D),
            ("2020-06-15 12:35:00", 0x646050CF),
            ("2021-01-01 00:00:00", 0x00005221),
            ("2021-07-09 22:11:32", 0xB17052E9),
            ("2024-02-29 23:59:58", 0xBF7D585D),
            ("2038-01-19 03:14:06", 0x19C37433),
            ("2038-01-19 03:14:08", 0x19C47433),
            ("2080-02-29 00:00:00", 0x0000C85D),
            ("2099-12-31 23:59:58", 0xBF7DEF9F),
            ("2100-02-28 23:59:58", 0xBF7DF05C),
            ("2100-03-01 00:00:00", 0x0000F061),
        ):
            with self.subTest(time_string=time_string):
                fat_date_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(
                    fat_date_time_object._fat_date_time, expected_fat_date_time
                )
                self.assertIsNone(fat_date_time_object._time_zone_offset)

        with self.assertRaises(ValueError):
            fat_date_time_object.CopyFromDateTimeString("1979-12-31 23:59:58")

        with self.assertRaises(ValueError):
            fat_date_time_object.CopyFromDateTimeString("2200-01-02 00:00:00")

    def testGetNumberOfSeconds(self):
        """Tests the _GetNumberOfSeconds function."""
        fat_date_time_object = fat_date_time.FATDateTime()

        fat_date_time_object._GetNumberOfSeconds(0xA8D03D0C)

        # Invalid number of seconds.
        test_fat_date_time = (0xA8D03D0C & ~(0x1F << 16)) | ((30 & 0x1F) << 16)
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(test_fat_date_time)

        # Invalid number of minutes.
        test_fat_date_time = (0xA8D03D0C & ~(0x3F << 21)) | ((60 & 0x3F) << 21)
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(test_fat_date_time)

        # Invalid number of hours.
        test_fat_date_time = (0xA8D03D0C & ~(0x1F << 27)) | ((24 & 0x1F) << 27)
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(test_fat_date_time)

        # Invalid day of month.
        test_fat_date_time = (0xA8D03D0C & ~0x1F) | (32 & 0x1F)
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(test_fat_date_time)

        # Invalid month.
        test_fat_date_time = (0xA8D03D0C & ~(0x0F << 5)) | ((13 & 0x0F) << 5)
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(test_fat_date_time)

        # Out of 32-bit unsigned bounds.
        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(-1)

        with self.assertRaises(ValueError):
            fat_date_time_object._GetNumberOfSeconds(0x100000021)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for fat_date_time_value, expected_date_time_string in (
            (0x00000021, "1980-01-01 00:00:00"),
            (0x00010021, "1980-01-01 00:00:02"),
            (0x00000022, "1980-01-02 00:00:00"),
            (0x645C285D, "2000-02-29 12:34:56"),
            (0xA8D03D0C, "2010-08-12 21:06:32"),
            (0x646050CF, "2020-06-15 12:35:00"),
            (0x00005221, "2021-01-01 00:00:00"),
            (0xB17052E9, "2021-07-09 22:11:32"),
            (0xBF7D585D, "2024-02-29 23:59:58"),
            (0x19C37433, "2038-01-19 03:14:06"),
            (0x19C47433, "2038-01-19 03:14:08"),
            (0x0000C85D, "2080-02-29 00:00:00"),
            ((101 << 9) | (1 << 5) | 1, "2081-01-01 00:00:00"),
            (0xBF7DEF9F, "2099-12-31 23:59:58"),
            (0xBF7DF05C, "2100-02-28 23:59:58"),
            (0x0000F061, "2100-03-01 00:00:00"),
            (0xBF7DFF9F, "2107-12-31 23:59:58"),
        ):
            with self.subTest(fat_date_time=hex(fat_date_time_value)):
                fat_date_time_object = fat_date_time.FATDateTime(
                    fat_date_time=fat_date_time_value
                )
                self.assertEqual(
                    fat_date_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        fat_date_time_object = fat_date_time.FATDateTime(
            fat_date_time=0xA8D03D0C, time_zone_offset=60
        )
        self.assertEqual(
            fat_date_time_object.CopyToDateTimeString(),
            "2010-08-12 21:06:32+01:00",
        )

        fat_date_time_object = fat_date_time.FATDateTime()

        date_time_string = fat_date_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        date_time_string = fat_date_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T21:06:32+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        expected_serializable_dict = {
            "__class_name__": "FATDateTime",
            "__type__": "DateTimeValues",
            "fat_date_time": 0xA8D03D0C,
        }
        serializable_dict = fat_date_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        date_tuple = fat_date_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        fat_date_time_object = fat_date_time.FATDateTime()

        date_tuple = fat_date_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        date_with_time_of_day_tuple = fat_date_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 21, 6, 32))

        fat_date_time_object = fat_date_time.FATDateTime()

        date_with_time_of_day_tuple = fat_date_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        time_of_day_tuple = fat_date_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (21, 6, 32))

        fat_date_time_object = fat_date_time.FATDateTime()

        time_of_day_tuple = fat_date_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


class FATTimestampTest(unittest.TestCase):
    """Tests for the FAT timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)
        self.assertEqual(fat_timestamp_object.timestamp, 131033589024)

        fat_timestamp_object = fat_date_time.FATTimestamp()
        self.assertIsNone(fat_timestamp_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        normalized_timestamp = fat_timestamp_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1625868690.24"))

        fat_timestamp_object = fat_date_time.FATTimestamp(
            time_zone_offset=60, timestamp=131033589024
        )

        normalized_timestamp = fat_timestamp_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1625865090.24"))

        fat_timestamp_object = fat_date_time.FATTimestamp()

        normalized_timestamp = fat_timestamp_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=-100)
        self.assertIsNone(fat_timestamp_object._GetNormalizedTimestamp())

    def testCopyFromDateTimeStringAfterNormalization(self):
        """Tests conversion after updating a previously normalized timestamp."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=0)
        self.assertEqual(fat_timestamp_object.GetPlasoTimestamp(), 315532800000000)

        fat_timestamp_object.CopyFromDateTimeString("2000-01-02 01:00:00.123456+01:00")
        self.assertEqual(fat_timestamp_object.GetPlasoTimestamp(), 946771200120000)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        fat_timestamp_object = fat_date_time.FATTimestamp()

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09")
        self.assertEqual(fat_timestamp_object._timestamp, 131025600000)
        self.assertIsNone(fat_timestamp_object._time_zone_offset)

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09 22:11:30")
        self.assertEqual(fat_timestamp_object._timestamp, 131033589000)
        self.assertIsNone(fat_timestamp_object._time_zone_offset)

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09 22:11:30.24")
        self.assertEqual(fat_timestamp_object._timestamp, 131033589024)
        self.assertIsNone(fat_timestamp_object._time_zone_offset)

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09 22:11:30.246875")
        self.assertEqual(fat_timestamp_object._timestamp, 131033589024)
        self.assertIsNone(fat_timestamp_object._time_zone_offset)

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09 22:11:30.246875-01:00")
        self.assertEqual(fat_timestamp_object._timestamp, 131033589024)
        self.assertEqual(fat_timestamp_object._time_zone_offset, -60)

        fat_timestamp_object.CopyFromDateTimeString("2021-07-09 22:11:30.246875+01:00")
        self.assertEqual(fat_timestamp_object._timestamp, 131033589024)
        self.assertEqual(fat_timestamp_object._time_zone_offset, 60)

        fat_timestamp_object.CopyFromDateTimeString("1980-01-02 00:00:00")
        self.assertEqual(fat_timestamp_object._timestamp, 8640000)
        self.assertIsNone(fat_timestamp_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("1980-01-01 00:00:00.00", 0),
            ("1980-01-01 00:00:00.01", 1),
            ("2000-02-29 12:34:56.00", 63629489600),
            ("2010-08-12 21:06:31.00", 96611439100),
            ("2010-08-12 21:06:32.00", 96611439200),
            ("2020-06-15 12:34:59.00", 127669169900),
            ("2020-12-31 23:59:59.00", 129392639900),
            ("2021-07-09 22:11:31.99", 131033589199),
            ("2024-02-29 23:59:58.00", 139371839800),
            ("2038-01-19 03:14:06.00", 183195084600),
            ("2038-01-19 03:14:08.00", 183195084800),
            ("2080-02-29 00:00:00.00", 316085760000),
            ("2099-12-31 23:59:58.00", 378691199800),
            ("2100-02-28 23:59:58.00", 379200959800),
            ("2100-03-01 00:00:00.00", 379200960000),
            ("2107-12-31 23:59:58.00", 403928639800),
        ):
            with self.subTest(time_string=time_string):
                fat_timestamp_object.CopyFromDateTimeString(time_string)
                self.assertEqual(fat_timestamp_object._timestamp, expected_timestamp)
                self.assertIsNone(fat_timestamp_object._time_zone_offset)

        with self.assertRaises(ValueError):
            fat_timestamp_object.CopyFromDateTimeString("2200-01-02 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (0, "1980-01-01 00:00:00.00"),
            (1, "1980-01-01 00:00:00.01"),
            (8640000, "1980-01-02 00:00:00.00"),
            (63629489600, "2000-02-29 12:34:56.00"),
            (96611439100, "2010-08-12 21:06:31.00"),
            (96611439200, "2010-08-12 21:06:32.00"),
            (127669169900, "2020-06-15 12:34:59.00"),
            (129392639900, "2020-12-31 23:59:59.00"),
            (131033589024, "2021-07-09 22:11:30.24"),
            (131033589199, "2021-07-09 22:11:31.99"),
            (139371839800, "2024-02-29 23:59:58.00"),
            (183195084600, "2038-01-19 03:14:06.00"),
            (183195084800, "2038-01-19 03:14:08.00"),
            (316085760000, "2080-02-29 00:00:00.00"),
            (378691199800, "2099-12-31 23:59:58.00"),
            (379200959800, "2100-02-28 23:59:58.00"),
            (379200960000, "2100-03-01 00:00:00.00"),
            (403928639800, "2107-12-31 23:59:58.00"),
        ):
            with self.subTest(timestamp=timestamp):
                fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=timestamp)
                self.assertEqual(
                    fat_timestamp_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        fat_timestamp_object = fat_date_time.FATTimestamp()

        date_time_string = fat_timestamp_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=-100)
        self.assertIsNone(fat_timestamp_object.CopyToDateTimeString())

        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=-(10**14))
        self.assertIsNone(fat_timestamp_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        date_time_string = fat_timestamp_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2021-07-09T22:11:30.24+00:00")

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        posix_timestamp, fraction_of_second = (
            fat_timestamp_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1625868690)
        self.assertEqual(fraction_of_second, 24)

        fat_timestamp_object = fat_date_time.FATTimestamp()

        posix_timestamp, fraction_of_second = (
            fat_timestamp_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        expected_serializable_dict = {
            "__class_name__": "FATTimestamp",
            "__type__": "DateTimeValues",
            "timestamp": 131033589024,
        }
        serializable_dict = fat_timestamp_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        date_tuple = fat_timestamp_object.GetDate()
        self.assertEqual(date_tuple, (2021, 7, 9))

        fat_timestamp_object = fat_date_time.FATTimestamp()

        date_tuple = fat_timestamp_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        date_with_time_of_day_tuple = fat_timestamp_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2021, 7, 9, 22, 11, 30))

        fat_timestamp_object = fat_date_time.FATTimestamp()

        date_with_time_of_day_tuple = fat_timestamp_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        fat_timestamp_object = fat_date_time.FATTimestamp(timestamp=131033589024)

        time_of_day_tuple = fat_timestamp_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (22, 11, 30))

        fat_timestamp_object = fat_date_time.FATTimestamp()

        time_of_day_tuple = fat_timestamp_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
