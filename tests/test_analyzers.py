from gitpulse.analyzers import dependencies, duplicates, unused

BODY = """
    total = 0
    for item in items:
        if item > 0:
            total += item * 2
    return total
"""


def test_finds_duplicate_functions(tmp_path):
    (tmp_path / "a.py").write_text(f"def one(items):{BODY}\ndef two(items):{BODY}")
    assert len(duplicates.analyze(tmp_path)) == 1


def test_finds_unpinned_dependency(tmp_path):
    (tmp_path / "requirements.txt").write_text("requests\nflask==3.0.0\n")
    findings = dependencies.analyze(tmp_path)
    assert [f.line for f in findings] == [1]


ROUTES = """
@app.get("/")
def home():
    return 1


@router.post("/items")
async def create_item():
    return 2


def forgotten():
    return 3
"""


def test_ignores_web_routes(tmp_path):
    (tmp_path / "api.py").write_text(ROUTES)
    findings = unused.analyze(tmp_path)
    assert len(findings) == 1
    assert "forgotten" in findings[0].message
