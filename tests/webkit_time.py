#!/usr/bin/env python3
"""Tests for the WebKit time implementation."""

import decimal
import unittest

from dfdatetime import webkit_time


class WebKitTimeTest(unittest.TestCase):
    """Tests for the WebKit timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)
        self.assertEqual(webkit_time_object.timestamp, 12926120791546875)

        webkit_time_object = webkit_time.WebKitTime()
        self.assertIsNone(webkit_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        normalized_timestamp = webkit_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281647191.546875"))

        webkit_time_object = webkit_time.WebKitTime(
            time_zone_offset=60, timestamp=12926120791546875
        )

        normalized_timestamp = webkit_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546875"))

        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)
        webkit_time_object.time_zone_offset = 60

        normalized_timestamp = webkit_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546875"))

        webkit_time_object = webkit_time.WebKitTime(timestamp=0x1FFFFFFFFFFFFFFFF)

        normalized_timestamp = webkit_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        webkit_time_object = webkit_time.WebKitTime()

        normalized_timestamp = webkit_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        webkit_time_object = webkit_time.WebKitTime()

        webkit_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(webkit_time_object._timestamp, 12926044800000000)
        self.assertIsNone(webkit_time_object._time_zone_offset)

        webkit_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(webkit_time_object._timestamp, 12926120791000000)
        self.assertIsNone(webkit_time_object._time_zone_offset)

        webkit_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(webkit_time_object._timestamp, 12926120791546875)
        self.assertIsNone(webkit_time_object._time_zone_offset)

        webkit_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(webkit_time_object._timestamp, 12926120791546875)
        self.assertEqual(webkit_time_object._time_zone_offset, -60)

        webkit_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(webkit_time_object._timestamp, 12926120791546875)
        self.assertEqual(webkit_time_object._time_zone_offset, 60)

        webkit_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(webkit_time_object._timestamp, 86400 * 1000000)
        self.assertIsNone(webkit_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.000000", -50491123200000000),
            ("1600-01-01 00:00:00.000000", -31622400000000),
            ("1600-12-31 23:59:59.000001", -999999),
            ("1600-12-31 23:59:59.999999", -1),
            ("1601-01-01 00:00:00.000000", 0),
            ("1601-01-01 00:00:00.000001", 1),
            ("1900-02-28 23:59:59.999999", 9440582399999999),
            ("1900-03-01 00:00:00.000000", 9440582400000000),
            ("1969-12-31 23:59:59.999999", 11644473599999999),
            ("1970-01-01 00:00:00.000000", 11644473600000000),
            ("2000-02-29 12:34:56.789012", 12596301296789012),
            ("2013-07-08 21:30:45.546875", 13017792645546875),
            ("2024-02-29 23:59:59.999999", 13353724799999999),
            ("2038-01-19 03:14:07.000000", 13791957247000000),
            ("2038-01-19 03:14:08.000000", 13791957248000000),
            ("2100-03-01 00:00:00.000000", 15752016000000000),
            ("9999-12-31 23:59:59.999999", 265046774399999999),
            ("10000-01-01 00:00:00.000000", 265046774400000000),
        ):
            with self.subTest(time_string=time_string):
                webkit_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(webkit_time_object._timestamp, expected_timestamp)
                self.assertIsNone(webkit_time_object._time_zone_offset)

        with self.assertRaises(ValueError):
            webkit_time_object.CopyFromDateTimeString("294248-01-01 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-50491123200000000, "0001-01-01 00:00:00.000000"),
            (-31622400000000, "1600-01-01 00:00:00.000000"),
            (-999999, "1600-12-31 23:59:59.000001"),
            (-1, "1600-12-31 23:59:59.999999"),
            (0, "1601-01-01 00:00:00.000000"),
            (1, "1601-01-01 00:00:00.000001"),
            (86400000000, "1601-01-02 00:00:00.000000"),
            (9440582399999999, "1900-02-28 23:59:59.999999"),
            (9440582400000000, "1900-03-01 00:00:00.000000"),
            (11644473599999999, "1969-12-31 23:59:59.999999"),
            (11644473600000000, "1970-01-01 00:00:00.000000"),
            (12596301296789012, "2000-02-29 12:34:56.789012"),
            (12926120791546875, "2010-08-12 21:06:31.546875"),
            (13017792645546875, "2013-07-08 21:30:45.546875"),
            (13353724799999999, "2024-02-29 23:59:59.999999"),
            (13791957247000000, "2038-01-19 03:14:07.000000"),
            (13791957248000000, "2038-01-19 03:14:08.000000"),
            (15752016000000000, "2100-03-01 00:00:00.000000"),
            (265046774399999999, "9999-12-31 23:59:59.999999"),
            (265046774400000000, "10000-01-01 00:00:00.000000"),
        ):
            with self.subTest(timestamp=timestamp):
                webkit_time_object = webkit_time.WebKitTime(timestamp=timestamp)
                self.assertEqual(
                    webkit_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        webkit_time_object = webkit_time.WebKitTime()

        date_time_string = webkit_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        webkit_time_object = webkit_time.WebKitTime(timestamp=-(1 << 63))
        self.assertIsNone(webkit_time_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        date_time_string = webkit_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T21:06:31.546875+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        expected_serializable_dict = {
            "__class_name__": "WebKitTime",
            "__type__": "DateTimeValues",
            "timestamp": 12926120791546875,
        }
        serializable_dict = webkit_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        date_tuple = webkit_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        webkit_time_object = webkit_time.WebKitTime()

        date_tuple = webkit_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        date_with_time_of_day_tuple = webkit_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 21, 6, 31))

        webkit_time_object = webkit_time.WebKitTime()

        date_with_time_of_day_tuple = webkit_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        webkit_time_object = webkit_time.WebKitTime(timestamp=12926120791546875)

        time_of_day_tuple = webkit_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (21, 6, 31))

        webkit_time_object = webkit_time.WebKitTime()

        time_of_day_tuple = webkit_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
