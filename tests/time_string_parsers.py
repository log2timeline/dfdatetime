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
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56+0200"),
            (12, 34, 56, None, 120),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("123456-0530"),
            (12, 34, 56, None, -330),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56-0045"),
            (12, 34, 56, None, -45),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56+02"),
            (12, 34, 56, None, 120),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12-05"),
            (12, None, None, None, -300),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12.5+02"),
            (12, 30, 0, 0, 120),
        )
        self.assertEqual(
            time_string_parsers.ParseTimeStringISO8601("12:34:56.5+0545"),
            (12, 34, 56, 500000000, 345),
        )

        for invalid_value in (
            "1",
            "24:00:00",
            "12:60:00",
            "12:00:60",
            "12:34:56.abc",
            "12:3045",
            "1230:45",
            "12:34:56+1",
            "12:34:56+010",
            "12:34:56+15",
            "12:34:56+1500",
            "12:34:56+0160",
            "12:34:56+01:0",
            "12:34:56+01000",
            "12:34:56+01Z",
            "12:34:56+",
            "12:34:56-",
            "12:34:56.5+",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseTimeStringISO8601(invalid_value)

    def testParseDateTimeStringCtime(self):
        """Tests the ParseDateTimeStringCtime function."""
        expected_date_dict = {
            "year": 1994,
            "month": 11,
            "day_of_month": 15,
            "hours": 8,
            "minutes": 12,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Tue Nov 15 08:12:31 1994"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1994,
            "month": 11,
            "day_of_month": 5,
            "hours": 8,
            "minutes": 12,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Sat Nov  5 08:12:31 1994"
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Sat Nov 05 08:12:31 1994"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1969,
            "month": 7,
            "day_of_month": 20,
            "hours": 20,
            "minutes": 17,
            "seconds": 40,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Sun Jul 20 20:17:40 1969"
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 2000,
            "month": 2,
            "day_of_month": 29,
            "hours": 0,
            "minutes": 0,
            "seconds": 0,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Tue Feb 29 00:00:00 2000"
        )
        self.assertEqual(date_dict, expected_date_dict)

        # Test with dates in every month, including non-leap century years.
        for time_string, expected_date_tuple in (
            ("Mon Jan  3 00:00:00 1994", (1994, 1, 3)),
            ("Tue Feb 14 00:00:00 1995", (1995, 2, 14)),
            ("Thu Mar  1 00:00:00 1900", (1900, 3, 1)),
            ("Wed Apr 30 00:00:00 1997", (1997, 4, 30)),
            ("Fri May  1 00:00:00 1998", (1998, 5, 1)),
            ("Wed Jun  9 00:00:00 1999", (1999, 6, 9)),
            ("Wed Jul  4 00:00:00 2001", (2001, 7, 4)),
            ("Sat Aug 31 00:00:00 2002", (2002, 8, 31)),
            ("Wed Sep  1 00:00:00 2100", (2100, 9, 1)),
            ("Sun Oct 10 00:00:00 2004", (2004, 10, 10)),
            ("Tue Nov 15 00:00:00 1994", (1994, 11, 15)),
            ("Fri Dec 31 00:00:00 1999", (1999, 12, 31)),
        ):
            date_dict = time_string_parsers.ParseDateTimeStringCtime(time_string)
            date_tuple = (
                date_dict["year"],
                date_dict["month"],
                date_dict["day_of_month"],
            )
            self.assertEqual(date_tuple, expected_date_tuple)

        for invalid_value in (
            None,
            " Nov 15 08:12:31 1994",
            "Nov 15 08:12:31 1994",
            "Tue Nov-15 08:12:31 1994",
            "Tue Nov 15 08:60:31 1994",
            "Tue Nov 15 08:12:60 1994",
            "Tue Nov 15 08:12:31 1994\n",
            "Sat Nov 5 08:12:31 1994",
            "Tue, Nov 15 08:12:31 94",
            "XXX Nov 15 08:12:31 1994",
            "Wed Nov 15 08:12:31 1994",
            "Tue XXX 15 08:12:31 1994",
            "Tue Nov XX 08:12:31 1994",
            "Tue Nov 00 08:12:31 1994",
            "Tue Nov 15 XX:XX:XX 1994",
            "Tue Nov 15 08.12.31 1994",
            "Tue Nov 15 24:12:31 1994",
            "Tue Nov 15 08:12:31 XXXX",
            "Thu Feb 29 00:00:00 2001",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseDateTimeStringCtime(invalid_value)

        # Test with the default (US English) weekday names passed explicitly.
        expected_date_dict = {
            "year": 1994,
            "month": 11,
            "day_of_month": 15,
            "hours": 8,
            "minutes": 12,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Tue Nov 15 08:12:31 1994", weekdays=None
        )
        self.assertEqual(date_dict, expected_date_dict)

        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Tue Nov 15 08:12:31 1994",
            weekdays=["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        )
        self.assertEqual(date_dict, expected_date_dict)

        # Test with localized (German) weekday names.
        german_weekdays = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"]

        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Di Nov 15 08:12:31 1994", weekdays=german_weekdays
        )
        self.assertEqual(date_dict, expected_date_dict)

        expected_date_dict = {
            "year": 1994,
            "month": 11,
            "day_of_month": 5,
            "hours": 8,
            "minutes": 12,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Sa Nov  5 08:12:31 1994", weekdays=german_weekdays
        )
        self.assertEqual(date_dict, expected_date_dict)

        for invalid_value in (
            "Tue Nov 15 08:12:31 1994",
            "Mi Nov 15 08:12:31 1994",
            "Di Nov 15 08:12:31 1994\n",
            "Di Nov 5 08:12:31 1994",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseDateTimeStringCtime(
                    invalid_value, weekdays=german_weekdays
                )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringCtime(
                "Di Nov 15 08:12:31 1994", weekdays=german_weekdays[:6]
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringCtime("Di Nov 15 08:12:31 1994")

        # Test with localized (Welsh) weekday names that contain a space.
        welsh_weekdays = [
            "Dydd Sul",
            "Dydd Llun",
            "Dydd Mawrth",
            "Dydd Mercher",
            "Dydd Iau",
            "Dydd Gwener",
            "Dydd Sadwrn",
        ]

        expected_date_dict = {
            "year": 1994,
            "month": 11,
            "day_of_month": 15,
            "hours": 8,
            "minutes": 12,
            "seconds": 31,
        }
        date_dict = time_string_parsers.ParseDateTimeStringCtime(
            "Dydd Mawrth Nov 15 08:12:31 1994", weekdays=welsh_weekdays
        )
        self.assertEqual(date_dict, expected_date_dict)

        for invalid_value in (
            "Mawrth Nov 15 08:12:31 1994",
            "Dydd Mercher Nov 15 08:12:31 1994",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseDateTimeStringCtime(
                    invalid_value, weekdays=welsh_weekdays
                )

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
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "2000-02-29T12:34:56.000001+00:00", _ParseDate
            ),
            {
                "year": 2000,
                "month": 2,
                "day_of_month": 29,
                "hours": 12,
                "minutes": 34,
                "seconds": 56,
                "nanoseconds": 1000,
                "time_zone_offset": 0,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "2020-06-15T14-05:00", _ParseDate
            ),
            {
                "year": 2020,
                "month": 6,
                "day_of_month": 15,
                "hours": 14,
                "time_zone_offset": -300,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "2020-06-15T12:00:00-00:45", _ParseDate
            ),
            {
                "year": 2020,
                "month": 6,
                "day_of_month": 15,
                "hours": 12,
                "minutes": 0,
                "seconds": 0,
                "time_zone_offset": -45,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601("20100812", _ParseDate),
            {"year": 2010, "month": 8, "day_of_month": 12},
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "20100812T200631Z", _ParseDate
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "time_zone_offset": 0,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "20100812T200631.5-0530", _ParseDate
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "minutes": 6,
                "seconds": 31,
                "nanoseconds": 500000000,
                "time_zone_offset": -330,
            },
        )
        self.assertEqual(
            time_string_parsers.ParseDateTimeStringISO8601(
                "20100812T20+02", _ParseDate
            ),
            {
                "year": 2010,
                "month": 8,
                "day_of_month": 12,
                "hours": 20,
                "time_zone_offset": 120,
            },
        )

        for invalid_value in (
            "",
            "2010-08-12 20:06:31",
            "2010-08-12T",
            "20100812 200631",
            "20100812T",
            "2010081",
            "201008123",
            "201008ab",
            "2016230",
            "2016W33",
            "2016W333",
        ):
            with self.assertRaises(ValueError):
                time_string_parsers.ParseDateTimeStringISO8601(
                    invalid_value, _ParseDate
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

        # Military and UT zones, sub-hour offsets, and optional weekday/seconds.
        for time_string, year_digits, expected_tz in (
            ("01 Jan 80 00:00 UT", 2, 0),
            ("Tue, 10 May 88 10:20:30 Z", 2, 0),
            ("Tue, 10 May 88 09:20:30 A", 2, -60),
            ("Mon, 09 May 88 22:20:30 M", 2, -720),
            ("Tue, 10 May 88 11:20:30 N", 2, 60),
            ("Tue, 10 May 88 22:20:30 Y", 2, 720),
            ("Mon, 15 Jun 92 12:00:00 -0045", 2, -45),
            ("Wed, 5 Jan 2000 08:09:10 GMT", 4, 0),
            ("25 Dec 2015 18:00:00 +0100", 4, 60),
            ("Sun, 01 Apr 2018 12:34 GMT", 4, 0),
            ("Fri, 01 Mar 2024 04:46:23 +0545", 4, 345),
            ("Wed, 01 Jan 2025 00:00:00 +1400", 4, 840),
            ("Tue, 31 Dec 2024 23:59:59 -1200", 4, -720),
        ):
            with self.subTest(time_string=time_string):
                date_dict = time_string_parsers.ParseDateTimeStringRFC822Or1123(
                    time_string, year_digits
                )
                self.assertEqual(date_dict["time_zone_offset"], expected_tz)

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

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "001 Jun 1982 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "00 Jun 1982 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "20 Jun 82 11:57:09 GMT", 4
            )

        with self.assertRaises(ValueError):
            time_string_parsers.ParseDateTimeStringRFC822Or1123(
                "20 Jun 1982 11:57:09 GMT", 2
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

        # RFC 2822 section 4.3 obsolete 2-digit/3-digit year rules and folding
        # whitespace.
        for time_string, expected_year, expected_tz in (
            ("Sun, 01 Jan 50 00:00:00 +0000", 1950, 0),
            ("Wed, 31 Dec 69 23:59:59 +0000", 1969, 0),
            ("Fri, 31 Dec 99 23:59:59 +0000", 1999, 0),
            ("Sat, 01 Jan 00 00:00:00 +0000", 2000, 0),
            ("Sat, 01 Jan 100 00:00:00 +0000", 2000, 0),
            ("Fri, 31 Dec 49 23:59:59 +0000", 2049, 0),
            ("Thu,  12\tAug   2010\t 21:06:31  +0000", 2010, 0),
            ("Mon, 15 Jun 2020 12:00:00 -0045", 2020, -45),
            ("Mon, 15 Jun 2020 12:00:00 +0030", 2020, 30),
        ):
            with self.subTest(time_string=time_string):
                date_dict = time_string_parsers.ParseDateTimeStringRFC2822(time_string)
                self.assertEqual(date_dict["year"], expected_year)
                self.assertEqual(date_dict["time_zone_offset"], expected_tz)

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
