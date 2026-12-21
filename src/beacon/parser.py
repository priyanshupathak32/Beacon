"""Parse one line of an nginx/Apache "combined" access log."""

import re
from dataclasses import dataclass
from datetime import datetime

LINE = re.compile(
    r"^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "
    r'"(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" '
    r"(?P<status>\d{3}) (?P<size>\d+|-)"
)


@dataclass(frozen=True)
class LogEntry:
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    size: int


def parse_line(line: str) -> LogEntry | None:
    """Return a LogEntry, or None if the line is not a valid log line."""
    match = LINE.match(line)
    if match is None:
        return None
    try:
        when = datetime.strptime(match["ts"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    size = 0 if match["size"] == "-" else int(match["size"])
    return LogEntry(
        ip=match["ip"],
        time=when,
        method=match["method"],
        path=match["path"].split("?")[0],
        status=int(match["status"]),
        size=size,
    )
