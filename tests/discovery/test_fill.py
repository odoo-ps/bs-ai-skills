"""Unit tests of the discovery workbook filler. Run: python3 -m unittest discover -s tests/discovery

The end-to-end tests need the department's template, which is not in the repository:
    QS_DISCOVERY_TEMPLATE="/path/[QS] Discovery Analysis Template.xlsx" python3 -m unittest discover -s tests/discovery
"""

import os
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "discovery" / "scripts"))

import fill  # noqa: E402

TEMPLATE = os.environ.get("QS_DISCOVERY_TEMPLATE")


def item(**over):
    it = {"id": "x", "phase": "Phase 1", "group": "Centre de tri", "need": "Être prévenu quand un produit passe sous un seuil.",
          "type": "STD", "priority": "Must", "solution": "Règle de stock minimum et maximum par produit.",
          "suggest_ba": 0.25, "basis": "Règle standard."}
    it.update(over)
    return it


def data(*items, groups=("Centre de tri",)):
    return {"client": "Test", "groups": list(groups), "items": list(items) or [item()], "assumptions": ["Odoo 20.0."]}


def warnings_of(d):
    errors, warnings = fill.check(d)
    assert not errors, errors
    return " | ".join(warnings)


class TestCheck(unittest.TestCase):
    def test_clean_item(self):
        self.assertEqual(fill.check(data()), ([], []))

    def test_blocking_errors(self):
        self.assertTrue(fill.check(data(item(group="Inconnu")))[0])
        self.assertTrue(fill.check(data(item(type="CODE")))[0])
        self.assertTrue(fill.check(data(item(phase="Phase 5")))[0])
        self.assertTrue(fill.check(data(item(suggest_ba=0.3)))[0])
        self.assertTrue(fill.check(data(item(solution="")))[0])

    def test_ten_priced_groups_block_but_drop_groups_do_not(self):
        groups = [f"G{i}" for i in range(10)]
        priced = [item(group=g) for g in groups]
        self.assertTrue(fill.check(data(*priced, groups=groups))[0])
        priced[-1] = item(group="G9", priority="Drop", phase="", solution="Refusé en atelier 1 : hors périmètre.")
        self.assertFalse(fill.check(data(*priced, groups=groups))[0])

    def test_dev_needs_technical_comment(self):
        self.assertIn("DEV without technical comment", warnings_of(data(item(type="DEV", suggest_dev=0.5))))


class TestProtection(unittest.TestCase):
    def test_matching_without_manual_is_flagged(self):
        w = warnings_of(data(item(solution="Relances manuelles par un chef de projet. Synchro bancaire et lettrage des paiements du donneur d’ordre.")))
        self.assertIn("matching/reconciliation", w)

    def test_manual_matching_passes(self):
        w = warnings_of(data(item(solution="Synchro bancaire. Lettrage manuel des paiements du donneur d’ordre par le comptable.")))
        self.assertNotIn("matching", w)

    def test_promises_and_future(self):
        self.assertIn("temps réel", warnings_of(data(item(solution="Le stock est visible en temps réel."))))
        self.assertIn("hors de cette estimation", warnings_of(data(item(solution="Un connecteur est possible plus tard."))))
        self.assertNotIn("future", warnings_of(data(item(solution="Plus tard, possible, hors de cette estimation."))))

    def test_negated_automation_is_not_flagged(self):
        self.assertNotIn("automatique", warnings_of(data(item(solution="Relances à la main (pas d'automatisation)."))))
        self.assertIn("automatique", warnings_of(data(item(solution="Odoo range chaque matière automatiquement."))))

    def test_module_as_need(self):
        self.assertIn("names a module", warnings_of(data(item(need="Mise en place d'un CRM"))))

    def test_drop_is_not_checked_for_protection(self):
        drop = item(priority="Drop", phase="", solution="Refusé en atelier 1 : relances automatiques, pas de lettrage.")
        self.assertNotIn("matching", warnings_of(data(item(), drop)))


class TestDiff(unittest.TestCase):
    def test_added_changed_removed(self):
        before = data(item(id="a"), item(id="b", priority="To be clarified"))
        after = data(item(id="b", priority="Must"), item(id="c", need="Peser le camion."))
        out = "\n".join(fill.diff(before, after))
        self.assertIn("+ added   [Must] Peser le camion.", out)
        self.assertIn("priority: 'To be clarified' -> 'Must'", out)
        self.assertIn("- removed", out)

    def test_item_without_id_is_reported(self):
        it = item()
        del it["id"]
        self.assertIn("without id", "\n".join(fill.diff(data(), data(it))))


class TestXml(unittest.TestCase):
    def test_cached_values_dropped(self):
        xml = '<c r="A1"><f>SUM(B1:B2)</f><v>12</v></c><c r="A2"><v>3</v></c><c r="A3"><f t="shared" si="0"/><v>4</v></c>'
        self.assertEqual(fill.drop_cached_values(xml),
                         '<c r="A1"><f>SUM(B1:B2)</f></c><c r="A2"><v>3</v></c><c r="A3"><f t="shared" si="0"/></c>')

    def test_layout_change_stops(self):
        titles = ["Ref", "Proposed phasing", "Group", "R.I.", "Need", "Type", "Must / Nice", "Solution", "Technical",
                  "Days DEV", "Days BA"]                                    # J and K swapped
        strings = "".join(f"<si><t>{t}</t></si>" for t in titles)
        row = "".join(f'<c r="{chr(65 + i)}1" t="s"><v>{i}</v></c>' for i in range(len(titles)))
        parts = {"xl/sharedStrings.xml": f"<sst>{strings}</sst>".encode(),
                 fill.SOW: f'<sheetData><row r="1">{row}</row></sheetData>'.encode()}
        with self.assertRaisesRegex(fill.FillError, "J1 should start with 'Days BA'"):
            fill.check_layout(parts)


@unittest.skipUnless(TEMPLATE, "set QS_DISCOVERY_TEMPLATE to the template to run the end-to-end tests")
class TestFill(unittest.TestCase):
    def test_fill_and_clean(self):
        d = data({"section": "CENTRE DE TRI"}, item(), item(id="y", type="DEV", technical="Environ 5 lignes.", suggest_dev=0.5))
        with tempfile.TemporaryDirectory() as tmp:
            out, client = Path(tmp, "out.xlsx"), Path(tmp, "client.xlsx")
            fill.fill(d, TEMPLATE, out)
            fill.clean(out, client)
            with zipfile.ZipFile(TEMPLATE) as t, zipfile.ZipFile(out) as o:
                self.assertEqual(set(o.namelist()), set(t.namelist()) - {"xl/calcChain.xml"})
                self.assertNotIn("calcChain", o.read("[Content_Types].xml").decode())
                for name in o.namelist():                 # charts, pivots, drawings untouched
                    if name.startswith(("xl/charts/", "xl/pivot", "xl/drawings/")):
                        self.assertEqual(o.read(name), t.read(name), name)
                sow = o.read(fill.SOW).decode()
            self.assertIn("CENTRE DE TRI", sow)
            self.assertIn("NOT COUNTED", sow)
            self.assertNotRegex(sow, r'<c r="[JK][2-4]"[^>]*><v>')      # Days BA / DEV left empty
            self.assertIn('fullCalcOnLoad="1"', zipfile.ZipFile(out).read(fill.WORKBOOK).decode())
            with zipfile.ZipFile(client) as c:
                self.assertNotRegex(c.read(fill.SOW).decode(), r'<c r="[QRS]\d+"')


if __name__ == "__main__":
    unittest.main()
