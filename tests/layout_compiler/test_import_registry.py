"""The importer's registry of import diagnostics (``tools/layout_compiler/diagnostics.json``; ADR 0012 §3.3), checked
against its raisers and against the import features. Every raised code is registered at the level it is raised; every
active code is raised; no code is both a rule check (registered with the schema) and an import diagnostic. A scenario's
diagnostic code is its tag; a registry entry's ``feature`` is ``file#scenario``, and every link resolves both ways.

These are checks of the repository's consistency, not of the importer's behaviour: that is the features' own, and
``make check`` runs them with behave. (The rule checks' half of the donor's two gates is in ``tests/layout_model``.)"""
from __future__ import annotations

import unittest
from pathlib import Path

from behave.parser import parse_file

import tools.layout_compiler as importer
from tests.layout_compiler import raised_codes
from tests.layout_model import raised_codes as rule_raised_codes
from tools.layout_model import derive

ROOT = Path(__file__).resolve().parents[2]
FEATURES = ROOT / "tools" / "layout_compiler" / "features"
LEVELS = ("error", "warning", "info", "missing")
NOT_CODES = frozenset({"pending"})


def import_raised() -> dict[str, set[str]]:
    out = raised_codes.import_codes(ROOT / "tools" / "layout_compiler")
    out.update(raised_codes.key_codes())
    return out


def rule_raised() -> set[str]:
    return rule_raised_codes.rule_codes(*(ROOT / "tools" / "layout_model").glob("*.py"), *(ROOT / "tools" / "railroad").glob("*.py"))


def scenarios() -> list[tuple[str, str, frozenset[str]]]:
    """(file relative to the features' root, scenario name, its tags and its feature's) for every import scenario."""
    out = []
    for path in sorted(FEATURES.rglob("*.feature")):
        feature = parse_file(str(path))
        for s in feature.scenarios:
            out.append((path.relative_to(FEATURES).as_posix(), s.name, frozenset(map(str, feature.tags + s.tags))))
    return out


class Registry(unittest.TestCase):
    def test_every_entry_has_a_level_and_a_lower_case_code(self):
        for code, entry in importer.registry().items():
            self.assertIn(entry["level"], LEVELS, code)
            self.assertIn(entry["lifecycle"], ("proposed", "active", "deprecated", "retired"), code)
            self.assertEqual(code, code.lower())

    def test_every_import_diagnostic_raised_is_registered_at_its_level_and_every_active_one_raised(self):
        raised, reg = import_raised(), importer.registry()
        self.assertNotIn(None, raised, "an import diagnostic whose code is not a literal")
        self.assertEqual(sorted(set(raised) - set(reg)), [])
        self.assertEqual(sorted(c for c, e in reg.items() if e["lifecycle"] == "active" and c not in raised), [])
        self.assertEqual(sorted(c for c, levels in raised.items() if levels != {reg[c]["level"]}), [])  # one code, one level

    def test_no_code_is_both_a_rule_check_and_an_import_diagnostic(self):
        self.assertEqual(sorted(set(derive.registry()) & set(importer.registry())), [])
        self.assertEqual(sorted(rule_raised() & set(import_raised())), [])


class Features(unittest.TestCase):
    def test_every_registry_link_names_a_scenario_tagged_with_its_code(self):
        tagged = {(f"{file}#{name}"): tags for file, name, tags in scenarios()}
        for code, entry in importer.registry().items():
            if entry["feature"] is not None:
                self.assertIn(entry["feature"], tagged, code)
                self.assertIn(code, tagged[entry["feature"]], f"{entry['feature']} is not tagged @{code}")

    def test_every_scenario_tag_is_a_code_of_the_registry_that_links_to_a_scenario(self):
        reg = importer.registry()
        for file, name, tags in scenarios():
            for tag in tags - NOT_CODES:
                self.assertIn(tag, reg, f"{file}#{name}")
                self.assertIsNotNone(reg[tag]["feature"], f"{tag} names no scenario")

    def test_a_code_is_active_only_when_a_scenario_that_runs_names_it(self):
        runs = {t for _, _, tags in scenarios() if "pending" not in tags for t in tags}
        for code, entry in importer.registry().items():
            if entry["feature"] is not None and code not in runs:
                self.assertEqual(entry["lifecycle"], "proposed", f"{code} is named only by pending scenarios")

    def test_scenario_names_are_unique_in_a_file(self):
        names = [f"{file}#{name}" for file, name, _ in scenarios()]
        self.assertEqual(sorted(n for n in set(names) if names.count(n) > 1), [])


if __name__ == "__main__":
    unittest.main()
