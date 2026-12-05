"""Issue 162 (FieldUnit-Subdivision, approved): a switch may state Authorization and Operation instead of a Style word.
The fixture with every switch's word replaced by the kind it derives as (``grammar.STYLE_KINDS``) derives the same
``derived`` maps and the same diagnostics as the fixture itself. The per-kind rules are in
``schema/layout-model/rules/features/logical/trackplan/appliance_switch_kind.feature``; this is the whole layout."""
from __future__ import annotations

import unittest
from pathlib import Path

from tools import layout_model
from tools.layout_model import derive, grammar

EXAMPLE = Path(__file__).resolve().parent / "fixtures" / "spcoast.layout.json"


def restated(model):
    """The file with each switch's and derail's Style word moved into Authorization and Operation; ``derail`` stays."""
    out = derive.strip(model)
    n = 0
    for ix in out["interlockings"].values():
        for a in ix.get("appliances", {}).values():
            g = a.get("given", {})
            words = grammar.styles(g)
            regime = [w for w in words if w in grammar.REGIMES]
            if g.get("Appliance") == "switch" and len(regime) == 1:
                g["Authorization"], g["Operation"] = grammar.STYLE_KINDS[regime[0]]
                rest = [w for w in words if w not in grammar.REGIMES]
                if rest:
                    g["Style"] = ", ".join(rest)
                else:
                    del g["Style"]
                n += 1
    return out, n


def with_givens_of(model, other):
    """``model`` with every appliance's ``given`` taken from ``other``: the stated words differ by construction."""
    for b, ix in model["interlockings"].items():
        for name, a in ix.get("appliances", {}).items():
            a["given"] = other["interlockings"][b]["appliances"][name]["given"]
    return model


class StatedKind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model = layout_model.read(EXAMPLE)
        cls.before, cls.before_report = derive.derive(model)
        facts, cls.restated = restated(model)
        cls.after, cls.after_report = derive.derive(facts)

    def test_every_switch_in_the_fixture_is_restated(self):
        self.assertEqual(self.restated, 32)

    def test_the_restated_fixture_derives_the_same(self):
        self.assertEqual(layout_model.dumps(with_givens_of(self.after, self.before)), layout_model.dumps(self.before))

    def test_and_reports_the_same(self):
        def codes(r):
            return sorted((d.severity, d.code, d.where) for d in r.diags)
        self.assertEqual(codes(self.after_report), codes(self.before_report))


if __name__ == "__main__":
    unittest.main()
