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

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=43044.480556
        )
        date_time_string = ole_automation_date_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2017-11-05 11:32:00.038400")

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=-0.25
        )
        date_time_string = ole_automation_date_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "1899-12-30 06:00:00.000000")

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=-1.25
        )
        date_time_string = ole_automation_date_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "1899-12-29 06:00:00.000000")

        ole_automation_date_object = ole_automation_date.OLEAutomationDate(
            timestamp=-12.5
        )
        date_time_string = ole_automation_date_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "1899-12-18 12:00:00.000000")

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
