#!/usr/bin/env python3
"""Tests for the .NET DateTime implementation."""

import decimal
import unittest

from dfdatetime import definitions
from dfdatetime import dotnet_datetime


class DotNetDateTimeTest(unittest.TestCase):
    """Tests for the ,NET DateTime timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime()
        self.assertIsNone(dotnet_date_time.timestamp)
        self.assertIsNone(dotnet_date_time.CopyToDateTimeString())

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=0)
        self.assertEqual(dotnet_date_time.timestamp, 0)
        self.assertEqual(
            dotnet_date_time.CopyToDateTimeString(), "0001-01-01 00:00:00.0000000"
        )

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637751130027210000)
        self.assertEqual(dotnet_date_time.timestamp, 637751130027210000)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433719321230000)

        expected_normalized_timestamp = decimal.Decimal(1607775132123) / 1000

        normalized_timestamp = dotnet_date_time._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        dotnet_date_time = dotnet_datetime.DotNetDateTime(
            time_zone_offset=60, timestamp=637433719321230000
        )
        expected_normalized_timestamp = decimal.Decimal(1607771532123) / 1000

        normalized_timestamp = dotnet_date_time._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433719321230000)
        dotnet_date_time.time_zone_offset = 60

        expected_normalized_timestamp = decimal.Decimal(1607771532123) / 1000

        normalized_timestamp = dotnet_date_time._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, expected_normalized_timestamp)

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=-1)
        self.assertIsNone(dotnet_date_time._GetNormalizedTimestamp())

        dotnet_date_time = dotnet_datetime.DotNetDateTime(
            timestamp=definitions.UINT64_MAX + 1
        )
        self.assertIsNone(dotnet_date_time._GetNormalizedTimestamp())

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime()

        dotnet_date_time.CopyFromDateTimeString("2020-12-12")
        self.assertEqual(dotnet_date_time._timestamp, 637433280000000000)
        self.assertIsNone(dotnet_date_time._time_zone_offset)

        dotnet_date_time.CopyFromDateTimeString("2020-12-12 12:12:12")
        self.assertEqual(dotnet_date_time._timestamp, 637433719320000000)
        self.assertIsNone(dotnet_date_time._time_zone_offset)

        dotnet_date_time.CopyFromDateTimeString("2020-12-12 12:12:12.123")
        self.assertEqual(dotnet_date_time._timestamp, 637433719321230000)
        self.assertIsNone(dotnet_date_time._time_zone_offset)

        dotnet_date_time.CopyFromDateTimeString("2020-12-12 12:12:12.1234567")
        self.assertEqual(dotnet_date_time._timestamp, 637433719321234567)
        self.assertIsNone(dotnet_date_time._time_zone_offset)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433280000000000)

        dotnet_date_string = dotnet_date_time.CopyToDateTimeString()
        self.assertEqual(dotnet_date_string, "2020-12-12 00:00:00.0000000")

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433719320000000)

        dotnet_date_string = dotnet_date_time.CopyToDateTimeString()
        self.assertEqual(dotnet_date_string, "2020-12-12 12:12:12.0000000")

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433719321230000)

        dotnet_date_string = dotnet_date_time.CopyToDateTimeString()
        self.assertEqual(dotnet_date_string, "2020-12-12 12:12:12.1230000")

        # Test out of range timestamp
        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=-1)
        self.assertIsNone(dotnet_date_time.CopyToDateTimeString())

        dotnet_date_time = dotnet_datetime.DotNetDateTime(
            timestamp=definitions.UINT64_MAX + 1
        )
        self.assertIsNone(dotnet_date_time.CopyToDateTimeString())

        # Test year out of range
        dotnet_date_time = dotnet_datetime.DotNetDateTime()
        with self.assertRaises(ValueError):
            dotnet_date_time.CopyFromDateTimeString("0000-01-01")

        with self.assertRaises(ValueError):
            dotnet_date_time.CopyFromDateTimeString("10000-01-01")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=637433719321230000)

        expected_serializable_dict = {
            "__class_name__": "DotNetDateTime",
            "__type__": "DateTimeValues",
            "timestamp": 637433719321230000,
        }
        serializable_dict = dotnet_date_time.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)


if __name__ == "__main__":
    unittest.main()
