#!/usr/bin/env python3
"""Tests for the .NET DateTime implementation."""

import decimal
import unittest

from dfdatetime import definitions
from dfdatetime import dotnet_datetime


class DotNetDateTimeTest(unittest.TestCase):
    """Tests for the .NET DateTime timestamp."""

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

        for timestamp, expected_normalized in (
            (0, decimal.Decimal("-62135596800.0")),
            (621355967999999999, decimal.Decimal("-0.0000001")),
            (621355968000000000, decimal.Decimal("0.0")),
            (3155378975999999999, decimal.Decimal("253402300799.9999999")),
        ):
            with self.subTest(timestamp=timestamp):
                dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=timestamp)
                self.assertEqual(
                    dotnet_date_time._GetNormalizedTimestamp(), expected_normalized
                )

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

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.0000000", 0),
            ("0001-01-01 00:00:00.0000001", 1),
            ("0001-01-02 00:00:00.0000000", 864000000000),
            ("1601-01-01 00:00:00.0000000", 504911232000000000),
            ("1899-12-30 00:00:00.0000000", 599264352000000000),
            ("1900-02-28 23:59:59.9999999", 599317055999999999),
            ("1900-03-01 00:00:00.0000000", 599317056000000000),
            ("1969-12-31 23:59:59.9999999", 621355967999999999),
            ("1970-01-01 00:00:00.0000000", 621355968000000000),
            ("2000-02-29 12:34:56.7890123", 630874244967890123),
            ("2010-08-12 21:06:31.5468750", 634172439915468750),
            ("2024-02-29 23:59:59.9999999", 638448479999999999),
            ("2038-01-19 03:14:07.0000000", 642830804470000000),
            ("2100-03-01 00:00:00.0000000", 662431392000000000),
            ("9999-12-31 23:59:59.9999998", 3155378975999999998),
            ("9999-12-31 23:59:59.9999999", 3155378975999999999),
        ):
            with self.subTest(time_string=time_string):
                dotnet_date_time.CopyFromDateTimeString(time_string)
                self.assertEqual(dotnet_date_time._timestamp, expected_timestamp)
                self.assertIsNone(dotnet_date_time._time_zone_offset)

        dotnet_date_time.CopyFromDateTimeString("2010-08-12 21:06:31.5468750-01:00")
        self.assertEqual(dotnet_date_time._timestamp, 634172439915468750)
        self.assertEqual(dotnet_date_time._time_zone_offset, -60)

        dotnet_date_time.CopyFromDateTimeString("2010-08-12 21:06:31.5468750+01:00")
        self.assertEqual(dotnet_date_time._timestamp, 634172439915468750)
        self.assertEqual(dotnet_date_time._time_zone_offset, 60)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (0, "0001-01-01 00:00:00.0000000"),
            (1, "0001-01-01 00:00:00.0000001"),
            (864000000000, "0001-01-02 00:00:00.0000000"),
            (504911232000000000, "1601-01-01 00:00:00.0000000"),
            (599264352000000000, "1899-12-30 00:00:00.0000000"),
            (599317055999999999, "1900-02-28 23:59:59.9999999"),
            (599317056000000000, "1900-03-01 00:00:00.0000000"),
            (621355967999999999, "1969-12-31 23:59:59.9999999"),
            (621355968000000000, "1970-01-01 00:00:00.0000000"),
            (630874244967890123, "2000-02-29 12:34:56.7890123"),
            (634172439915468750, "2010-08-12 21:06:31.5468750"),
            (637433280000000000, "2020-12-12 00:00:00.0000000"),
            (637433719320000000, "2020-12-12 12:12:12.0000000"),
            (637433719321230000, "2020-12-12 12:12:12.1230000"),
            (638448479999999999, "2024-02-29 23:59:59.9999999"),
            (642830804470000000, "2038-01-19 03:14:07.0000000"),
            (662431392000000000, "2100-03-01 00:00:00.0000000"),
            (3155378975999999998, "9999-12-31 23:59:59.9999998"),
            (3155378975999999999, "9999-12-31 23:59:59.9999999"),
        ):
            with self.subTest(timestamp=timestamp):
                dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=timestamp)
                self.assertEqual(
                    dotnet_date_time.CopyToDateTimeString(),
                    expected_date_time_string,
                )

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

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=634172439915468750)
        self.assertEqual(
            dotnet_date_time.CopyToDateTimeStringISO8601(),
            "2010-08-12T21:06:31.5468750+00:00",
        )

        dotnet_date_time = dotnet_datetime.DotNetDateTime(timestamp=3155378975999999999)
        self.assertEqual(
            dotnet_date_time.CopyToDateTimeStringISO8601(),
            "9999-12-31T23:59:59.9999999+00:00",
        )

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
