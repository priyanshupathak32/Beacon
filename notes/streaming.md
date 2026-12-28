# Streaming: measured (28 Dec 2026)

Generated 2,000,000 lines (264 MB) with tools/gen_log.py (every 2000th line garbage).

| Check | Expected | Got |
|---|---|---|
| total | 1,999,000 | 1,999,000 |
| skipped | 1,000 | 1,000 |
| shell `grep -c garbage` | 1,000 | 1,000 |
| peak memory (`/usr/bin/time -v`) | flat | 29 MB for a 264 MB file |
| time | - | 16 s |

Why it is flat: `for line in handle` reads one line at a time; only counters are kept.
Exit codes: 0 ok, 2 bad arguments (argparse), 3 file problem (our scheme from session 7;
the plan's 1/2 is shifted so argparse's own exit 2 keeps meaning "usage").
