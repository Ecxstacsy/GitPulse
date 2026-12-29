from gitpulse.analyzers import dependencies


def test_markers_and_wildcards_are_not_pins(tmp_path):
    (tmp_path / "requirements.txt").write_text(
        'requests>=2 ; python_version == "3.10"\n'
        "flask==3.*\n"
        'click==8.1.7 ; python_version == "3.10"\n'
        "django==5.0,!=5.0.1\n"
    )
    findings = dependencies.analyze(tmp_path)
    assert [f.line for f in findings] == [1, 2]
