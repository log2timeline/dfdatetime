#!/usr/bin/env python3
"""Tests for the date and time values documentation export script."""

import io
import os
import tempfile
import unittest
from unittest import mock

from dfdatetime import definitions
from dfdatetime import factory
from dfdatetime import interface
from utils import export_date_time_values


class _SampleDateTimeValues(interface.DateTimeValues):
    """Sample timestamp.

    Sample description with a list:
      * item one
        * nested item
      * item two

    struct {
        uint32_t value
    }

    Also see:
      https://example.com/spec

    Attributes:
      is_local_time (bool): True if the date and time value is in local time.
    """

    _DEFAULT_PRECISION = definitions.PRECISION_1_SECOND
    _EPOCH = interface.DateTimeEpoch(2000, 1, 2)
    _MAXIMUM_TIMESTAMP = 100
    _MAXIMUM_YEAR = 2100
    _MINIMUM_TIMESTAMP = 0
    _MINIMUM_YEAR = 2000

    # pylint: disable=redundant-returns-doc

    def _GetNormalizedTimestamp(self):
        """Retrieves the normalized timestamp.

        Returns:
          decimal.Decimal: None.
        """
        return None

    def CopyFromDateTimeString(self, time_string):
        """Copies a date time value from a date and time string.

        Args:
          time_string (str): date and time string.
        """
        return

    def CopyToDateTimeString(self):
        """Copies the date time value to a date and time string.

        Returns:
          str: None.
        """
        return None

    def CopyToSerializableDict(self):
        """Copies the date time value to a serializable dictionary.

        Returns:
          dict[str, object]: serializable dictionary.
        """
        return {}


class DateTimeValuesDocumentationGeneratorTest(unittest.TestCase):
    """Tests for DateTimeValuesDocumentationGenerator."""

    def testGetDateTimeValuesDescriptors(self):
        """Tests the GetDateTimeValuesDescriptors function."""
        generator = export_date_time_values.DateTimeValuesDocumentationGenerator()
        descriptors = generator.GetDateTimeValuesDescriptors()

        registered_names = sorted(
            factory.Factory.GetDateTimeValuesTypes().keys(),
            key=lambda name: (name.lower(), name),
        )
        descriptor_names = [descriptor.class_name for descriptor in descriptors]
        self.assertEqual(descriptor_names, registered_names)

        descriptors_by_name = {
            descriptor.class_name: descriptor for descriptor in descriptors
        }
        apfs_descriptor = descriptors_by_name["APFSTime"]
        self.assertEqual(apfs_descriptor.module_name, "dfdatetime.apfs_time")
        self.assertEqual(
            apfs_descriptor.default_precision, definitions.PRECISION_1_NANOSECOND
        )
        self.assertEqual(apfs_descriptor.epoch, "1970-01-01")
        self.assertEqual(apfs_descriptor.minimum_timestamp, definitions.INT64_MIN)
        self.assertEqual(apfs_descriptor.maximum_timestamp, definitions.INT64_MAX)
        self.assertEqual(apfs_descriptor.summary, "Apple File System (APFS) timestamp.")

    def testGetDateTimeValuesDescriptorsCustomClass(self):
        """Tests descriptor extraction on a custom DateTimeValues class."""
        generator = export_date_time_values.DateTimeValuesDocumentationGenerator()
        descriptors = generator.GetDateTimeValuesDescriptors(
            date_time_values_types=[_SampleDateTimeValues]
        )

        self.assertEqual(len(descriptors), 1)
        descriptor = descriptors[0]
        self.assertEqual(descriptor.class_name, "_SampleDateTimeValues")
        self.assertEqual(descriptor.summary, "Sample timestamp.")
        self.assertEqual(descriptor.epoch, "2000-01-02")
        self.assertEqual(descriptor.minimum_timestamp, 0)
        self.assertEqual(descriptor.maximum_timestamp, 100)
        self.assertEqual(descriptor.minimum_year, 2000)
        self.assertEqual(descriptor.maximum_year, 2100)
        self.assertEqual(descriptor.also_see, ["https://example.com/spec"])
        self.assertIn("```c\nstruct {\n", descriptor.description)
        self.assertIn(
            "\n* item one\n  * nested item\n* item two\n", descriptor.description
        )
        self.assertNotIn("is_local_time", descriptor.description)

    def testFormatMarkdown(self):
        """Tests the FormatMarkdown function."""
        generator = export_date_time_values.DateTimeValuesDocumentationGenerator()
        descriptors = generator.GetDateTimeValuesDescriptors(
            date_time_values_types=[_SampleDateTimeValues]
        )

        markdown = generator.FormatMarkdown(descriptors, version="20260101")

        self.assertIn("# Supported date and time values\n", markdown)
        self.assertIn(
            "The information below is generated from dfDateTime version 20260101.",
            markdown,
        )
        self.assertIn(
            f"_SampleDateTimeValues | {_SampleDateTimeValues.__module__:s} | "
            "1 second (1s) | 2000-01-02 | Sample timestamp.",
            markdown,
        )
        self.assertIn("Timestamp bounds | 0 through 100", markdown)
        self.assertIn("Year bounds | 2000 through 2100", markdown)
        self.assertIn(
            "#### Also see\n\n* [https://example.com/spec](https://example.com/spec)",
            markdown,
        )

    def testMainStdoutAndOutputFile(self):
        """Tests the Main function with stdout and --output."""
        stdout_buffer = io.StringIO()
        with mock.patch("sys.stdout", stdout_buffer):
            exit_code = export_date_time_values.Main([])

        self.assertEqual(exit_code, 0)
        stdout_output = stdout_buffer.getvalue()
        self.assertIn("# Supported date and time values", stdout_output)
        self.assertIn("### APFSTime", stdout_output)

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = os.path.join(temp_dir, "output.md")
            exit_code = export_date_time_values.Main(["--output", output_path])
            self.assertEqual(exit_code, 0)

            with open(output_path, "r", encoding="utf-8") as file_object:
                file_output = file_object.read()

            self.assertEqual(file_output, stdout_output)

        stderr_buffer = io.StringIO()
        with (
            mock.patch.object(
                export_date_time_values.DateTimeValuesDocumentationGenerator,
                "GetDateTimeValuesDescriptors",
                return_value=[],
            ),
            mock.patch("sys.stderr", stderr_buffer),
        ):
            exit_code = export_date_time_values.Main([])

        self.assertEqual(exit_code, 1)
        self.assertIn("Unable to determine", stderr_buffer.getvalue())

    def testFormattingEdgeCases(self):
        """Tests formatting edge cases for bounds, docstrings, and references."""
        # pylint: disable=protected-access
        generator = export_date_time_values.DateTimeValuesDocumentationGenerator()

        self.assertEqual(generator._FormatBounds(None, 100), "maximum 100")
        self.assertEqual(generator._FormatPrecision("custom"), "custom")
        self.assertEqual(generator._ParseDocstring(""), ("", "", []))

        summary, description, also_see = generator._ParseDocstring(
            "Summary.\n\nIntro line\nstruct {\n    int x;\n"
        )
        self.assertEqual(summary, "Summary.")
        self.assertIn("Intro line\n\n```c\nstruct {\n", description)
        self.assertTrue(description.endswith("```"))
        self.assertEqual(also_see, [])

        _, description, also_see = generator._ParseDocstring(
            "Summary.\n\nAlso see:\n  RFC 1234\n\nTrailing note.\n"
        )
        self.assertEqual(also_see, ["RFC 1234"])
        self.assertEqual(description, "Trailing note.")

        description = generator._FormatDescriptionLines(["", "Line one."])
        self.assertEqual(description, "Line one.")

        descriptor = export_date_time_values.DateTimeValuesDescriptor(
            also_see=["RFC 1234"],
            class_name="CustomTime",
            module_name="dfdatetime.custom",
            summary="",
        )
        markdown = generator.FormatMarkdown([descriptor], version="20260101")
        self.assertIn("* RFC 1234", markdown)


if __name__ == "__main__":
    unittest.main()
