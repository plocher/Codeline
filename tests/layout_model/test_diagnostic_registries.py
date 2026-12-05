"""The registry of rule checks (ADR 0012 §3.3), checked against its raisers: the reference derivation and the domain
libraries, registered with the schema. Every raised code is registered; every active code is raised. (The donor,
FieldUnit-Subdivision, also checks the KiCad importer's registry here; Codeline did not harvest the importer.)"""
from __future__ import annotations

import unittest
from pathlib import Path

from tests.layout_model import raised_codes
from tools.layout_model import derive

ROOT = Path(__file__).resolve().parents[2]
LEVELS = ("error", "warning", "info", "missing")


def rule_raised() -> set[str]:
    return raised_codes.rule_codes(*(ROOT / "tools" / "layout_model").glob("*.py"), *(ROOT / "tools" / "railroad").glob("*.py"))


class Registries(unittest.TestCase):
    def test_every_entry_has_a_level_and_a_lower_case_code(self):
        for reg in (derive.registry(),):
            for code, entry in reg.items():
                self.assertIn(entry["level"], LEVELS, code)
                self.assertIn(entry["lifecycle"], ("proposed", "active", "deprecated", "retired"), code)
                self.assertEqual(code, code.lower())

    def test_every_rule_check_raised_is_registered_and_every_active_one_raised(self):
        raised = rule_raised()
        self.assertNotIn(None, raised, "a rule check whose code is not a literal")
        self.assertEqual(sorted(raised - set(derive.registry())), [])
        self.assertEqual(sorted(c for c, e in derive.registry().items() if e["lifecycle"] == "active" and c not in raised), [])


if __name__ == "__main__":
    unittest.main()
