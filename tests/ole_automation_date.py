#!/usr/bin/env python3
"""Tests for the OLE Automation date implementation."""

import decimal
import unittest

from dfdatetime import ole_automation_date


class OLEAutomationDateTest(unittest.TestCase):
    """Tests for the OLE Automation date."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        self.assertEqual(ole_automation_date_object.timestamp, 43044.480556)

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()
        self.assertIsNone(ole_automation_date_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=-1.25
        )
        expected_normalized_timestamp = decimal.Decimal("-2209226400.00")
        normalized_timestamp = ole_automation_date_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)
        self.assertEqual(
            ole_automation_date_object._GetNormalizedTimestamp(),
            expected_normalized_timestamp,
        )

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        expected_normalized_timestamp = decimal.Decimal("1509881520.038400194607675076")
        normalized_timestamp = ole_automation_date_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            time_zone_offset=60, timestamp=43044.480556
        )
        expected_normalized_timestamp = decimal.Decimal("1509877920.038400194607675076")
        normalized_timestamp = ole_automation_date_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        ole_automation_date_object.time_zone_offset = 60

        expected_normalized_timestamp = decimal.Decimal("1509877920.038400194607675076")
        normalized_timestamp = ole_automation_date_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        normalized_timestamp = ole_automation_date_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        for non_finite in (float("nan"), float("inf"), float("-inf")):
            ole_automation_date_object = ole_automation_date.OLEAutomationDate(
                timestamp=non_finite
            )
            self.assertIsNone(ole_automation_date_object._GetNormalizedTimestamp())

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        ole_automation_date_object.CopyFromDateTimeString("2017-11-05")
        self.assertEqual(ole_automation_date_object._timestamp, 43044.0)
        self.assertIsNone(ole_automation_date_object._time_zone_offset)

        ole_automation_date_object.CopyFromDateTimeString("2017-11-05 11:32:00")
        self.assertEqual(ole_automation_date_object._timestamp, 43044.48055555555)
        self.assertIsNone(ole_automation_date_object._time_zone_offset)

        ole_automation_date_object.CopyFromDateTimeString("2017-11-05 11:32:00.546875")
        self.assertEqual(ole_automation_date_object._timestamp, 43044.480561885124)
        self.assertIsNone(ole_automation_date_object._time_zone_offset)

        ole_automation_date_object.CopyFromDateTimeString(
            "2017-11-05 11:32:00.546875-01:00"
        )
        self.assertEqual(ole_automation_date_object._timestamp, 43044.480561885124)
        self.assertEqual(ole_automation_date_object._time_zone_offset, -60)

        ole_automation_date_object.CopyFromDateTimeString(
            "2017-11-05 11:32:00.546875+01:00"
        )
        self.assertEqual(ole_automation_date_object._timestamp, 43044.480561885124)
        self.assertEqual(ole_automation_date_object._time_zone_offset, 60)

        ole_automation_date_object.CopyFromDateTimeString("1900-01-01 00:00:00")
        self.assertEqual(ole_automation_date_object._timestamp, 2.0)
        self.assertIsNone(ole_automation_date_object._time_zone_offset)

        ole_automation_date_object.CopyFromDateTimeString("1899-12-29 06:00:00")
        self.assertEqual(ole_automation_date_object._timestamp, -1.25)

        ole_automation_date_object.CopyFromDateTimeString("1899-12-29 18:00:00")
        self.assertEqual(ole_automation_date_object._timestamp, -1.75)

        ole_automation_date_object.CopyFromDateTimeString("1899-12-29")
        self.assertEqual(ole_automation_date_object._timestamp, -1.0)

        for time_string, expected_timestamp in (
            ("0100-01-01 00:00:00", -657434.0),
            ("0100-01-01 23:59:59", -657434.9999884259),
            ("1601-01-01 00:00:00", -109205.0),
            ("1899-12-18 12:00:00", -12.5),
            ("1899-12-30 00:00:00", 0.0),
            ("1899-12-30 06:00:00", 0.25),
            ("1899-12-31 00:00:00", 1.0),
            ("1900-03-01 00:00:00", 61.0),
            ("1970-01-01 00:00:00", 25569.0),
            ("2100-03-01 00:00:00", 73110.0),
            ("9999-12-31 23:59:59", 2958465.999988426),
        ):
            with self.subTest(time_string=time_string):
                ole_automation_date_object.CopyFromDateTimeString(time_string)
                self.assertEqual(
                    ole_automation_date_object._timestamp, expected_timestamp
                )
                self.assertIsNone(ole_automation_date_object._time_zone_offset)

        zeros = "0" * 305
        huge_year_string = f"1{zeros:s}-01-01 00:00:00"
        with self.assertRaises(ValueError):
            ole_automation_date_object.CopyFromDateTimeString(huge_year_string)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-657434.9999884259, "0100-01-01 23:59:58.999992"),
            (-657434, "0100-01-01 00:00:00.000000"),
            (-109205, "1601-01-01 00:00:00.000000"),
            (-12.5, "1899-12-18 12:00:00.000000"),
            (-1.999988425925926, "1899-12-29 23:59:59.000000"),
            (-1.75, "1899-12-29 18:00:00.000000"),
            (-1.25, "1899-12-29 06:00:00.000000"),
            (-1.000011574074074, "1899-12-29 00:00:01.000000"),
            (-1, "1899-12-29 00:00:00.000000"),
            (-0.25, "1899-12-30 06:00:00.000000"),
            (0, "1899-12-30 00:00:00.000000"),
            (1.1574074074074073e-05, "1899-12-30 00:00:01.000000"),
            (0.25, "1899-12-30 06:00:00.000000"),
            (0.999988425925926, "1899-12-30 23:59:59.000000"),
            (1, "1899-12-31 00:00:00.000000"),
            (2, "1900-01-01 00:00:00.000000"),
            (60.99998842592593, "1900-02-28 23:59:59.000000"),
            (61, "1900-03-01 00:00:00.000000"),
            (25569, "1970-01-01 00:00:00.000000"),
            (36585.52425925926, "2000-02-29 12:34:56.000000"),
            (43044.48055555556, "2017-11-05 11:32:00.000000"),
            (43044.480556, "2017-11-05 11:32:00.038400"),
            (45351.99998842592, "2024-02-29 23:59:59.000000"),
            (73110, "2100-03-01 00:00:00.000000"),
            (2958465.999988426, "9999-12-31 23:59:59.000000"),
        ):
            with self.subTest(timestamp=timestamp):
                ole_automation_date_object = ole_automation_date.OLEAutomationDate(
                    timestamp=timestamp
                )
                self.assertEqual(
                    ole_automation_date_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            time_zone_offset=120, timestamp=25569
        )
        self.assertEqual(
            ole_automation_date_object.CopyToDateTimeString(),
            "1970-01-01 00:00:00.000000+02:00",
        )

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        date_time_string = ole_automation_date_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        for invalid_value in (float("nan"), float("inf"), float("-inf"), 1e308, -1e9):
            ole_automation_date_object = ole_automation_date.OLEAutomationDate(
                timestamp=invalid_value
            )
            self.assertIsNone(ole_automation_date_object.CopyToDateTimeString())

        # Large finite timestamps complete without hanging.
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=8.0e174
        )
        self.assertIsNotNone(ole_automation_date_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        date_time_string = ole_automation_date_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2017-11-05T11:32:00.038400+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        expected_serializable_dict = {
            "__class_name__": "OLEAutomationDate",
            "__type__": "DateTimeValues",
            "timestamp": 43044.480556,
        }
        serializable_dict = ole_automation_date_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        date_tuple = ole_automation_date_object.GetDate()
        self.assertEqual(date_tuple, (2017, 11, 5))

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        date_tuple = ole_automation_date_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        date_with_time_of_day_tuple = ole_automation_date_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2017, 11, 5, 11, 32, 0))

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        date_with_time_of_day_tuple = ole_automation_date_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetPlasoTimestamp(self):
        """Tests the GetPlasoTimestamp function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        micro_posix_timestamp = ole_automation_date_object.GetPlasoTimestamp()
        self.assertEqual(micro_posix_timestamp, 1509881520038400)

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=8.0e174
        )
        with self.assertRaises(ValueError):
            ole_automation_date_object.GetPlasoTimestamp()

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        time_of_day_tuple = ole_automation_date_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (11, 32, 0))

        ole_automation_date_object = ole_automation_date.OLEAutomationDate()

        time_of_day_tuple = ole_automation_date_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
