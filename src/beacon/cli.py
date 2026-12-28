"""Command line interface: `beacon summary FILE` and `beacon top FILE`."""

import argparse
import json
import sys
from collections.abc import Callable, Iterable

from beacon.stats import summarize, top_endpoints

EXIT_OK = 0
EXIT_FILE = 3
EXIT_DATA = 4  # --strict: input is not valid UTF-8



def positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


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
    summary.add_argument(
        "--strict",
        action="store_true",
        help="exit 4 on invalid UTF-8 instead of replacing it (files only)",
    )

    top = sub.add_parser("top", help="most requested endpoints")
    top.add_argument("file", help="log file path, or - to read stdin")
    top.add_argument(
        "--n", type=positive_int, default=10, help="how many to show (default 10)"
    )
    return parser


def print_table(result: dict) -> None:
    print(f"total requests : {result['total']}")
    print(f"skipped lines  : {result['skipped']}")
    print(f"undecodable    : {result['undecodable']}")
    print(f"error rate (5xx): {result['error_rate_pct']}%")
    print("\nstatus   count")
    for code, count in result["status"].items():
        print(f"{code:<8} {count}")
    print("\nhour              count")
    for hour, count in result["per_hour"].items():
        print(f"{hour:<17} {count}")


def _with_lines[T](
    path: str, func: Callable[[Iterable[str]], T], errors: str = "replace"
) -> T:
    """Run func over the lines of a file (or stdin for '-'). May raise OSError."""
    if path == "-":
        return func(sys.stdin)
    with open(path, encoding="utf-8", errors=errors) as handle:
        return func(handle)


def run_summary(path: str, as_json: bool, strict: bool = False) -> int:
    errors = "strict" if strict else "replace"
    try:
        result = _with_lines(path, summarize, errors)
    except OSError as err:
        print(f"beacon: cannot read {path}: {err.strerror}", file=sys.stderr)
        return EXIT_FILE
    except UnicodeDecodeError as err:
        print(
            f"beacon: {path} is not valid UTF-8 ({err.reason} at byte {err.start})",
            file=sys.stderr,
        )
        return EXIT_DATA
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print_table(result)
    return EXIT_OK


def run_top(path: str, n: int) -> int:
    try:
        ranked = _with_lines(path, lambda lines: top_endpoints(lines, n))
    except OSError as err:
        print(f"beacon: cannot read {path}: {err.strerror}", file=sys.stderr)
        return EXIT_FILE
    for endpoint, count in ranked:
        print(f"{count:>7} {endpoint}")  # same layout as `uniq -c`
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "summary":
        return run_summary(args.file, args.json, args.strict)
    if args.command == "top":
        return run_top(args.file, args.n)
    return 2  # unreachable: argparse enforces a valid command
