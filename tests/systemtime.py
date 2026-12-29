#!/usr/bin/env python3
"""Tests for the SYSTEMTIME structure implementation."""

import decimal
import unittest

from dfdatetime import systemtime


class SystemtimeTest(unittest.TestCase):
    """Tests for the SYSTEMTIME structure."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        systemtime_object = systemtime.Systemtime()
        self.assertIsNotNone(systemtime_object)

        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        self.assertIsNotNone(systemtime_object)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 20)
        self.assertEqual(systemtime_object.minutes, 6)
        self.assertEqual(systemtime_object.seconds, 31)
        self.assertEqual(systemtime_object.milliseconds, 142)

        # Years >= 10000 up to 30827 are valid SYSTEMTIME values.
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(10000, 1, 6, 1, 0, 0, 0, 0)
        )
        self.assertEqual(
            systemtime_object.CopyToDateTimeString(), "10000-01-01 00:00:00.000"
        )
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(30827, 12, 5, 31, 23, 59, 59, 999)
        )
        self.assertEqual(
            systemtime_object.CopyToDateTimeString(), "30827-12-31 23:59:59.999"
        )

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 12, 20, 6, 31))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(1500, 8, 4, 12, 20, 6, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 13, 4, 12, 20, 6, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 7, 12, 20, 6, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 32, 20, 6, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 12, 24, 6, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 12, 20, 61, 31, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 12, 20, 6, 61, 142))

        with self.assertRaises(ValueError):
            systemtime.Systemtime(system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 1001))

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        normalized_timestamp = systemtime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.142"))
        self.assertEqual(
            systemtime_object._GetNormalizedTimestamp(),
            decimal.Decimal("1281643591.142"),
        )

        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142), time_zone_offset=60
        )
        normalized_timestamp = systemtime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.142"))

        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        systemtime_object.time_zone_offset = 60

        normalized_timestamp = systemtime_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.142"))

        systemtime_object = systemtime.Systemtime()

        normalized_timestamp = systemtime_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        systemtime_object = systemtime.Systemtime()

        systemtime_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(systemtime_object._number_of_seconds, 1281571200)
        self.assertIsNone(systemtime_object._time_zone_offset)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 0)
        self.assertEqual(systemtime_object.minutes, 0)
        self.assertEqual(systemtime_object.seconds, 0)
        self.assertEqual(systemtime_object.milliseconds, 0)

        systemtime_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(systemtime_object._number_of_seconds, 1281647191)
        self.assertIsNone(systemtime_object._time_zone_offset)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_week, 4)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 21)
        self.assertEqual(systemtime_object.minutes, 6)
        self.assertEqual(systemtime_object.seconds, 31)
        self.assertEqual(systemtime_object.milliseconds, 0)

        systemtime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(systemtime_object._number_of_seconds, 1281647191)
        self.assertIsNone(systemtime_object._time_zone_offset)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 21)
        self.assertEqual(systemtime_object.minutes, 6)
        self.assertEqual(systemtime_object.seconds, 31)
        self.assertEqual(systemtime_object.milliseconds, 546)

        systemtime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(systemtime_object._number_of_seconds, 1281647191)
        self.assertEqual(systemtime_object._time_zone_offset, -60)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 21)
        self.assertEqual(systemtime_object.minutes, 6)
        self.assertEqual(systemtime_object.seconds, 31)
        self.assertEqual(systemtime_object.milliseconds, 546)
        self.assertEqual(systemtime_object.time_zone_offset, -60)

        systemtime_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(systemtime_object._number_of_seconds, 1281647191)
        self.assertEqual(systemtime_object._time_zone_offset, 60)
        self.assertEqual(systemtime_object.year, 2010)
        self.assertEqual(systemtime_object.month, 8)
        self.assertEqual(systemtime_object.day_of_month, 12)
        self.assertEqual(systemtime_object.hours, 21)
        self.assertEqual(systemtime_object.minutes, 6)
        self.assertEqual(systemtime_object.seconds, 31)
        self.assertEqual(systemtime_object.milliseconds, 546)
        self.assertEqual(systemtime_object.time_zone_offset, 60)

        systemtime_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(systemtime_object._number_of_seconds, -11644387200)
        self.assertIsNone(systemtime_object._time_zone_offset)
        self.assertEqual(systemtime_object.year, 1601)
        self.assertEqual(systemtime_object.month, 1)
        self.assertEqual(systemtime_object.day_of_week, 2)
        self.assertEqual(systemtime_object.day_of_month, 2)
        self.assertEqual(systemtime_object.hours, 0)
        self.assertEqual(systemtime_object.minutes, 0)
        self.assertEqual(systemtime_object.seconds, 0)
        self.assertEqual(systemtime_object.milliseconds, 0)

        systemtime_object.CopyFromDateTimeString("30827-12-31 23:59:59.999")
        self.assertEqual(systemtime_object.year, 30827)
        self.assertEqual(
            systemtime_object.CopyToDateTimeString(), "30827-12-31 23:59:59.999"
        )

        for time_string, expected_tuple in (
            ("1601-01-01 00:00:00.000", (1601, 1, 1, 1, 0, 0, 0, 0)),
            ("1601-01-02 00:00:00.000", (1601, 1, 2, 2, 0, 0, 0, 0)),
            ("1900-02-28 23:59:59.999", (1900, 2, 3, 28, 23, 59, 59, 999)),
            ("1900-03-01 00:00:00.000", (1900, 3, 4, 1, 0, 0, 0, 0)),
            ("1969-12-31 23:59:59.999", (1969, 12, 3, 31, 23, 59, 59, 999)),
            ("1970-01-01 00:00:00.000", (1970, 1, 4, 1, 0, 0, 0, 0)),
            ("2000-02-29 12:34:56.789", (2000, 2, 2, 29, 12, 34, 56, 789)),
            ("2024-01-07 12:00:00.000", (2024, 1, 0, 7, 12, 0, 0, 0)),
            ("2024-01-08 12:00:00.000", (2024, 1, 1, 8, 12, 0, 0, 0)),
            ("2024-01-09 12:00:00.000", (2024, 1, 2, 9, 12, 0, 0, 0)),
            ("2024-01-10 12:00:00.000", (2024, 1, 3, 10, 12, 0, 0, 0)),
            ("2024-01-11 12:00:00.000", (2024, 1, 4, 11, 12, 0, 0, 0)),
            ("2024-01-12 12:00:00.000", (2024, 1, 5, 12, 12, 0, 0, 0)),
            ("2024-01-13 12:00:00.000", (2024, 1, 6, 13, 12, 0, 0, 0)),
            ("2024-02-29 23:59:59.999", (2024, 2, 4, 29, 23, 59, 59, 999)),
            ("2038-01-19 03:14:07.000", (2038, 1, 2, 19, 3, 14, 7, 0)),
            ("2100-03-01 00:00:00.000", (2100, 3, 1, 1, 0, 0, 0, 0)),
            ("9999-12-31 23:59:59.999", (9999, 12, 5, 31, 23, 59, 59, 999)),
            ("10000-01-01 00:00:00.000", (10000, 1, 6, 1, 0, 0, 0, 0)),
            ("30827-12-31 23:59:59.999", (30827, 12, 5, 31, 23, 59, 59, 999)),
        ):
            with self.subTest(time_string=time_string):
                systemtime_object.CopyFromDateTimeString(time_string)
                actual_tuple = (
                    systemtime_object.year,
                    systemtime_object.month,
                    systemtime_object.day_of_week,
                    systemtime_object.day_of_month,
                    systemtime_object.hours,
                    systemtime_object.minutes,
                    systemtime_object.seconds,
                    systemtime_object.milliseconds,
                )
                self.assertEqual(actual_tuple, expected_tuple)

        with self.assertRaises(ValueError):
            systemtime_object.CopyFromDateTimeString("1600-01-02 00:00:00")

        with self.assertRaises(ValueError):
            systemtime_object.CopyFromDateTimeString("30828-01-01 00:00:00")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for system_time_tuple, expected_date_time_string in (
            ((1601, 1, 1, 1, 0, 0, 0, 0), "1601-01-01 00:00:00.000"),
            ((1601, 1, 2, 2, 0, 0, 0, 0), "1601-01-02 00:00:00.000"),
            ((1900, 2, 3, 28, 23, 59, 59, 999), "1900-02-28 23:59:59.999"),
            ((1900, 3, 4, 1, 0, 0, 0, 0), "1900-03-01 00:00:00.000"),
            ((1969, 12, 3, 31, 23, 59, 59, 999), "1969-12-31 23:59:59.999"),
            ((1970, 1, 4, 1, 0, 0, 0, 0), "1970-01-01 00:00:00.000"),
            ((2000, 2, 2, 29, 12, 34, 56, 789), "2000-02-29 12:34:56.789"),
            ((2010, 8, 4, 12, 20, 6, 31, 142), "2010-08-12 20:06:31.142"),
            ((2024, 2, 4, 29, 23, 59, 59, 999), "2024-02-29 23:59:59.999"),
            ((2038, 1, 2, 19, 3, 14, 7, 0), "2038-01-19 03:14:07.000"),
            ((2100, 3, 1, 1, 0, 0, 0, 0), "2100-03-01 00:00:00.000"),
            ((9999, 12, 5, 31, 23, 59, 59, 999), "9999-12-31 23:59:59.999"),
            ((10000, 1, 6, 1, 0, 0, 0, 0), "10000-01-01 00:00:00.000"),
            ((30827, 12, 5, 31, 23, 59, 59, 999), "30827-12-31 23:59:59.999"),
        ):
            with self.subTest(system_time_tuple=system_time_tuple):
                systemtime_object = systemtime.Systemtime(
                    system_time_tuple=system_time_tuple
                )
                self.assertEqual(
                    systemtime_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142), time_zone_offset=-60
        )
        self.assertEqual(
            systemtime_object.CopyToDateTimeString(),
            "2010-08-12 20:06:31.142-01:00",
        )

        systemtime_object = systemtime.Systemtime()

        date_time_string = systemtime_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        date_time_string = systemtime_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.142+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        expected_serializable_dict = {
            "__class_name__": "Systemtime",
            "__type__": "DateTimeValues",
            "system_time_tuple": (2010, 8, 4, 12, 20, 6, 31, 142),
        }
        serializable_dict = systemtime_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        systemtime_object = systemtime.Systemtime()
        systemtime_object.CopyFromDateTimeString("2010-08-12 20:06:31.142")
        serializable_dict = systemtime_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)
        roundtrip_object = systemtime.Systemtime(
            system_time_tuple=serializable_dict["system_time_tuple"]
        )
        self.assertEqual(roundtrip_object, systemtime_object)

        systemtime_object = systemtime.Systemtime()
        serializable_dict = systemtime_object.CopyToSerializableDict()
        self.assertIsNone(serializable_dict["system_time_tuple"])
        roundtrip_object = systemtime.Systemtime(
            system_time_tuple=serializable_dict["system_time_tuple"]
        )
        self.assertEqual(roundtrip_object, systemtime_object)

    def testGetDate(self):
        """Tests the GetDate function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        date_tuple = systemtime_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        systemtime_object = systemtime.Systemtime()

        date_tuple = systemtime_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        date_with_time_of_day_tuple = systemtime_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        systemtime_object = systemtime.Systemtime()

        date_with_time_of_day_tuple = systemtime_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )
        time_of_day_tuple = systemtime_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        systemtime_object = systemtime.Systemtime()

        time_of_day_tuple = systemtime_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
