"""Turn log lines into summary numbers. Streams: one line in memory at a time."""

from collections import Counter
from collections.abc import Iterable

from beacon.parser import parse_line


def summarize(lines: Iterable[str]) -> dict:
    total = 0
    skipped = 0
    undecodable = 0  # lines where bytes had to be replaced
    by_status: Counter[int] = Counter()
    by_class: Counter[str] = Counter()
    by_hour: Counter[str] = Counter()

    for line in lines:
        if not line.strip():
            continue
        if "\ufffd" in line:
            undecodable += 1
        entry = parse_line(line)
        if entry is None:
            skipped += 1
            continue
        total += 1
        by_status[entry.status] += 1
        by_class[f"{entry.status // 100}xx"] += 1
        by_hour[entry.time.strftime("%Y-%m-%d %H:00")] += 1

    errors = by_class["5xx"]
    return {
        "total": total,
        "skipped": skipped,
        "undecodable": undecodable,
        "status": dict(sorted(by_status.items())),
        "classes": dict(sorted(by_class.items())),
        "error_rate_pct": round(100 * errors / total, 2) if total else 0.0,
        "per_hour": dict(sorted(by_hour.items())),
    }


def top_endpoints(lines: Iterable[str], n: int = 10) -> list[tuple[str, int]]:
    """The n most requested paths as (path, count), busiest first.

    Ties are broken by path so the order is the same on every run.
    Streams like summarize(): one line in memory, plus one counter entry per path.
    """
    counts: Counter[str] = Counter()
    for line in lines:
        entry = parse_line(line)
        if entry is not None:
            counts[entry.path] += 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:n]
