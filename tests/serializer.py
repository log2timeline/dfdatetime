#!/usr/bin/env python3
"""Tests for the date and time values serializer."""

import decimal
import unittest

from dfdatetime import definitions
from dfdatetime import dotnet_datetime
from dfdatetime import fake_time
from dfdatetime import fat_date_time
from dfdatetime import filetime
from dfdatetime import golang_time
from dfdatetime import posix_time
from dfdatetime import rfc2579_date_time
from dfdatetime import semantic_time
from dfdatetime import serializer
from dfdatetime import systemtime
from dfdatetime import time_elements


class SerializerTest(unittest.TestCase):
    """Tests for the date and time values serializer."""

    def testConvertDateTimeValuesToJSON(self):
        """Test ConvertDateTimeValuesToJSON function."""
        posix_time_object = posix_time.PosixTime(timestamp=1281643591)

        expected_json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(posix_time_object)
        self.assertEqual(json_dict, expected_json_dict)

        posix_time_object.is_local_time = True
        posix_time_object.time_zone_hint = "Europe/Amsterdam"

        expected_json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "is_local_time": True,
            "time_zone_hint": "Europe/Amsterdam",
            "timestamp": 1281643591,
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(posix_time_object)
        self.assertEqual(json_dict, expected_json_dict)

        posix_time_object = posix_time.PosixTime(
            timestamp=1281643591, time_zone_offset=60
        )

        expected_json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
            "time_zone_offset": 60,
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(posix_time_object)
        self.assertEqual(json_dict, expected_json_dict)

        never_time_object = semantic_time.Never()

        expected_json_dict = {
            "__class_name__": "Never",
            "__type__": "DateTimeValues",
            "string": "Never",
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(never_time_object)
        self.assertEqual(json_dict, expected_json_dict)

        dotnet_datetime_object = dotnet_datetime.DotNetDateTime(
            timestamp=637433719321230000
        )

        expected_json_dict = {
            "__class_name__": "DotNetDateTime",
            "__type__": "DateTimeValues",
            "timestamp": 637433719321230000,
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            dotnet_datetime_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        fat_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        expected_json_dict = {
            "__class_name__": "FATDateTime",
            "__type__": "DateTimeValues",
            "fat_date_time": 2832219404,
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            fat_date_time_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        golang_timestamp = bytes.fromhex("01000000000000000200000003ffff")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)

        expected_json_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": (
                b"\x01\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x03\xff\xff"
            ),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_time_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        rfc2579_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 0)
        )

        expected_json_dict = {
            "__class_name__": "RFC2579DateTime",
            "__type__": "DateTimeValues",
            "rfc2579_date_time_tuple": (2010, 8, 12, 20, 6, 31, 6, "+", 2, 0),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            rfc2579_date_time_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        negative_timezone_rfc2579_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "-", 2, 0)
        )

        expected_json_dict = {
            "__class_name__": "RFC2579DateTime",
            "__type__": "DateTimeValues",
            "rfc2579_date_time_tuple": (2010, 8, 12, 20, 6, 31, 6, "-", 2, 0),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            negative_timezone_rfc2579_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        systemtime_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )

        expected_json_dict = {
            "__class_name__": "Systemtime",
            "__type__": "DateTimeValues",
            "system_time_tuple": (2010, 8, 4, 12, 20, 6, 31, 142),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(systemtime_object)
        self.assertEqual(json_dict, expected_json_dict)

        time_elements_object = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )

        expected_json_dict = {
            "__class_name__": "TimeElements",
            "__type__": "DateTimeValues",
            "is_delta": True,
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            time_elements_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        time_elements_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 546)
        )

        expected_json_dict = {
            "__class_name__": "TimeElementsInMilliseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 546),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            time_elements_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        time_elements_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )

        expected_json_dict = {
            "__class_name__": "TimeElementsInMicroseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            time_elements_object
        )
        self.assertEqual(json_dict, expected_json_dict)

        time_elements_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876543)
        )

        expected_json_dict = {
            "__class_name__": "TimeElementsInNanoseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876543),
        }

        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            time_elements_object
        )
        self.assertEqual(json_dict, expected_json_dict)

    def testConvertJSONToDateTimeValues(self):
        """Test ConvertJSONToDateTimeValues function."""
        json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
        }

        expected_date_time_object = posix_time.PosixTime(timestamp=1281643591)

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "is_local_time": True,
            "time_zone_hint": "Europe/Amsterdam",
            "timestamp": 1281643591,
        }

        expected_date_time_object.is_local_time = True
        expected_date_time_object.time_zone_hint = "Europe/Amsterdam"

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
            "time_zone_offset": 60,
        }

        expected_date_time_object = posix_time.PosixTime(
            timestamp=1281643591, time_zone_offset=60
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "Never",
            "__type__": "DateTimeValues",
            "string": "Never",
        }

        expected_date_time_object = semantic_time.Never()

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "DotNetDateTime",
            "__type__": "DateTimeValues",
            "timestamp": 637433719321230000,
        }

        expected_date_time_object = dotnet_datetime.DotNetDateTime(
            timestamp=637433719321230000
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "FATDateTime",
            "__type__": "DateTimeValues",
            "fat_date_time": 2832219404,
        }

        expected_date_time_object = fat_date_time.FATDateTime(fat_date_time=0xA8D03D0C)

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "GolangTime",
            "__type__": "DateTimeValues",
            "golang_timestamp": (
                b"\x01\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x03\xff\xff"
            ),
            "time_zone_offset": 60,
        }

        golang_timestamp = bytes.fromhex("01000000000000000200000003ffff")
        expected_date_time_object = golang_time.GolangTime(
            golang_timestamp=golang_timestamp
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "RFC2579DateTime",
            "__type__": "DateTimeValues",
            "rfc2579_date_time_tuple": (2010, 8, 12, 20, 6, 31, 6, "+", 2, 0),
        }

        expected_date_time_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 0)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "Systemtime",
            "__type__": "DateTimeValues",
            "system_time_tuple": (2010, 8, 4, 12, 20, 6, 31, 142),
        }

        expected_date_time_object = systemtime.Systemtime(
            system_time_tuple=(2010, 8, 4, 12, 20, 6, 31, 142)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "TimeElements",
            "__type__": "DateTimeValues",
            "is_delta": True,
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31),
        }

        expected_date_time_object = time_elements.TimeElements(
            is_delta=True, time_elements_tuple=(2010, 8, 12, 20, 6, 31)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)
        self.assertTrue(date_time_object.is_delta)

        json_dict = {
            "__class_name__": "TimeElementsInMilliseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 546),
        }

        expected_date_time_object = time_elements.TimeElementsInMilliseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 546)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "TimeElementsInMicroseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876),
        }

        expected_date_time_object = time_elements.TimeElementsInMicroseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        json_dict = {
            "__class_name__": "TimeElementsInNanoseconds",
            "__type__": "DateTimeValues",
            "time_elements_tuple": (2010, 8, 12, 20, 6, 31, 429876543),
        }

        expected_date_time_object = time_elements.TimeElementsInNanoseconds(
            time_elements_tuple=(2010, 8, 12, 20, 6, 31, 429876543)
        )

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, expected_date_time_object)

        # Test if is_delta is removed.
        json_dict = {
            "__class_name__": "PosixTime",
            "__type__": "DateTimeValues",
            "timestamp": 1281643591,
            "is_delta": True,
        }

        date_time_object = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertFalse(date_time_object.is_delta)
        self.assertEqual(json_dict["__type__"], "DateTimeValues")
        self.assertEqual(json_dict["__class_name__"], "PosixTime")

        date_time_object2 = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(date_time_object, date_time_object2)

        with self.assertRaises(KeyError):
            json_dict = {"__class_name__": "UnknownType", "__type__": "DateTimeValues"}
            serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)

        with self.assertRaises(KeyError):
            json_dict = {"__type__": "DateTimeValues"}
            serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)

        # Non-default precision round-trips through the serializer.
        filetime_object = filetime.Filetime(
            precision=definitions.PRECISION_1_HOUR, timestamp=0x01CB3A623D0A17CE
        )
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(filetime_object)
        self.assertEqual(json_dict["precision"], definitions.PRECISION_1_HOUR)
        roundtrip_filetime = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertEqual(roundtrip_filetime.precision, definitions.PRECISION_1_HOUR)
        self.assertEqual(roundtrip_filetime, filetime_object)

        # GolangTime preserves metadata and overridden time_zone_offset.
        golang_timestamp = bytes.fromhex("010000000ed922d5b52a627fec003c")
        golang_time_object = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        golang_time_object.is_local_time = True
        golang_time_object.time_zone_hint = "Europe/Amsterdam"
        golang_time_object.time_zone_offset = 120
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_time_object
        )
        roundtrip_golang = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(roundtrip_golang, golang_time_object)
        self.assertTrue(roundtrip_golang.is_local_time)
        self.assertEqual(roundtrip_golang.time_zone_hint, "Europe/Amsterdam")
        self.assertEqual(roundtrip_golang.time_zone_offset, 120)

        # RFC2579DateTime preserves is_local_time and time_zone_hint.
        rfc2579_object = rfc2579_date_time.RFC2579DateTime(
            rfc2579_date_time_tuple=(2010, 8, 12, 20, 6, 31, 6, "+", 2, 0)
        )
        rfc2579_object.is_local_time = True
        rfc2579_object.time_zone_hint = "Europe/Amsterdam"
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(rfc2579_object)
        roundtrip_rfc2579 = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(roundtrip_rfc2579, rfc2579_object)
        self.assertTrue(roundtrip_rfc2579.is_local_time)
        self.assertEqual(roundtrip_rfc2579.time_zone_hint, "Europe/Amsterdam")

        # FakeTime round-trips without double-applying time_zone_offset.
        fake_time_object = fake_time.FakeTime()
        fake_time_object.CopyFromDateTimeString("2010-08-12 21:06:31.546875+01:00")
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(fake_time_object)
        roundtrip_fake = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(roundtrip_fake, fake_time_object)
        self.assertEqual(roundtrip_fake.time_zone_offset, 60)

        # Unset FakeTime round-trips as unset instead of using current clock.
        empty_fake = fake_time.FakeTime(timestamp=None)
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(empty_fake)
        roundtrip_empty_fake = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertIsNone(roundtrip_empty_fake.CopyToDateTimeString())
        self.assertEqual(roundtrip_empty_fake, empty_fake)

        # SemanticTime preserves metadata across serialization.
        semantic_object = semantic_time.Never()
        semantic_object.time_zone_hint = "UTC"
        semantic_object.time_zone_offset = 60
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(semantic_object)
        roundtrip_semantic = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertEqual(roundtrip_semantic.time_zone_hint, "UTC")
        self.assertEqual(roundtrip_semantic.time_zone_offset, 60)

        # Extra precision in SemanticTime JSON is ignored on deserialization.
        semantic_json = {
            "__class_name__": "SemanticTime",
            "__type__": "DateTimeValues",
            "precision": definitions.PRECISION_1_SECOND,
            "string": "Yesterday",
            "time_zone_offset": 60,
        }
        roundtrip_semantic = serializer.Serializer.ConvertJSONToDateTimeValues(
            semantic_json
        )
        self.assertEqual(roundtrip_semantic.string, "Yesterday")
        self.assertEqual(roundtrip_semantic.time_zone_offset, 60)

        # Explicit UTC time_zone_offset=0 round-trips with is_local_time=True.
        local_utc_posix = posix_time.PosixTime(time_zone_offset=0, timestamp=1281643591)
        local_utc_posix.is_local_time = True
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(local_utc_posix)
        roundtrip_local_utc = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertEqual(roundtrip_local_utc.time_zone_offset, 0)
        self.assertEqual(
            roundtrip_local_utc.CopyToDateTimeStringISO8601(),
            local_utc_posix.CopyToDateTimeStringISO8601(),
        )

        # GolangTime preserves a time_zone_offset override to None.
        golang_none_tz = golang_time.GolangTime(golang_timestamp=golang_timestamp)
        golang_none_tz.time_zone_offset = None
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(golang_none_tz)
        roundtrip_golang_none = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertIsNone(roundtrip_golang_none.time_zone_offset)
        self.assertEqual(roundtrip_golang_none, golang_none_tz)

        # GolangTime initialized from CopyFromDateTimeString round-trips cleanly.
        golang_from_string = golang_time.GolangTime()
        golang_from_string.CopyFromDateTimeString("2000-01-01 12:23:45.567890+01:00")
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_from_string
        )
        roundtrip_golang_from_string = (
            serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        )
        self.assertEqual(roundtrip_golang_from_string, golang_from_string)
        self.assertEqual(
            roundtrip_golang_from_string.CopyToDateTimeString(),
            "2000-01-01 12:23:45.567890000+01:00",
        )
        self.assertEqual(
            roundtrip_golang_from_string.CopyToDateTimeStringISO8601(),
            "2000-01-01T12:23:45.567890000+01:00",
        )
        self.assertEqual(
            roundtrip_golang_from_string.GetPlasoTimestamp(),
            golang_from_string.GetPlasoTimestamp(),
        )
        self.assertEqual(roundtrip_golang_from_string.time_zone_offset, 60)

        golang_from_string_utc = golang_time.GolangTime()
        golang_from_string_utc.CopyFromDateTimeString("2000-01-01 12:23:45.567890")
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_from_string_utc
        )
        roundtrip_golang_from_string_utc = (
            serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        )
        self.assertEqual(roundtrip_golang_from_string_utc, golang_from_string_utc)
        self.assertEqual(
            roundtrip_golang_from_string_utc.CopyToDateTimeString(),
            "2000-01-01 12:23:45.567890000",
        )
        self.assertEqual(
            roundtrip_golang_from_string_utc.GetPlasoTimestamp(),
            golang_from_string_utc.GetPlasoTimestamp(),
        )
        self.assertIsNone(roundtrip_golang_from_string_utc.time_zone_offset)

        # Negative offset, explicit +00:00, post-parse override, and unset
        # GolangTime with time_zone_offset round-trip cleanly.
        golang_from_string_neg = golang_time.GolangTime()
        golang_from_string_neg.CopyFromDateTimeString(
            "2000-01-01 12:23:45.567890-05:00"
        )
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_from_string_neg
        )
        self.assertEqual(
            json_dict["golang_timestamp"],
            bytes.fromhex("010000000eb0002f2121d95050fed4"),
        )
        roundtrip_neg = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(roundtrip_neg, golang_from_string_neg)
        self.assertEqual(
            roundtrip_neg.CopyToDateTimeStringISO8601(),
            "2000-01-01T12:23:45.567890000-05:00",
        )
        self.assertEqual(roundtrip_neg.time_zone_offset, -300)

        golang_from_string_zero = golang_time.GolangTime()
        golang_from_string_zero.CopyFromDateTimeString(
            "2000-01-01 12:23:45.567890+00:00"
        )
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_from_string_zero
        )
        self.assertEqual(
            json_dict["golang_timestamp"],
            bytes.fromhex("010000000eafffe8d121d950500000"),
        )
        roundtrip_zero = serializer.Serializer.ConvertJSONToDateTimeValues(json_dict)
        self.assertEqual(roundtrip_zero, golang_from_string_zero)
        self.assertEqual(
            roundtrip_zero.CopyToDateTimeStringISO8601(),
            "2000-01-01T12:23:45.567890000+00:00",
        )
        self.assertEqual(roundtrip_zero.time_zone_offset, 0)

        golang_from_string_override = golang_time.GolangTime()
        golang_from_string_override.CopyFromDateTimeString(
            "2000-01-01 12:23:45.567890+01:00"
        )
        golang_from_string_override.time_zone_offset = 120
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(
            golang_from_string_override
        )
        roundtrip_override = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertEqual(roundtrip_override, golang_from_string_override)
        self.assertEqual(
            roundtrip_override.CopyToDateTimeStringISO8601(),
            "2000-01-01T12:23:45.567890000+02:00",
        )
        self.assertEqual(
            roundtrip_override.GetPlasoTimestamp(),
            golang_from_string_override.GetPlasoTimestamp(),
        )
        self.assertEqual(roundtrip_override.time_zone_offset, 120)

        empty_golang_tz = golang_time.GolangTime()
        empty_golang_tz.time_zone_offset = 60
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(empty_golang_tz)
        roundtrip_empty_golang = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertIsNone(roundtrip_empty_golang.CopyToDateTimeString())
        self.assertEqual(roundtrip_empty_golang.time_zone_offset, 60)

        empty_rfc2579_tz = rfc2579_date_time.RFC2579DateTime()
        empty_rfc2579_tz.time_zone_offset = 60
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(empty_rfc2579_tz)
        roundtrip_empty_rfc2579 = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertIsNone(roundtrip_empty_rfc2579.CopyToDateTimeString())
        self.assertEqual(roundtrip_empty_rfc2579.time_zone_offset, 60)

        # RFC2579DateTime without a time zone offset preserves time_zone_offset=None.
        local_rfc2579 = rfc2579_date_time.RFC2579DateTime()
        local_rfc2579.CopyFromDateTimeString("2020-06-15 12:34:56.1")
        local_rfc2579.is_local_time = True
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(local_rfc2579)
        roundtrip_local_rfc2579 = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertIsNone(roundtrip_local_rfc2579.time_zone_offset)
        self.assertTrue(roundtrip_local_rfc2579.is_local_time)
        self.assertEqual(
            roundtrip_local_rfc2579.CopyToDateTimeString(),
            "2020-06-15 12:34:56.1",
        )
        self.assertEqual(
            roundtrip_local_rfc2579.CopyToDateTimeStringISO8601(),
            "2020-06-15T12:34:56.1",
        )

        # TimeElementsWithFractionOfSecond round-trips with fraction and is_delta.
        fraction_object = time_elements.TimeElementsWithFractionOfSecond(
            fraction_of_second=decimal.Decimal("0.5"),
            is_delta=True,
            precision=definitions.PRECISION_1_MILLISECOND,
            time_elements_tuple=(2020, 1, 1, 0, 0, 0),
        )
        json_dict = serializer.Serializer.ConvertDateTimeValuesToJSON(fraction_object)
        roundtrip_fraction = serializer.Serializer.ConvertJSONToDateTimeValues(
            json_dict
        )
        self.assertEqual(roundtrip_fraction, fraction_object)
        self.assertEqual(roundtrip_fraction.fraction_of_second, decimal.Decimal("0.5"))
        self.assertTrue(roundtrip_fraction.is_delta)
        self.assertEqual(
            roundtrip_fraction.precision, definitions.PRECISION_1_MILLISECOND
        )

        # Invalid __type__ is rejected.
        with self.assertRaises(ValueError):
            serializer.Serializer.ConvertJSONToDateTimeValues(
                {
                    "__class_name__": "PosixTime",
                    "__type__": "NotADateTime",
                    "timestamp": 0,
                }
            )


if __name__ == "__main__":
    unittest.main()
