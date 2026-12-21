from beacon.stats import top_endpoints

LINE = '1.2.3.4 - - [21/Dec/2026:10:15:32 +0000] "GET {path} HTTP/1.1" 200 5 "-" "ua"'


def lines(*paths):
    return [LINE.format(path=p) for p in paths]


def test_orders_by_count_then_path():
    result = top_endpoints(lines("/b", "/a", "/b", "/c", "/a"))
    assert result == [("/a", 2), ("/b", 2), ("/c", 1)]


def test_limits_to_n_and_ignores_garbage_and_query():
    result = top_endpoints(lines("/a?x=1", "/a?x=2", "/b") + ["garbage", ""], n=1)
    assert result == [("/a", 2)]


def test_empty_input():
    assert top_endpoints([]) == []
