#!/usr/bin/env python3
"""Tests for the Golang time.Time timestamp implementation."""

import decimal
import struct
import unittest

from dfdatetime import golang_time


class GolangTest(unittest.TestCase):
    """Tests for the Golang time.Time timestamp."""

    # pylint: disable=protected-access

    def testProperties(self):
        """Tests the Golang time.Time timestamp properties."""
        golang_timestamp = struct.pack(">Bqih", 1, 0, 0, -1)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(golang_time_object._number_of_seconds, 0)
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertEqual(golang_time_object.is_local_time, False)
        self.assertEqual(golang_time_object._time_zone_offset, 0)

        golang_timestamp = struct.pack(
            ">Bqih", 1, golang_time.GolangTime._GOLANG_TO_POSIX_BASE, 0, 60
        )
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(
            golang_time_object._number_of_seconds,
            golang_time.GolangTime._GOLANG_TO_POSIX_BASE,
        )
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertEqual(golang_time_object.is_local_time, False)
        self.assertEqual(golang_time_object._time_zone_offset, 60)

        golang_timestamp = bytes.fromhex("010000000e7791f70000000000ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(
            golang_time_object._number_of_seconds,
            golang_time.GolangTime._GOLANG_TO_POSIX_BASE,
        )
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertEqual(golang_time_object.is_local_time, False)
        self.assertEqual(golang_time_object._time_zone_offset, 0)

    def testGetNormalizedTimestamp(self):
        """Test the _GetNormalizedTimestamp function."""
        golang_timestamp = bytes.fromhex("010000000000000000000000000000")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

        golang_timestamp = struct.pack(">Bqih", 1, 63772480949, 711098348, 0)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1636884149.711098348"))

        golang_timestamp = struct.pack(">Bqih", 1, 63772480949, 711098348, 60)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1636884149.711098348"))

        golang_timestamp = struct.pack(">Bqih", 1, 63772480949, 711098348, 0)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        golang_time_object.time_zone_offset = 60

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("1636880549.711098348"))

        golang_timestamp = bytes.fromhex("010000000e7791f70000000000ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertEqual(normalized_timestamp, decimal.Decimal("0"))

        golang_timestamp = bytes.fromhex("010000000e7791f60000000000ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        normalized_timestamp = golang_time_object._GetNormalizedTimestamp()
        self.assertIsNone(normalized_timestamp)

    def testGolangTimeZoneOffsets(self):
        """Tests Go binary timestamps with offsets east and west of UTC."""
        # time.Unix(1709247683, 123456789).In(time.FixedZone("", 20700)).MarshalBinary()
        golang_timestamp = bytes.fromhex("010000000edd7303c3075bcd150159")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(
            golang_time_object.CopyToPosixTimestampWithFractionOfSecond(),
            (1709247683, 123456789),
        )
        self.assertEqual(golang_time_object.GetDate(), (2024, 2, 29))
        self.assertEqual(
            golang_time_object.CopyToDateTimeStringISO8601(),
            "2024-03-01T04:46:23.123456789+05:45",
        )

        # The local time precedes 1970, but the stored instant is the Unix epoch.
        golang_timestamp = bytes.fromhex("010000000e7791f70000000000fe20")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(golang_time_object.GetPlasoTimestamp(), 0)
        self.assertEqual(
            golang_time_object.CopyToDateTimeStringISO8601(),
            "1969-12-31T16:00:00.000000000-08:00",
        )

        # A positive offset does not bring a pre-epoch instant into range.
        golang_timestamp = bytes.fromhex("010000000e7791f60000000000003c")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertIsNone(golang_time_object.CopyToPosixTimestamp())

        # The local date precedes year 1.
        golang_timestamp = struct.pack(">Bqih", 1, 0, 0, -60)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertIsNone(golang_time_object.CopyToDateTimeString())

        golang_timestamp = struct.pack(">Bqih", 1, -3600, 0, 60)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(
            golang_time_object.CopyToDateTimeStringISO8601(),
            "0001-01-01T00:00:00.000000000+01:00",
        )

        # CopyFromDateTimeString applies the 1970 cutoff to UTC, not local time.
        golang_time_object = golang_time.GolangTime()
        golang_time_object.CopyFromDateTimeString("1969-12-31 23:30:00-01:00")
        self.assertEqual(
            golang_time_object._GetNormalizedTimestamp(), decimal.Decimal("1800")
        )
        roundtrip_object = golang_time.GolangTime(
            golang_timestamp=golang_time_object.CopyToSerializableDict()[
                "golang_timestamp"
            ]
        )
        self.assertEqual(
            roundtrip_object._GetNormalizedTimestamp(), decimal.Decimal("1800")
        )

        golang_time_object = golang_time.GolangTime()
        golang_time_object.CopyFromDateTimeString("1970-01-01 00:30:00+01:00")
        self.assertIsNone(golang_time_object._GetNormalizedTimestamp())

        # Version 2 sub-minute time zone offset seconds are honored, and ISO 8601
        # formats the exact UTC instant rather than dropping the seconds offset.
        golang_timestamp = struct.pack(">Bqihb", 2, 63772480949, 0, 60, 30)
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(
            golang_time_object.CopyToDateTimeString(), "2021-11-14 11:02:59.000000000"
        )
        self.assertEqual(
            golang_time_object.CopyToDateTimeStringISO8601(),
            "2021-11-14T10:02:29.000000000+00:00",
        )
        self.assertEqual(
            golang_time_object._GetNormalizedTimestamp(), decimal.Decimal("1636884149")
        )

    def testTimeZoneOffsetOverride(self):
        """Tests changing the offset of a decoded timestamp."""
        golang_timestamp = bytes.fromhex("010000000ed922d5b52a627fec003c")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        self.assertEqual(golang_time_object.CopyToPosixTimestamp(), 1636884149)

        golang_time_object.time_zone_offset = 120
        self.assertEqual(golang_time_object.CopyToPosixTimestamp(), 1636880549)

        golang_time_object.CopyFromDateTimeString("2000-01-01 12:23:45+01:00")
        self.assertEqual(golang_time_object.CopyToPosixTimestamp(), 946725825)
        self.assertEqual(
            golang_time_object.CopyToDateTimeString(), "2000-01-01 12:23:45.000000000"
        )

        serializable_dict = golang_time_object.CopyToSerializableDict()
        roundtrip_object = golang_time.GolangTime(
            golang_timestamp=serializable_dict["golang_timestamp"]
        )
        self.assertEqual(roundtrip_object, golang_time_object)
        self.assertEqual(
            roundtrip_object.CopyToDateTimeStringISO8601(),
            "2000-01-01T12:23:45.000000000+01:00",
        )

    def testParseGolangTimestamp(self):
        """Test the _ParseGolangTimestamp function."""
        golang_time_object = golang_time.GolangTime()

        golang_timestamp = bytes.fromhex("010000000000000002000000030004")
        number_of_seconds, nanoseconds, time_zone_offset, offset_seconds = (
            golang_time_object._ParseGolangTimestamp(golang_timestamp)
        )
        self.assertEqual(number_of_seconds, 2)
        self.assertEqual(nanoseconds, 3)
        self.assertEqual(time_zone_offset, 4)
        self.assertEqual(offset_seconds, 0)

        golang_timestamp = bytes.fromhex("02000000000000000500000006ffff08")
        number_of_seconds, nanoseconds, time_zone_offset, offset_seconds = (
            golang_time_object._ParseGolangTimestamp(golang_timestamp)
        )
        self.assertEqual(number_of_seconds, 5)
        self.assertEqual(nanoseconds, 6)
        self.assertEqual(time_zone_offset, 0)
        self.assertEqual(offset_seconds, 0)

        with self.assertRaises(ValueError):
            golang_timestamp = bytes.fromhex("0100")
            golang_time_object._ParseGolangTimestamp(golang_timestamp)

        with self.assertRaises(ValueError):
            golang_timestamp = bytes.fromhex("020000000000000000000000000000")
            golang_time_object._ParseGolangTimestamp(golang_timestamp)

        with self.assertRaises(ValueError):
            golang_timestamp = bytes.fromhex("ff0000000000000000000000000000")
            golang_time_object._ParseGolangTimestamp(golang_timestamp)

        with self.assertRaises(ValueError):
            golang_timestamp = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            golang_time_object._ParseGolangTimestamp(golang_timestamp)

        # Out-of-bounds nanoseconds and version 2 offset seconds are rejected.
        with self.assertRaises(ValueError):
            golang_time_object._ParseGolangTimestamp(
                struct.pack(">Bqih", 1, 63772480949, -1, 0)
            )
        with self.assertRaises(ValueError):
            golang_time_object._ParseGolangTimestamp(
                struct.pack(">Bqih", 1, 63772480949, 1000000000, 0)
            )
        with self.assertRaises(ValueError):
            golang_time_object._ParseGolangTimestamp(
                struct.pack(">Bqihb", 2, 63772480949, 0, 60, 60)
            )

    def testCopyFromDateTimeString(self):
        """Tests the CopyFromDateTimeString function."""
        golang_time_object = golang_time.GolangTime()

        golang_time_object.CopyFromDateTimeString("0001-01-01")
        self.assertEqual(golang_time_object._number_of_seconds, 0)
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertIsNone(golang_time_object._time_zone_offset)

        golang_time_object.CopyFromDateTimeString("0001-01-01 00:01:00")
        self.assertEqual(golang_time_object._number_of_seconds, 60)
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertIsNone(golang_time_object._time_zone_offset)

        golang_time_object.CopyFromDateTimeString("0001-01-01 00:00:00.000001")
        self.assertEqual(golang_time_object._number_of_seconds, 0)
        self.assertEqual(golang_time_object._nanoseconds, 1000)
        self.assertIsNone(golang_time_object._time_zone_offset)

        golang_time_object.CopyFromDateTimeString("2000-01-01")
        self.assertEqual(golang_time_object._number_of_seconds, 63082281600)
        self.assertEqual(golang_time_object._nanoseconds, 0)
        self.assertIsNone(golang_time_object._time_zone_offset)

        golang_time_object.CopyFromDateTimeString("2000-01-01 12:23:45.567890")
        self.assertEqual(golang_time_object._number_of_seconds, 63082326225)
        self.assertEqual(golang_time_object._nanoseconds, 567890000)
        self.assertIsNone(golang_time_object._time_zone_offset)
        self.assertEqual(
            golang_time_object.golang_timestamp,
            bytes.fromhex("010000000eafffe8d121d95050ffff"),
        )

        # Matches Go time.Date(2000, 1, 1, 12, 23, 45, 567890000,
        # time.FixedZone("", 3600)).MarshalBinary().
        golang_time_object.CopyFromDateTimeString("2000-01-01 12:23:45.567890+01:00")
        self.assertEqual(golang_time_object._number_of_seconds, 63082326225)
        self.assertEqual(golang_time_object._nanoseconds, 567890000)
        self.assertEqual(golang_time_object._time_zone_offset, 60)
        self.assertEqual(
            golang_time_object.golang_timestamp,
            bytes.fromhex("010000000eafffdac121d95050003c"),
        )

        # Test with invalid date string.
        with self.assertRaises(ValueError):
            golang_time_object.CopyFromDateTimeString("0001:01-01 00:01:00")

        # Test with negative or year-0 date.
        with self.assertRaises(ValueError):
            golang_time_object.CopyFromDateTimeString("-001-01-01 00:01:00")

        with self.assertRaises(ValueError):
            golang_time_object.CopyFromDateTimeString("0000-06-15 12:00:00")

        # -00:01 collides with the Go binary UTC sentinel (-1).
        with self.assertRaises(ValueError):
            golang_time_object.CopyFromDateTimeString("2020-01-01 00:00:00-00:01")

    def testCopyToDateTimeString(self):
        """Test the CopyToDateTimeString function."""
        golang_timestamp = bytes.fromhex("010000000eafffe8d121d95050ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        self.assertEqual(golang_time_object._number_of_seconds, 63082326225)
        self.assertEqual(golang_time_object._nanoseconds, 567890000)
        self.assertEqual(golang_time_object._time_zone_offset, 0)

        date_time_string = golang_time_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2000-01-01 12:23:45.567890000")

        golang_timestamp = bytes.fromhex("010000000eafffe8d10000ddd5ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        self.assertEqual(golang_time_object._number_of_seconds, 63082326225)
        self.assertEqual(golang_time_object._nanoseconds, 56789)
        self.assertEqual(golang_time_object._time_zone_offset, 0)

        date_time_string = golang_time_object.CopyToDateTimeString()
        self.assertEqual(date_time_string, "2000-01-01 12:23:45.000056789")

        golang_time_object = golang_time.GolangTime()
        date_time_string = golang_time_object.CopyToDateTimeString()
        self.assertIsNone(date_time_string)

    def testCopyToSerializableDict(self):
        """Test the CopyToSerializableDict function."""
        golang_timestamp = bytes.fromhex("010000000eafffe8d121d95050ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        expected_serializable_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": (
                b"\x01\x00\x00\x00\x0e\xaf\xff\xe8\xd1\x21\xd9\x50\x50\xff\xff"
            ),
        }
        serializable_dict = golang_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        golang_time_object = golang_time.GolangTime()
        golang_time_object.CopyFromDateTimeString("2000-01-01 12:23:45.567890+01:00")
        expected_serializable_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": bytes.fromhex("010000000eafffdac121d95050003c"),
        }
        serializable_dict = golang_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        golang_time_object = golang_time.GolangTime()
        golang_time_object.CopyFromDateTimeString("2000-01-01 12:23:45.567890")
        expected_serializable_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": bytes.fromhex("010000000eafffe8d121d95050ffff"),
            "time_zone_offset": None,
        }
        serializable_dict = golang_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)

        golang_time_object = golang_time.GolangTime()
        golang_time_object.time_zone_offset = 60
        expected_serializable_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": None,
            "time_zone_offset": 60,
        }
        serializable_dict = golang_time_object.CopyToSerializableDict()
        self.assertEqual(serializable_dict, expected_serializable_dict)


if __name__ == "__main__":
    unittest.main()
