#!/usr/bin/env python3
"""Tests for the UUID version 1 time implementation."""

import decimal
import unittest
import uuid

from dfdatetime import uuid_time


class UUIDTimeTest(unittest.TestCase):
    """Tests for the UUID version 1 timestamp."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the initialization function."""
        uuid_time_object = uuid_time.UUIDTime()
        self.assertIsNotNone(uuid_time_object)

        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)
        self.assertIsNotNone(uuid_time_object)
        expected_timestamp = 135564234616544084
        self.assertEqual(uuid_time_object.timestamp, expected_timestamp)

        with self.assertRaises(ValueError):
            uuid_time.UUIDTime(timestamp=0x1FFFFFFFFFFFFFFF)

        with self.assertRaises(ValueError):
            uuid_time.UUIDTime(timestamp=-1)

    def testProperties(self):
        """Tests the properties."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)
        self.assertEqual(uuid_time_object.timestamp, 0x1E19EF400911B54)

        uuid_time_object = uuid_time.UUIDTime()
        self.assertIsNone(uuid_time_object.timestamp)

    def testGetNormalizedTimestamp(self):
        """Tests the _GetNormalizedTimestamp function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1337130661.6544084"))

        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(
            time_zone_offset=60, timestamp=uuid_object.time
        )
        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1337127061.6544084"))

        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)
        uuid_time_object.time_zone_offset = 60

        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1337127061.6544084"))

        uuid_time_object = uuid_time.UUIDTime()
        uuid_time_object._timestamp = 0x1FFFFFFFFFFFFFFF

        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        uuid_time_object = uuid_time.UUIDTime()
        uuid_time_object._timestamp = -1

        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        uuid_time_object = uuid_time.UUIDTime()

        normalized_timestamp = uuid_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        uuid_time_object = uuid_time.UUIDTime()

        uuid_time_object.CopyFromDateTimeString("2013-08-01")
        self.assertEqual(uuid_time_object._timestamp, 135946080000000000)
        self.assertIsNone(uuid_time_object._time_zone_offset)

        uuid_time_object.CopyFromDateTimeString("2013-08-01 15:25:28")
        self.assertEqual(uuid_time_object._timestamp, 135946635280000000)
        self.assertIsNone(uuid_time_object._time_zone_offset)

        uuid_time_object.CopyFromDateTimeString("2012-05-16 01:11:01.6544084")
        self.assertEqual(
            uuid_time_object.CopyToDateTimeString(), "2012-05-16 01:11:01.6544084"
        )
        self.assertIsNone(uuid_time_object._time_zone_offset)

        uuid_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875")
        self.assertEqual(uuid_time_object._timestamp, 135946635285468750)
        self.assertIsNone(uuid_time_object._time_zone_offset)

        uuid_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875-01:00")
        self.assertEqual(uuid_time_object._timestamp, 135946635285468750)
        self.assertEqual(uuid_time_object._time_zone_offset, -60)

        uuid_time_object.CopyFromDateTimeString("2013-08-01 15:25:28.546875+01:00")
        self.assertEqual(uuid_time_object._timestamp, 135946635285468750)
        self.assertEqual(uuid_time_object._time_zone_offset, 60)

        uuid_time_object.CopyFromDateTimeString("1582-10-16 00:00:00")
        self.assertEqual(uuid_time_object._timestamp, 864000000000)
        self.assertIsNone(uuid_time_object._time_zone_offset)

        for time_string, expected_timestamp in (
            ("1582-10-15 00:00:00.0000000", 0),
            ("1582-10-15 00:00:00.0000001", 1),
            ("1582-10-15 00:07:09.4967295", 4294967295),
            ("1582-10-15 00:07:09.4967296", 4294967296),
            ("1583-09-05 18:29:36.7106560", 281465767106560),
            ("1601-01-01 00:00:00.0000000", 5748192000000000),
            ("1900-03-01 00:00:00.0000000", 100154016000000000),
            ("1969-12-31 23:59:59.9999999", 122192927999999999),
            ("1970-01-01 00:00:00.0000000", 122192928000000000),
            ("2000-02-29 12:34:56.7890123", 131711204967890123),
            ("2024-02-29 23:59:59.9999999", 139285439999999999),
            ("2038-01-19 03:14:07.0000000", 143667764470000000),
            ("2100-03-01 00:00:00.0000000", 163268352000000000),
            ("3400-01-01 00:00:00.0000000", 573457536000000000),
            ("5236-03-31 21:21:00.6846974", 1152921504606846974),
            ("5236-03-31 21:21:00.6846975", 1152921504606846975),
        ):
            with self.subTest(time_string=time_string):
                uuid_time_object.CopyFromDateTimeString(time_string)
                self.assertEqual(uuid_time_object._timestamp, expected_timestamp)
                self.assertIsNone(uuid_time_object._time_zone_offset)

        with self.assertRaises(ValueError):
            uuid_time_object.CopyFromDateTimeString("1570-01-02 00:00:00")

        with self.assertRaises(ValueError):
            uuid_time_object.CopyFromDateTimeString("1582-01-01 00:00:00")

        with self.assertRaises(ValueError):
            uuid_time_object.CopyFromDateTimeString("5236-03-31 21:21:01")

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        for uuid_string, expected_timestamp, expected_date_time_string in (
            (
                "00000000-0000-1000-be53-525400123456",
                0,
                "1582-10-15 00:00:00.0000000",
            ),
            (
                "00000001-0000-1000-be53-525400123456",
                1,
                "1582-10-15 00:00:00.0000001",
            ),
            (
                "ffffffff-0000-1000-be53-525400123456",
                4294967295,
                "1582-10-15 00:07:09.4967295",
            ),
            (
                "00000000-0001-1000-be53-525400123456",
                4294967296,
                "1582-10-15 00:07:09.4967296",
            ),
            (
                "2a69c000-00c9-1000-be53-525400123456",
                864000000000,
                "1582-10-16 00:00:00.0000000",
            ),
            (
                "db109800-fffd-1000-be53-525400123456",
                281465767106560,
                "1583-09-05 18:29:36.7106560",
            ),
            (
                "3e42c000-6bf3-1014-be53-525400123456",
                5748192000000000,
                "1601-01-01 00:00:00.0000000",
            ),
            (
                "02824000-d18c-1163-be53-525400123456",
                100154016000000000,
                "1900-03-01 00:00:00.0000000",
            ),
            (
                "13813fff-1dd2-11b2-be53-525400123456",
                122192927999999999,
                "1969-12-31 23:59:59.9999999",
            ),
            (
                "13814000-1dd2-11b2-be53-525400123456",
                122192928000000000,
                "1970-01-01 00:00:00.0000000",
            ),
            (
                "a10cbccb-eea4-11d3-be53-525400123456",
                131711204967890123,
                "2000-02-29 12:34:56.7890123",
            ),
            (
                "00911b54-9ef4-11e1-be53-525400123456",
                135564234616544084,
                "2012-05-16 01:11:01.6544084",
            ),
            (
                "9899964e-fabe-11e2-be53-525400123456",
                135946635285468750,
                "2013-08-01 15:25:28.5468750",
            ),
            (
                "a5957fff-d75e-11ee-be53-525400123456",
                139285439999999999,
                "2024-02-29 23:59:59.9999999",
            ),
            (
                "12e8a980-6912-11fe-be53-525400123456",
                143667764470000000,
                "2038-01-19 03:14:07.0000000",
            ),
            (
                "7c060000-0bb3-1244-be53-525400123456",
                163268352000000000,
                "2100-03-01 00:00:00.0000000",
            ),
            (
                "370d0000-5497-17f5-be53-525400123456",
                573457536000000000,
                "3400-01-01 00:00:00.0000000",
            ),
            (
                "fffffffe-ffff-1fff-be53-525400123456",
                1152921504606846974,
                "5236-03-31 21:21:00.6846974",
            ),
            (
                "ffffffff-ffff-1fff-be53-525400123456",
                1152921504606846975,
                "5236-03-31 21:21:00.6846975",
            ),
        ):
            with self.subTest(uuid_string=uuid_string):
                uuid_object = uuid.UUID(uuid_string)
                self.assertEqual(uuid_object.time, expected_timestamp)
                uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)
                self.assertEqual(
                    uuid_time_object.CopyToDateTimeString(),
                    expected_date_time_string,
                )

        uuid_time_object = uuid_time.UUIDTime(timestamp=13824000000000)

        date_time_string = uuid_time_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "1582-10-31 00:00:00.0000000")

        uuid_time_object = uuid_time.UUIDTime()

        date_time_string = uuid_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToDateTimeStringISO8601(self):
        """Tests the CopyToDateTimeStringISO8601 function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        date_time_string = uuid_time_object.CopyToDateTimeStringISO8601()
        self.assertEqual(date_time_string, "2012-05-16T01:11:01.6544084+00:00")

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        expected_serializable_dict = {
            "__class_name__": "UUIDTime",
            "__type__": "DateTimeValues",
            "timestamp": 135564234616544084,
        }
        serializable_dict = uuid_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

    def testGetDate(self):
        """Tests the GetDate function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        date_tuple = uuid_time_object.GetDate()
        self.assertEqual(date_tuple, (2012, 5, 16))

        uuid_time_object = uuid_time.UUIDTime()

        date_tuple = uuid_time_object.GetDate()
        self.assertEqual(date_tuple, (None, None, None))

    def testGetDateWithTimeOfDay(self):
        """Tests the GetDateWithTimeOfDay function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        date_with_time_of_day_tuple = uuid_time_object.GetDateWithTimeOfDay()
        self.assertEqual(date_with_time_of_day_tuple, (2012, 5, 16, 1, 11, 1))

        uuid_time_object = uuid_time.UUIDTime()

        date_with_time_of_day_tuple = uuid_time_object.GetDateWithTimeOfDay()
        self.assertEqual(
            date_with_time_of_day_tuple, (None, None, None, None, None, None)
        )

    def testGetTimeOfDay(self):
        """Tests the GetTimeOfDay function."""
        uuid_object = uuid.UUID("00911b54-9ef4-11e1-be53-525400123456")
        uuid_time_object = uuid_time.UUIDTime(timestamp=uuid_object.time)

        time_of_day_tuple = uuid_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (1, 11, 1))

        uuid_time_object = uuid_time.UUIDTime()

        time_of_day_tuple = uuid_time_object.GetTimeOfDay()
        self.assertEqual(time_of_day_tuple, (None, None, None))


if __name__ == "__main__":
    unittest.main()
