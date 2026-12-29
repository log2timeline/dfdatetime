#!/usr/bin/env python3
"""Tests for the time elements implementation."""

import datetime
import decimal
import unittest

from dfdatetime import definitions
from dfdatetime import time_elements
from dfdatetime import time_string_parsers


class TimeElementsTest(unittest.TestCase):
    """Tests for the time elements."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNotNone(time_elements_object)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.year, 2010)
        self.assertEqual(time_elements_object.month, 8)
        self.assertEqual(time_elements_object.day_of_month, 12)
        self.assertEqual(time_elements_object.hours, 20)
        self.assertEqual(time_elements_object.minutes, 6)
        self.assertEqual(time_elements_object.seconds, 31)

        expected_time_elements_tuple = (2010, 2, 29, 20, 6, 31)
        time_elements_object = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(2010, 2, 29, 20, 6, 31)
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.year, 2010)
        self.assertEqual(time_elements_object.month, 2)
        self.assertEqual(time_elements_object.day_of_month, 29)
        self.assertEqual(time_elements_object.hours, 20)
        self.assertEqual(time_elements_object.minutes, 6)
        self.assertEqual(time_elements_object.seconds, 31)
        self.assertTrue(time_elements_object.is_delta)

        with self.assertRaises(ValueError):
            time_elements.TimeElements(time_elements_tuple=(2010, 8, 12, 20, 6))

        with self.assertRaises(ValueError):
            time_elements.TimeElements(time_elements_tuple=(2010, 2, 29, 20, 6))

        with self.assertRaises(ValueError):
            time_elements.TimeElements(time_elements_tuple=(2010, 13, 12, 20, 6, 31))

    def testDayOfMonth(self):
        """Tests the day_of_month property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.day_of_month)

    def testHours(self):
        """Tests the hours property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.hours)

    def testMinutes(self):
        """Tests the minutes property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.minutes)

    def testMonth(self):
        """Tests the month property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.month)

    def testSeconds(self):
        """Tests the seconds property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.seconds)

    def testYear(self):
        """Tests the year property."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNone(time_elements_object.year)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591"))
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(),
            decimal.Decimal("1281643591"),
        )

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31), time_zone_offset=60
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991"))

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        time_elements_object.time_zone_offset = 60

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991"))

        time_elements_object = time_elements.TimeElements()

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyDateTimeFromStringISO8601(self):
        """Tests the _CopyDateTimeFromStringISO8601 function."""
        time_elements_object = time_elements.TimeElements()

        expected_date_dict = {"year": 2010, "month": 8, "day_of_month": 12}
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12", time_elements_object._CopyDateFromString
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12T21:06:31", time_elements_object._CopyDateFromString
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
            "nanoseconds": 546875000,
        }
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12T21:06:31.546875", time_elements_object._CopyDateFromString
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
            "nanoseconds": 546875000,
            "time_zone_offset": -60,
        }
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12T21:06:31.546875-01:00", time_elements_object._CopyDateFromString
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
            "nanoseconds": 546875000,
            "time_zone_offset": 60,
        }
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12T21:06:31.546875+01:00", time_elements_object._CopyDateFromString
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
            "nanoseconds": 546875333,
            "time_zone_offset": 60,
        }
        date_dict = time_string_parsers.ParseDateTimeStringISO8601(
            "2010-08-12T21:06:31.546875333+01:00",
            time_elements_object._CopyDateFromString,
        )
        self.assertEqual(date_dict, expected_date_dict)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringISO8601(
                "", time_elements_object._CopyDateFromString
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringISO8601(
                "2010-08-12T1", time_elements_object._CopyDateFromString
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringISO8601(
                "2010-08-12 21:06:31.546875+01:00",
                time_elements_object._CopyDateFromString,
            )

    def testCopyDateTimeFromStringRFC822(self):
        """Tests the _CopyDateTimeFromStringRFC822 function."""
        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 82 11:57:09 GMT", 2
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "20 Jun 82 11:57:09 GMT", 2
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "20 Jun 82 11:57 GMT", 2
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 82 11:57:09 EST", 2
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 82 11:57:09 -0500", 2
        )
        self.assertEqual(date_dict, expected_date_dict)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(None, 2)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "XXX, 20 Jun 82 11:57:09 GMT BOGUS", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "XXX, 20 Jun 82 11:57:09 GMT", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, XX Jun 82 11:57:09 GMT", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 XXX 82 11:57:09 GMT", 2
            )

        with self.assertRaisesRegex(ValueError, "Invalid year: XX."):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun XX 11:57:09 GMT", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun 82 11:57:09", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun 82 XX:XX:XX XXX", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun -1 11:57:09 GMT", 2
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, +5 Jun 82 11:57:09 GMT", 2
            )

    def testCopyDateTimeFromStringRFC1123(self):
        """Tests the _CopyDateTimeFromStringRFC1123 function."""
        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 1982 11:57:09 GMT", 4
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "20 Jun 1982 11:57:09 GMT", 4
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "20 Jun 1982 11:57 GMT", 4
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 1982 11:57:09 EST", 4
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
            "Sun, 20 Jun 1982 11:57:09 -0500", 4
        )
        self.assertEqual(date_dict, expected_date_dict)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(None, 4)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun 1982 11:57:09", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "XXX, 20 Jun 1982 11:57:09 GMT BOGUS", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "XXX, 20 Jun 1982 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, XX Jun 1982 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 XXX 1982 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun XXXX 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun 1982 XX:XX:XX XXX", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, 20 Jun -100 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Sun, +5 Jun 1982 11:57:09 GMT", 4
            )

    def testCopyDateTimeFromStringRFC2822(self):
        """Tests the _CopyDateTimeFromStringRFC2822 function."""
        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 1982 11:57:09 +0000"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "20 Jun 1982 11:57:09 +0000"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun,20 Jun 1982 11:57:09 GMT"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20  Jun\r\n 1982\t11:57:09 +0000"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "time_zone_offset": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "20 Jun 1982 11:57 +0000"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": 120,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 1982 11:57:09 +0200 (CEST)"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1982,
            "month": 6,
            "day_of_month": 20,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 1982 11:57:09 -0500"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 1982 11:57:09 EST"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 82 11:57:09 -0500"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 20 Jun 082 11:57:09 -0500"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2008,
            "month": 6,
            "day_of_month": 1,
            "hours": 11,
            "minutes": 57,
            "seconds": 9,
            "time_zone_offset": -300,
        }
        date_dict = time_string_parsers.ParseDateTimeStringRFC2822(
            "Sun, 1 Jun 08 11:57:09 -0500"
        )
        self.assertEqual(date_dict, expected_date_dict)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(None)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun 1982 11:57:09 +0000 BOGUS"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822("Sun, 20 Jun 1982 11:57:09")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun 1982 11:57:09 +0000 CEST)"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "XXX, 20 Jun 1982 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, XX Jun 1982 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, +2 Jun 1982 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 XXX 1982 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun XXXX 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun 2 11:57:09 +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun 1982 XX:XX:XX +0000"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, 20 Jun 1982 11:57:09 XXX"
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Sun, \u0662\u0660 Jun \u0661\u0669\u0668\u0662 11:57:09 +0000"
            )

    # TODO: add tests for _CopyFromDateTimeValues

    def testCopyTimeFromStringISO8601(self):
        """Tests the _CopyTimeFromStringISO8601 function."""
        expected_time_tuple = (8, None, None, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("08")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, None, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("08:04")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, None, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("0804")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 30, 0, 0, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20.5")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, 32, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("08:04:32")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, 32, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("080432")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 30, 0, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23.5")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 30, 0, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("2023.5")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, None, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, None, 330)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56+05:30")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327000000, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56.327")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327000000, 60)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56.327+01:00")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327124000, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56.327124")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, 32, None, 0)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("08:04:32Z")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (8, 4, 32, None, 0)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("08:04:32+00:00")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327124000, -300)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56.327124-05:00")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327124519, None)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:23:56.327124519")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 23, 56, 327124519, -300)
        time_tuple = time_string_parsers.ParseTimeStringISO8601(
            "20:23:56.327124519-05:00"
        )
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 6, None, None, 330)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:06+05:30")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 6, None, None, 600)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:06+10:00")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, 6, None, None, 0)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20:06Z")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (20, None, None, None, 60)
        time_tuple = time_string_parsers.ParseTimeStringISO8601("20+01:00")
        self.assertEqual(time_tuple, expected_time_tuple)

        # Long fractional strings truncate instead of rounding up to 1.0.
        time_tuple = time_string_parsers.ParseTimeStringISO8601("12:00:00." + "9" * 29)
        self.assertEqual(time_tuple, (12, 0, 0, 999999999, None))

        time_tuple = time_string_parsers.ParseTimeStringISO8601("12." + "9" * 29)
        self.assertEqual(time_tuple, (12, 59, 59, 999999999, None))

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("20:06x")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("20:06:31.1_2")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("20:06:31. 12")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("20:06:31++1:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("1")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("14:1")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("14:15:1")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("24:00:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12b00:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00b00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("1s:00:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("00:60:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("00:e0:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("00:00:60")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("00:00:w0")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00.00w")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00+01b00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00+0w:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00+20:00")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00+01:0w")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringISO8601("12:00:00+01:60")

    def testCopyTimeFromStringRFC(self):
        """Tests the _CopyTimeFromStringRFC function."""
        expected_time_tuple = (11, 57, 9, 0)
        time_tuple = time_string_parsers.ParseTimeStringRFC("11:57:09", "GMT")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (11, 57, None, 0)
        time_tuple = time_string_parsers.ParseTimeStringRFC("11:57", "GMT")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (11, 57, None, -300)
        time_tuple = time_string_parsers.ParseTimeStringRFC("11:57", "EST")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (11, 57, None, -300)
        time_tuple = time_string_parsers.ParseTimeStringRFC("11:57", "-0500")
        self.assertEqual(time_tuple, expected_time_tuple)

        expected_time_tuple = (11, 57, None, 60)
        time_tuple = time_string_parsers.ParseTimeStringRFC("11:57", "+0100")
        self.assertEqual(time_tuple, expected_time_tuple)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57:", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("XX:57:09", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("24:57:09", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:XX:09", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:60:09", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57:XX", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57:60", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57:09", "XXX")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("12:34:56:78", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("12X34:56", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("12:34X56", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "+01000")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "ZZZ")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "A0160")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "+A500")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "+1600")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "+01A0")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("11:57", "+0160")

    def testCopyFromDatetime(self):
        """Tests the CopyFromDatetime function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(2010, 8, 12, 21, 6, 31, 546875)
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertTrue(time_elements_object.is_local_time)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(
            2010, 8, 12, 21, 6, 31, 546875, tzinfo=datetime.timezone.utc
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertFalse(time_elements_object.is_local_time)

        time_zone = datetime.timezone(datetime.timedelta(hours=2))
        datetime_object = datetime.datetime(
            2010, 8, 12, 23, 6, 31, 546875, tzinfo=time_zone
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertFalse(time_elements_object.is_local_time)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (1601, 1, 2, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, -11644387200)
        self.assertIsNone(time_elements_object._time_zone_offset)

    def testCopyFromStringCtime(self):
        """Tests the CopyFromStringCtime function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (1982, 6, 20, 11, 57, 9)
        time_elements_object.CopyFromStringCtime("Sun Jun 20 11:57:09 1982")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 393422229)
        self.assertIsNone(time_elements_object._time_zone_offset)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringCtime("Mon Jun 20 11:57:09 1982")

        # Test with localized (German) weekday names.
        german_weekdays = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"]

        time_elements_object = time_elements.TimeElements()
        time_elements_object.CopyFromStringCtime(
            "So Jun 20 11:57:09 1982", weekdays=german_weekdays
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 393422229)
        self.assertIsNone(time_elements_object._time_zone_offset)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringCtime(
                "Sun Jun 20 11:57:09 1982", weekdays=german_weekdays
            )

    def testCopyFromStringISO8601(self):
        """Tests the CopyFromStringISO8601 function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromStringISO8601("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.5")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31,546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (2012, 3, 5, 20, 40, 0)
        time_elements_object.CopyFromStringISO8601("2012-03-05T20:40:00.0000000+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1330980000)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        time_elements_object.CopyFromStringISO8601("2010-08-12T20:06+05:30")
        self.assertEqual(
            time_elements_object.CopyToDateTimeStringISO8601(),
            "2010-08-12T20:06:00+05:30",
        )

        for time_string, expected_tuple, expected_tz, expected_iso in (
            (
                "0001-01-01T00:00:00+00:00",
                (1, 1, 1, 0, 0, 0),
                0,
                "0001-01-01T00:00:00+00:00",
            ),
            (
                "1900-02-28T23:59:59+00:00",
                (1900, 2, 28, 23, 59, 59),
                0,
                "1900-02-28T23:59:59+00:00",
            ),
            (
                "1969-12-31T23:30:00-01:00",
                (1969, 12, 31, 23, 30, 0),
                -60,
                "1969-12-31T23:30:00-01:00",
            ),
            (
                "1970-01-01T00:00:00Z",
                (1970, 1, 1, 0, 0, 0),
                0,
                "1970-01-01T00:00:00+00:00",
            ),
            (
                "1970-01-01T00:30:00+01:00",
                (1970, 1, 1, 0, 30, 0),
                60,
                "1970-01-01T00:30:00+01:00",
            ),
            (
                "2000-02-29T12:34:56.000001+00:00",
                (2000, 2, 29, 12, 34, 56),
                0,
                "2000-02-29T12:34:56+00:00",
            ),
            (
                "2020-06-15T12:00:00-00:45",
                (2020, 6, 15, 12, 0, 0),
                -45,
                "2020-06-15T12:00:00-00:45",
            ),
            (
                "2020-06-15T12:00:00+00:30",
                (2020, 6, 15, 12, 0, 0),
                30,
                "2020-06-15T12:00:00+00:30",
            ),
            (
                "2020-06-15T14:30+02:00",
                (2020, 6, 15, 14, 30, 0),
                120,
                "2020-06-15T14:30:00+02:00",
            ),
            (
                "2020-06-15T14-05:00",
                (2020, 6, 15, 14, 0, 0),
                -300,
                "2020-06-15T14:00:00-05:00",
            ),
            (
                "2023-11-05T01:30:00-03:30",
                (2023, 11, 5, 1, 30, 0),
                -210,
                "2023-11-05T01:30:00-03:30",
            ),
            (
                "2024-02-29T23:59:59Z",
                (2024, 2, 29, 23, 59, 59),
                0,
                "2024-02-29T23:59:59+00:00",
            ),
            (
                "2024-03-01T04:46:23.123456+05:45",
                (2024, 3, 1, 4, 46, 23),
                345,
                "2024-03-01T04:46:23+05:45",
            ),
            (
                "2024-12-31T23:59:59-12:00",
                (2024, 12, 31, 23, 59, 59),
                -720,
                "2024-12-31T23:59:59-12:00",
            ),
            (
                "2025-01-01T00:00:00+14:00",
                (2025, 1, 1, 0, 0, 0),
                840,
                "2025-01-01T00:00:00+14:00",
            ),
            (
                "20200615",
                (2020, 6, 15, 0, 0, 0),
                None,
                "2020-06-15T00:00:00+00:00",
            ),
            (
                "20200615T143000Z",
                (2020, 6, 15, 14, 30, 0),
                0,
                "2020-06-15T14:30:00+00:00",
            ),
            (
                "20200615T143000+0200",
                (2020, 6, 15, 14, 30, 0),
                120,
                "2020-06-15T14:30:00+02:00",
            ),
            (
                "20200615T143000-05",
                (2020, 6, 15, 14, 30, 0),
                -300,
                "2020-06-15T14:30:00-05:00",
            ),
            (
                "2020-06-15T14:30:00-0530",
                (2020, 6, 15, 14, 30, 0),
                -330,
                "2020-06-15T14:30:00-05:30",
            ),
            (
                "2020-06-15T14:30:00+02",
                (2020, 6, 15, 14, 30, 0),
                120,
                "2020-06-15T14:30:00+02:00",
            ),
            (
                "20000229T123456+0000",
                (2000, 2, 29, 12, 34, 56),
                0,
                "2000-02-29T12:34:56+00:00",
            ),
            (
                "2100-03-01T00:00:00+00:00",
                (2100, 3, 1, 0, 0, 0),
                0,
                "2100-03-01T00:00:00+00:00",
            ),
            (
                "9999-12-31T23:59:59.999999+00:00",
                (9999, 12, 31, 23, 59, 59),
                0,
                "9999-12-31T23:59:59+00:00",
            ),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringISO8601(time_string)
                self.assertEqual(
                    time_elements_object._time_elements_tuple, expected_tuple
                )
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)
                self.assertEqual(
                    time_elements_object.CopyToDateTimeStringISO8601(), expected_iso
                )

        # Verify POSIX-epoch crossing offsets normalize to the expected UTC instants.
        time_elements_object.CopyFromStringISO8601("1969-12-31T23:30:00-01:00")
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(), decimal.Decimal("1800")
        )
        time_elements_object.CopyFromStringISO8601("1970-01-01T00:30:00+01:00")
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(), decimal.Decimal("-1800")
        )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(None)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(
                "2010-08-12 21:06:31.546875+01:00"
            )

        # Valid ISO 8601 notations currently not supported.
        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33-3")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W333")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("--08-17")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("20100229")

    def testCopyFromStringRFC822(self):
        """Tests the CopyFromStringRFC822 function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (1982, 6, 20, 11, 57, 9)
        time_elements_object.CopyFromStringRFC822("Sun, 20 Jun 82 11:57:09 GMT")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 393422229)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        for time_string, expected_tuple, expected_tz in (
            ("Wed, 31 Dec 69 23:59:59 GMT", (1969, 12, 31, 23, 59, 59), 0),
            ("Thu, 1 Jan 70 00:00:00 -0530", (1970, 1, 1, 0, 0, 0), -330),
            ("01 Jan 80 00:00 UT", (1980, 1, 1, 0, 0, 0), 0),
            ("13 Aug 82 15:30 GMT", (1982, 8, 13, 15, 30, 0), 0),
            ("Fri, 13 Aug 82 15:30:45 GMT", (1982, 8, 13, 15, 30, 45), 0),
            ("20 Jan 85 09:15 EST", (1985, 1, 20, 9, 15, 0), -300),
            ("Tue, 10 May 88 10:20:30 Z", (1988, 5, 10, 10, 20, 30), 0),
            ("Tue, 10 May 88 09:20:30 A", (1988, 5, 10, 9, 20, 30), -60),
            ("Mon, 09 May 88 22:20:30 M", (1988, 5, 9, 22, 20, 30), -720),
            ("Tue, 10 May 88 11:20:30 N", (1988, 5, 10, 11, 20, 30), 60),
            ("Tue, 10 May 88 22:20:30 Y", (1988, 5, 10, 22, 20, 30), 720),
            ("Mon, 15 Jun 92 12:00:00 -0045", (1992, 6, 15, 12, 0, 0), -45),
            ("18 Nov 95 22:45 +0200", (1995, 11, 18, 22, 45, 0), 120),
            ("Thu, 29 Feb 96 23:59:59 +0200", (1996, 2, 29, 23, 59, 59), 120),
            ("Sun, 04 Jul 99 12:00:59 PDT", (1999, 7, 4, 12, 0, 59), -420),
            ("Fri, 31 Dec 99 23:59:59 GMT", (1999, 12, 31, 23, 59, 59), 0),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringRFC822(time_string)
                self.assertEqual(
                    time_elements_object._time_elements_tuple, expected_tuple
                )
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)

    def testCopyFromStringRFC1123(self):
        """Tests the CopyFromStringRFC1123 function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (1982, 6, 20, 11, 57, 9)
        time_elements_object.CopyFromStringRFC1123("Sun, 20 Jun 1982 11:57:09 GMT")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 393422229)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        for time_string, expected_tuple, expected_tz in (
            ("Thu, 01 Mar 1900 00:00:00 GMT", (1900, 3, 1, 0, 0, 0), 0),
            ("Wed, 31 Dec 1969 23:59:59 GMT", (1969, 12, 31, 23, 59, 59), 0),
            ("Thu, 01 Jan 1970 00:00:00 GMT", (1970, 1, 1, 0, 0, 0), 0),
            ("Thu, 01 Jan 1970 00:00:00 UT", (1970, 1, 1, 0, 0, 0), 0),
            ("Wed, 5 Jan 2000 08:09:10 GMT", (2000, 1, 5, 8, 9, 10), 0),
            ("Tue, 29 Feb 2000 12:34:56 GMT", (2000, 2, 29, 12, 34, 56), 0),
            ("Thu, 12 Aug 2010 21:06:31 GMT", (2010, 8, 12, 21, 6, 31), 0),
            ("25 Dec 2015 18:00:00 +0100", (2015, 12, 25, 18, 0, 0), 60),
            ("Fri, 15 Jan 2016 10:20:30 EST", (2016, 1, 15, 10, 20, 30), -300),
            ("Sun, 01 Apr 2018 12:34 GMT", (2018, 4, 1, 12, 34, 0), 0),
            ("Mon, 15 Jun 2020 12:00:00 -0045", (2020, 6, 15, 12, 0, 0), -45),
            ("Mon, 15 Jun 2020 14:30:00 +0100", (2020, 6, 15, 14, 30, 0), 60),
            ("Sun, 01 Jan 2023 00:00:00 Z", (2023, 1, 1, 0, 0, 0), 0),
            ("Thu, 29 Feb 2024 23:59:59 -0800", (2024, 2, 29, 23, 59, 59), -480),
            ("Fri, 01 Mar 2024 04:46:23 +0545", (2024, 3, 1, 4, 46, 23), 345),
            ("Tue, 31 Dec 2024 23:59:59 -1200", (2024, 12, 31, 23, 59, 59), -720),
            ("Wed, 01 Jan 2025 00:00:00 +1400", (2025, 1, 1, 0, 0, 0), 840),
            ("Mon, 01 Mar 2100 00:00:00 GMT", (2100, 3, 1, 0, 0, 0), 0),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringRFC1123(time_string)
                self.assertEqual(
                    time_elements_object._time_elements_tuple, expected_tuple
                )
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)

    def testCopyFromStringRFC2822(self):
        """Tests the CopyFromStringRFC2822 function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (1982, 6, 20, 11, 57, 9)
        time_elements_object.CopyFromStringRFC2822("Sun, 20 Jun 1982 11:57:09 -0500")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 393422229)
        self.assertEqual(time_elements_object._time_zone_offset, -300)

        for time_string, expected_tuple, expected_tz in (
            ("Thu, 01 Mar 1900 00:00:00 +0000", (1900, 3, 1, 0, 0, 0), 0),
            ("Sun, 01 Jan 50 00:00:00 +0000", (1950, 1, 1, 0, 0, 0), 0),
            ("Sun, 20 Jul 1969 16:17:40 -0500", (1969, 7, 20, 16, 17, 40), -300),
            ("Wed, 31 Dec 69 23:59:59 +0000", (1969, 12, 31, 23, 59, 59), 0),
            ("Thu, 01 Jan 1970 00:00:00 +0000", (1970, 1, 1, 0, 0, 0), 0),
            ("Fri, 31 Dec 99 23:59:59 +0000", (1999, 12, 31, 23, 59, 59), 0),
            ("Sat, 01 Jan 00 00:00:00 +0000", (2000, 1, 1, 0, 0, 0), 0),
            ("Sat, 01 Jan 100 00:00:00 +0000", (2000, 1, 1, 0, 0, 0), 0),
            ("Wed, 05 Jan 2000 08:09:10 -0800", (2000, 1, 5, 8, 9, 10), -480),
            ("Tue, 29 Feb 2000 12:34:56 +0000", (2000, 2, 29, 12, 34, 56), 0),
            ("Thu, 12 Aug 2010 21:06:31 +0000", (2010, 8, 12, 21, 6, 31), 0),
            ("Thu, 12 Aug 2010 21:06:31 GMT", (2010, 8, 12, 21, 6, 31), 0),
            ("Thu,  12\tAug   2010\t 21:06:31  +0000", (2010, 8, 12, 21, 6, 31), 0),
            ("12 Aug 2010 21:06 +0200", (2010, 8, 12, 21, 6, 0), 120),
            ("Mon, 15 Jun 2020 12:00:00 -0045", (2020, 6, 15, 12, 0, 0), -45),
            ("Mon, 15 Jun 2020 12:00:00 +0030", (2020, 6, 15, 12, 0, 0), 30),
            ("Mon, 15 Jun 2020 14:30:00 +0200", (2020, 6, 15, 14, 30, 0), 120),
            ("Sun, 14 Nov 2021 10:02:29 -0800 (PST)", (2021, 11, 14, 10, 2, 29), -480),
            ("Sun, 05 Nov 2023 01:30:15 -0330", (2023, 11, 5, 1, 30, 15), -210),
            ("Thu, 29 Feb 2024 23:59:59 +0545", (2024, 2, 29, 23, 59, 59), 345),
            ("Tue, 31 Dec 2024 23:59:59 -1200", (2024, 12, 31, 23, 59, 59), -720),
            ("Wed, 01 Jan 2025 00:00:00 +1400", (2025, 1, 1, 0, 0, 0), 840),
            ("Fri, 31 Dec 49 23:59:59 +0000", (2049, 12, 31, 23, 59, 59), 0),
            ("Mon, 01 Mar 2100 00:00:00 +0000", (2100, 3, 1, 0, 0, 0), 0),
            ("Fri, 31 Dec 9999 23:59:59 +0000", (9999, 12, 31, 23, 59, 59), 0),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringRFC2822(time_string)
                self.assertEqual(
                    time_elements_object._time_elements_tuple, expected_tuple
                )
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)

    def testCopyFromStringTuple(self):
        """Tests the CopyFromStringTuple function."""
        time_elements_object = time_elements.TimeElements()

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object.CopyFromDateTimeString("2020-01-01 12:00:00+02:00")
        self.assertEqual(time_elements_object.time_zone_offset, 120)
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31")
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertIsNone(time_elements_object.time_zone_offset)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("20A0", "B", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "B", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "1C", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "D0", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "E", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "F1")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "1_0")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", " 10")
            )

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31")

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(0, 8, 12, 20, 6, 31)
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "0000-08-12 20:06:31")

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31), time_zone_offset=120
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31+02:00")

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31), time_zone_offset=-300
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31-05:00")

        time_elements_object = time_elements.TimeElements()

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31+00:00")

        time_elements_object.is_local_time = True

        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31")

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31), time_zone_offset=120
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31+02:00")

        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31), time_zone_offset=-300
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31-05:00")

    def testCopyToPosixTimestamp(self):
        """Tests the CopyToPosixTimestamp function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertEqual(posix_timestamp, 1281643591)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertIsNone(posix_timestamp)

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertIsNone(fraction_of_second)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        expected_serializable_dict = {
            "__class_name__": "TimeElements",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31),
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        time_elements_object = time_elements.TimeElements()

        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

        # Delta dates after February in non-leap years must not shift by a day.
        delta_march = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(2010, 3, 1, 0, 0, 0)
        )
        self.assertEqual(delta_march.GetDate(), (2010, 3, 1))
        delta_dec = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(2010, 12, 31, 0, 0, 0)
        )
        self.assertEqual(delta_dec.GetDate(), (2010, 12, 31))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        time_elements_object = time_elements.TimeElements()

        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        time_elements_object = time_elements.TimeElements(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )
        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        time_elements_object = time_elements.TimeElements()

        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))

    def testNewFromDeltaAndDate(self):
        """Tests the NewFromDeltaAndDate function."""
        time_elements_object = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(1, 0, 0, 20, 6, 31)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.month, 1)
        self.assertEqual(new_time_elements_object.day_of_month, 12)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

    def testNewFromDeltaAndYear(self):
        """Tests the NewFromDeltaAndYear function."""
        time_elements_object = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(1, 8, 12, 20, 6, 31)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndYear(2009)


class TimeElementsWithFractionOfSeconds(unittest.TestCase):
    """Tests for the time elements with fractions of seconds."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond()
        self.assertIsNotNone(time_elements_object)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal(0.87),
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.fraction_of_second, 0.87)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal(0.8742),
            precision=definitions.PRECISION_100_MICROSECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.fraction_of_second, 0.8742)

        with self.assertRaises(ValueError):
            time_elements.TimeElementsWithFractionOfSecond(
                fraction_of_second=decimal.Decimal("1.87"),
                precision=definitions.PRECISION_10_MILLISECONDS,
                time_elements_tuple=(2010, 8, 12, 20, 6, 31),
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsWithFractionOfSecond(
                fraction_of_second=decimal.Decimal("-1"),
                precision=definitions.PRECISION_10_MILLISECONDS,
                time_elements_tuple=(2010, 8, 12, 20, 6, 31),
            )

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
            False,
            True,
        ):
            with self.assertRaises(ValueError):
                time_elements.TimeElementsWithFractionOfSecond(
                    fraction_of_second=invalid_fraction,
                    precision=definitions.PRECISION_10_MILLISECONDS,
                    time_elements_tuple=(2010, 8, 12, 20, 6, 31),
                )

        # Float fractions normalize to Decimal so normalization and formatting work.
        float_fraction_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=0.29,
            precision=definitions.PRECISION_1_MILLISECOND,
            time_elements_tuple=(2020, 1, 1, 0, 0, 0),
        )
        self.assertEqual(
            float_fraction_object.fraction_of_second, decimal.Decimal("0.29")
        )
        self.assertEqual(
            float_fraction_object._GetNormalizedTimestamp(),
            decimal.Decimal("1577836800.29"),
        )
        self.assertEqual(
            float_fraction_object.CopyToDateTimeString(),
            "2020-01-01 00:00:00.290",
        )

        # Updating fraction_of_second invalidates cached normalized timestamp
        # and CopyToSerializableDict preserves fraction_of_second.
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.5"),
            precision=definitions.PRECISION_1_MILLISECOND,
            time_elements_tuple=(2020, 1, 1, 0, 0, 0),
        )
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(),
            decimal.Decimal("1577836800.5"),
        )
        time_elements_object.fraction_of_second = decimal.Decimal("0.9")
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(),
            decimal.Decimal("1577836800.9"),
        )
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(
            serializable_dict["fraction_of_second"], decimal.Decimal("0.9")
        )

        for invalid_string in ("NaN", "sNaN", "Infinity"):
            with self.assertRaises(ValueError):
                time_elements_object.CopyFromStringTuple(
                    ("2020", "1", "1", "0", "0", "0", invalid_string)
                )

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.87"))
        self.assertEqual(
            time_elements_object._GetNormalizedTimestamp(),
            decimal.Decimal("1281643591.87"),
        )

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
            time_zone_offset=60,
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.87"))

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        time_elements_object.time_zone_offset = 60
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.87"))

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.8724"),
            precision=definitions.PRECISION_100_MICROSECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.8724"))

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond()
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeValues(self):
        """Tests the _CopyFromDateTimeValues function."""
        date_time_values = {
            "year": 2010,
            "month": 8,
            "day_of_month": 12,
            "hours": 21,
            "minutes": 6,
            "seconds": 31,
            "nanoseconds": 123456789,
            "time_zone_offset": 60,
        }
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_10_MILLISECONDS
        )
        time_elements_object._CopyFromDateTimeValues(date_time_values)

        self.assertEqual(
            time_elements_object._time_elements_tuple, (2010, 8, 12, 21, 6, 31)
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, decimal.Decimal("0.12")
        )
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_1_MILLISECOND
        )
        time_elements_object._CopyFromDateTimeValues(date_time_values)
        self.assertEqual(
            time_elements_object.fraction_of_second, decimal.Decimal("0.123")
        )
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_100_MICROSECONDS
        )
        time_elements_object._CopyFromDateTimeValues(date_time_values)
        self.assertEqual(
            time_elements_object.fraction_of_second, decimal.Decimal("0.1234")
        )

    def testCopyFromDatetime(self):
        """Tests the CopyFromDatetime function."""
        datetime_object = datetime.datetime(2010, 8, 12, 21, 6, 31, 546875)
        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191
        expected_fraction_of_second = decimal.Decimal("0.54")

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_10_MILLISECONDS
        )
        time_elements_object.CopyFromDatetime(datetime_object)

        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, expected_fraction_of_second
        )
        self.assertTrue(time_elements_object.is_local_time)

        datetime_object = datetime.datetime(
            2010, 8, 12, 21, 6, 31, 546875, tzinfo=datetime.timezone.utc
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, expected_fraction_of_second
        )
        self.assertFalse(time_elements_object.is_local_time)

    def testCopyFromStringTuple(self):
        """Tests the CopyFromStringTuple function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_10_MILLISECONDS
        )
        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        expected_fraction_of_second = decimal.Decimal("0.46")
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31", "0.46")
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, expected_fraction_of_second
        )
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            precision=definitions.PRECISION_100_MICROSECONDS
        )
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31", "0.4671")
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, decimal.Decimal("0.4671")
        )
        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "96")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2020", "1", "1", "0", "0", "0", "bad")
            )
        self.assertEqual(
            time_elements_object._time_elements_tuple, (2010, 8, 12, 20, 6, 31)
        )
        self.assertEqual(
            time_elements_object.fraction_of_second, decimal.Decimal("0.4671")
        )

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.87")

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.874"),
            precision=definitions.PRECISION_1_MILLISECOND,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.874")

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.8741"),
            precision=definitions.PRECISION_100_MICROSECONDS,
            time_elements_tuple=(2010, 8, 12, 20, 6, 31),
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.8741")

        for precision, value in (
            (definitions.PRECISION_100_MILLISECONDS, "2010-08-12 20:06:31.8"),
            (definitions.PRECISION_10_MILLISECONDS, "2010-08-12 20:06:31.87"),
            (definitions.PRECISION_100_NANOSECONDS, "2010-08-12 20:06:31.8741234"),
            (definitions.PRECISION_1_MICROSECOND, "2010-08-12 20:06:31.874123+02:00"),
            (definitions.PRECISION_1_MILLISECOND, "2010-08-12 20:06:31.874-05:30"),
        ):
            parsed = time_elements.TimeElementsWithFractionOfSecond(precision=precision)
            parsed.CopyFromDateTimeString(value)
            self.assertEqual(parsed.CopyToDateTimeString(), value)

    def testNewFromDeltaAndDate(self):
        """Tests the NewFromDeltaAndDate function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            is_delta=True,
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(1, 0, 0, 20, 6, 31),
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.month, 1)
        self.assertEqual(new_time_elements_object.day_of_month, 12)
        self.assertEqual(
            new_time_elements_object.fraction_of_second, decimal.Decimal("0.87")
        )
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            time_elements_tuple=(1, 0, 0, 20, 6, 31)
        )
        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

        time_elements_object = time_elements.TimeElementsWithFractionOfSecond()

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

    def testNewFromDeltaAndYear(self):
        """Tests the NewFromDeltaAndYear function."""
        time_elements_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.87"),
            is_delta=True,
            precision=definitions.PRECISION_10_MILLISECONDS,
            time_elements_tuple=(1, 8, 12, 20, 6, 31),
        )

        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)


class TimeElementsInMillisecondsTest(unittest.TestCase):
    """Tests for the time elements in milliseconds."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNotNone(time_elements_object)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 546)
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.milliseconds, 546)

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInMilliseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31)
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInMilliseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31, 1001)
            )

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.429"))

        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429), time_zone_offset=60
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429"))

        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        time_elements_object.time_zone_offset = 60

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429"))

        time_elements_object = time_elements.TimeElementsInMilliseconds()

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    # TODO: add tests for _CopyFromDateTimeValues

    def testCopyFromDatetime(self):
        """Tests the CopyFromDatetime function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds()

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(2010, 8, 12, 21, 6, 31, 546875)
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertTrue(time_elements_object.is_local_time)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(
            2010, 8, 12, 21, 6, 31, 546875, tzinfo=datetime.timezone.utc
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertFalse(time_elements_object.is_local_time)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (1601, 1, 2, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, -11644387200)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

    def testCopyFromStringISO8601(self):
        """Tests the CopyFromStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromStringISO8601("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.5")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 500)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31,546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.milliseconds, 546)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (2012, 3, 5, 20, 40, 0)
        time_elements_object.CopyFromStringISO8601("2012-03-05T20:40:00.0000000+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1330980000)
        self.assertEqual(time_elements_object.milliseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        time_elements_object.CopyFromStringISO8601("2010-08-12T20:06+05:30")
        self.assertEqual(
            time_elements_object.CopyToDateTimeStringISO8601(),
            "2010-08-12T20:06:00.000+05:30",
        )

        for time_string, expected_ms, expected_tz, expected_iso in (
            (
                "2010-08-12T21:06:31.546+00:00",
                546,
                0,
                "2010-08-12T21:06:31.546+00:00",
            ),
            (
                "2024-03-01T04:46:23.123456+05:45",
                123,
                345,
                "2024-03-01T04:46:23.123+05:45",
            ),
            (
                "2000-02-29T12:34:56.000001+00:00",
                0,
                0,
                "2000-02-29T12:34:56.000+00:00",
            ),
            (
                "9999-12-31T23:59:59.999999+00:00",
                999,
                0,
                "9999-12-31T23:59:59.999+00:00",
            ),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringISO8601(time_string)
                self.assertEqual(time_elements_object.milliseconds, expected_ms)
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)
                self.assertEqual(
                    time_elements_object.CopyToDateTimeStringISO8601(), expected_iso
                )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(None)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(
                "2010-08-12 21:06:31.546875+01:00"
            )

        # Valid ISO 8601 notations currently not supported.
        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33-3")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W333")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("--08-17")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("20100229")

    def testCopyFromStringTuple(self):
        """Tests the CopyFromStringTuple function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds()

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31", "546")
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.milliseconds, 546)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "9S")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "1000")
            )

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.429")

        time_elements_object = time_elements.TimeElementsInMilliseconds()

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.429+00:00")

    def testCopyToPosixTimestamp(self):
        """Tests the CopyToPosixTimestamp function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertEqual(posix_timestamp, 1281643591)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertIsNone(posix_timestamp)

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 429)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        expected_serializable_dict = {
            "__class_name__": "TimeElementsInMilliseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429),
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        time_elements_object = time_elements.TimeElementsInMilliseconds()
        expected_serializable_dict = {
            "__class_name__": "TimeElementsInMilliseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": None,
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        time_elements_object = time_elements.TimeElementsInMilliseconds(
            is_delta=True, time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        expected_serializable_dict = {
            "__class_name__": "TimeElementsInMilliseconds",
            "__type__": "DateTimeValues",
            "is_delta": True,
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429),
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        time_elements_object = time_elements.TimeElementsInMilliseconds()

        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        time_elements_object = time_elements.TimeElementsInMilliseconds()

        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429)
        )
        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        time_elements_object = time_elements.TimeElementsInMilliseconds()

        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))

    def testNewFromDeltaAndDate(self):
        """Tests the NewFromDeltaAndDate function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            is_delta=True, time_elements_tuple=(1, 0, 0, 20, 6, 31, 429)
        )
        time_elements_object.is_local_time = True
        time_elements_object.time_zone_hint = "Europe/Amsterdam"
        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertTrue(new_time_elements_object.is_local_time)
        self.assertEqual(new_time_elements_object.time_zone_hint, "Europe/Amsterdam")
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.month, 1)
        self.assertEqual(new_time_elements_object.day_of_month, 12)
        self.assertEqual(new_time_elements_object.milliseconds, 429)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

    def testNewFromDeltaAndYear(self):
        """Tests the NewFromDeltaAndYear function."""
        time_elements_object = time_elements.TimeElementsInMilliseconds(
            is_delta=True, time_elements_tuple=(1, 8, 12, 20, 6, 31, 429)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.milliseconds, 429)

        time_elements_object = time_elements.TimeElementsInMilliseconds(
            is_delta=True, time_elements_tuple=(1, 8, 12, 20, 6, 31, 429)
        )
        time_elements_object.fraction_of_second = None
        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNotNone(new_time_elements_object)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertIsNone(new_time_elements_object.milliseconds)

        serializable_dict = new_time_elements_object.CopyToSerializableDict()
        roundtrip_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=serializable_dict["time_elements_tuple"]
        )
        self.assertEqual(roundtrip_object.year, 2010)
        self.assertIsNone(roundtrip_object.milliseconds)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndYear(2009)


class TimeElementsInMicrosecondsTest(unittest.TestCase):
    """Tests for the time elements in microseconds."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNotNone(time_elements_object)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 546875)
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.microseconds, 546875)

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInMicroseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31)
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInMicroseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31, 1001)
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInMicroseconds(
                time_elements_tuple=(2010, 8, 12, 20, 6, 31, 1000000)
            )

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.429876"))

        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876), time_zone_offset=60
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429876"))

        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        time_elements_object.time_zone_offset = 60

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429876"))

        time_elements_object = time_elements.TimeElementsInMicroseconds()

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    # TODO: add tests for _CopyFromDateTimeValues

    def testCopyFromDatetime(self):
        """Tests the CopyFromDatetime function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds()

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(2010, 8, 12, 21, 6, 31, 546875)
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertTrue(time_elements_object.is_local_time)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        datetime_object = datetime.datetime(
            2010, 8, 12, 21, 6, 31, 546875, tzinfo=datetime.timezone.utc
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertFalse(time_elements_object.is_local_time)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (1601, 1, 2, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, -11644387200)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

    def testCopyFromStringISO8601(self):
        """Tests the CopyFromStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromStringISO8601("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.5")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 500000)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31,546875")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875-01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875+01:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.microseconds, 546875)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (2012, 3, 5, 20, 40, 0)
        time_elements_object.CopyFromStringISO8601("2012-03-05T20:40:00.0000000+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1330980000)
        self.assertEqual(time_elements_object.microseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        time_elements_object.CopyFromStringISO8601("2010-08-12T20:06+05:30")
        self.assertEqual(
            time_elements_object.CopyToDateTimeStringISO8601(),
            "2010-08-12T20:06:00.000000+05:30",
        )

        for time_string, expected_us, expected_tz, expected_iso in (
            (
                "2010-08-12T21:06:31.546+00:00",
                546000,
                0,
                "2010-08-12T21:06:31.546000+00:00",
            ),
            (
                "2024-03-01T04:46:23.123456+05:45",
                123456,
                345,
                "2024-03-01T04:46:23.123456+05:45",
            ),
            (
                "2000-02-29T12:34:56.000001+00:00",
                1,
                0,
                "2000-02-29T12:34:56.000001+00:00",
            ),
            (
                "9999-12-31T23:59:59.999999+00:00",
                999999,
                0,
                "9999-12-31T23:59:59.999999+00:00",
            ),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringISO8601(time_string)
                self.assertEqual(time_elements_object.microseconds, expected_us)
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)
                self.assertEqual(
                    time_elements_object.CopyToDateTimeStringISO8601(), expected_iso
                )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(None)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(
                "2010-08-12 21:06:31.546875+01:00"
            )

        # Valid ISO 8601 notations currently not supported.
        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33-3")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W333")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("--08-17")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("20100229")

    def testCopyFromStringTuple(self):
        """Tests the CopyFromStringTuple function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds()

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31", "546")
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.microseconds, 546)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "9S")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "1000000")
            )

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.429876")

        time_elements_object = time_elements.TimeElementsInMicroseconds()

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.429876+00:00")

    def testCopyToPosixTimestamp(self):
        """Tests the CopyToPosixTimestamp function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertEqual(posix_timestamp, 1281643591)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertIsNone(posix_timestamp)

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 429876)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        expected_serializable_dict = {
            "__class_name__": "TimeElementsInMicroseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876),
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        time_elements_object = time_elements.TimeElementsInMicroseconds()

        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        time_elements_object = time_elements.TimeElementsInMicroseconds()

        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )
        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        time_elements_object = time_elements.TimeElementsInMicroseconds()

        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))

    def testNewFromDeltaAndDate(self):
        """Tests the NewFromDeltaAndDate function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            is_delta=True, time_elements_tuple=(1, 0, 0, 20, 6, 31, 429876)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.month, 1)
        self.assertEqual(new_time_elements_object.day_of_month, 12)
        self.assertEqual(new_time_elements_object.microseconds, 429876)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

    def testNewFromDeltaAndYear(self):
        """Tests the NewFromDeltaAndYear function."""
        time_elements_object = time_elements.TimeElementsInMicroseconds(
            is_delta=True, time_elements_tuple=(1, 8, 12, 20, 6, 31, 429876)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.microseconds, 429876)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndYear(2009)


class TimeElementsInNanosecondsTest(unittest.TestCase):
    """Tests for the time elements in nanoseconds."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        time_elements_object = time_elements.TimeElements()
        self.assertIsNotNone(time_elements_object)

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 546875218)
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.nanoseconds, 546875218)

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInNanoseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31)
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInNanoseconds(
                time_elements_tuple=(2010, 13, 12, 20, 6, 31, 1001)
            )

        with self.assertRaises(ValueError):
            time_elements.TimeElementsInNanoseconds(
                time_elements_tuple=(2010, 8, 12, 20, 6, 31, 1000000000)
            )

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.429876301"))

        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301), time_zone_offset=60
        )
        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429876301"))

        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        time_elements_object.time_zone_offset = 60

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.429876301"))

        time_elements_object = time_elements.TimeElementsInNanoseconds()

        normalized_timestamp = time_elements_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    # TODO: add tests for _CopyFromDateTimeValues

    def testCopyFromDatetime(self):
        """Tests the CopyFromDatetime function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds()

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        # Note that datetime has microsecond precision.
        datetime_object = datetime.datetime(2010, 8, 12, 21, 6, 31, 546875)
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.nanoseconds, 546875000)
        self.assertTrue(time_elements_object.is_local_time)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        expected_number_of_seconds = 1281647191

        # Note that datetime has microsecond precision.
        datetime_object = datetime.datetime(
            2010, 8, 12, 21, 6, 31, 546875, tzinfo=datetime.timezone.utc
        )
        time_elements_object.CopyFromDatetime(datetime_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(
            time_elements_object._number_of_seconds, expected_number_of_seconds
        )
        self.assertEqual(time_elements_object.nanoseconds, 546875000)
        self.assertFalse(time_elements_object.is_local_time)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875218")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString(
            "2010-08-12 21:06:31.546875218-01:00"
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromDateTimeString(
            "2010-08-12 21:06:31.546875218+01:00"
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (1601, 1, 2, 0, 0, 0)
        time_elements_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, -11644387200)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

    def testCopyFromStringISO8601(self):
        """Tests the CopyFromStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds()

        expected_time_elements_tuple = (2010, 8, 12, 0, 0, 0)
        time_elements_object.CopyFromStringISO8601("2010-08-12")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281571200)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.5")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 500000000)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31.546875218")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601("2010-08-12T21:06:31,546875218")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertIsNone(time_elements_object._time_zone_offset)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601(
            "2010-08-12T21:06:31.546875218-01:00"
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertEqual(time_elements_object._time_zone_offset, -60)

        expected_time_elements_tuple = (2010, 8, 12, 21, 6, 31)
        time_elements_object.CopyFromStringISO8601(
            "2010-08-12T21:06:31.546875218+01:00"
        )
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1281647191)
        self.assertEqual(time_elements_object.nanoseconds, 546875218)
        self.assertEqual(time_elements_object._time_zone_offset, 60)

        expected_time_elements_tuple = (2012, 3, 5, 20, 40, 0)
        time_elements_object.CopyFromStringISO8601("2012-03-05T20:40:00.0000000+00:00")
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object._number_of_seconds, 1330980000)
        self.assertEqual(time_elements_object.nanoseconds, 0)
        self.assertEqual(time_elements_object._time_zone_offset, 0)

        time_elements_object.CopyFromStringISO8601("2010-08-12T20:06+05:30")
        self.assertEqual(
            time_elements_object.CopyToDateTimeStringISO8601(),
            "2010-08-12T20:06:00.000000000+05:30",
        )

        for time_string, expected_ns, expected_tz, expected_iso in (
            (
                "2010-08-12T21:06:31.546+00:00",
                546000000,
                0,
                "2010-08-12T21:06:31.546000000+00:00",
            ),
            (
                "2024-03-01T04:46:23.123456+05:45",
                123456000,
                345,
                "2024-03-01T04:46:23.123456000+05:45",
            ),
            (
                "2000-02-29T12:34:56.000001+00:00",
                1000,
                0,
                "2000-02-29T12:34:56.000001000+00:00",
            ),
            (
                "9999-12-31T23:59:59.999999+00:00",
                999999000,
                0,
                "9999-12-31T23:59:59.999999000+00:00",
            ),
        ):
            with self.subTest(time_string=time_string):
                time_elements_object.CopyFromStringISO8601(time_string)
                self.assertEqual(time_elements_object.nanoseconds, expected_ns)
                self.assertEqual(time_elements_object._time_zone_offset, expected_tz)
                self.assertEqual(
                    time_elements_object.CopyToDateTimeStringISO8601(), expected_iso
                )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(None)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601(
                "2010-08-12 21:06:31.546875218+01:00"
            )

        # Valid ISO 8601 notations currently not supported.
        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W33")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-W33-3")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016W333")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("--08-17")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016-230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("2016230")

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringISO8601("20100229")

    def testCopyFromStringTuple(self):
        """Tests the CopyFromStringTuple function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds()

        expected_time_elements_tuple = (2010, 8, 12, 20, 6, 31)
        time_elements_object.CopyFromStringTuple(
            time_elements_tuple=("2010", "8", "12", "20", "6", "31", "546")
        )
        self.assertIsNotNone(time_elements_object)
        self.assertEqual(
            time_elements_object._time_elements_tuple, expected_time_elements_tuple
        )
        self.assertEqual(time_elements_object.nanoseconds, 546)

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "9S")
            )

        with self.assertRaises(ValueError):
            time_elements_object.CopyFromStringTuple(
                time_elements_tuple=("2010", "8", "12", "20", "6", "31", "1000000000")
            )

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.429876301")

        time_elements_object = time_elements.TimeElementsInNanoseconds()

        date_time_string = time_elements_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        date_time_string = time_elements_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.429876301+00:00")

    def testCopyToPosixTimestamp(self):
        """Tests the CopyToPosixTimestamp function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertEqual(posix_timestamp, 1281643591)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp = time_elements_object.CopyToPosixTimestamp()
        self.assertIsNone(posix_timestamp)

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 429876301)

        time_elements_object = time_elements.TimeElements()

        posix_timestamp, fraction_of_second = (
            time_elements_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        expected_serializable_dict = {
            "__class_name__": "TimeElementsInNanoseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876301),
        }
        serializable_dict = time_elements_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        time_elements_object = time_elements.TimeElementsInNanoseconds()

        date_tuple = time_elements_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))
        self.assertIsNone(time_elements_object.nanoseconds)
        self.assertIsNone(time_elements.TimeElementsInMilliseconds().milliseconds)
        self.assertIsNone(time_elements.TimeElementsInMicroseconds().microseconds)

        time_elements_object.CopyFromStringISO8601("2020-01-01T12:00:00." + "9" * 29)
        self.assertEqual(time_elements_object.nanoseconds, 999999999)

        ms_object = time_elements.TimeElementsInMilliseconds()
        ms_object.CopyFromStringTuple(
            ("2021", "01", "01", "12", "00", "00", "123", "extra")
        )
        self.assertEqual(ms_object.milliseconds, 123)

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        time_elements_object = time_elements.TimeElementsInNanoseconds()

        date_with_time_of_day_tuple = time_elements_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876301)
        )
        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        time_elements_object = time_elements.TimeElementsInNanoseconds()

        time_of_day_tuple = time_elements_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))

    def testNewFromDeltaAndDate(self):
        """Tests the NewFromDeltaAndDate function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            is_delta=True, time_elements_tuple=(1, 0, 0, 20, 6, 31, 429876301)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.month, 1)
        self.assertEqual(new_time_elements_object.day_of_month, 12)
        self.assertEqual(new_time_elements_object.nanoseconds, 429876301)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndDate(2009, 1, 12)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndDate(2009, 1, 12)

    def testNewFromDeltaAndYear(self):
        """Tests the NewFromDeltaAndYear function."""
        time_elements_object = time_elements.TimeElementsInNanoseconds(
            is_delta=True, time_elements_tuple=(1, 8, 12, 20, 6, 31, 429876301)
        )
        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNotNone(new_time_elements_object)
        self.assertFalse(new_time_elements_object.is_delta)
        self.assertEqual(new_time_elements_object.year, 2010)
        self.assertEqual(new_time_elements_object.nanoseconds, 429876301)

        time_elements_object = time_elements.TimeElements(is_delta=True)

        new_time_elements_object = time_elements_object.NewFromDeltaAndYear(2009)
        self.assertIsNone(new_time_elements_object)

        time_elements_object = time_elements.TimeElements(is_delta=False)

        with self.assertRaises(ValueError):
            time_elements_object.NewFromDeltaAndYear(2009)


if __name__ == "__main__":
    unittest.main()
