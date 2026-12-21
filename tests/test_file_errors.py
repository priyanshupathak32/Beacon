import os
import stat

import pytest

from beacon.cli import EXIT_FILE, main


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
@pytest.mark.parametrize("command", [["summary"], ["top"]])
def test_unreadable_file_exits_3_with_message(command, tmp_path, capsys):
    log = tmp_path / "locked.log"
    log.write_text("anything\n")
    log.chmod(0)
    try:
        assert main([*command, str(log)]) == EXIT_FILE
    finally:
        log.chmod(stat.S_IRUSR | stat.S_IWUSR)  # restore so pytest can clean up
    err = capsys.readouterr().err
    assert "cannot read" in err
    assert "Permission denied" in err


@pytest.mark.parametrize("command", [["summary"], ["top"]])
def test_missing_file_exits_3_with_a_different_reason(command, tmp_path, capsys):
    assert main([*command, str(tmp_path / "nope.log")]) == EXIT_FILE
    assert "No such file" in capsys.readouterr().err
