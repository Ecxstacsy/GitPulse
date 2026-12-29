import ast
from dataclasses import dataclass
from fnmatch import fnmatch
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


def is_excluded(relative: Path, exclude) -> bool:
    """A pattern without "/" matches any name; with "/" it matches from the root."""
    parts = relative.parts
    for raw in exclude:
        pattern = raw.replace("\\", "/").removeprefix("./").rstrip("/")
        if "/" in pattern:
            names = ("/".join(parts[:i]) for i in range(1, len(parts) + 1))
        else:
            names = parts
        if any(fnmatch(name, pattern) for name in names):
            return True
    return False


def iter_files(root: Path, pattern: str, exclude=()):
    for path in sorted(root.rglob(pattern)):
        relative = path.relative_to(root)
        if (path.is_file() and not SKIP_DIRS & set(relative.parts)
                and not is_excluded(relative, exclude)):
            yield path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def parse(path: Path):
    """Return the syntax tree, or None if the file cannot be parsed."""
    try:
        return ast.parse(read_text(path))
    except (SyntaxError, ValueError):
        return None
