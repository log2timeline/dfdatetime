#!/usr/bin/env python3
"""Tests for the ISO 8601 and RFC 822/1123/2822 date and time string parsers."""

import unittest

from dfdatetime import time_string_parsers


class TimeStringParsersTest(unittest.TestCase):
    """Tests for the date and time string parser helper functions."""

    def testParseDigits(self):
        """Tests the ParseDigits function."""
        self.assertEqual(time_string_parsers.ParseDigits("0", "error"), 0)
        self.assertEqual(time_string_parsers.ParseDigits("2010", "error"), 2010)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDigits("", "error")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDigits("12a", "error")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDigits("-1", "error")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDigits("\u0661\u0662", "error")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDigits(None, "error")

    def testParseTimeZoneOffset(self):
        """Tests the ParseTimeZoneOffset function."""
        self.assertEqual(time_string_parsers.ParseTimeZoneOffset("+00:00"), 0)
        self.assertEqual(time_string_parsers.ParseTimeZoneOffset("-00:00"), 0)
        self.assertEqual(time_string_parsers.ParseTimeZoneOffset("+02:30"), 150)
        self.assertEqual(time_string_parsers.ParseTimeZoneOffset("-03:30"), -210)
        self.assertEqual(time_string_parsers.ParseTimeZoneOffset("+14:00"), 840)

        for invalid_value in ("+02:0", "+15:00", "+02:60", "02:00", "+02-00", ""):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseTimeZoneOffset(invalid_value)

    def testParseTimeStringISO8601(self):
        """Tests the ParseTimeStringISO8601 function."""
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56Z"),
            (12, 34, 56, None, 0),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56.123456+02:00"),
            (12, 34, 56, 123456000, 120),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12,5"),
            (12, 30, 0, 0, None),
        )

        for invalid_value in (
            "1",
            "24:00:00",
            "12:60:00",
            "12:00:60",
            "12:34:56.abc",
            "12:3045",
            "1230:45",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseTimeStringISO8601(invalid_value)

    def testParseDateTimeStringISO8601(self):
        """Tests the ParseDateTimeStringISO8601 function."""

        def _ParseDate(date_string):
            return (
                int(date_string[0:4], 10),
                int(date_string[5:7], 10),
                int(date_string[8:10], 10),
            )

        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601("2010-08-12", _ParseDate),
            {"year": 2010, "month": 8, "day_of_month": 12},
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "2010-08-12T20:06:31.5-03:30", _ParseDate
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "nanoseconds": 500000000,
                "time_zone_offset": -210,
            },
        )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringISO8601("", _ParseDate)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringISO8601(
                "2010-08-12 20:06:31", _ParseDate
            )

    def testParseTimeStringRFC(self):
        """Tests the ParseTimeStringRFC function."""
        self.assertEqual(
            time_string_parsers.ParseTimeStringRFC("20:06:31", "GMT"),
            (20, 6, 31, 0),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringRFC("20:06", "-0530"),
            (20, 6, None, -330),
        )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("20:0", "GMT")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("20:06:31", "BOGUS")

        with self.assertRaises(ValueError):
            time_string_parsers.ParseTimeStringRFC("20:06:31", "+1500")

    def testParseDateTimeStringRFC822Or1123(self):
        """Tests the ParseDateTimeStringRFC822Or1123 function."""
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Thu, 12 Aug 10 20:06:31 GMT", 2
            ),
            {
                "year": 1910,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "time_zone_offset": 0,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Thu, 12 Aug 2010 20:06:31 +0200", 4
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "time_zone_offset": 120,
            },
        )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123("", 4)

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "Bad, 12 Aug 2010 20:06:31 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "30 Feb 2020 20:06:31 GMT", 4
            )

    def testParseDateTimeStringRFC2822(self):
        """Tests the ParseDateTimeStringRFC2822 function."""
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringRFC2822(
                "Thu, 12 Aug 2010 20:06:31 +0200 (CEST)"
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "time_zone_offset": 120,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringRFC2822("12 Aug 10 20:06 GMT"),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "time_zone_offset": 0,
            },
        )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC2822("")

        for invalid_value in (
            "12 Aug 2010 20:06:31 GMT )",
            "12 Aug 2010 20:06:31 +0000 (a) (b)",
            "12 Aug 2010 20:06:31 +0000 ((a))",
            "12 Aug 2010 20:06:31 +0000 (UTC) junk)",
            "30 Feb 2020 20:06:31 +0000",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseDateTimeStringRFC2822(invalid_value)


if __name__ == "__main__":
    unittest.main()
