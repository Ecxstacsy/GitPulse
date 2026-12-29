import ast

from ..core import Finding, iter_files, read_text


def analyze(root, exclude=()):
    findings = []
    for path in iter_files(root, "*.py", exclude):
        try:
            ast.parse(read_text(path))
        except (SyntaxError, ValueError) as error:
            findings.append(Finding(
                "syntax", "high", path.relative_to(root).as_posix(),
                getattr(error, "lineno", None) or 1,
                f"Cannot parse this file, so other checks skip it: {getattr(error, 'msg', error)}",
            ))
    return findings
