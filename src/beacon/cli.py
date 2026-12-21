"""Command line interface: `beacon summary FILE`."""

import argparse
import json
import sys

from beacon.stats import summarize

EXIT_OK = 0
EXIT_FILE = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="beacon", description="Summarise access logs."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    summary = sub.add_parser(
        "summary", help="totals, status codes, error rate, per-hour"
    )
    summary.add_argument("file", help="log file path, or - to read stdin")
    summary.add_argument(
        "--json", action="store_true", help="print JSON instead of a table"
    )
    return parser


def print_table(result: dict) -> None:
    print(f"total requests : {result['total']}")
    print(f"skipped lines  : {result['skipped']}")
    print(f"error rate (5xx): {result['error_rate_pct']}%")
    print("\nstatus   count")
    for code, count in result["status"].items():
        print(f"{code:<8} {count}")
    print("\nhour              count")
    for hour, count in result["per_hour"].items():
        print(f"{hour:<17} {count}")


def run_summary(path: str, as_json: bool) -> int:
    try:
        if path == "-":
            result = summarize(sys.stdin)
        else:
            with open(path, encoding="utf-8", errors="replace") as handle:
                result = summarize(handle)
    except OSError as err:
        print(f"beacon: cannot read {path}: {err.strerror}", file=sys.stderr)
        return EXIT_FILE
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print_table(result)
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "summary":
        return run_summary(args.file, args.json)
    return 2  # unreachable: argparse enforces a valid command
