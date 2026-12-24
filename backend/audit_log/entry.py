"""Satu baris log akses (immutable)."""
from collections import namedtuple

LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])
