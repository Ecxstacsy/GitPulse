import ast
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", ".tox", "site-packages",
    "node_modules", "__pycache__", "build", "dist",
}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}


@dataclass
class Finding:
    analyzer: str
    severity: str  # "high", "medium" or "low"
    file: str
    line: int
    message: str


def iter_files(root: Path, pattern: str):
    for path in sorted(root.rglob(pattern)):
        if path.is_file() and not SKIP_DIRS & set(path.relative_to(root).parts):
            yield path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def parse(path: Path):
    """Return the syntax tree, or None if the file cannot be parsed."""
    try:
        return ast.parse(read_text(path))
    except (SyntaxError, ValueError):
        return None
