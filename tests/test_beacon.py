from beacon.parser import parse_line
from beacon.stats import summarize

GOOD = '1.2.3.4 - - [21/Dec/2026:10:15:32 +0000] "GET /a?x=1 HTTP/1.1" 404 12 "-" "ua"'


def test_parse_good_line_strips_query():
    entry = parse_line(GOOD)
    assert entry is not None
    assert (entry.path, entry.status, entry.size) == ("/a", 404, 12)


def test_parse_garbage_returns_none():
    assert parse_line("not a log line") is None


def test_dash_size_is_zero():
    line = GOOD.replace(" 12 ", " - ")
    assert parse_line(line).size == 0


def test_summarize_counts_and_error_rate():
    lines = [GOOD, GOOD.replace("404", "500"), "garbage", ""]
    result = summarize(lines)
    assert result["total"] == 2
    assert result["skipped"] == 1
    assert result["error_rate_pct"] == 50.0
    assert result["status"] == {404: 1, 500: 1}


def test_summarize_empty_has_no_division_error():
    assert summarize([])["error_rate_pct"] == 0.0
