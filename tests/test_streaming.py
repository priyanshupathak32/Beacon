"""Streaming guarantee: memory must not grow with the size of the input."""

import tracemalloc

from beacon.stats import summarize

GOOD = (
    '10.0.0.1 - - [01/Dec/2026:00:00:{sec:02d} +0000] '
    '"GET /x HTTP/1.1" 200 5 "-" "test"\n'
)


def fake_lines(n: int):
    """A generator: yields one line at a time, never builds a list."""
    for i in range(n):
        if i % 100 == 99:
            yield "not a log line\n"
        else:
            yield GOOD.format(sec=i % 60)


def test_counts_valid_and_skipped_lines():
    result = summarize(fake_lines(1000))
    assert result["total"] == 990
    assert result["skipped"] == 10


def test_memory_does_not_grow_with_input_size():
    tracemalloc.start()
    summarize(fake_lines(100_000))
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    # Holding 100k lines in a list would be ~20 MB; streaming stays far below.
    assert peak < 5_000_000
