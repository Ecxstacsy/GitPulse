import pytest

from gitpulse.__main__ import main


def run_cli(monkeypatch, *args):
    monkeypatch.setattr("sys.argv", ["gitpulse", *args])
    main()


def test_fail_on_sets_the_exit_code(tmp_path, monkeypatch):
    # An unpinned dependency is a "medium" finding.
    (tmp_path / "requirements.txt").write_text("requests\n")
    path = str(tmp_path)

    run_cli(monkeypatch, path)
    run_cli(monkeypatch, path, "--fail-on", "high")
    for level in ("medium", "low"):
        with pytest.raises(SystemExit) as error:
            run_cli(monkeypatch, path, "--fail-on", level)
        assert error.value.code == 1
