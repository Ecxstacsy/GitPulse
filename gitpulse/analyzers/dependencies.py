from ..core import Finding, iter_files, read_text


def is_pinned(spec):
    """True if the requirement names one exact version or a direct URL."""
    if " @ " in spec:
        return True
    requirement = spec.split(";")[0]  # drop the environment marker
    return any("==" in part and "*" not in part for part in requirement.split(","))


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
    return findings
