from gitpulse.analyzers import dependencies


def test_flags_only_dependencies_without_limits(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\n'
        'dependencies = [\n'
        '  "requests",\n'
        '  "flask>=2,<4",\n'
        '  "click; python_version < \'3.11\'",\n'
        ']\n'
        '[project.optional-dependencies]\n'
        'dev = ["pytest"]\n'
    )
    findings = dependencies.analyze(tmp_path)
    assert [f.line for f in findings] == [3, 5, 8]


def test_reports_invalid_toml(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project\n")
    findings = dependencies.analyze(tmp_path)
    assert "Cannot read" in findings[0].message
