#!/usr/bin/env python3
"""Script to generate date and time values documentation from source."""

import argparse
import dataclasses
import inspect
import os
import sys

# Ensure the repository root is on sys.path when invoked directly.
_REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPOSITORY_ROOT not in sys.path:
    sys.path.insert(0, _REPOSITORY_ROOT)

import dfdatetime  # pylint: disable=wrong-import-position
from dfdatetime import definitions  # pylint: disable=wrong-import-position
from dfdatetime import factory  # pylint: disable=wrong-import-position


@dataclasses.dataclass
class DateTimeValuesDescriptor:
    """Descriptor of a date and time values class.

    Attributes:
      also_see (list[str]): reference URLs extracted from the class docstring.
      class_name (str): name of the date and time values class.
      default_precision (str): default precision constant value, or None.
      description (str): Markdown-formatted description extracted from the
          class docstring.
      epoch (str): epoch date formatted as YYYY-MM-DD, or None.
      maximum_timestamp (int): maximum supported integer timestamp, or None.
      maximum_year (int): maximum supported year, or None.
      minimum_timestamp (int): minimum supported integer timestamp, or None.
      minimum_year (int): minimum supported year, or None.
      module_name (str): fully qualified module name of the class.
      summary (str): one-line summary extracted from the class docstring.
    """

    also_see: list = dataclasses.field(default_factory=list)
    class_name: str = None
    default_precision: str = None
    description: str = ""
    epoch: str = None
    maximum_timestamp: int = None
    maximum_year: int = None
    minimum_timestamp: int = None
    minimum_year: int = None
    module_name: str = None
    summary: str = ""


class DateTimeValuesDocumentationGenerator:
    """Generator for date and time values Markdown documentation."""

    _DOCSTRING_STOP_SECTIONS = frozenset(
        [
            "Args:",
            "Attributes:",
            "Raises:",
            "Returns:",
        ]
    )

    _PRECISION_DESCRIPTIONS = {
        definitions.PRECISION_1_DAY: "1 day",
        definitions.PRECISION_1_HOUR: "1 hour",
        definitions.PRECISION_1_MINUTE: "1 minute",
        definitions.PRECISION_2_SECONDS: "2 seconds",
        definitions.PRECISION_1_SECOND: "1 second",
        definitions.PRECISION_100_MILLISECONDS: "100 milliseconds",
        definitions.PRECISION_10_MILLISECONDS: "10 milliseconds",
        definitions.PRECISION_1_MILLISECOND: "1 millisecond",
        definitions.PRECISION_100_MICROSECONDS: "100 microseconds",
        definitions.PRECISION_10_MICROSECONDS: "10 microseconds",
        definitions.PRECISION_1_MICROSECOND: "1 microsecond",
        definitions.PRECISION_100_NANOSECONDS: "100 nanoseconds",
        definitions.PRECISION_10_NANOSECONDS: "10 nanoseconds",
        definitions.PRECISION_1_NANOSECOND: "1 nanosecond",
    }

    def _FormatBounds(self, minimum, maximum):
        """Formats numeric lower and upper bounds for Markdown output.

        Args:
          minimum (Optional[int]): lower bound value.
          maximum (Optional[int]): upper bound value.

        Returns:
          str: formatted bounds string, or None if neither bound is set.
        """
        if minimum is not None and maximum is not None:
            return f"`{minimum:d}` through `{maximum:d}`"
        if minimum is not None:
            return f"minimum `{minimum:d}`"
        if maximum is not None:
            return f"maximum `{maximum:d}`"
        return None

    def _FormatDescriptionLines(self, lines):
        """Formats docstring body lines as clean Markdown.

        Wraps C-style struct blocks in fenced code blocks and normalizes
        indented bullet lists so they render properly in Markdown.

        Args:
          lines (list[str]): docstring body lines.

        Returns:
          str: Markdown-formatted description.
        """
        formatted_lines = []
        in_struct_block = False
        list_base_indent = None

        for line in lines:
            stripped = line.strip()

            if in_struct_block:
                formatted_lines.append(line.rstrip())
                if stripped == "}":
                    formatted_lines.append("```")
                    in_struct_block = False
                continue

            if stripped.startswith("struct ") and stripped.endswith("{"):
                if formatted_lines and formatted_lines[-1] != "":
                    formatted_lines.append("")
                formatted_lines.append("```c")
                formatted_lines.append(stripped)
                in_struct_block = True
                list_base_indent = None
                continue

            if not stripped:
                list_base_indent = None
                if formatted_lines and formatted_lines[-1] != "":
                    formatted_lines.append("")
                continue

            if stripped.startswith("* "):
                indent = len(line) - len(line.lstrip())
                if list_base_indent is None:
                    list_base_indent = indent
                    if formatted_lines and formatted_lines[-1] != "":
                        formatted_lines.append("")
                relative_indent = max(0, indent - list_base_indent)
                formatted_lines.append(f"{' ' * relative_indent:s}{stripped:s}")
                continue

            if list_base_indent is not None:
                indent = len(line) - len(line.lstrip())
                relative_indent = max(0, indent - list_base_indent)
                formatted_lines.append(f"{' ' * relative_indent:s}{stripped:s}")
                continue

            formatted_lines.append(line.rstrip())

        if in_struct_block:
            formatted_lines.append("```")

        while formatted_lines and not formatted_lines[0]:
            formatted_lines.pop(0)
        while formatted_lines and not formatted_lines[-1]:
            formatted_lines.pop()

        return "\n".join(formatted_lines)

    def _FormatPrecision(self, precision):
        """Formats a precision constant for Markdown output.

        Args:
          precision (Optional[str]): precision constant value.

        Returns:
          str: human-readable precision description, or None if not set.
        """
        if precision is None:
            return None

        precision_description = self._PRECISION_DESCRIPTIONS.get(precision)
        if precision_description:
            return f"{precision_description:s} (`{precision:s}`)"
        return f"`{precision:s}`"

    def _ParseDocstring(self, docstring):
        """Parses summary, description, and references from a class docstring.

        Args:
          docstring (Optional[str]): class docstring.

        Returns:
          tuple[str, str, list[str]]: summary line, formatted description, and
              list of reference URLs from the "Also see:" section.
        """
        cleaned = inspect.cleandoc(docstring or "")
        if not cleaned:
            return "", "", []

        lines = cleaned.splitlines()
        summary = lines[0].strip()

        body_lines = []
        also_see = []
        in_also_see = False

        for line in lines[1:]:
            stripped = line.strip()

            if stripped in self._DOCSTRING_STOP_SECTIONS:
                break

            if stripped == "Also see:":
                in_also_see = True
                continue

            if in_also_see:
                if not stripped:
                    continue
                indent = len(line) - len(line.lstrip())
                if indent == 0:
                    in_also_see = False
                    body_lines.append(line)
                else:
                    also_see.append(stripped)
                continue

            body_lines.append(line)

        description = self._FormatDescriptionLines(body_lines)
        return summary, description, also_see

    def GetDateTimeValuesDescriptors(self, date_time_values_types=None):
        """Retrieves descriptors for registered date and time values classes.

        Args:
          date_time_values_types (Optional[list[type]]): date and time values
              classes to describe. If None, uses all classes registered with
              Factory.

        Returns:
          list[DateTimeValuesDescriptor]: descriptors sorted by class name.
        """
        if date_time_values_types is None:
            date_time_values_types = list(
                factory.Factory.GetDateTimeValuesTypes().values()
            )

        descriptors = []
        for cls in sorted(
            date_time_values_types,
            key=lambda item: (item.__name__.lower(), item.__name__),
        ):
            summary, description, also_see = self._ParseDocstring(cls.__doc__)

            epoch = getattr(cls, "_EPOCH", None)
            if epoch is not None:
                epoch_string = (
                    f"{epoch.year:04d}-{epoch.month:02d}-{epoch.day_of_month:02d}"
                )
            else:
                epoch_string = None

            descriptor = DateTimeValuesDescriptor(
                also_see=also_see,
                class_name=cls.__name__,
                default_precision=getattr(cls, "_DEFAULT_PRECISION", None),
                description=description,
                epoch=epoch_string,
                maximum_timestamp=getattr(cls, "_MAXIMUM_TIMESTAMP", None),
                maximum_year=getattr(cls, "_MAXIMUM_YEAR", None),
                minimum_timestamp=getattr(cls, "_MINIMUM_TIMESTAMP", None),
                minimum_year=getattr(cls, "_MINIMUM_YEAR", None),
                module_name=cls.__module__,
                summary=summary,
            )
            descriptors.append(descriptor)

        return descriptors

    def FormatMarkdown(self, descriptors, version=None):
        """Formats date and time values descriptors as Markdown documentation.

        Args:
          descriptors (list[DateTimeValuesDescriptor]): date and time values
              descriptors.
          version (Optional[str]): dfDateTime version string. Defaults to
              dfdatetime.__version__.

        Returns:
          str: Markdown documentation.
        """
        if version is None:
            version = dfdatetime.__version__

        lines = [
            "# Supported date and time values",
            "",
            f"The information below is generated from dfDateTime version {version:s}.",
            "",
            "## Overview",
            "",
            "Class | Module | Default precision | Epoch | Description",
            "--- | --- | --- | --- | ---",
        ]

        for descriptor in descriptors:
            precision_text = self._FormatPrecision(descriptor.default_precision) or "-"
            epoch_text = f"`{descriptor.epoch:s}`" if descriptor.epoch else "-"
            summary_text = descriptor.summary.replace("|", "\\|")
            lines.append(
                f"`{descriptor.class_name:s}` | `{descriptor.module_name:s}` | "
                f"{precision_text:s} | {epoch_text:s} | {summary_text:s}"
            )

        lines.extend(
            [
                "",
                "## Details",
                "",
            ]
        )

        for descriptor in descriptors:
            lines.append(f"### {descriptor.class_name:s}")
            lines.append("")

            if descriptor.summary:
                lines.append(descriptor.summary)
                lines.append("")

            precision_text = (
                self._FormatPrecision(descriptor.default_precision) or "None"
            )
            lines.extend(
                [
                    "Attribute | Value",
                    "--- | ---",
                    f"Module | `{descriptor.module_name:s}`",
                    f"Default precision | {precision_text:s}",
                ]
            )

            if descriptor.epoch is not None:
                lines.append(f"Epoch | `{descriptor.epoch:s}`")

            timestamp_bounds = self._FormatBounds(
                descriptor.minimum_timestamp, descriptor.maximum_timestamp
            )
            if timestamp_bounds is not None:
                lines.append(f"Timestamp bounds | {timestamp_bounds:s}")

            year_bounds = self._FormatBounds(
                descriptor.minimum_year, descriptor.maximum_year
            )
            if year_bounds is not None:
                lines.append(f"Year bounds | {year_bounds:s}")

            lines.append("")

            if descriptor.description:
                lines.append(descriptor.description)
                lines.append("")

            if descriptor.also_see:
                lines.append("#### Also see")
                lines.append("")
                for reference in descriptor.also_see:
                    if reference.startswith(("http://", "https://")):
                        lines.append(f"* [{reference:s}]({reference:s})")
                    else:
                        lines.append(f"* {reference:s}")
                lines.append("")

        while lines and not lines[-1]:
            lines.pop()

        return "\n".join(lines) + "\n"


def Main(arguments=None):
    """The main program function.

    Args:
      arguments (Optional[list[str]]): command line arguments.

    Returns:
      int: exit code that is provided to sys.exit().
    """
    argument_parser = argparse.ArgumentParser(
        description=(
            "Generate documentation for dfDateTime date and time values from source."
        )
    )
    argument_parser.add_argument(
        "-o",
        "--output",
        dest="output",
        action="store",
        metavar="PATH",
        default=None,
        help="path of the Markdown file to write (defaults to stdout).",
    )

    options = argument_parser.parse_args(arguments)

    generator = DateTimeValuesDocumentationGenerator()
    descriptors = generator.GetDateTimeValuesDescriptors()
    if not descriptors:
        print("Unable to determine date and time values.", file=sys.stderr)
        return 1

    output_text = generator.FormatMarkdown(descriptors)

    if options.output:
        with open(options.output, "w", encoding="utf-8") as file_object:
            file_object.write(output_text)
    else:
        sys.stdout.write(output_text)

    return 0


if __name__ == "__main__":
    sys.exit(Main())
