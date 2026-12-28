"""Corrupt UTF-8 in a log: beacon survives, and says how many lines were hit."""

import json

import pytest

from beacon.cli import main

GOOD = b'10.0.0.1 - - [01/Dec/2026:00:00:01 +0000] "GET /ok HTTP/1.1" 200 5 "-" "t"\n'
BAD = b'10.0.0.1 - - [01/Dec/2026:00:00:02 +0000] "GET /caf\xff\xfe HTTP/1.1" 200 5 "-" "t"\n'


@pytest.fixture
def bad_log(tmp_path):
    path = tmp_path / "bad.log"
    path.write_bytes(GOOD + BAD)
    return path


def test_strict_decoding_would_fail(bad_log):
    with pytest.raises(UnicodeDecodeError), open(bad_log, encoding="utf-8") as handle:
        handle.read()


def test_beacon_survives_and_counts_undecodable_lines(bad_log, capsys):
    code = main(["summary", str(bad_log), "--json"])
    result = json.loads(capsys.readouterr().out)
    assert code == 0
    assert result["total"] == 2
    assert result["undecodable"] == 1


def test_strict_flag_exits_4_on_bad_utf8(bad_log, capsys):
    code = main(["summary", str(bad_log), "--strict"])
    assert code == 4
    assert "not valid UTF-8" in capsys.readouterr().err
