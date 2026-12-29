import ast

from ..core import Finding, iter_files, parse

MIN_NODES = 20  # ignore very small functions


def analyze(root, exclude=()):
    seen, findings = {}, []
    for path in iter_files(root, "*.py", exclude):
        tree = parse(path)
        if tree is None:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            body = node.body[1:] if ast.get_docstring(node) is not None else node.body
            if sum(1 for stmt in body for _ in ast.walk(stmt)) < MIN_NODES:
                continue
            key = "".join(ast.dump(stmt) for stmt in body)
            name = path.relative_to(root).as_posix()
            if key in seen:
                findings.append(Finding(
                    "duplicates", "medium", name, node.lineno,
                    f"'{node.name}' has the same body as {seen[key]}. Keep one copy.",
                ))
            else:
                seen[key] = f"'{node.name}' ({name}:{node.lineno})"
    return findings
