#!/usr/bin/env python3
"""Tests for the POSIX time implementation."""

import decimal
import unittest

from dfdatetime import posix_time


class PosixTimeTest(unittest.TestCase):
    """Tests for the POSIX timestamp."""

    # pylint: disable=protected-access

    def testCopyFromDateTimeStringAfterNormalization(self):
        """Tests conversion after updating a previously normalized timestamp."""
        cases = (
            (posix_time.PosixTime, 946771200000000),
            (posix_time.PosixTimeInMilliseconds, 946771200123000),
            (posix_time.PosixTimeInMicroseconds, 946771200123456),
        )
        for timestamp_class, expected in cases:
            with self.subTest(timestamp_class=timestamp_class):
                timestamp = timestamp_class(timestamp=0)
                self.assertEqual(timestamp.GetPlasoTimestamp(), 0)
                timestamp.CopyFromDateTimeString("2000-01-02 01:00:00.123456+01:00")
                self.assertEqual(timestamp.GetPlasoTimestamp(), expected)

    def testProperties(self):
        """Tests the properties."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)
        self.assertEqual(posix_time_object.timestamp, 1281643591)

        posix_time_object = posix_time.PosixTime()
        self.assertIsNone(posix_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.0"))

        posix_time_object = posix_time.PosixTime(
            time_zone_offset=60, timestamp=1281643591
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.0"))

        posix_time_object = posix_time.PosixTime(timestamp=1281643591)
        posix_time_object.time_zone_offset = 60

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.0"))

        posix_time_object = posix_time.PosixTime()

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        posix_time_object = posix_time.PosixTime()

        posix_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(posix_time_object._timestamp, 1281571200)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(posix_time_object._timestamp, 1281647191)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(posix_time_object._timestamp, 1281647191)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191)
        self.assertEqual(posix_time_object._time_zone_offset, -60)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191)
        self.assertEqual(posix_time_object._time_zone_offset, 60)

        posix_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(posix_time_object._timestamp, -11644387200)
        self.assertIsNone(posix_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00", -62135596800),
            ("1601-01-01 00:00:00", -11644473600),
            ("1677-09-21 00:12:43", -9223372037),
            ("1900-02-28 23:59:59", -2203891201),
            ("1900-03-01 00:00:00", -2203891200),
            ("1901-12-13 20:45:51", -2147483649),
            ("1901-12-13 20:45:52", -2147483648),
            ("1969-12-31 23:59:58", -2),
            ("1969-12-31 23:59:59", -1),
            ("1970-01-01 00:00:00", 0),
            ("2000-02-29 12:34:56", 951827696),
            ("2024-02-29 23:59:59", 1709251199),
            ("2038-01-19 03:14:07", 2147483647),
            ("2038-01-19 03:14:08", 2147483648),
            ("2100-02-28 23:59:59", 4107542399),
            ("2100-03-01 00:00:00", 4107542400),
            ("2106-02-07 06:28:15", 4294967295),
            ("2106-02-07 06:28:16", 4294967296),
            ("2262-04-11 23:47:16", 9223372036),
            ("2400-02-29 12:00:00", 13574606400),
            ("9999-12-31 23:59:59", 253402300799),
            ("10000-01-01 00:00:00", 253402300800),
        ):
            with self.subTest(time_string=time_string):
                posix_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(posix_time_object._timestamp, expected_timestamp)
                self.assertIsNone(posix_time_object._time_zone_offset)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-62135596800, "0001-01-01 00:00:00"),
            (-11644473600, "1601-01-01 00:00:00"),
            (-9223372037, "1677-09-21 00:12:43"),
            (-2208988801, "1899-12-31 23:59:59"),
            (-2203891201, "1900-02-28 23:59:59"),
            (-2203891200, "1900-03-01 00:00:00"),
            (-2147483649, "1901-12-13 20:45:51"),
            (-2147483648, "1901-12-13 20:45:52"),
            (-2, "1969-12-31 23:59:58"),
            (-1, "1969-12-31 23:59:59"),
            (0, "1970-01-01 00:00:00"),
            (951827696, "2000-02-29 12:34:56"),
            (1281643591, "2010-08-12 20:06:31"),
            (1281647191, "2010-08-12 21:06:31"),
            (1709251199, "2024-02-29 23:59:59"),
            (2147483647, "2038-01-19 03:14:07"),
            (2147483648, "2038-01-19 03:14:08"),
            (4107542399, "2100-02-28 23:59:59"),
            (4107542400, "2100-03-01 00:00:00"),
            (4294967295, "2106-02-07 06:28:15"),
            (4294967296, "2106-02-07 06:28:16"),
            (9223372036, "2262-04-11 23:47:16"),
            (13574606400, "2400-02-29 12:00:00"),
            (253402300799, "9999-12-31 23:59:59"),
            (253402300800, "10000-01-01 00:00:00"),
            ((1 << 63) - 1, "292277026596-12-04 15:30:07"),
        ):
            with self.subTest(timestamp=timestamp):
                posix_time_object = posix_time.PosixTime(timestamp=timestamp)
                self.assertEqual(
                    posix_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        posix_time_object = posix_time.PosixTime(
            time_zone_offset=120, timestamp=1281643591
        )
        self.assertEqual(
            posix_time_object.CopyToDateTimeString(), "2010-08-12 20:06:31+02:00"
        )

        posix_time_object = posix_time.PosixTime(
            time_zone_offset=-210, timestamp=1281643591
        )
        self.assertEqual(
            posix_time_object.CopyToDateTimeString(), "2010-08-12 20:06:31-03:30"
        )

        posix_time_object = posix_time.PosixTimeInMicroseconds(
            time_zone_offset=0, timestamp=1281643591546875
        )
        self.assertEqual(
            posix_time_object.CopyToDateTimeString(),
            "2010-08-12 20:06:31.546875+00:00",
        )

        posix_time_object = posix_time.PosixTime()

        date_time_string = posix_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

        posix_time_object = posix_time.PosixTime(timestamp=-62167219201)
        self.assertIsNone(posix_time_object.CopyToDateTimeString())

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31+00:00")

        posix_time_object = posix_time.PosixTime(timestamp=-11644468446)

        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "1601-01-01T01:25:54+00:00")

    def testCopyToDateTimeStringISO8601WithTimeZoneOffsets(self):
        """Tests that ISO 8601 preserves signed offsets with minute components."""
        for time_zone_offset, expected_offset in (
            (-210, "-03:30"),
            (-195, "-03:15"),
            (-30, "-00:30"),
            (-60, "-01:00"),
            (345, "+05:45"),
        ):
            with self.subTest(time_zone_offset=time_zone_offset):
                posix_time_object = posix_time.PosixTime(
                    time_zone_offset=time_zone_offset, timestamp=1281643591
                )
                date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
                self.assertEqual(
                    date_time_string, f"2010-08-12T20:06:31{expected_offset:s}"
                )

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertIsNone(fraction_of_second)

        posix_time_object = posix_time.PosixTime(timestamp=-11644468446)

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644468446)
        self.assertIsNone(fraction_of_second)

        posix_time_object = posix_time.PosixTime()

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        expected_serializable_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
        }
        serializable_dict = posix_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        posix_time_object = posix_time.PosixTime()

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        posix_time_object = posix_time.PosixTime()

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        posix_time_object = posix_time.PosixTime()

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


class PosixTimeInMillisecondsTest(unittest.TestCase):
    """Tests for the POSIX timestamp in milliseconds."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)
        self.assertEqual(posix_time_object.timestamp, 1281643591546)

        posix_time_object = posix_time.PosixTimeInMilliseconds()
        self.assertIsNone(posix_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546"))

        posix_time_object = posix_time.PosixTimeInMilliseconds(
            time_zone_offset=60, timestamp=1281643591546
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546"))

        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)
        posix_time_object.time_zone_offset = 60

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546"))

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    # pylint: disable=protected-access

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds()

        posix_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(posix_time_object._timestamp, 1281571200000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(posix_time_object._timestamp, 1281647191000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546")
        self.assertEqual(posix_time_object._timestamp, 1281647191546)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546-01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191546)
        self.assertEqual(posix_time_object._time_zone_offset, -60)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546+01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191546)
        self.assertEqual(posix_time_object._time_zone_offset, 60)

        posix_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(posix_time_object._timestamp, -11644387200000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.000", -62135596800000),
            ("1677-09-21 00:12:43.145", -9223372036855),
            ("1969-12-31 23:59:58.123", -1877),
            ("1969-12-31 23:59:59.750", -250),
            ("1969-12-31 23:59:59.999", -1),
            ("1970-01-01 00:00:00.000", 0),
            ("2000-02-29 12:34:56.789", 951827696789),
            ("2024-02-29 23:59:59.987", 1709251199987),
            ("2106-02-07 06:28:15.000", 4294967295000),
            ("2262-04-11 23:47:16.854", 9223372036854),
            ("9999-12-31 23:59:59.999", 253402300799999),
            ("10000-01-01 00:00:00.000", 253402300800000),
        ):
            with self.subTest(time_string=time_string):
                posix_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(posix_time_object._timestamp, expected_timestamp)
                self.assertIsNone(posix_time_object._time_zone_offset)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-62135596800000, "0001-01-01 00:00:00.000"),
            (-9223372036855, "1677-09-21 00:12:43.145"),
            (-2203891200001, "1900-02-28 23:59:59.999"),
            (-1877, "1969-12-31 23:59:58.123"),
            (-1000, "1969-12-31 23:59:59.000"),
            (-250, "1969-12-31 23:59:59.750"),
            (-1, "1969-12-31 23:59:59.999"),
            (0, "1970-01-01 00:00:00.000"),
            (951827696789, "2000-02-29 12:34:56.789"),
            (1281643591546, "2010-08-12 20:06:31.546"),
            (1709251199987, "2024-02-29 23:59:59.987"),
            (2147483647000, "2038-01-19 03:14:07.000"),
            (4107542399999, "2100-02-28 23:59:59.999"),
            (4294967295000, "2106-02-07 06:28:15.000"),
            (9223372036854, "2262-04-11 23:47:16.854"),
            (253402300799999, "9999-12-31 23:59:59.999"),
            (253402300800000, "10000-01-01 00:00:00.000"),
        ):
            with self.subTest(timestamp=timestamp):
                posix_time_object = posix_time.PosixTimeInMilliseconds(
                    timestamp=timestamp
                )
                self.assertEqual(
                    posix_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        date_time_string = posix_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.546+00:00")

        posix_time_object = posix_time.PosixTimeInMilliseconds(
            timestamp=-11644468446327
        )
        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "1601-01-01T01:25:53.673+00:00")

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 546)

        posix_time_object = posix_time.PosixTimeInMilliseconds(
            timestamp=-11644468446327
        )
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644468446)
        self.assertEqual(fraction_of_second, 327)

        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=-250)
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 0)
        self.assertEqual(fraction_of_second, -250)

        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=250)
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 0)
        self.assertEqual(fraction_of_second, 250)

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        expected_serializable_dict = {
            "__class_name__": "PosixTimeInMilliseconds",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591546,
        }
        serializable_dict = posix_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=-500)

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (1969, 12, 31, 23, 59, 59))

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInMilliseconds(timestamp=1281643591546)

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        posix_time_object = posix_time.PosixTimeInMilliseconds()

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


class PosixTimeInMicrosecondsTest(unittest.TestCase):
    """Tests for the POSIX timestamp in microseconds."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        self.assertEqual(posix_time_object.timestamp, 1281643591546875)

        posix_time_object = posix_time.PosixTimeInMicroseconds()
        self.assertIsNone(posix_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.546875"))

        posix_time_object = posix_time.PosixTimeInMicroseconds(
            time_zone_offset=60, timestamp=1281643591546875
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546875"))

        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        posix_time_object.time_zone_offset = 60

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.546875"))

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    # pylint: disable=protected-access

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds()

        posix_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(posix_time_object._timestamp, 1281571200000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(posix_time_object._timestamp, 1281647191000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875")
        self.assertEqual(posix_time_object._timestamp, 1281647191546875)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875-01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191546875)
        self.assertEqual(posix_time_object._time_zone_offset, -60)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        self.assertEqual(posix_time_object._timestamp, 1281647191546875)
        self.assertEqual(posix_time_object._time_zone_offset, 60)

        posix_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(posix_time_object._timestamp, -11644387200000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.000000", -62135596800000000),
            ("1677-09-21 00:12:43.145224", -9223372036854776),
            ("1969-12-31 23:59:58.123456", -1876544),
            ("1969-12-31 23:59:59.750000", -250000),
            ("1969-12-31 23:59:59.999999", -1),
            ("1970-01-01 00:00:00.000000", 0),
            ("2000-02-29 12:34:56.789012", 951827696789012),
            ("2024-02-29 23:59:59.987654", 1709251199987654),
            ("2262-04-11 23:47:16.854775", 9223372036854775),
            ("9999-12-31 23:59:59.999999", 253402300799999999),
            ("10000-01-01 00:00:00.000000", 253402300800000000),
        ):
            with self.subTest(time_string=time_string):
                posix_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(posix_time_object._timestamp, expected_timestamp)
                self.assertIsNone(posix_time_object._time_zone_offset)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-62135596800000000, "0001-01-01 00:00:00.000000"),
            (-9223372036854776, "1677-09-21 00:12:43.145224"),
            (-2203891200000001, "1900-02-28 23:59:59.999999"),
            (-1876544, "1969-12-31 23:59:58.123456"),
            (-1000000, "1969-12-31 23:59:59.000000"),
            (-250000, "1969-12-31 23:59:59.750000"),
            (-1, "1969-12-31 23:59:59.999999"),
            (0, "1970-01-01 00:00:00.000000"),
            (951827696789012, "2000-02-29 12:34:56.789012"),
            (1281643591546875, "2010-08-12 20:06:31.546875"),
            (1709251199987654, "2024-02-29 23:59:59.987654"),
            (4107542399999999, "2100-02-28 23:59:59.999999"),
            (9223372036854775, "2262-04-11 23:47:16.854775"),
            (253402300799999999, "9999-12-31 23:59:59.999999"),
            (253402300800000000, "10000-01-01 00:00:00.000000"),
        ):
            with self.subTest(timestamp=timestamp):
                posix_time_object = posix_time.PosixTimeInMicroseconds(
                    timestamp=timestamp
                )
                self.assertEqual(
                    posix_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        date_time_string = posix_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.546875+00:00")

        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=-11644468446327447
        )
        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "1601-01-01T01:25:53.672553+00:00")

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 546875)

        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=-11644468446327447
        )
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644468446)
        self.assertEqual(fraction_of_second, 327447)

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        expected_serializable_dict = {
            "__class_name__": "PosixTimeInMicroseconds",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591546875,
        }
        serializable_dict = posix_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInMicroseconds(
            timestamp=1281643591546875
        )
        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        posix_time_object = posix_time.PosixTimeInMicroseconds()

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


class PosixTimeInNanoSecondsTest(unittest.TestCase):
    """Tests for the POSIX timestamp in nanoseconds."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the properties."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        self.assertEqual(posix_time_object.timestamp, 1281643591987654321)

        posix_time_object = posix_time.PosixTimeInNanoseconds()
        self.assertIsNone(posix_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281643591.987654321"))

        posix_time_object = posix_time.PosixTimeInNanoseconds(
            time_zone_offset=60, timestamp=1281643591987654321
        )
        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.987654321"))

        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        posix_time_object.time_zone_offset = 60

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1281639991.987654321"))

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        normalized_timestamp = posix_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds()

        posix_time_object.CopyFromDateTimeString("2010-08-12")
        self.assertEqual(posix_time_object.timestamp, 1281571200000000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31")
        self.assertEqual(posix_time_object.timestamp, 1281647191000000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.654321")
        self.assertEqual(posix_time_object.timestamp, 1281647191654321000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.654321-01:00")
        self.assertEqual(posix_time_object.timestamp, 1281647191654321000)
        self.assertEqual(posix_time_object._time_zone_offset, -60)

        posix_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.654321+01:00")
        self.assertEqual(posix_time_object.timestamp, 1281647191654321000)
        self.assertEqual(posix_time_object._time_zone_offset, 60)

        posix_time_object.CopyFromDateTimeString("1601-01-02 00:00:00")
        self.assertEqual(posix_time_object.timestamp, -11644387200000000000)
        self.assertIsNone(posix_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("0001-01-01 00:00:00.000000000", -62135596800000000000),
            ("1677-09-21 00:12:43.145224192", -9223372036854775808),
            ("1969-12-31 23:59:58.123456789", -1876543211),
            ("1969-12-31 23:59:59.000000001", -999999999),
            ("1969-12-31 23:59:59.750000000", -250000000),
            ("1969-12-31 23:59:59.999999999", -1),
            ("1970-01-01 00:00:00.000000000", 0),
            ("1970-01-01 00:00:00.000000001", 1),
            ("2000-02-29 12:34:56.789012345", 951827696789012345),
            ("2024-02-29 23:59:59.987654321", 1709251199987654321),
            ("2262-04-11 23:47:16.854775807", 9223372036854775807),
            ("9999-12-31 23:59:59.999999999", 253402300799999999999),
            ("10000-01-01 00:00:00.000000000", 253402300800000000000),
        ):
            with self.subTest(time_string=time_string):
                posix_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(posix_time_object.timestamp, expected_timestamp)
                self.assertIsNone(posix_time_object._time_zone_offset)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for timestamp, expected_date_time_string in (
            (-62135596800000000000, "0001-01-01 00:00:00.000000000"),
            (-9223372036854775808, "1677-09-21 00:12:43.145224192"),
            (-2203891200000000001, "1900-02-28 23:59:59.999999999"),
            (-1876543211, "1969-12-31 23:59:58.123456789"),
            (-1000000000, "1969-12-31 23:59:59.000000000"),
            (-999999999, "1969-12-31 23:59:59.000000001"),
            (-250000000, "1969-12-31 23:59:59.750000000"),
            (-1, "1969-12-31 23:59:59.999999999"),
            (0, "1970-01-01 00:00:00.000000000"),
            (1, "1970-01-01 00:00:00.000000001"),
            (951827696789012345, "2000-02-29 12:34:56.789012345"),
            (1281643591987654321, "2010-08-12 20:06:31.987654321"),
            (1709251199987654321, "2024-02-29 23:59:59.987654321"),
            (4107542399999999999, "2100-02-28 23:59:59.999999999"),
            (9223372036854775807, "2262-04-11 23:47:16.854775807"),
            (253402300799999999999, "9999-12-31 23:59:59.999999999"),
            (253402300800000000000, "10000-01-01 00:00:00.000000000"),
        ):
            with self.subTest(timestamp=timestamp):
                posix_time_object = posix_time.PosixTimeInNanoseconds(
                    timestamp=timestamp
                )
                self.assertEqual(
                    posix_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        date_time_string = posix_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        date_time_string = posix_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2010-08-12T20:06:31.987654321+00:00")

    def testCopyToPosixTimestampWithFractionOfSecond(self):
        """Tests the CopyToPosixTimestampWithFractionOfSecond function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, 1281643591)
        self.assertEqual(fraction_of_second, 987654321)

        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=-11644468446327447321
        )
        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertEqual(posix_timestamp, -11644468446)
        self.assertEqual(fraction_of_second, 327447321)

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        posix_timestamp, fraction_of_second = (
            posix_time_object.CopyToPosixTimestampWithFractionOfSecond()
        )
        self.assertIsNone(posix_timestamp)
        self.assertIsNone(fraction_of_second)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        expected_serializable_dict = {
            "__class_name__": "PosixTimeInNanoseconds",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591987654321,
        }
        serializable_dict = posix_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (2010, 8, 12))

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        date_tuple = posix_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2010, 8, 12, 20, 6, 31))

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        date_with_time_of_day_tuple = posix_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        posix_time_object = posix_time.PosixTimeInNanoseconds(
            timestamp=1281643591987654321
        )
        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (20, 6, 31))

        posix_time_object = posix_time.PosixTimeInNanoseconds()

        time_of_day_tuple = posix_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
