from gitpulse.core import Finding
from gitpulse.report import render


def test_report_escapes_text_from_the_repository():
    finding = Finding("dependencies", "medium", "requirements.txt", 1, "<script>x</script>")
    page = render([finding], "demo")
    assert "<script>" not in page
    assert "&lt;script&gt;" in page


def test_report_without_findings():
    assert "No findings" in render([], "demo")
