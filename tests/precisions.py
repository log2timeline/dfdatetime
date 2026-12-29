#!/usr/bin/env python3
"""Tests for date and time precision helpers."""

import decimal
import unittest

from dfdatetime import definitions
from dfdatetime import precisions


class NormalizeFractionOfSecondTest(unittest.TestCase):
    """Tests for the NormalizeFractionOfSecond function."""

    def testNormalizeFractionOfSecond(self):
        """Tests the NormalizeFractionOfSecond function."""
        self.assertEqual(
            precisions.NormalizeFractionOfSecond(decimal.Decimal("0.25")),
            decimal.Decimal("0.25"),
        )
        self.assertEqual(
            precisions.NormalizeFractionOfSecond(0.29),
            decimal.Decimal("0.29"),
        )
        self.assertEqual(
            precisions.NormalizeFractionOfSecond(0),
            decimal.Decimal("0"),
        )

        for invalid_value in (
            -0.1,
            1.0,
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
            False,
            True,
            "0.5",
        ):
            with self.assertRaises(ValueError):
                precisions.NormalizeFractionOfSecond(invalid_value)


class DateTimePrecisionHelperTest(unittest.TestCase):
    """Tests for the date time precision helper interface."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.DateTimePrecisionHelper

        with self.assertRaises(NotImplementedError):
            precision_helper.CopyNanosecondsToFractionOfSecond(0)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.DateTimePrecisionHelper

        with self.assertRaises(NotImplementedError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 0.5)


class SecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the seconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.SecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(123456)
        self.assertEqual(fraction_of_second, 0.0)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.SecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456)

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
        ):
            with self.assertRaises(ValueError):
                precision_helper.CopyToDateTimeString(
                    (2018, 1, 2, 19, 45, 12), invalid_fraction
                )


class CentisecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the centiseconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.CentisecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            123456789
        )
        self.assertEqual(fraction_of_second, decimal.Decimal("0.12"))

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.CentisecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.12")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456)

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
        ):
            with self.assertRaises(ValueError):
                precision_helper.CopyToDateTimeString(
                    (2018, 1, 2, 19, 45, 12), invalid_fraction
                )


class MillisecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the milliseconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.MillisecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            123456789
        )
        self.assertEqual(fraction_of_second, decimal.Decimal("0.123"))

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.MillisecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.123")

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.29
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.290")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456)

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
            False,
        ):
            with self.assertRaises(ValueError):
                precision_helper.CopyToDateTimeString(
                    (2018, 1, 2, 19, 45, 12), invalid_fraction
                )


class DecimillisecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the decimilliseconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.DecimillisecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            123456789
        )
        self.assertEqual(fraction_of_second, decimal.Decimal("0.1234"))

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.DecimillisecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.1234")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456)

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
        ):
            with self.assertRaises(ValueError):
                precision_helper.CopyToDateTimeString(
                    (2018, 1, 2, 19, 45, 12), invalid_fraction
                )


class MicrosecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the microseconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.MicrosecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            123456789
        )
        self.assertEqual(fraction_of_second, decimal.Decimal("0.123456"))

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.MicrosecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.123456")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456)

        for invalid_fraction in (
            float("nan"),
            float("inf"),
            decimal.Decimal("NaN"),
            decimal.Decimal("sNaN"),
        ):
            with self.assertRaises(ValueError):
                precision_helper.CopyToDateTimeString(
                    (2018, 1, 2, 19, 45, 12), invalid_fraction
                )


class NanosecondsPrecisionHelperTest(unittest.TestCase):
    """Tests for the nanoseconds precision helper."""

    def testCopyNanosecondsToFractionOfSecond(self):
        """Tests the CopyNanosecondsToFractionOfSecond function."""
        precision_helper = precisions.NanosecondsPrecisionHelper

        fraction_of_second = precision_helper.CopyNanosecondsToFractionOfSecond(
            123456789
        )
        self.assertEqual(fraction_of_second, decimal.Decimal("0.123456789"))

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(-1)

        with self.assertRaises(ValueError):
            precision_helper.CopyNanosecondsToFractionOfSecond(1000000000)

    def testCopyToDateTimeString(self):
        """Tests the CopyToDateTimeString function."""
        precision_helper = precisions.NanosecondsPrecisionHelper

        date_time_string = precision_helper.CopyToDateTimeString(
            (2018, 1, 2, 19, 45, 12), 0.123456789
        )
        self.assertEqual(date_time_string, "2018-01-02 19:45:12.123456789")

        with self.assertRaises(ValueError):
            precision_helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), 4.123456789)


class PrecisionHelperFactoryTest(unittest.TestCase):
    """Tests for the date time precision helper factory."""

    def testCreatePrecisionHelper(self):
        """Tests the CreatePrecisionHelper function."""
        precision_helper = precisions.PrecisionHelperFactory.CreatePrecisionHelper(
            definitions.PRECISION_1_MICROSECOND
        )

        self.assertIsNotNone(precision_helper)

        for precision_value in definitions.PRECISION_VALUES:
            helper = precisions.PrecisionHelperFactory.CreatePrecisionHelper(
                precision_value
            )
            self.assertIsNotNone(helper)
            fraction = helper.CopyNanosecondsToFractionOfSecond(123456789)
            self.assertIsNotNone(
                helper.CopyToDateTimeString((2018, 1, 2, 19, 45, 12), fraction)
            )

        with self.assertRaises(ValueError):
            precisions.PrecisionHelperFactory.CreatePrecisionHelper("bogus")


if __name__ == "__main__":
    unittest.main()
