"""Digital Forensics Date and Time (dfDateTime).

dfDateTime, or Digital Forensics date and time, provides date and time objects to
preserve accuracy and precision.
"""

# Imports for date time values factory.
from dfdatetime import apfs_time
from dfdatetime import cocoa_time
from dfdatetime import delphi_date_time
from dfdatetime import dotnet_datetime
from dfdatetime import fake_time
from dfdatetime import fat_date_time
from dfdatetime import filetime
from dfdatetime import golang_time
from dfdatetime import hfs_time
from dfdatetime import java_time
from dfdatetime import ole_automation_date
from dfdatetime import posix_time
from dfdatetime import rfc2579_date_time
from dfdatetime import semantic_time
from dfdatetime import systemtime
from dfdatetime import time_elements
from dfdatetime import uuid_time
from dfdatetime import webkit_time

__version__ = "20261224"
