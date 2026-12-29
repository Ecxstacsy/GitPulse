from gitpulse.core import iter_files


def test_skips_environment_folders(tmp_path):
    for name in ("app.py", "env/lib.py", ".tox/lib.py", "my-env/site-packages/lib.py"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
    assert [p.name for p in iter_files(tmp_path, "*.py")] == ["app.py"]
