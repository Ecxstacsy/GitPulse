import re

from ..core import Finding, iter_files, read_text

try:
    import tomllib
except ImportError:  # Python 3.10
    import tomli as tomllib


def is_pinned(spec):
    """True if the requirement names one exact version or a direct URL."""
    if " @ " in spec:
        return True
    requirement = spec.split(";")[0]  # drop the environment marker
    return any("==" in part and "*" not in part for part in requirement.split(","))


def is_bounded(spec):
    """True if the requirement limits the version or names a direct URL."""
    requirement = spec.split(";")[0]
    return "@" in requirement or bool(re.search(r"==|~=|[<>]", requirement))


def check_pyproject(path, name):
    """Flag [project] dependencies that accept any version."""
    text = read_text(path)
    try:
        project = tomllib.loads(text).get("project", {})
    except tomllib.TOMLDecodeError as error:
        return [Finding("dependencies", "medium", name, 1, f"Cannot read this file: {error}")]

    specs = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        specs.extend(group)

    findings = []
    lines = text.splitlines()
    for spec in dict.fromkeys(specs):  # report a repeated entry once
        if is_bounded(spec):
            continue
        number = next(
            (i for i, line in enumerate(lines, 1) if f'"{spec}"' in line or f"'{spec}'" in line),
            1,
        )
        findings.append(Finding(
            "dependencies", "low", name, number, f"'{spec}' has no version limit.",
        ))
    return findings


def analyze(root, exclude=()):
    findings = []
    for path in iter_files(root, "requirements*.txt", exclude):
        for number, line in enumerate(read_text(path).splitlines(), 1):
            spec = line.split("#")[0].strip()
            if spec and not spec.startswith("-") and not is_pinned(spec):
                findings.append(Finding(
                    "dependencies", "medium", path.relative_to(root).as_posix(), number,
                    f"'{spec}' is not pinned to an exact version.",
                ))
    for path in iter_files(root, "pyproject.toml", exclude):
        findings.extend(check_pyproject(path, path.relative_to(root).as_posix()))
    return findings
