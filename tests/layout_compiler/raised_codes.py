"""Every import diagnostic code the KiCad importer raises, read from its source: the gate's evidence for its registry
(ADR 0012 §3.3). An import diagnostic is raised through ``report.error/warning/info/missing("code", ...)``,
``one(..., "code")`` (error) or ``stated(..., "code")`` (missing, the code with ``.missing``). A code built at run time
is listed by the rule that builds it. (The rule checks' half is ``tests/layout_model/raised_codes.py``.)"""
from __future__ import annotations

import ast
from pathlib import Path

LEVEL_OF_METHOD = {"error": "error", "warning": "warning", "info": "info", "missing": "missing"}


def _calls(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            yield node


def _literal(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def import_codes(package: Path) -> dict[str, set[str]]:
    """Each code the KiCad importer raises, to the levels it raises it at; a code it cannot read is under ``None``."""
    out: dict[str, set[str]] = {}
    for path in sorted(package.glob("*.py")):
        for call in _calls(path):
            f = call.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
            if isinstance(f, ast.Attribute) and name in LEVEL_OF_METHOD and call.args:
                code = _literal(call.args[0])
                if code is None and isinstance(call.args[0], ast.JoinedStr) and ast.unparse(call.args[0])[2:].startswith("identity."):
                    continue                                          # identity.<key field>: listed by key_codes()
                if code is None and isinstance(call.args[0], (ast.Name, ast.JoinedStr)) and path.name == "seams.py" \
                        and ast.unparse(call.args[0]) in ("code", "f'{code}.missing'"):
                    continue                                          # one() and stated(): their callers name the code
                out.setdefault(code, set()).add(LEVEL_OF_METHOD[name])
            elif isinstance(f, ast.Name) and name in ("one", "stated") and len(call.args) == 5:
                code = _literal(call.args[4])
                if name == "one":
                    out.setdefault(code, set()).add("error")
                else:
                    out.setdefault(None if code is None else f"{code}.missing", set()).add("missing")
    return out


def key_codes() -> dict[str, set[str]]:
    """``identity.<key field>``: a symbol whose library lacks its key field (``seams.key_of``), one per key field."""
    from tools.layout_compiler import seams
    fields = set(seams.KEYS.values()) | {"Name"}
    return {f"identity.{k.replace(' ', '_').lower()}": {"missing"} for k in fields}
