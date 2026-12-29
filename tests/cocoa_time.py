#!/usr/bin/env python3
"""Tests for the Cocoa time implementation."""

import decimal
import unittest

from dfdatetime import cocoa_time


class CocoaTimeTest(unittest.TestCase):
    """Tests for the Cocoa timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.0)
        self.assertEqual(cocoa_time_object.timestamp, 395011845.0)

        cocoa_time_object = cocoa_time.CocoaTime()
        self.assertIsNone(cocoa_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.0)

        normalized_timestamp = cocoa_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1373319045.0"))
        self.assertEqual(
            cocoa_time_object._GetNormalizedTimestamp(),
            decimal.Decimal("1373319045.0"),
        )

        cocoa_time_object = cocoa_time.CocoaTime(
            time_zone_offset=60, timestamp=395011845.0
        )
        normalized_timestamp = cocoa_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1373315445.0"))

        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.0)
        cocoa_time_object.time_zone_offset = 60

        normalized_timestamp = cocoa_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1373315445.0"))

        for timestamp, expected_normalized in (
            (-978307200.0, decimal.Decimal("0.0")),
            (-0.25, decimal.Decimal("978307199.75")),
            (0.0, decimal.Decimal("978307200.0")),
        ):
            with self.subTest(timestamp=timestamp):
                cocoa_time_object = cocoa_time.CocoaTime(timestamp=timestamp)
                self.assertEqual(
                    cocoa_time_object._GetNormalizedTimestamp(), expected_normalized
                )

        cocoa_time_object = cocoa_time.CocoaTime()

        normalized_timestamp = cocoa_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        for non_finite in (float("nan"), float("inf"), float("-inf")):
            cocoa_time_object = cocoa_time.CocoaTime(timestamp=non_finite)
            self.assertIsNone(cocoa_time_object._GetNormalizedTimestamp())

        # Non-finite values sort cleanly alongside valid timestamps.
        valid_time = cocoa_time.CocoaTime(timestamp=0.0)
        nan_time = cocoa_time.CocoaTime(timestamp=float("nan"))
        self.assertEqual(sorted([valid_time, nan_time]), [nan_time, valid_time])

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        cocoa_time_object = cocoa_time.CocoaTime()

        cocoa_time_object.CopyFromDateTimeString("2013-07-08")
        self.assertEqual(cocoa_time_object._timestamp, 394934400.0)
        self.assertIsNone(cocoa_time_object._time_zone_offset)

        cocoa_time_object.CopyFromDateTimeString("2013-07-08 21:30:45")
        self.assertEqual(cocoa_time_object._timestamp, 395011845.0)
        self.assertIsNone(cocoa_time_object._time_zone_offset)

        cocoa_time_object.CopyFromDateTimeString("2013-07-08 21:30:45.546875")
        self.assertEqual(cocoa_time_object._timestamp, 395011845.546875)
        self.assertIsNone(cocoa_time_object._time_zone_offset)

        cocoa_time_object.CopyFromDateTimeString("2013-07-08 21:30:45.546875-01:00")
        self.assertEqual(cocoa_time_object._timestamp, 395011845.546875)
        self.assertEqual(cocoa_time_object._time_zone_offset, -60)

        cocoa_time_object.CopyFromDateTimeString("2013-07-08 21:30:45.546875+01:00")
        self.assertEqual(cocoa_time_object._timestamp, 395011845.546875)
        self.assertEqual(cocoa_time_object._time_zone_offset, 60)

        cocoa_time_object.CopyFromDateTimeString("2001-01-02 00:00:00")
        self.assertEqual(cocoa_time_object._timestamp, 86400.0)
        self.assertIsNone(cocoa_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("1900-03-01 00:00:00", -3182198400.0),
            ("1904-01-01 00:00:00", -3061152000.0),
            ("1970-01-01 00:00:00", -978307200.0),
            ("2000-02-29 12:34:56", -26479504.0),
            ("2000-12-31 23:59:59", -1.0),
            ("2000-12-31 23:59:59.750000", -0.25),
            ("2001-01-01 00:00:00", 0.0),
            ("2001-01-01 00:00:00.000001", 1e-06),
            ("2024-02-29 23:59:59.500000", 730943999.5),
            ("2038-01-19 03:14:07", 1169176447.0),
            ("2100-03-01 00:00:00", 3129235200.0),
            ("9999-12-31 23:59:59", 252423993599.0),
        ):
            with self.subTest(time_string=time_string):
                cocoa_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(cocoa_time_object._timestamp, expected_timestamp)
                self.assertIsNone(cocoa_time_object._time_zone_offset)

        zeros = "0" * 305
        huge_year_string = f"1{zeros:s}-01-01 00:00:00"
        with self.assertRaises(ValueError):
            cocoa_time_object.CopyFromDateTimeString(huge_year_string)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-3182198400, "1900-03-01 00:00:00.000000"),
            (-3061152000, "1904-01-01 00:00:00.000000"),
            (-978307200, "1970-01-01 00:00:00.000000"),
            (-26479504, "2000-02-29 12:34:56.000000"),
            (-1.8765439999988303, "2000-12-31 23:59:58.123456"),
            (-1, "2000-12-31 23:59:59.000000"),
            (-0.25, "2000-12-31 23:59:59.750000"),
            (-9.999930625781417e-07, "2000-12-31 23:59:59.999999"),
            (-1e-17, "2001-01-01 00:00:00.000000"),
            (0, "2001-01-01 00:00:00.000000"),
            (1e-06, "2001-01-01 00:00:00.000001"),
            (86400, "2001-01-02 00:00:00.000000"),
            (395011845, "2013-07-08 21:30:45.000000"),
            (395011845.546875, "2013-07-08 21:30:45.546875"),
            (730943999.5, "2024-02-29 23:59:59.500000"),
            (771683697, "2025-06-15 12:34:57.000000"),
            (1169176447, "2038-01-19 03:14:07.000000"),
            (3129235200, "2100-03-01 00:00:00.000000"),
            (252423993599, "9999-12-31 23:59:59.000000"),
        ):
            with self.subTest(timestamp=timestamp):
                cocoa_time_object = cocoa_time.CocoaTime(timestamp=timestamp)
                self.assertEqual(
                    cocoa_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)
        epoch_year = cocoa_time_object._EPOCH.year
        cocoa_time_object._EPOCH.year = -1

        with self.assertRaises(ValueError):
            cocoa_time_object.CopyToDateTimeString()

        cocoa_time_object._EPOCH.year = epoch_year

        cocoa_time_object = cocoa_time.CocoaTime(
            time_zone_offset=-300, timestamp=395011845.546875
        )
        self.assertEqual(
            cocoa_time_object.CopyToDateTimeString(),
            "2013-07-08 21:30:45.546875-05:00",
        )

        cocoa_time_object = cocoa_time.CocoaTime()

        date_time_string = cocoa_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        for invalid_value in (float("nan"), float("inf"), float("-inf"), -1e12):
            cocoa_time_object = cocoa_time.CocoaTime(timestamp=invalid_value)
            self.assertIsNone(cocoa_time_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)

        date_time_string = cocoa_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2013-07-08T21:30:45.546875+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)

        expected_serializable_dict = {
            "__class_name__": "CocoaTime",
            "__type__": "DateTimeValues",
            "timestamp": 395011845.546875,
        }
        serializable_dict = cocoa_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)

        date_tuple = cocoa_time_object.GetDate()
        self.assertEqual(date_tuple, (2013, 7, 8))

        cocoa_time_object = cocoa_time.CocoaTime()

        date_tuple = cocoa_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)

        date_with_time_of_day_tuple = cocoa_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2013, 7, 8, 21, 30, 45))

        cocoa_time_object = cocoa_time.CocoaTime()

        date_with_time_of_day_tuple = cocoa_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    # TODO: remove this method when there is no more need for it in Plaso.
    def testGetPlasoTimestamp(self):
        """Tests the GetPlasoTimestamp function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.0)

        micro_posix_timestamp = cocoa_time_object.GetPlasoTimestamp()
        self.assertEqual(micro_posix_timestamp, 1373319045000000)

        cocoa_time_object = cocoa_time.CocoaTime()

        micro_posix_timestamp = cocoa_time_object.GetPlasoTimestamp()
        self.assertIsNone(micro_posix_timestamp)

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        cocoa_time_object = cocoa_time.CocoaTime(timestamp=395011845.546875)

        time_of_day_tuple = cocoa_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (21, 30, 45))

        cocoa_time_object = cocoa_time.CocoaTime()

        time_of_day_tuple = cocoa_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
