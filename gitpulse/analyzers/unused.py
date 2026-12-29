from pathlib import Path

import vulture

from ..core import Finding, iter_files

# Web frameworks call these functions through the decorator, not by name.
ROUTE_DECORATORS = [
    f"@*.{name}" for name in (
        "get", "post", "put", "patch", "delete", "head", "options", "trace",
        "route", "api_route", "websocket", "websocket_route",
        "middleware", "exception_handler", "on_event",
    )
]


def analyze(root, exclude=()):
    files = [p for p in iter_files(root, "*.py", exclude) if parse_ok(p)]
    if not files:
        return []
    scanner = vulture.Vulture(ignore_decorators=ROUTE_DECORATORS)
    scanner.scavenge(files)
    findings = []
    for item in scanner.get_unused_code(min_confidence=60):
        if item.typ not in ("function", "method"):
            continue
        name = Path(item.filename).resolve().relative_to(root.resolve()).as_posix()
        findings.append(Finding(
            "unused", "low", name, item.first_lineno,
            f"'{item.name}' looks unused. Check before deleting it.",
        ))
    return findings


def parse_ok(path):
    from ..core import parse
    return parse(path) is not None
