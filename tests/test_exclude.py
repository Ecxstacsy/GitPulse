from gitpulse.__main__ import run


def test_exclude_skips_folders_and_patterns(tmp_path):
    for name in ("app/requirements.txt", "docs/requirements.txt",
                 "app/old/requirements.txt", "requirements-dev.txt"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("requests\n")
    findings = run(tmp_path, ["docs/", "app/old", "*-dev.txt"])
    assert [f.file for f in findings] == ["app/requirements.txt"]
