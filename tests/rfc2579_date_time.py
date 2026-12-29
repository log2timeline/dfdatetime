#!/usr/bin/env python3
"""Tests for the RFC2579 date-time implementation."""

import decimal
import unittest

from dfdatetime import rfc2579_date_time


class RFC2579DateTimeInvalidYear(rfc2579_date_time.RFC2579DateTime):
    """RFC2579 date-time for testing invalid year."""

    def _CopyDateTimeFromString(self, time_string):
        """Copies a date and time from a string.

        Args:
          time_string (str): date and time value formatted as:
              YYYY-MM-DD hh:mm:ss.######[+-]##:##

              Where # are numeric digits ranging from 0 to 9 and the seconds
              fraction can be 1 to 9 digits. The time of day, seconds
              fraction and time zone offset are optional. The default time zone
              is UTC.

        Returns:
          dict[str, int]: date and time values, such as year, month, day of month,
              hours, minutes, seconds, microseconds.

        Raises:
          ValueError: if the time string is invalid or not supported.
        """
        return {
            "year": 70000,
            "month": 1,
            "day_of_month": 2,
            "hours": 0,
            "minutes": 0,
            "seconds": 0,
        }


class RFC2579DateTimeTest(unittest.TestCase):
    """Tests for the RFC2579 date-time."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()
        self.assertIsNotNone(rfc2579_date_time_object)

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 0)
        )
        self.assertIsNotNone(rfc2579_date_time_object)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 20)
        self.assertEqual(rfc2579_date_time_object.minutes, 6)
        self.assertEqual(rfc2579_date_time_object.seconds, 31)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 6)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, 120)

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "-", 2, 0)
        )
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, -120)

        # Years >= 10000 up to 65536 are valid RFC 2579 values.
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(10000, 1, 1, 0, 0, 0, 0, "+", 0, 0)
        )
        self.assertEqual(
            rfc2579_date_time_object.CopyToDateTimeString(),
            "10000-01-01 00:00:00.0+00:00",
        )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(65537, 8, 12, 20, 6, 31, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 13, 12, 20, 6, 31, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 32, 20, 6, 31, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 24, 6, 31, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 61, 31, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 61, 6, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 11, "+", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "#", 2, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 14, 0)
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time.RFC2579DateTime(
                rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 60)
            )

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        normalized_timestamp = rfc2579_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.6"))
        self.assertEqual(
            rfc2579_date_time_object._GetNormalizedTimestamp(),
            decimal.Decimal("1281643591.6"),
        )

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 1, 0)
        )
        normalized_timestamp = rfc2579_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.6"))

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        rfc2579_date_time_object.time_zone_offset = 60

        normalized_timestamp = rfc2579_date_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.6"))

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.time_zone_offset = 840

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.time_zone_offset = -840

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        normalized_timestamp = rfc2579_date_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281571200)
        self.assertIsNone(rfc2579_date_time_object._time_zone_offset)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 0)
        self.assertEqual(rfc2579_date_time_object.minutes, 0)
        self.assertEqual(rfc2579_date_time_object.seconds, 0)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 0)

        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281647191)
        self.assertIsNone(rfc2579_date_time_object._time_zone_offset)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 21)
        self.assertEqual(rfc2579_date_time_object.minutes, 6)
        self.assertEqual(rfc2579_date_time_object.seconds, 31)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 0)

        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281647191)
        self.assertIsNone(rfc2579_date_time_object._time_zone_offset)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 21)
        self.assertEqual(rfc2579_date_time_object.minutes, 6)
        self.assertEqual(rfc2579_date_time_object.seconds, 31)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 5)

        rfc2579_date_time_object.CopyFromDateTimeString(
            "2010-08-12 21:06:31.546875-01:00"
        )
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281647191)
        self.assertEqual(rfc2579_date_time_object._time_zone_offset, -60)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 21)
        self.assertEqual(rfc2579_date_time_object.minutes, 6)
        self.assertEqual(rfc2579_date_time_object.seconds, 31)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 5)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, -60)

        rfc2579_date_time_object.CopyFromDateTimeString(
            "2010-08-12 21:06:31.546875+01:00"
        )
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281647191)
        self.assertEqual(rfc2579_date_time_object._time_zone_offset, 60)
        self.assertEqual(rfc2579_date_time_object.year, 2010)
        self.assertEqual(rfc2579_date_time_object.month, 8)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 12)
        self.assertEqual(rfc2579_date_time_object.hours, 21)
        self.assertEqual(rfc2579_date_time_object.minutes, 6)
        self.assertEqual(rfc2579_date_time_object.seconds, 31)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 5)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, 60)

        rfc2579_date_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, -11644387200)
        self.assertIsNone(rfc2579_date_time_object._time_zone_offset)
        self.assertEqual(rfc2579_date_time_object.year, 1601)
        self.assertEqual(rfc2579_date_time_object.month, 1)
        self.assertEqual(rfc2579_date_time_object.day_of_month, 2)
        self.assertEqual(rfc2579_date_time_object.hours, 0)
        self.assertEqual(rfc2579_date_time_object.minutes, 0)
        self.assertEqual(rfc2579_date_time_object.seconds, 0)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 0)

        # One-digit deciseconds output from CopyToDateTimeString round-trips.
        source_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 0)
        )
        rfc2579_date_time_object.CopyFromDateTimeString(
            source_object.CopyToDateTimeString()
        )
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281643591)
        self.assertEqual(rfc2579_date_time_object._time_zone_offset, 120)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 6)
        self.assertEqual(
            rfc2579_date_time_object.CopyToDateTimeString(),
            "2010-08-12 20:06:31.6+02:00",
        )

        # One-digit deciseconds with explicit time zone offset.
        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 20:06:31.6-05:30")
        self.assertEqual(rfc2579_date_time_object._number_of_seconds, 1281643591)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 6)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, -330)
        self.assertEqual(
            rfc2579_date_time_object.CopyToDateTimeString(),
            "2010-08-12 20:06:31.6-05:30",
        )

        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 20:06:31.6+02:00")
        self.assertEqual(rfc2579_date_time_object.deciseconds, 6)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, 120)

        # 5-digit RFC 2579 years (10000-65536) round-trip cleanly.
        rfc2579_date_time_object.CopyFromDateTimeString("10000-01-01 00:00:00.0")
        self.assertEqual(rfc2579_date_time_object.year, 10000)
        self.assertEqual(
            rfc2579_date_time_object.CopyToDateTimeString(), "10000-01-01 00:00:00.0"
        )

        rfc2579_date_time_object.CopyFromDateTimeString("65536-12-31 23:59:59.9+02:00")
        self.assertEqual(rfc2579_date_time_object.year, 65536)
        self.assertEqual(rfc2579_date_time_object.deciseconds, 9)
        self.assertEqual(rfc2579_date_time_object.time_zone_offset, 120)
        self.assertEqual(
            rfc2579_date_time_object.CopyToDateTimeString(),
            "65536-12-31 23:59:59.9+02:00",
        )

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString("65537-01-01 00:00:00.0")

        rfc2579_date_time_object = RFC2579DateTimeInvalidYear()

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString("9999-01-02 00:00:00")

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()
        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString("2020-01-01 12:00:00+14:00")

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString(None)

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString("")

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString(
                "2010-08-12 20:06:31.0123456789"
            )

        with self.assertRaises(ValueError):
            rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 20:06:31.6+")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        date_time_string = rfc2579_date_time_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.6+00:00")

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "-", 5, 30)
        )
        date_time_string = rfc2579_date_time_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2010-08-12 20:06:31.6-05:30")

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        date_time_string = rfc2579_date_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        for rfc2579_tuple, expected_iso8601_string in (
            ((0, 1, 1, 0, 0, 0, 0, "+", 0, 0), "0000-01-01T00:00:00.0+00:00"),
            ((1900, 3, 1, 0, 0, 0, 0, "+", 0, 0), "1900-03-01T00:00:00.0+00:00"),
            ((2000, 2, 29, 12, 34, 56, 0, "+", 0, 0), "2000-02-29T12:34:56.0+00:00"),
            ((2010, 8, 12, 20, 6, 31, 6, "+", 0, 0), "2010-08-12T20:06:31.6+00:00"),
            ((2010, 8, 12, 20, 6, 31, 0, "+", 2, 0), "2010-08-12T20:06:31.0+02:00"),
            ((2010, 8, 12, 20, 6, 31, 0, "-", 5, 30), "2010-08-12T20:06:31.0-05:30"),
            ((2020, 6, 15, 11, 15, 0, 0, "-", 0, 45), "2020-06-15T11:15:00.0-00:45"),
            ((2024, 3, 1, 4, 46, 23, 0, "+", 5, 45), "2024-03-01T04:46:23.0+05:45"),
            ((2025, 1, 1, 1, 30, 0, 0, "+", 2, 0), "2025-01-01T01:30:00.0+02:00"),
            ((2024, 12, 31, 22, 30, 0, 0, "-", 2, 0), "2024-12-31T22:30:00.0-02:00"),
            ((2024, 6, 15, 23, 59, 0, 0, "+", 13, 59), "2024-06-15T23:59:00.0+13:59"),
            ((2024, 6, 14, 20, 1, 0, 0, "-", 13, 59), "2024-06-14T20:01:00.0-13:59"),
            ((2038, 1, 19, 3, 14, 7, 0, "+", 0, 0), "2038-01-19T03:14:07.0+00:00"),
            ((2100, 3, 1, 0, 0, 0, 0, "+", 0, 0), "2100-03-01T00:00:00.0+00:00"),
            ((10000, 1, 1, 0, 0, 0, 0, "+", 0, 0), "10000-01-01T00:00:00.0+00:00"),
        ):
            with self.subTest(rfc2579_tuple=rfc2579_tuple):
                rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
                    rfc2579_date_time_tuple=rfc2579_tuple
                )
                self.assertEqual(
                    rfc2579_date_time_object.CopyToDateTimeStringISO8601(),
                    expected_iso8601_string,
                )

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        expected_serializable_dict = {
            "__class_name__": "RFC2579DateTime",
            "__type__": "DateTimeValues",
            "rfc2579_date_time_tuple": (2010, 8, 12, 20, 6, 31, 6, "+", 0, 0),
        }
        serializable_dict = rfc2579_date_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        for offset in (("-", 5, 30), ("-", 0, 45), ("-", 13, 15), ("+", 5, 45)):
            with self.subTest(offset=offset):
                values = (2010, 8, 12, 20, 6, 31, 6, *offset)
                date_time = rfc2579_date_time.RFC2579DateTime(
                    rfc2579_date_time_tuple=values
                )
                result = date_time.CopyToSerializableDict()
                self.assertEqual(result["rfc2579_date_time_tuple"], values)

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()
        rfc2579_date_time_object.CopyFromDateTimeString("2010-08-12 20:06:31.600")
        serializable_dict = rfc2579_date_time_object.CopyToSerializableDict()
        self.assertEqual(
            serializable_dict["rfc2579_date_time_tuple"],
            (2010, 8, 12, 20, 6, 31, 6, "+", 0, 0),
        )

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()
        rfc2579_date_time_object.time_zone_offset = 60
        serializable_dict = rfc2579_date_time_object.CopyToSerializableDict()
        self.assertIsNone(serializable_dict["rfc2579_date_time_tuple"])
        self.assertEqual(serializable_dict["time_zone_offset"], 60)

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()
        serializable_dict = rfc2579_date_time_object.CopyToSerializableDict()
        self.assertIsNone(serializable_dict["rfc2579_date_time_tuple"])
        roundtrip_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=serializable_dict["rfc2579_date_time_tuple"]
        )
        self.assertEqual(roundtrip_object, rfc2579_date_time_object)

    def testGetDate(self):
        """Tests the GetDate function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        date_tuple = rfc2579_date_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        date_tuple = rfc2579_date_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        date_with_time_of_day_tuple = rfc2579_date_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        date_with_time_of_day_tuple = rfc2579_date_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 0, 0)
        )
        time_of_day_tuple = rfc2579_date_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime()

        time_of_day_tuple = rfc2579_date_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
