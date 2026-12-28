"""Write a fake nginx access log one line at a time (never held in memory).

Every 2000th line is garbage on purpose, so the correct "skipped" count is
known in advance: LINES // 2000.
Usage: python tools/gen_log.py LINES OUTFILE
"""

import random
import sys
from datetime import datetime, timedelta, timezone

PATHS = ["/", "/login", "/api/orders", "/api/orders/42", "/api/users",
         "/static/app.js", "/health", "/search?q=beacon"]
STATUSES = [200, 301, 404, 401, 500, 502]
WEIGHTS = [80, 5, 6, 3, 4, 2]
AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: gen_log.py LINES OUTFILE", file=sys.stderr)
        return 2
    lines = int(sys.argv[1])
    rng = random.Random(42)
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    garbage = 0
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for i in range(lines):
            if i % 2000 == 1999:
                out.write(f"garbage line {i} ###\n")
                garbage += 1
                continue
            when = start + timedelta(seconds=i // 20)
            ip = f"203.0.113.{rng.randint(1, 254)}"
            status = rng.choices(STATUSES, WEIGHTS)[0]
            out.write(
                f'{ip} - - [{when:%d/%b/%Y:%H:%M:%S} +0000] '
                f'"GET {rng.choice(PATHS)} HTTP/1.1" {status} '
                f'{rng.randint(100, 5000)} "-" "{AGENT}"\n'
            )
    print(f"garbage lines written: {garbage}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
