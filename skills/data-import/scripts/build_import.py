#!/usr/bin/env python3
"""Build the import workbook: a README sheet, then one sheet per import, numbered in the order to import them.

    build_import.py check <import.json>                 only run the checks
    build_import.py build <import.json> <out.xlsx>      write the workbook (after the checks)

Needs Python 3 and openpyxl (`pip install openpyxl`). No database is touched.

import.json:
{
  "client": "...", "version": "20.0", "language": "fr",
  "modules": ["sale_management", "stock"],                       # apps of the test database
  "readme": ["a line for the consultant", "..."],                 # optional, after the generated steps
  "sheets": [
    {"name": "Catégories", "model": "product.category",
     "menu": "Inventaire > Configuration > Catégories de produits",
     "columns": [["id", "Identifiant (ne pas modifier)"], ["name", "Nom"], ["parent_id/id", "Catégorie parente"]],
     "rows": [["categ_boissons", "Boissons", ""], ["categ_bieres", "Bières", "categ_boissons"]],
     "after": "what to check in Odoo once imported"}
  ]
}
- A column header is the field's technical name (`name`, `categ_id/id`, `name@en_US`), never a label: Odoo matches
  it exactly, in any language. The label goes in the header's comment and in the README.
- `id` is the external identifier: a re-import updates the record instead of duplicating it. A `.../id` column
  points to an `id` of an earlier sheet or of a row above in the same sheet (parent categories first), or to the
  external id of an existing record (`base.be`, with a dot).
- Values: text, numbers, true/false, dates as "YYYY-MM-DD" (written as real date cells).
"""
import datetime
import json
import re
import sys

HEADER = re.compile(r"^(\.?id|[a-z_][a-z0-9_]*(/(\.?id|[a-z_][a-z0-9_]*))*)(@[a-z]{2}(_[A-Z]{2})?)?$")
EXTERNAL_ID = re.compile(r"^[A-Za-z0-9_.\-]+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
IBAN = re.compile(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$")
SECRET = re.compile(r"password|passwd|api_key|secret|token|identification_id|ssnid|passport", re.I)
FORBIDDEN = re.compile(r"[\[\]:*?/\\]")
LABELS = {
    "fr": {"readme": "LISEZ-MOI", "title": "Imports", "version": "Version Odoo", "order": "Ordre des imports",
           "how": "Pour chaque feuille, dans l'ordre", "step": ["Ouvrir le menu indiqué, puis Actions (engrenage) > "
           "Importer des enregistrements.", "Charger CE fichier et choisir la feuille dans la liste « Feuille ».",
           "Vérifier que chaque colonne est reliée à son champ (rien à modifier), puis cliquer sur Tester.",
           "Si le test est vert, cliquer sur Importer. Passer à la feuille suivante."],
           "cols": ["N°", "Feuille", "Modèle", "Menu", "Lignes", "À vérifier après l'import"],
           "fields": "Colonnes de chaque feuille", "fcols": ["Feuille", "Colonne (nom technique)", "Signification"],
           "notes": "Remarques", "keep": "Ne pas renommer les colonnes ni la colonne id : une nouvelle importation "
           "met alors à jour les fiches au lieu de créer des doublons."},
    "en": {"readme": "README", "title": "Imports", "version": "Odoo version", "order": "Import order",
           "how": "For each sheet, in order", "step": ["Open the menu given, then Actions (gear) > Import records.",
           "Upload THIS file and pick the sheet in the 'Sheet' list.",
           "Check that each column is linked to its field (nothing to change), then click Test.",
           "If the test is green, click Import. Go on to the next sheet."],
           "cols": ["No.", "Sheet", "Model", "Menu", "Rows", "To check after the import"],
           "fields": "Columns of each sheet", "fcols": ["Sheet", "Column (technical name)", "Meaning"],
           "notes": "Notes", "keep": "Do not rename the columns or the id column: importing again then updates the "
           "records instead of creating duplicates."},
}


def sheet_title(number, name):
    return f"{number} {FORBIDDEN.sub('-', name)}"[:31]


def is_iban(value):
    """A real IBAN (checksum included), so that references that only look like one pass."""
    text = re.sub(r"[ .\-]", "", str(value)).upper()
    if not IBAN.match(text):
        return False
    return int("".join(str(int(c, 36)) for c in text[4:] + text[:4])) % 97 == 1


def check(data):
    """Errors block the build; warnings are for the consultant."""
    errors, warnings = [], []
    sheets = data.get("sheets") or []
    if not sheets:
        errors.append("no sheets")
    if data.get("language", "en") not in LABELS:
        errors.append(f"language must be one of {sorted(LABELS)}")
    defined = {}                                   # external id -> (sheet number, model)
    for number, sheet in enumerate(sheets, 1):
        where = f"sheet {number} ({sheet.get('name')})"
        if not sheet.get("model") or not sheet.get("name") or not sheet.get("menu"):
            errors.append(f"{where}: name, model and menu are required")
        columns = [c[0] for c in sheet.get("columns", [])]
        if not columns:
            errors.append(f"{where}: no columns")
            continue
        for column in columns:
            if not HEADER.match(column):
                errors.append(f"{where}: column {column!r} is not a technical field name")
            if SECRET.search(column):
                errors.append(f"{where}: column {column!r} holds sensitive data: take it out, the consultant enters it by hand")
        if len(set(columns)) != len(columns):
            errors.append(f"{where}: a column is repeated")
        if "id" not in columns:
            warnings.append(f"{where}: no id column, a second import would create duplicates")
        rows = sheet.get("rows") or []
        if not rows:
            warnings.append(f"{where}: no rows")
        id_index = columns.index("id") if "id" in columns else None
        own = set()
        sheet_ids = {str(row[id_index]) for row in rows if id_index is not None and len(row) > id_index}
        for r, row in enumerate(rows, 2):
            if len(row) != len(columns):
                errors.append(f"{where} row {r}: {len(row)} values for {len(columns)} columns")
                continue
            if id_index is not None:
                xid = str(row[id_index] or "")
                if not xid or not EXTERNAL_ID.match(xid):
                    errors.append(f"{where} row {r}: id {xid!r} must be letters, digits, _ . -")
                elif xid in own or (xid in defined and defined[xid][1] == sheet["model"]):
                    errors.append(f"{where} row {r}: id {xid!r} used twice")
            for column, value in zip(columns, row):
                if is_iban(value):               # the value itself is never printed
                    errors.append(f"{where} row {r}: {column} holds a bank account number: take it out, the consultant "
                                  "enters it by hand")
                if not column.endswith("/id") or value in (None, ""):
                    continue
                for ref in str(value).split(","):
                    ref = ref.strip()
                    if ref in defined or ref in own or "." in ref:
                        continue                   # earlier sheet, earlier row, or an existing record (module.name)
                    if ref in sheet_ids:
                        errors.append(f"{where} row {r}: {column} = {ref!r} is on a lower row of the same sheet: "
                                      "put the parent row above")
                    else:
                        errors.append(f"{where} row {r}: {column} = {ref!r} is not the id of an earlier sheet")
            if id_index is not None:
                own.add(str(row[id_index]))
        for xid in own:
            defined[xid] = (number, sheet.get("model"))
    return errors, warnings


def build(data, out):
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    errors, warnings = check(data)
    if errors:
        raise SystemExit("ERROR: not written:\n  " + "\n  ".join(errors))
    t = LABELS[data.get("language", "en")]
    bold, head_fill = Font(bold=True), PatternFill("solid", fgColor="D9D2E9")
    wrap = Alignment(wrap_text=True, vertical="top")
    wb = Workbook()
    readme = wb.active
    readme.title = t["readme"]
    lines = [[f"{t['title']} · {data.get('client', '')}"], [f"{t['version']}: {data.get('version', '')}"], [],
             [t["how"]]] + [[f"{i}. {s}"] for i, s in enumerate(t["step"], 1)] + [[t["keep"]], [], [t["order"]],
                                                                                    t["cols"]]
    for row in lines:
        readme.append(row)
    readme["A1"].font = Font(bold=True, size=14)
    for cell in readme[len(lines)]:
        cell.font, cell.fill = bold, head_fill
    for number, sheet in enumerate(data["sheets"], 1):
        readme.append([number, sheet_title(number, sheet["name"]), sheet["model"], sheet["menu"],
                       len(sheet.get("rows", [])), sheet.get("after", "")])
    readme.append([])
    readme.append([t["fields"]])
    readme.append(t["fcols"])
    for cell in readme[readme.max_row]:
        cell.font, cell.fill = bold, head_fill
    for number, sheet in enumerate(data["sheets"], 1):
        for column, label in sheet["columns"]:
            readme.append([sheet_title(number, sheet["name"]), column, label])
    if data.get("readme"):
        readme.append([])
        readme.append([t["notes"]])
        for line in data["readme"]:
            readme.append([line])
    for column, width in zip("ABCDEF", (8, 28, 24, 48, 8, 60)):
        readme.column_dimensions[column].width = width
    for row in readme.iter_rows():
        for cell in row:
            cell.alignment = wrap
    for title in (t["how"], t["order"], t["fields"], t["notes"]):
        for row in readme.iter_rows(max_col=1):
            if row[0].value == title:
                row[0].font = Font(bold=True, size=12)

    for number, sheet in enumerate(data["sheets"], 1):
        ws = wb.create_sheet(sheet_title(number, sheet["name"]))
        ws.append([c[0] for c in sheet["columns"]])
        for index, (column, label) in enumerate(sheet["columns"], 1):
            cell = ws.cell(row=1, column=index)
            cell.font, cell.fill = bold, head_fill
            cell.comment = Comment(label, "Import")
            ws.column_dimensions[get_column_letter(index)].width = max(12, min(45, len(label) + 4, len(column) + 30))
        for r, row in enumerate(sheet.get("rows", []), 2):
            for c, value in enumerate(row, 1):
                cell = ws.cell(row=r, column=c)
                if isinstance(value, str) and DATE.match(value):
                    cell.value = datetime.date.fromisoformat(value)
                    cell.number_format = "yyyy-mm-dd"
                elif isinstance(value, str):
                    cell.value = value
                    cell.number_format = "@"           # text stays text: leading zeros, phone numbers, refs
                else:
                    cell.value = value
        ws.freeze_panes = "A2"
    wb.save(out)
    return warnings


def main(argv):
    if len(argv) == 3 and argv[1] == "check":
        errors, warnings = check(json.load(open(argv[2], encoding="utf-8")))
        for line in errors:
            print("ERROR:", line)
        for line in warnings:
            print("CHECK:", line)
        return 1 if errors else 0
    if len(argv) == 4 and argv[1] == "build":
        for line in build(json.load(open(argv[2], encoding="utf-8")), argv[3]):
            print("CHECK:", line)
        print("written:", argv[3])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
