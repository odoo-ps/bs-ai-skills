"""Unit tests of the import workbook builder. Run: python3 -m unittest discover -s tests/import

The workbook itself needs openpyxl (odev's Python): ~/odev/virtualenvs/<version>/bin/python -m unittest ...
The replay on a database is `skills/import/scripts/test_import.py`, run by hand.
"""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "import" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build  # noqa: E402

HAS_OPENPYXL = importlib.util.find_spec("openpyxl") is not None


def spec(*sheets):
    return {"client": "Demo", "version": "20.0", "language": "fr", "sheets": list(sheets) or [categories()]}


def categories(rows=None):
    return {"name": "Catégories", "model": "product.category", "menu": "Inventaire > Configuration",
            "columns": [["id", "Identifiant"], ["name", "Nom"], ["parent_id/id", "Parente"]],
            "rows": rows if rows is not None else [["c_drinks", "Boissons", ""], ["c_beer", "Bières", "c_drinks"]]}


def products(ref="c_beer"):
    return {"name": "Produits", "model": "product.template", "menu": "Ventes > Produits",
            "columns": [["id", "Id"], ["name", "Nom"], ["categ_id/id", "Catégorie"], ["default_code", "Réf"]],
            "rows": [["p_blonde", "Blonde", ref, "000123"]]}


class TestCheck(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(build.check(spec(categories(), products())), ([], []))

    def test_label_instead_of_technical_name(self):
        sheet = categories()
        sheet["columns"][1] = ["Nom", "Nom"]
        self.assertIn("not a technical field name", " ".join(build.check(spec(sheet))[0]))

    def test_order_between_sheets(self):
        self.assertIn("not the id of an earlier sheet", " ".join(build.check(spec(products(), categories()))[0]))

    def test_parent_must_be_above_in_same_sheet(self):
        rows = [["c_beer", "Bières", "c_drinks"], ["c_drinks", "Boissons", ""]]
        self.assertIn("put the parent row above", " ".join(build.check(spec(categories(rows)))[0]))

    def test_existing_record_by_module_id(self):
        sheet = {"name": "Sociétés", "model": "res.partner", "menu": "Contacts",
                 "columns": [["id", "Id"], ["name", "Nom"], ["country_id/id", "Pays"]],
                 "rows": [["p1", "Café", "base.be"]]}
        self.assertEqual(build.check(spec(sheet))[0], [])

    def test_duplicate_id_and_row_length(self):
        errors = " ".join(build.check(spec(categories([["c1", "A", ""], ["c1", "B", ""], ["c2", "C"]])))[0])
        self.assertIn("used twice", errors)
        self.assertIn("2 values for 3 columns", errors)

    def test_missing_id_column_warns(self):
        sheet = categories()
        sheet["columns"] = sheet["columns"][1:2]
        sheet["rows"] = [["Boissons"]]
        self.assertIn("duplicates", " ".join(build.check(spec(sheet))[1]))

    def test_sheet_title_is_valid_for_excel(self):
        title = build.sheet_title(12, "Prix / fournisseurs [achat] et conditions longues")
        self.assertLessEqual(len(title), 31)
        self.assertNotRegex(title, r"[\[\]:*?/\\]")


@unittest.skipUnless(HAS_OPENPYXL, "run with odev's Python to test the workbook itself")
class TestWorkbook(unittest.TestCase):
    def test_build(self):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp, "imports.xlsx")
            build.build(spec(categories(), products()), out)
            wb = openpyxl.load_workbook(out)
            self.assertEqual(wb.sheetnames, ["LISEZ-MOI", "1 Catégories", "2 Produits"])
            ws = wb["2 Produits"]
            self.assertEqual([c.value for c in ws[1]], ["id", "name", "categ_id/id", "default_code"])
            self.assertEqual(ws["D2"].value, "000123")           # leading zeros kept as text
            self.assertEqual(ws["B1"].comment.text, "Nom")


if __name__ == "__main__":
    unittest.main()
