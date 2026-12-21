"""Cross-check: `beacon top` must agree with an independent shell pipeline."""

import os
import subprocess
from pathlib import Path

from beacon.cli import main

SAMPLE = Path(__file__).resolve().parents[1] / "sample.log"

# Field 7 of the combined log format is the request path. The shell has to be told
# what beacon already knows: skip lines that are not log lines (NF > 6) and drop
# the query string. $1 is the file, passed as an argument, never pasted into the script.
FAIR = (
    "awk 'NF > 6 {print $7}' \"$1\" | cut -d'?' -f1"
    " | sort | uniq -c | sort -k1,1nr -k2 | head -10"
)
NAIVE = "awk '{print $7}' \"$1\" | sort | uniq -c | sort -k1,1nr -k2 | head -10"


def shell(script: str) -> list[tuple[int, str]]:
    out = subprocess.run(
        ["bash", "-c", script, "bash", str(SAMPLE)],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "LC_ALL": "C"},  # same byte-order sort on every machine
    ).stdout
    return parse(out)


def parse(text: str) -> list[tuple[int, str]]:
    rows = []
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        rows.append((int(parts[0]), parts[1].strip() if len(parts) > 1 else ""))
    return rows


def test_beacon_top_matches_shell_pipeline(capsys):
    assert main(["top", "--n", "10", str(SAMPLE)]) == 0
    assert parse(capsys.readouterr().out) == shell(FAIR)


def test_naive_shell_pipeline_disagrees(capsys):
    """The naive pipeline counts the garbage line and ?page=2 as endpoints."""
    assert main(["top", "--n", "10", str(SAMPLE)]) == 0
    assert parse(capsys.readouterr().out) != shell(NAIVE)
