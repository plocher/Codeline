"""Every rule check code the derivation and the domain libraries raise, read from their source: the gate's evidence for
the registry (ADR 0012 §3.3). A rule check is raised through the derivation's reporter (``self.r.add("code", ...)``,
``add("code", ...)``) or a domain library's problem kind (``derive._Derivation.PROBLEM_CODES``). (The donor's copy also
reads the KiCad importer's import diagnostics; Codeline did not harvest the importer.)"""
from __future__ import annotations

import ast
from pathlib import Path


def _calls(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            yield node


def _literal(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def rule_codes(*paths: Path) -> set[str | None]:
    """Each code the reference derivation and the domain libraries raise through the derivation's reporter."""
    out: set[str | None] = set()
    for path in paths:
        for call in _calls(path):
            f = call.func
            if (isinstance(f, ast.Attribute) and f.attr == "add" and ast.unparse(f.value) == "self.r") \
                    or (isinstance(f, ast.Name) and f.id == "add"):
                if call.args and ast.unparse(call.args[0]) == "self.PROBLEM_CODES[p.kind]":
                    continue                                          # the domain library's kinds: PROBLEM_CODES
                out.add(_literal(call.args[0]) if call.args else None)
    from tools.layout_model import derive
    return out | set(derive._Derivation.PROBLEM_CODES.values())
