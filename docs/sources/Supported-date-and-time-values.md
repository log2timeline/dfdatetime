# Supported date and time values

The information below is generated from dfDateTime version 20261219.

## Overview

Class | Module | Default precision | Epoch | Description
--- | --- | --- | --- | ---
`APFSTime` | `dfdatetime.apfs_time` | 1 nanosecond (`1ns`) | `1970-01-01` | Apple File System (APFS) timestamp.
`CocoaTime` | `dfdatetime.cocoa_time` | 1 second (`1s`) | `2001-01-01` | Cocoa timestamp.
`DelphiDateTime` | `dfdatetime.delphi_date_time` | 1 millisecond (`1ms`) | `1899-12-30` | Delphi TDateTime timestamp.
`DotNetDateTime` | `dfdatetime.dotnet_datetime` | 100 nanoseconds (`100ns`) | `0001-01-01` | .NET DateTime ticks.
`FakeTime` | `dfdatetime.fake_time` | 1 microsecond (`1us`) | `1970-01-01` | Fake timestamp.
`FATDateTime` | `dfdatetime.fat_date_time` | 2 seconds (`2s`) | `1980-01-01` | FAT date time.
`FATTimestamp` | `dfdatetime.fat_date_time` | 10 milliseconds (`10ms`) | `1980-01-01` | FAT timestamp.
`Filetime` | `dfdatetime.filetime` | 100 nanoseconds (`100ns`) | `1601-01-01` | FILETIME timestamp.
`GolangTime` | `dfdatetime.golang_time` | 1 nanosecond (`1ns`) | `0001-01-01` | Golang time.Time timestamp.
`HFSTime` | `dfdatetime.hfs_time` | 1 second (`1s`) | `1904-01-01` | HFS timestamp.
`InvalidTime` | `dfdatetime.semantic_time` | - | - | Semantic time that represents invalid.
`JavaTime` | `dfdatetime.java_time` | 1 millisecond (`1ms`) | `1970-01-01` | Java java.util.Date timestamp.
`Never` | `dfdatetime.semantic_time` | - | - | Semantic time that represents never.
`NotSet` | `dfdatetime.semantic_time` | - | - | Semantic time that represents not set.
`OLEAutomationDate` | `dfdatetime.ole_automation_date` | 1 microsecond (`1us`) | `1899-12-30` | OLE Automation date.
`PosixTime` | `dfdatetime.posix_time` | 1 second (`1s`) | `1970-01-01` | POSIX timestamp.
`PosixTimeInMicroseconds` | `dfdatetime.posix_time` | 1 microsecond (`1us`) | `1970-01-01` | POSIX timestamp in microseconds.
`PosixTimeInMilliseconds` | `dfdatetime.posix_time` | 1 millisecond (`1ms`) | `1970-01-01` | POSIX timestamp in milliseconds.
`PosixTimeInNanoseconds` | `dfdatetime.posix_time` | 1 nanosecond (`1ns`) | `1970-01-01` | POSIX timestamp in nanoseconds.
`RFC2579DateTime` | `dfdatetime.rfc2579_date_time` | 100 milliseconds (`100ms`) | - | RFC2579 date-time.
`SemanticTime` | `dfdatetime.semantic_time` | - | - | Semantic time.
`Systemtime` | `dfdatetime.systemtime` | 1 millisecond (`1ms`) | - | SYSTEMTIME structure.
`TimeElements` | `dfdatetime.time_elements` | 1 second (`1s`) | - | Time elements.
`TimeElementsInMicroseconds` | `dfdatetime.time_elements` | 1 microsecond (`1us`) | - | Time elements in microseconds.
`TimeElementsInMilliseconds` | `dfdatetime.time_elements` | 1 millisecond (`1ms`) | - | Time elements in milliseconds.
`TimeElementsInNanoseconds` | `dfdatetime.time_elements` | 1 nanosecond (`1ns`) | - | Time elements in nanoseconds.
`TimeElementsWithFractionOfSecond` | `dfdatetime.time_elements` | 1 second (`1s`) | - | Time elements with a fraction of second interface.
`UUIDTime` | `dfdatetime.uuid_time` | 100 nanoseconds (`100ns`) | `1582-10-15` | UUID version 1 timestamp.
`WebKitTime` | `dfdatetime.webkit_time` | 1 microsecond (`1us`) | `1601-01-01` | WebKit timestamp.

## Details

### APFSTime

Apple File System (APFS) timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.apfs_time`
Default precision | 1 nanosecond (`1ns`)
Epoch | `1970-01-01`
Timestamp bounds | `-9223372036854775808` through `9223372036854775807`

The APFS timestamp is a signed 64-bit integer that contains the number of
nanoseconds since 1970-01-01 00:00:00 (supported date range:
1677-09-21 00:12:43.145224192 through 2262-04-11 23:47:16.854775807).
The time zone is externally represented, typically UTC.

### CocoaTime

Cocoa timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.cocoa_time`
Default precision | 1 second (`1s`)
Epoch | `2001-01-01`

The Cocoa timestamp is a 32-bit or 64-bit floating point value that
contains the number of seconds since 2001-01-01 00:00:00 (also known as
the Cocoa epoch). Negative values represent date and times predating the
Cocoa epoch. The time zone is externally represented, typically UTC.

#### Also see

* [https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/DatesAndTimes/Articles/dtDates.html](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/DatesAndTimes/Articles/dtDates.html)
* [https://developer.apple.com/documentation/foundation/nsdate](https://developer.apple.com/documentation/foundation/nsdate)

### DelphiDateTime

Delphi TDateTime timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.delphi_date_time`
Default precision | 1 millisecond (`1ms`)
Epoch | `1899-12-30`
Year bounds | `1` through `9999`

The Delphi TDateTime timestamp is a floating point value that contains
the number of days since 1899-12-30 00:00:00 (also known as the epoch),
where the fractional part represents the fraction of a day since midnight.
Negative values represent date and times predating the epoch. The time
zone is externally represented, typically UTC.

The supported date range is 0001-01-01 00:00:00.000 through
9999-12-31 23:59:59.999.

### DotNetDateTime

.NET DateTime ticks.

Attribute | Value
--- | ---
Module | `dfdatetime.dotnet_datetime`
Default precision | 100 nanoseconds (`100ns`)
Epoch | `0001-01-01`
Timestamp bounds | `0` through `18446744073709551615`
Year bounds | `1` through `9999`

The .NET DateTime timestamp is a 64-bit integer that contains the date and
time as the number of 100-nanosecond intervals since 0001-01-01 00:00:00
in the proleptic Gregorian Calendar. The .NET DateTime range is
0001-01-01 00:00:00.0000000 through 9999-12-31 23:59:59.9999999. The time
zone is externally represented, typically UTC.

#### Also see

* [https://learn.microsoft.com/en-us/dotnet/api/system.datetime?view=net-8.0](https://learn.microsoft.com/en-us/dotnet/api/system.datetime?view=net-8.0)
* [https://learn.microsoft.com/en-us/dotnet/api/system.datetime.ticks?view=net-8.0](https://learn.microsoft.com/en-us/dotnet/api/system.datetime.ticks?view=net-8.0)

### FakeTime

Fake timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.fake_time`
Default precision | 1 microsecond (`1us`)
Epoch | `1970-01-01`

The fake timestamp is intended for testing purposes. On initialization
it contains the current time in UTC in microsecond precision.

### FATDateTime

FAT date time.

Attribute | Value
--- | ---
Module | `dfdatetime.fat_date_time`
Default precision | 2 seconds (`2s`)
Epoch | `1980-01-01`
Year bounds | `1980` through `2107`

The FAT date time is mainly used in DOS/Windows file formats and FAT.

The FAT date and time is a 32-bit value containing two 16-bit values:

* The date (lower 16-bit).
  * bits 0 - 4: day of month, where 1 represents the first day
  * bits 5 - 8: month of year, where 1 represents January
  * bits 9 - 15: year since 1980
* The time of day (upper 16-bit).
  * bits 0 - 4: seconds (in 2 second intervals)
  * bits 5 - 10: minutes
  * bits 11 - 15: hours

The supported date range is 1980-01-01 00:00:00 through
2107-12-31 23:59:58 (sometimes 2099-12-31 23:59:58 is defined as the
upper bound of DOS date and time).

The FAT date time has no time zone information and is typically stored
in the local time of the computer.

#### Also see

* [https://en.wikipedia.org/wiki/File_Allocation_Table](https://en.wikipedia.org/wiki/File_Allocation_Table)
* [https://en.wikipedia.org/wiki/Time_formatting_and_storage_bugs#2100](https://en.wikipedia.org/wiki/Time_formatting_and_storage_bugs#2100)
* [https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-dosdatetimetofiletime](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-dosdatetimetofiletime)

### FATTimestamp

FAT timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.fat_date_time`
Default precision | 10 milliseconds (`10ms`)
Epoch | `1980-01-01`
Timestamp bounds | minimum `0`
Year bounds | `1980` through `2107`

The FAT timestamp is an unsigned integer that contains the number of
10-millisecond intervals since 1980-01-01 00:00:00 (also known as
the FAT date time epoch).

### Filetime

FILETIME timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.filetime`
Default precision | 100 nanoseconds (`100ns`)
Epoch | `1601-01-01`
Timestamp bounds | `0` through `18446744073709551615`
Year bounds | minimum `1601`

The FILETIME timestamp is a 64-bit integer that contains the number
of 100-nanosecond intervals since 1601-01-01 00:00:00. The time zone
is externally represented, typically UTC.

Do not confuse this with the FILETIME structure that consists of
2 x 32-bit integers and is presumed to be unsigned.

An empty (or unset) FILETIME timestamp can be represented by 0, and
values such as {0xffffffff, 0xffffffff} can carry special meaning
depending on the context in which the timestamp is used.

#### Also see

* [https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime)

### GolangTime

Golang time.Time timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.golang_time`
Default precision | 1 nanosecond (`1ns`)
Epoch | `0001-01-01`

A Golang time.Time timestamp contains the number of nanoseconds since
January 1, 1 UTC. Depending on the version of the timestamp, the time
zone is stored in minutes or seconds relative to UTC.

A serialized version 1 Golang time.Time timestamp is a 15 byte value
that consists of:

* byte 0 - version as an 8-bit integer.
* bytes 1-8 - number of seconds since January 1, 1 as a big-endian signed
    integer.
* bytes 9-12 - fraction of second, number of nanoseconds as a big-endian
    signed integer.
* bytes 13-14 - time zone offset in minutes as a 16-bit big-endian integer,
    where -1 represents UTC.

A serialized version 2 Golang time.Time timestamp is a 16 byte value
that consists of:

* byte 0 - version as an 8-bit integer.
* bytes 1-8 - number of seconds since January 1, 1 as a big-endian signed
    integer.
* bytes 9-12 - fraction of second, number of nanoseconds as a big-endian
    signed integer.
* bytes 13-14 - time zone offset in minutes as a 16-bit big-endian integer,
    where -1 represents UTC.
* byte 15 - time zone offset in seconds as an 8-bit integer.

#### Also see

* [https://cs.opensource.google/go/go/+/master:src/time/time.go](https://cs.opensource.google/go/go/+/master:src/time/time.go)

### HFSTime

HFS timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.hfs_time`
Default precision | 1 second (`1s`)
Epoch | `1904-01-01`
Timestamp bounds | `0` through `4294967295`
Year bounds | `1904` through `2040`

The HFS timestamp is an unsigned 32-bit integer that contains the number of
seconds since 1904-01-01 00:00:00 (supported date range: 1904-01-01 00:00:00
through 2040-02-06 06:28:15). In HFS the timestamp is typically in local
time and in HFS+/HFSX in UTC, depending on the context in which it is used.

An empty (or unset) HFS timestamp can be represented by 0, depending on
context.

#### Also see

* [https://en.wikipedia.org/wiki/HFS_Plus](https://en.wikipedia.org/wiki/HFS_Plus)
* [https://developer.apple.com/library/archive/technotes/tn/tn1150.html](https://developer.apple.com/library/archive/technotes/tn/tn1150.html)

### InvalidTime

Semantic time that represents invalid.

Attribute | Value
--- | ---
Module | `dfdatetime.semantic_time`
Default precision | None

### JavaTime

Java java.util.Date timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.java_time`
Default precision | 1 millisecond (`1ms`)
Epoch | `1970-01-01`
Timestamp bounds | `-9223372036854775808` through `9223372036854775807`

The Java java.util.Date timestamp is a signed 64-bit integer that contains
the number of milliseconds since 1970-01-01 00:00:00 (also known as the
POSIX epoch). Negative values represent date and times predating the POSIX
epoch.

#### Also see

* [https://docs.oracle.com/javase/8/docs/api/java/util/Date.html](https://docs.oracle.com/javase/8/docs/api/java/util/Date.html)

### Never

Semantic time that represents never.

Attribute | Value
--- | ---
Module | `dfdatetime.semantic_time`
Default precision | None

### NotSet

Semantic time that represents not set.

Attribute | Value
--- | ---
Module | `dfdatetime.semantic_time`
Default precision | None

### OLEAutomationDate

OLE Automation date.

Attribute | Value
--- | ---
Module | `dfdatetime.ole_automation_date`
Default precision | 1 microsecond (`1us`)
Epoch | `1899-12-30`

The OLE Automation date (also known as Floatingtime or Application time) is
a floating point value that contains the number of days since 1899-12-30
(also known as the OLE Automation date epoch), and the fractional part
represents the fraction of a day since midnight. Negative values represent
date and times predating the OLE Automation date epoch, where the integral
part counts the days before the epoch and the fractional part is still the
time of day, for example -1.25 is 1899-12-29 06:00.

#### Also see

* [https://learn.microsoft.com/en-us/dotnet/api/system.datetime.tooadate?view=net-8.0](https://learn.microsoft.com/en-us/dotnet/api/system.datetime.tooadate?view=net-8.0)

### PosixTime

POSIX timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.posix_time`
Default precision | 1 second (`1s`)
Epoch | `1970-01-01`

The POSIX timestamp is a signed integer that contains the number of
seconds since 1970-01-01 00:00:00 (also known as the POSIX epoch).
Negative values represent date and times predating the POSIX epoch.

The POSIX timestamp was initially 32-bit (covering 1901-12-13 20:45:52
through 2038-01-19 03:14:07), though 64-bit variants are commonly used.
An empty (or unset) POSIX timestamp can be represented by 0, depending on
context.

#### Also see

* [https://en.wikipedia.org/wiki/Unix_time](https://en.wikipedia.org/wiki/Unix_time)

### PosixTimeInMicroseconds

POSIX timestamp in microseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.posix_time`
Default precision | 1 microsecond (`1us`)
Epoch | `1970-01-01`

Variant of the POSIX timestamp in microseconds.

### PosixTimeInMilliseconds

POSIX timestamp in milliseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.posix_time`
Default precision | 1 millisecond (`1ms`)
Epoch | `1970-01-01`

Variant of the POSIX timestamp in milliseconds.

### PosixTimeInNanoseconds

POSIX timestamp in nanoseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.posix_time`
Default precision | 1 nanosecond (`1ns`)
Epoch | `1970-01-01`

Variant of the POSIX timestamp in nanoseconds.

### RFC2579DateTime

RFC2579 date-time.

Attribute | Value
--- | ---
Module | `dfdatetime.rfc2579_date_time`
Default precision | 100 milliseconds (`100ms`)
Year bounds | `0` through `65536`

The RFC2579 date-time structure is 11 bytes of size and contains:

```c
struct {
    uint16_t year,
    uint8_t month,
    uint8_t day_of_month,
    uint8_t hours,
    uint8_t minutes,
    uint8_t seconds,
    uint8_t deciseconds,
    char direction_from_utc,
    uint8_t hours_from_utc,
    uint8_t minutes_from_utc
}
```

#### Also see

* [https://datatracker.ietf.org/doc/html/rfc2579](https://datatracker.ietf.org/doc/html/rfc2579)

### SemanticTime

Semantic time.

Attribute | Value
--- | ---
Module | `dfdatetime.semantic_time`
Default precision | None

Semantic time is a term to describe date and time values that have specific
meaning such as: "Never", "Yesterday", "Not set".

### Systemtime

SYSTEMTIME structure.

Attribute | Value
--- | ---
Module | `dfdatetime.systemtime`
Default precision | 1 millisecond (`1ms`)
Year bounds | `1601` through `30827`

The SYSTEMTIME structure is 16 bytes of size and contains:

```c
struct {
    WORD year,
    WORD month,
    WORD day_of_week,
    WORD day_of_month,
    WORD hour,
    WORD minute,
    WORD second,
    WORD millisecond
}
```

The supported date range is 1601-01-01 00:00:00.000 through
30827-12-31 23:59:59.999. An empty (or unset) SYSTEMTIME can be
represented by 16 zero bytes.

#### Also see

* [https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-systemtime](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-systemtime)

### TimeElements

Time elements.

Attribute | Value
--- | ---
Module | `dfdatetime.time_elements`
Default precision | 1 second (`1s`)

Time elements contain separate values for year, month, day of month,
hours, minutes and seconds.

### TimeElementsInMicroseconds

Time elements in microseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.time_elements`
Default precision | 1 microsecond (`1us`)

### TimeElementsInMilliseconds

Time elements in milliseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.time_elements`
Default precision | 1 millisecond (`1ms`)

### TimeElementsInNanoseconds

Time elements in nanoseconds.

Attribute | Value
--- | ---
Module | `dfdatetime.time_elements`
Default precision | 1 nanosecond (`1ns`)

### TimeElementsWithFractionOfSecond

Time elements with a fraction of second interface.

Attribute | Value
--- | ---
Module | `dfdatetime.time_elements`
Default precision | 1 second (`1s`)

### UUIDTime

UUID version 1 timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.uuid_time`
Default precision | 100 nanoseconds (`100ns`)
Epoch | `1582-10-15`
Timestamp bounds | `0` through `1152921504606846975`
Year bounds | minimum `1582`

The UUID version 1 timestamp is an unsigned 60-bit value that contains
the number of 100-nanosecond intervals since 1582-10-15 00:00:00. The
time zone is externally represented, typically UTC.

#### Also see

* [https://en.wikipedia.org/wiki/Universally_unique_identifier](https://en.wikipedia.org/wiki/Universally_unique_identifier)

### WebKitTime

WebKit timestamp.

Attribute | Value
--- | ---
Module | `dfdatetime.webkit_time`
Default precision | 1 microsecond (`1us`)
Epoch | `1601-01-01`
Timestamp bounds | `-9223372036854775808` through `9223372036854775807`

The WebKit timestamp is a signed 64-bit integer that contains the number of
microseconds since 1601-01-01 00:00:00. The time zone is externally
represented, typically UTC.

#### Also see

* [https://chromium.googlesource.com/chromium/src/base/+/refs/heads/main/time/time.h#5](https://chromium.googlesource.com/chromium/src/base/+/refs/heads/main/time/time.h#5)
