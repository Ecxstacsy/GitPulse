"""Every analyzer is a function: analyze(root: Path, exclude=()) -> list[Finding]."""
from . import dependencies, duplicates, syntax, unused

ANALYZERS = [syntax.analyze, duplicates.analyze, unused.analyze, dependencies.analyze]
