"""Count lines two ways, to compare peak memory.

Usage: python tools/mem_compare.py stream|load FILE
"""

import sys


def count_stream(path: str) -> int:
    n = 0
    with open(path, encoding="utf-8") as handle:
        for _ in handle:  # one line at a time
            n += 1
    return n


def count_load(path: str) -> int:
    with open(path, encoding="utf-8") as handle:
        return len(handle.readlines())  # every line in memory at once


if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    count = count_stream(path) if mode == "stream" else count_load(path)
    print(f"{mode}: {count} lines")
