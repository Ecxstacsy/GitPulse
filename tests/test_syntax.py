from gitpulse.__main__ import run


def test_reports_files_that_cannot_be_parsed(tmp_path):
    (tmp_path / "ok.py").write_text("x = 1\n")
    (tmp_path / "broken.py").write_text("x = 1\ndef broken(:\n")
    findings = run(tmp_path)
    assert [(f.file, f.line, f.severity) for f in findings] == [("broken.py", 2, "high")]
