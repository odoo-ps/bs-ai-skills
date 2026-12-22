#!/usr/bin/env python3
"""Write and check the Items sheet of the Discovery Analysis workbook.

  items.py fill <workbook.xlsx> <items.json> <output.xlsx> [--clear-rows 2-12] [--overwrite]
  items.py check <workbook.xlsx>
  items.py export <workbook.xlsx> <items.json> [--overwrite]
  items.py stats <items.json> [--sample 20] [--base <workbook.xlsx>]
  items.py merge-tests <items.json> <tests_dir>

fill   writes Readme values, Items rows, Integrations rows and, when the JSON has
       "tests", the Tests sheet (format: references/template-structure.md and
       references/db-tests.md) with the skill's formatting, then checks the
       result. Nothing is saved if a check fails.
check  checks a workbook and prints the counts for the final summary.
export writes the Items, Integrations and Tests of an existing workbook as the
       JSON of fill, to add documents to it (references/add-documents.md).
stats  reads the JSON only (before any workbook): confidence counts, what keeps
       items below Verified, testable items and the test options with estimates.
       With --base, compares the JSON with the existing workbook: new, changed
       and missing items; the test options then cover new and changed items only.
merge-tests  merges the sub-agents' tests/*.result.json into the JSON (Sources
       test: lines, tests entries, Confidence) and lists what is left to decide.

Exit code: 0 OK, 1 check errors, 2 usage or input error.
"""
import argparse
import hashlib
import json
import math
import re
import sys
import warnings
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

try:
    from openpyxl import load_workbook
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import column_index_from_string
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    sys.exit("openpyxl is missing: run `python3 -m pip install openpyxl`")

# openpyxl drops the list validations Excel stores in extLst; restore_ext_lists() puts them back.
warnings.filterwarnings("ignore", message="Data Validation extension is not supported")

# Colours of the skill, applied whatever the template (hex RGB).
BLACK = "000000"
HEADER_FILL = "DEF5FF"
ODD_FILL, EVEN_FILL = "F3F3F3", "FFFFFF"
UNVERIFIED = "FC787D"
TAGS = {"ASSUMPTION": "4A86E8", "OPEN POINT": "FBB130", "RECOMMENDATION": "714B67", "RISK": "CC0000"}
FONT_NAME, FONT_SIZE = "Inter", 10
TAG_RE = re.compile(r"\[(%s)\]" % "|".join(TAGS))

# Confidence levels, in review order (references/odev-code-checks.md §3), and their colour.
CONFIDENCE = {"Unverified": UNVERIFIED, "Partial": "E69138", "Verified": "38761D"}
SAMPLE_RATE = 0.10  # share of Verified items the BA also tests in a database

# JSON key -> start of the normalised column header.
ITEM_COLS = {
    "ref": "ref", "phase": "phase", "group": "group", "related": "r.i.",
    "need": "business need", "type": "type of work", "priority": "must / nice",
    "answer": "functional answer", "technical": "technical comment",
    "confidence": "confidence", "further": "to go further", "sources": "sources",
    "risk": "adoption risk",
}
HUMAN_COLS = {"days_ba": "days ba", "days_dev": "days dev", "verified_by": "verified by"}
BOLD_KEYS = ("type", "priority", "risk")
ITEM_KEYS = set(ITEM_COLS) | {"header", "untestable"}  # untestable: reason, JSON only

# Test options (references/db-tests.md §2). Estimates to calibrate with the times
# `merge-tests` reports: writing a test (reading the code included) dominates.
EST_DB_MINUTES = 1            # measured: 38-43 s to create the database (2026-12-10)
EST_ITEM_MINUTES = 4          # not measured yet: reading the code + writing + running one test
EST_ITEM_TOKENS = 20000       # not measured yet: one sub-agent for one item
EST_MAIN_TOKENS = 1500        # brief + result read by the main agent, per item
EST_SPREAD = 0.5              # estimates shown as +/- 50 %
PARALLEL = 3                  # sub-agents at the same time
TEST_SAMPLE_RATE = 0.20       # default random sample of the testable items
INTG_COLS = {
    "ref": "ref", "phase": "phase", "software": "software", "description": "description",
    "models": "odoo target model", "direction": "direction", "protocol": "interface protocol",
    "format": "format", "frequency": "frequency", "responsible": "responsible",
    "comment": "comment",
}
# Optional database tests (references/db-tests.md): sheet created by the script.
TESTS_SHEET = "Tests"
TEST_KEYS = ("ref", "item", "result", "showed", "script")
TEST_HEADERS = {
    "EN": ("Ref", "Item", "Result", "What the test showed", "Script"),
    "FR": ("Ref", "Item", "Résultat", "Ce que le test a montré", "Script"),
}
TEST_WIDTHS = (8, 40, 10, 80, 28)
TEST_RESULTS = {"PASS": CONFIDENCE["Verified"], "FAIL": UNVERIFIED}
EXAMPLE_MARK = "header line (one per group)"
ASSETS_DIR = (Path(__file__).resolve().parent.parent / "assets").resolve()


class InputError(Exception):
    pass


def norm(value):
    return re.sub(r"\s+", " ", str(value)).strip().lower() if value is not None else ""


def text(value):
    return "" if value is None else str(value).strip()


def hidden_columns(ws):
    hidden = set()
    for key, dim in ws.column_dimensions.items():
        if dim.hidden:
            lo = dim.min or column_index_from_string(key)
            hidden.update(range(lo, (dim.max or lo) + 1))
    return hidden


def map_columns(ws, row, wanted, sheet):
    """Return ({key: column}, [visible table columns]) found by header on `row`."""
    hidden = hidden_columns(ws)
    headers = {c: norm(ws.cell(row, c).value) for c in range(1, ws.max_column + 1) if c not in hidden}
    headers = {c: h for c, h in headers.items() if h}
    cols, problems = {}, []
    for key, prefix in wanted.items():
        hits = [c for c, h in headers.items() if h.startswith(prefix)]
        if len(hits) == 1:
            cols[key] = hits[0]
        else:
            problems.append(f"{sheet}: header '{prefix}…' found {len(hits)} times on row {row}")
    if problems:
        raise InputError("\n".join(problems))
    return cols, sorted(headers)


def find_header_row(ws, first_header, sheet):
    for r in range(1, 11):
        if any(norm(c.value).startswith(first_header) for c in ws[r]):
            return r
    raise InputError(f"{sheet}: no header row starting with '{first_header}' in rows 1-10")


def list_rule(wb, ws, col):
    """Allowed values and last covered row of the list validation on `col`, or (None, None)."""
    for dv in ws.data_validations.dataValidation:
        if dv.type != "list" or not dv.formula1:
            continue
        ranges = [r for r in dv.sqref.ranges if r.min_col <= col <= r.max_col]
        if not ranges:
            continue
        last = max(r.max_row for r in ranges)
        formula = dv.formula1
        if formula.startswith('"'):
            return [v.strip() for v in formula.strip('"').split(",")], last
        sheet, rng = formula.rsplit("!", 1)
        cells = wb[sheet.strip("'")][rng.replace("$", "")]
        return [text(c.value) for row in cells for c in row if text(c.value)], last
    return None, None


NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "x14": "http://schemas.microsoft.com/office/spreadsheetml/2009/9/main",
    "xm": "http://schemas.microsoft.com/office/excel/2006/main",
}


def restore_ext_lists(wb, path):
    """Re-add the list validations Excel keeps in extLst (lists pointing to another
    sheet, e.g. Phase and Group -> Settings). openpyxl drops them on load, which
    would remove the drop-downs from the output and the checks on those columns."""
    try:
        with zipfile.ZipFile(path) as z:
            book = ET.fromstring(z.read("xl/workbook.xml"))
            rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            targets = {r.get("Id"): r.get("Target") for r in rels}
            for sheet in book.iter(f"{{{NS['main']}}}sheet"):
                target = targets.get(sheet.get(f"{{{NS['rel']}}}id"), "")
                part = target.lstrip("/") if target.startswith("/") else "xl/" + target
                if part not in z.namelist() or sheet.get("name") not in wb.sheetnames:
                    continue
                ws = wb[sheet.get("name")]
                have = {str(dv.sqref) for dv in ws.data_validations.dataValidation}
                for dv in ET.fromstring(z.read(part)).iter(f"{{{NS['x14']}}}dataValidation"):
                    formula = dv.find("x14:formula1/xm:f", NS)
                    sqref = dv.find("xm:sqref", NS)
                    if dv.get("type") != "list" or formula is None or sqref is None or sqref.text in have:
                        continue
                    ws.add_data_validation(DataValidation(
                        type="list", formula1=formula.text, sqref=sqref.text, allow_blank=True,
                        showErrorMessage=dv.get("showErrorMessage") == "1"))
    except (KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        raise InputError(f"cannot read the lists of {Path(path).name}: {exc}")


def open_workbook(path):
    wb = load_workbook(path, rich_text=True)
    restore_ext_lists(wb, path)
    return wb


class Sheet:
    """A table (Items or Integrations): columns by header, lists, capacity."""

    def __init__(self, wb, name, wanted, extra=None):
        if name not in wb.sheetnames:
            raise InputError(f"sheet '{name}' missing")
        self.ws = wb[name]
        self.name = name
        self.header_row = find_header_row(self.ws, "ref", name)
        self.cols, self.visible = map_columns(self.ws, self.header_row, {**wanted, **(extra or {})}, name)
        self.lists, caps = {}, []
        for key, col in self.cols.items():
            values, last = list_rule(wb, self.ws, col)
            if values is not None:
                self.lists[key] = values
                caps.append(last)
        self.last_row = max(caps) if caps else self.ws.max_row

    def get(self, row, key):
        return self.ws.cell(row, self.cols[key]).value

    def is_empty(self, row):
        return all(text(self.ws.cell(row, c).value) == "" for c in self.visible)

    def used_rows(self):
        return [r for r in range(self.header_row + 1, self.ws.max_row + 1) if not self.is_empty(r)]


# ---------------------------------------------------------------- formatting

def font(color=BLACK, bold=False):
    return InlineFont(rFont=FONT_NAME, sz=FONT_SIZE, b=bold or None, color="FF" + color)


def style(cell, fill=None, bold=False):
    cell.font = Font(name=FONT_NAME, size=FONT_SIZE, bold=bold, color="FF" + BLACK)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    if fill:
        cell.fill = PatternFill("solid", fgColor="FF" + fill)


def need_rich(value):
    title, _, rest = value.partition("\n")
    blocks = [TextBlock(font(bold=True), title)]
    if rest:
        blocks.append(TextBlock(font(), "\n" + rest))
    return CellRichText(blocks)


def answer_rich(value, unverified):
    color = UNVERIFIED if unverified else BLACK
    blocks, pos = [], 0
    for m in TAG_RE.finditer(value):
        if m.start() > pos:
            blocks.append(TextBlock(font(color), value[pos:m.start()]))
        color = TAGS[m.group(1)]
        blocks.append(TextBlock(font(color, bold=True), m.group(0)))
        pos = m.end()
    if pos < len(value):
        blocks.append(TextBlock(font(color), value[pos:]))
    return CellRichText(blocks)


def row_fill(row):
    return ODD_FILL if row % 2 else EVEN_FILL


def cell_value(value):
    if isinstance(value, str) and re.fullmatch(r"\d+", value.strip()):
        return int(value)
    return value


# ---------------------------------------------------------------- fill

def parse_rows(spec):
    m = re.fullmatch(r"(\d+)-(\d+)", spec or "")
    if not m or int(m.group(1)) < 2 or int(m.group(1)) > int(m.group(2)):
        raise InputError(f"--clear-rows expects FIRST-LAST with FIRST >= 2, got '{spec}'")
    return range(int(m.group(1)), int(m.group(2)) + 1)


def check_item_input(i, item, kept_drop=()):
    """kept_drop: refs already marked Drop by the BA in the workbook (kept as they are)."""
    where = f"items[{i}]"
    if "unverified" in item:
        raise InputError(f"{where}: 'unverified' was replaced by 'confidence' (Verified, Partial, Unverified)")
    unknown = set(item) - ITEM_KEYS
    if unknown:
        raise InputError(f"{where}: unknown keys {sorted(unknown)} (Days BA, Days DEV and Verified by are never filled)")
    need = text(item.get("need"))
    if not need:
        raise InputError(f"{where}: 'need' is required")
    if item.get("header"):
        if item.get("ref") not in (None, ""):
            raise InputError(f"{where}: a group header row has no 'ref'")
        if text(item.get("confidence")):
            raise InputError(f"{where}: a group header row has no 'confidence'")
        return
    for key in ("ref", "group", "type", "priority", "answer", "confidence"):
        if text(item.get(key)) == "":
            raise InputError(f"{where}: '{key}' is required")
    title = need.partition("\n")[0].strip()
    if not (title.startswith("[") and title.endswith("]")):
        raise InputError(f"{where} (ref {item['ref']}): 'need' must start with '[Short title]' on its own line")
    if item["priority"] == "Drop" and text(item["ref"]) not in kept_drop:
        raise InputError(f"{where}: 'Drop' is reserved for the BA")


def write_item(items, row, item):
    ws = items.ws
    header = bool(item.get("header"))
    values = dict(item)
    if header:
        values.setdefault("type", "STD")
        values.setdefault("priority", "Must")
    for col in items.visible:
        style(ws.cell(row, col), HEADER_FILL if header else row_fill(row), bold=header)
    for key, col in items.cols.items():
        if key in HUMAN_COLS:
            continue
        value = values.get(key)
        cell = ws.cell(row, col)
        if value in (None, ""):
            cell.value = None
        elif key == "need" and not header:
            cell.value = need_rich(str(value))
        elif key == "answer" and not header:
            cell.value = answer_rich(str(value), values.get("confidence") == "Unverified")
        else:
            cell.value = cell_value(value) if key == "ref" else value
            if key in BOLD_KEYS:
                cell.font = Font(name=FONT_NAME, size=FONT_SIZE, bold=True, color="FF" + BLACK)
            elif key == "confidence":
                cell.font = Font(name=FONT_NAME, size=FONT_SIZE, bold=True,
                                 color="FF" + CONFIDENCE.get(value, BLACK))


def item_titles(items):
    """{ref: short title} from the Business need of each item row."""
    titles = {}
    for r in items.used_rows():
        ref = text(items.get(r, "ref"))
        if ref:
            titles[ref] = text(items.get(r, "need")).partition("\n")[0].strip().strip("[]").strip()
    return titles


def write_tests(wb, tests, language, titles):
    """Write the Tests sheet; a row with the same (ref, script) is replaced."""
    if language not in TEST_HEADERS:
        raise InputError(f"'language' must be one of {', '.join(TEST_HEADERS)}, got '{language}'")
    if TESTS_SHEET in wb.sheetnames:
        ws = wb[TESTS_SHEET]
    else:
        ws = wb.create_sheet(TESTS_SHEET)
        for i, width in enumerate(TEST_WIDTHS):
            ws.column_dimensions[chr(ord("A") + i)].width = width
        ws.freeze_panes = "A2"
    for c, label in enumerate(TEST_HEADERS[language], start=1):
        cell = ws.cell(1, c, label)
        style(cell, HEADER_FILL, bold=True)
    existing = {(text(ws.cell(r, 1).value), text(ws.cell(r, 5).value)): r
                for r in range(2, ws.max_row + 1) if text(ws.cell(r, 1).value)}
    next_row = max(existing.values(), default=1) + 1
    for i, test in enumerate(tests):
        where = f"tests[{i}]"
        unknown = set(test) - set(TEST_KEYS)
        if unknown:
            raise InputError(f"{where}: unknown keys {sorted(unknown)}")
        for key in ("ref", "result", "showed", "script"):
            if text(test.get(key)) == "":
                raise InputError(f"{where}: '{key}' is required")
        ref, result = text(test["ref"]), text(test["result"]).upper()
        if result not in TEST_RESULTS:
            raise InputError(f"{where}: result must be PASS or FAIL, got '{test['result']}'")
        if ref not in titles:
            raise InputError(f"{where}: ref {ref} is not an item")
        key = (ref, text(test["script"]))
        if key in existing:
            row = existing[key]
        else:
            row, next_row = next_row, next_row + 1
            existing[key] = row
        values = (cell_value(ref), text(test.get("item")) or titles[ref], result, text(test["showed"]), key[1])
        for c, value in enumerate(values, start=1):
            cell = ws.cell(row, c, value)
            style(cell, row_fill(row), bold=(c == 3))
        ws.cell(row, 3).font = Font(name=FONT_NAME, size=FONT_SIZE, bold=True, color="FF" + TEST_RESULTS[result])


def fill(args):
    src, out = Path(args.workbook).resolve(), Path(args.output).resolve()
    if out == src:
        raise InputError("output must be a new file, never the original")
    if ASSETS_DIR in out.parents:
        raise InputError("never write into the skill's assets/ folder")
    if out.exists() and not args.overwrite:
        raise InputError(f"{out.name} exists: choose another name or pass --overwrite")
    try:
        data = json.loads(Path(args.items).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InputError(f"cannot read {args.items}: {exc}")

    wb = open_workbook(src)
    items = Sheet(wb, "Items", ITEM_COLS, HUMAN_COLS)

    for row in parse_rows(args.clear_rows) if args.clear_rows else []:
        for col in items.visible:
            cell = items.ws.cell(row, col)
            cell.value = None
            style(cell, row_fill(row))

    readme = data.get("readme") or {}
    if readme:
        ws = wb["Readme"]
        labels = {norm(ws.cell(r, 2).value): r for r in range(1, ws.max_row + 1) if ws.cell(r, 2).value}
        for label, value in readme.items():
            if norm(label) not in labels:
                raise InputError(f"Readme: no label '{label}' in column B")
            ws.cell(labels[norm(label)], 3).value = value

    existing = {text(items.get(r, "ref")): r for r in items.used_rows() if text(items.get(r, "ref"))}
    kept_drop = {ref for ref, r in existing.items() if text(items.get(r, "priority")) == "Drop"}
    # Group header rows have no Ref: an existing one is matched by its group (one header per group).
    headers = {}
    for r in items.used_rows():
        if not text(items.get(r, "ref")) and text(items.get(r, "group")):
            headers.setdefault(norm(items.get(r, "group")), r)
    next_row = max(items.used_rows(), default=items.header_row) + 1
    seen = set()
    for i, item in enumerate(data.get("items") or []):
        check_item_input(i, item, kept_drop)
        ref = text(item.get("ref"))
        if ref:
            if ref in seen:
                raise InputError(f"items[{i}]: ref {ref} used twice in the JSON")
            seen.add(ref)
        group = norm(item.get("group"))
        if item.get("header") and group in headers:
            row = headers.pop(group)
        elif ref in existing:
            row = existing[ref]
        else:
            row, next_row = next_row, next_row + 1
        if row > items.last_row:
            raise InputError(f"Items: row {row} is beyond the lists (last row {items.last_row}); ask the user to extend the range")
        write_item(items, row, item)

    intg_rows = data.get("integrations") or []
    if intg_rows:
        intg = Sheet(wb, "Integrations", INTG_COLS)
        # The rows of a ref given in the JSON replace that ref's rows: no duplicates when adding documents.
        replaced = {text(e.get("ref")) for e in intg_rows}
        for r in intg.used_rows():
            if text(intg.get(r, "ref")) in replaced:
                for col in intg.visible:
                    intg.ws.cell(r, col).value = None
        free = [r for r in range(intg.header_row + 1, intg.last_row + 1) if intg.is_empty(r)]
        if len(free) < len(intg_rows):
            raise InputError(f"Integrations: {len(intg_rows)} rows to write, {len(free)} free up to row {intg.last_row}; ask the user to extend the range")
        for i, (row, entry) in enumerate(zip(free, intg_rows)):
            unknown = set(entry) - set(INTG_COLS)
            if unknown:
                raise InputError(f"integrations[{i}]: unknown keys {sorted(unknown)}")
            for col in intg.visible:
                style(intg.ws.cell(row, col))
            for key, col in intg.cols.items():
                value = entry.get(key)
                intg.ws.cell(row, col).value = None if value in (None, "") else (cell_value(value) if key == "ref" else value)

    tests = data.get("tests") or []
    if tests:
        write_tests(wb, tests, text(data.get("language") or "EN").upper(), item_titles(items))

    errors, summary = check_workbook(wb)
    if errors:
        print("NOT SAVED: fix the JSON and run again", *errors, sep="\n- ")
        return 1
    wb.save(out)
    print(f"Saved: {out}")
    print(summary)
    return 0


# ---------------------------------------------------------------- check

def source_kinds(sources):
    """Kinds of proof cited in Sources, one per line: 'code: …', 'doc: …'."""
    return {line.split(":", 1)[0].strip().lower() for line in sources.splitlines() if ":" in line}


def test_lines(sources):
    """{script: result} of the 'test: <script> · <database> · PASS|FAIL' lines of Sources."""
    found = {}
    for line in sources.splitlines():
        kind, _, rest = line.partition(":")
        if kind.strip().lower() == "test" and rest.strip():
            parts = [p.strip() for p in rest.split("·")]
            found[parts[0]] = parts[-1].upper() if len(parts) > 1 else ""
    return found


def confidence_errors(label, level, priority, answer, sources):
    tests = test_lines(sources)
    bad = [s for s, res in tests.items() if res not in TEST_RESULTS]
    if bad:
        return [f"{label}: test line for {', '.join(bad)} must end with '· PASS' or '· FAIL'"]
    if "FAIL" in tests.values() and level != "Unverified":
        return [f"{label}: a failed test makes the item Unverified"]
    if level == "Verified":
        kinds = source_kinds(sources)
        if "code" not in kinds:
            return [f"{label}: Verified without a 'code:' line in Sources"]
        if "doc" not in kinds and "PASS" not in tests.values():
            return [f"{label}: Verified without a 'doc:' line or a passed 'test:' line in Sources"]
        tags = [t for t in ("[ASSUMPTION]", "[OPEN POINT]") if t in answer]
        if tags:
            return [f"{label}: Verified with {' and '.join(tags)} in the answer (Partial at most)"]
    if priority == "To be clarified" and level != "Unverified":
        return [f"{label}: To be clarified must be Unverified"]
    return []


def read_tests(wb):
    """{(ref, script): result} of the Tests sheet, and its errors."""
    if TESTS_SHEET not in wb.sheetnames:
        return {}, []
    ws, rows, errors = wb[TESTS_SHEET], {}, []
    if norm(ws.cell(1, 1).value) != "ref":
        return {}, [f"{TESTS_SHEET}: cell A1 must be 'Ref'"]
    for r in range(2, ws.max_row + 1):
        values = [text(ws.cell(r, c).value) for c in range(1, len(TEST_KEYS) + 1)]
        if not any(values):
            continue
        ref, _, result, showed, script = values
        if not (ref and result and showed and script):
            errors.append(f"{TESTS_SHEET} row {r}: Ref, Result, what the test showed and Script are required")
        if result not in TEST_RESULTS:
            errors.append(f"{TESTS_SHEET} row {r}: result must be PASS or FAIL")
        rows[(ref, script)] = result
    return rows, errors


def stable_sample(pairs, rate):
    """Stable random sample of (ref, need) pairs: same content, same sample."""
    if not pairs:
        return []
    size = math.ceil(len(pairs) * rate)
    ranked = sorted(pairs, key=lambda rn: hashlib.sha1(f"{rn[0]}|{rn[1]}".encode()).hexdigest())
    return sorted((ref for ref, _ in ranked[:size]), key=ref_key)


def spot_check(verified):
    return stable_sample(verified, SAMPLE_RATE)


def ref_key(ref):
    return [int(p) if p.isdigit() else p for p in ref.split(".")]


def refs_line(label, refs):
    return f"{label}: {len(refs)}" + (f" (refs {', '.join(refs)})" if refs else "")


def check_workbook(wb):
    errors = []
    items = Sheet(wb, "Items", ITEM_COLS, HUMAN_COLS)
    intg = Sheet(wb, "Integrations", INTG_COLS) if "Integrations" in wb.sheetnames else None
    intg_refs = set()
    if intg:
        for r in intg.used_rows():
            ref = text(intg.get(r, "ref"))
            intg_refs.add(ref)
            for key, allowed in intg.lists.items():
                v = text(intg.get(r, key))
                if v and v not in allowed:
                    errors.append(f"Integrations row {r}: '{v}' not allowed in {key} ({', '.join(allowed)})")

    sheet_tests, test_errors = read_tests(wb)
    errors += test_errors
    cited_tests = {}

    refs, by_type, by_group = Counter(), Counter(), Counter()
    clarify, assumptions, open_points = [], [], []
    by_level, verified, estimated = {level: [] for level in CONFIDENCE}, [], []
    for r in items.used_rows():
        g = lambda k: text(items.get(r, k))
        ref, need, answer = g("ref"), g("need"), g("answer")
        label = f"Items row {r}" + (f" (ref {ref})" if ref else "")
        if r > items.last_row:
            errors.append(f"{label}: beyond the lists (last row {items.last_row})")
        if EXAMPLE_MARK in need.lower():
            errors.append(f"{label}: example row of the template left")
        if ref and any(g(key) for key in HUMAN_COLS):
            estimated.append(ref)  # filled by the consultants; the script never writes these columns
        for key, allowed in items.lists.items():
            if key in HUMAN_COLS:
                continue
            v = g(key)
            if v and v not in allowed:
                errors.append(f"{label}: '{v}' not allowed in {ITEM_COLS[key]} ({', '.join(allowed)})")
        if g("priority") == "Must" and not g("phase"):
            errors.append(f"{label}: Must without Phase")
        if not ref:
            if need.startswith("["):
                errors.append(f"{label}: item without Ref")
            continue  # group header row
        refs[ref] += 1
        by_type[g("type")] += 1
        by_group[g("group")] += 1
        if g("priority") == "To be clarified":
            clarify.append(ref)
            if "[OPEN POINT]" not in answer:
                errors.append(f"{label}: To be clarified without [OPEN POINT]")
        if g("type") == "STD" and g("technical"):
            errors.append(f"{label}: Technical Comment must be empty for STD")
        if g("type") == "INTG" and intg is not None and ref not in intg_refs:
            errors.append(f"{label}: INTG without a row in Integrations")
        level = g("confidence")
        if level in by_level:
            by_level[level].append(ref)
        elif not level or "confidence" not in items.lists:  # otherwise the list check reported it
            errors.append(f"{label}: Confidence must be one of {', '.join(CONFIDENCE)}")
        if level == "Verified":
            verified.append((ref, need))
        errors += confidence_errors(label, level, g("priority"), answer, g("sources"))
        for script, result in test_lines(g("sources")).items():
            cited_tests[(ref, script)] = result
            if (ref, script) not in sheet_tests:
                errors.append(f"{label}: test {script} cited in Sources has no row in {TESTS_SHEET}")
            elif result in TEST_RESULTS and sheet_tests[(ref, script)] != result:
                errors.append(f"{label}: test {script} is {result} in Sources, {sheet_tests[(ref, script)]} in {TESTS_SHEET}")
        if "[ASSUMPTION]" in answer:
            assumptions.append(ref)
        if "[OPEN POINT]" in answer:
            open_points.append(ref)
    errors += [f"Items: ref {ref} used {n} times" for ref, n in refs.items() if n > 1]
    for ref in sorted(intg_refs - set(refs)):
        errors.append(f"Integrations: ref {ref or '(empty)'} is not an item")
    for ref, script in sorted(set(sheet_tests) - set(cited_tests)):
        errors.append(f"{TESTS_SHEET}: test {script} (ref {ref}) is not cited in the Sources of item {ref}")
    passed = sorted({ref for (ref, _), res in sheet_tests.items() if res == "PASS"}, key=ref_key)
    failed = sorted({ref for (ref, _), res in sheet_tests.items() if res == "FAIL"}, key=ref_key)

    summary = "\n".join([
        f"items: {sum(refs.values())} · " + ", ".join(f"{k} {n}" for k, n in sorted(by_type.items())),
        "groups: " + ", ".join(f"{k} {n}" for k, n in by_group.items()),
        "confidence: " + " · ".join(f"{k} {len(v)}" for k, v in by_level.items()),
        "review order (every item is reviewed; this sets the order):",
        "  " + refs_line("1. Unverified", by_level["Unverified"]),
        "  " + refs_line("2. Partial", by_level["Partial"]),
        "  " + refs_line("3. Verified", by_level["Verified"]),
        refs_line(f"spot-check sample ({SAMPLE_RATE:.0%} of Verified, BA reproduces in a database)",
                  spot_check(verified)),
        refs_line("to be clarified", clarify),
        refs_line("items with [ASSUMPTION]", assumptions),
        refs_line("items with [OPEN POINT]", open_points),
    ] + ([
        f"estimated by the consultants (Days BA, Days DEV or Verified by filled): {len(estimated)}",
    ] if estimated else []) + ([
        f"database tests ({TESTS_SHEET} sheet): {len(sheet_tests)}",
        "  " + refs_line("PASS", passed),
        "  " + refs_line("FAIL", failed),
    ] if sheet_tests else []))
    return errors, summary


def check(args):
    errors, summary = check_workbook(open_workbook(args.workbook))
    print("ERRORS" if errors else "OK", *errors, sep="\n- " if errors else "\n")
    print(summary)
    return 1 if errors else 0


# ---------------------------------------------------------------- export (adding documents)

def json_value(value):
    """Cell value as written in the JSON: rich text as plain text, whole numbers as int."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, (int, float)):
        return value
    return text(value)


def read_workbook(wb):
    """Items, Integrations and Tests of a workbook, in the JSON format of fill,
    and {ref: True} for the items the consultants already estimated."""
    items = Sheet(wb, "Items", ITEM_COLS, HUMAN_COLS)
    rows, estimated = [], {}
    for r in items.used_rows():
        if EXAMPLE_MARK in text(items.get(r, "need")).lower():
            continue  # example row of the template
        entry = {}
        for key in ITEM_COLS:
            value = json_value(items.get(r, key))
            if value != "":
                entry[key] = value
        ref = text(entry.get("ref"))
        if not ref:
            entry = {"header": True, **entry}
        elif any(text(items.get(r, key)) for key in HUMAN_COLS):
            estimated[ref] = True
        rows.append(entry)
    data = {"items": rows}
    if "Integrations" in wb.sheetnames:
        intg = Sheet(wb, "Integrations", INTG_COLS)
        data["integrations"] = [
            {k: v for k in INTG_COLS if (v := json_value(intg.get(r, k))) != ""}
            for r in intg.used_rows()]
    if TESTS_SHEET in wb.sheetnames:
        ws = wb[TESTS_SHEET]
        header = text(ws.cell(1, 3).value)
        data["language"] = next((lang for lang, h in TEST_HEADERS.items() if h[2] == header), "EN")
        data["tests"] = []
        for r in range(2, ws.max_row + 1):
            values = [ws.cell(r, c).value for c in range(1, len(TEST_KEYS) + 1)]
            if any(text(v) for v in values):
                data["tests"].append({k: json_value(v) for k, v in zip(TEST_KEYS, values) if text(v)})
    return data, estimated


def export(args):
    out = Path(args.items)
    if out.exists() and not args.overwrite:
        raise InputError(f"{out.name} exists: choose another name or pass --overwrite")
    data, estimated = read_workbook(open_workbook(args.workbook))
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    items = [i for i in data["items"] if not i.get("header")]
    refs = [text(i["ref"]) for i in items]
    numbers = [int(r) for r in refs if r.isdigit()]
    print(f"Exported: {out}")
    print(f"items: {len(items)} · group headers: {len(data['items']) - len(items)} · "
          f"integrations: {len(data.get('integrations', []))} · tests: {len(data.get('tests', []))}")
    print(f"next free ref: {max(numbers, default=0) + 1}")
    print(refs_line("estimated by the consultants (never change their columns)", sorted(estimated, key=ref_key)))
    print(refs_line("Drop (set by the BA, keep as is)",
                    [text(i["ref"]) for i in items if text(i.get("priority")) == "Drop"]))
    return 0


COMPARED = [k for k in ITEM_COLS if k != "ref"]


def compare(base_items, new_items):
    """New, changed ({ref: [keys]}) and missing refs between the workbook and the JSON."""
    base = {text(i["ref"]): i for i in base_items}
    new = {text(i["ref"]): i for i in new_items}
    same = lambda a, b: norm(a) == norm(b)
    changed = {}
    for ref in base.keys() & new.keys():
        keys = [k for k in COMPARED if not same(base[ref].get(k), new[ref].get(k))]
        if keys:
            changed[ref] = keys
    added = sorted(new.keys() - base.keys(), key=ref_key)
    missing = sorted(base.keys() - new.keys(), key=ref_key)
    return added, changed, missing


# ---------------------------------------------------------------- stats and tests (JSON only)

def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InputError(f"cannot read {path}: {exc}")


def json_items(data, kept_drop=()):
    """Validated item entries of the JSON (group header rows left out)."""
    rows = []
    for i, item in enumerate(data.get("items") or []):
        check_item_input(i, item, kept_drop)
        if not item.get("header"):
            rows.append(item)
    return rows


def missing_proofs(item):
    """What keeps an item below Verified, in plain words."""
    sources, answer = text(item.get("sources")), text(item.get("answer"))
    kinds, tests = source_kinds(sources), test_lines(sources)
    missing = []
    if text(item.get("priority")) == "To be clarified":
        missing.append("to be clarified")
    if "code" not in kinds:
        missing.append("no code")
    if "doc" not in kinds and "PASS" not in tests.values():
        missing.append("no doc")
    missing += [tag.strip("[]").lower() for tag in ("[ASSUMPTION]", "[OPEN POINT]") if tag in answer]
    if "FAIL" in tests.values():
        missing.append("failed test")
    return missing


def testable(item, retest=False):
    """(True, '') or (False, reason): a test can bring the missing behaviour proof.
    retest: the answer changed after a test, which may no longer prove it."""
    sources = text(item.get("sources"))
    if text(item.get("priority")) == "To be clarified":
        return False, "to be clarified"
    if text(item.get("type")) != "STD":
        return False, f"{text(item.get('type'))}: no standard behaviour to test"
    if text(item.get("untestable")):
        return False, text(item["untestable"])
    if "doc" in source_kinds(sources):
        return False, "confirmed by the doc"
    if test_lines(sources) and not retest:
        return False, "already tested"
    return True, ""


def modules_of(items):
    """Odoo modules named in the code: lines (addons/<module>/… or <module>/…)."""
    modules = set()
    for item in items:
        for line in text(item.get("sources")).splitlines():
            kind, _, rest = line.partition(":")
            if kind.strip().lower() != "code" or "·" not in rest:
                continue
            path = rest.split("·", 1)[1].strip().split()[0]
            parts = [p for p in path.split("/") if p]
            if parts[:1] == ["addons"]:
                parts = parts[1:]
            if parts and re.fullmatch(r"[a-z0-9_]+", parts[0]):
                modules.add(parts[0])
    return sorted(modules)


def estimate(n):
    if not n:
        return "—"
    minutes = EST_DB_MINUTES + math.ceil(n / PARALLEL) * EST_ITEM_MINUTES
    tokens = n * (EST_ITEM_TOKENS + EST_MAIN_TOKENS)
    lo, hi = 1 - EST_SPREAD, 1 + EST_SPREAD
    return (f"~{max(1, round(minutes * lo))}–{round(minutes * hi)} min · "
            f"~{round(tokens * lo / 1000)}k–{round(tokens * hi / 1000)}k tokens")


def stats(args):
    data = read_json(args.items)
    base, estimated, kept_drop = None, {}, ()
    if args.base:
        base_data, estimated = read_workbook(open_workbook(args.base))
        base = [i for i in base_data["items"] if not i.get("header")]
        kept_drop = {text(i["ref"]) for i in base if text(i.get("priority")) == "Drop"}
    items = json_items(data, kept_drop)
    errors = []
    for item in items:
        errors += confidence_errors(f"ref {item['ref']}", text(item.get("confidence")), text(item.get("priority")),
                                    text(item.get("answer")), text(item.get("sources")))
    scope, retest = None, set()
    if base is not None:
        added, changed, missing = compare(base, items)
        by_ref = {text(i["ref"]): i for i in items}
        errors += [f"ref {ref}: in the workbook, missing from the JSON (never remove a row; ask the user)"
                   for ref in missing]
        errors += [f"ref {ref}: new item without a 'source:' line in Sources (the document it comes from)"
                   for ref in added if "source" not in source_kinds(text(by_ref[ref].get("sources")))]
        retest = {ref for ref, keys in changed.items()
                  if "answer" in keys and test_lines(text(by_ref[ref].get("sources")))}
        scope = set(added) | set(changed)
    levels = {level: [text(i["ref"]) for i in items if text(i.get("confidence")) == level] for level in CONFIDENCE}
    gaps = Counter(m for i in items if text(i.get("confidence")) != "Verified" for m in missing_proofs(i))
    candidates, excluded = [], Counter()
    for item in items:
        ref = text(item["ref"])
        if scope is not None and ref not in scope:
            continue
        ok, reason = testable(item, retest=ref in retest)
        if ok:
            candidates.append(item)
        elif text(item.get("confidence")) != "Verified":
            excluded[reason] += 1
    refs = [text(i["ref"]) for i in candidates]
    sample = stable_sample([(text(i["ref"]), text(i["need"])) for i in candidates], args.sample / 100)

    print("ERRORS" if errors else "OK", *errors, sep="\n- " if errors else "\n")
    print(f"items: {len(items)} · " + " · ".join(f"{k} {len(v)}" for k, v in levels.items()))
    print("what keeps items below Verified: " + (", ".join(f"{k} {n}" for k, n in gaps.most_common()) or "nothing"))
    print("  " + refs_line("Unverified", levels["Unverified"]))
    print("  " + refs_line("Partial", levels["Partial"]))
    if base is not None:
        print(f"\ncompared with {Path(args.base).name}: {len(added)} new · {len(changed)} changed · "
              f"{len(items) - len(added) - len(changed)} unchanged")
        print("  " + refs_line("new", added))
        print(f"  changed: {len(changed)}" + "".join(
            f"\n    ref {ref}: {', '.join(keys)}" for ref, keys in sorted(changed.items(), key=lambda kv: ref_key(kv[0]))))
        print("  " + refs_line("estimate to review by the consultants (changed after estimation)",
                               sorted((r for r in changed if r in estimated), key=ref_key)))
        print("  " + refs_line("answer changed after a test (test again, or remove its test: line)",
                               sorted(retest, key=ref_key)))
        print("test options below: new and changed items only")
    print(refs_line("testable (STD, no doc, no test yet)", refs))
    if excluded:
        print("not testable: " + ", ".join(f"{k} {n}" for k, n in excluded.most_common()))
    print(f"\ntest options (estimates to calibrate: {EST_ITEM_MINUTES} min and {EST_ITEM_TOKENS // 1000}k tokens "
          f"per item, {PARALLEL} sub-agents in parallel, ±{EST_SPREAD:.0%}):")
    print("  A. no test: 0 items")
    print(f"  B. all testable items: {len(refs)} items · {estimate(len(refs))}")
    print(f"  C. random sample {args.sample:g} %: {len(sample)} items (refs {', '.join(sample) or '—'}) · {estimate(len(sample))}")
    print(f"  D. items chosen by the user: per item {estimate(1)}")
    print("modules for B: " + (", ".join(modules_of(candidates)) or "—"))
    return 1 if errors else 0


def merge_tests(args):
    """Merge the sub-agents' tests/*.result.json into the JSON (in place)."""
    path = Path(args.items)
    data = read_json(path)
    # Drop accepted: only the BA sets it (in the workbook), and tests never change the priority.
    every_ref = {text(i.get("ref")) for i in data.get("items") or []}
    items = {text(i.get("ref")): i for i in json_items(data, kept_drop=every_ref)}
    tests = data.setdefault("tests", [])
    files = sorted(Path(args.tests_dir).glob("*.result.json"))
    if not files:
        raise InputError(f"no *.result.json in {args.tests_dir}")
    report, actions, minutes = [], [], 0.0
    for f in files:
        r = read_json(f)
        ref, result = text(r.get("ref")), text(r.get("result")).upper()
        if ref not in items:
            raise InputError(f"{f.name}: ref {ref or '(empty)'} is not an item")
        if r.get("missing_modules"):
            actions.append(f"ref {ref}: not run, modules to install: {', '.join(r['missing_modules'])}")
            continue
        for key in ("script", "database", "showed"):
            if not text(r.get(key)):
                raise InputError(f"{f.name}: '{key}' is required")
        if result not in TEST_RESULTS:
            raise InputError(f"{f.name}: result must be PASS or FAIL")
        item, script = items[ref], text(r["script"])
        lines = [l for l in text(item.get("sources")).splitlines()
                 if not (l.partition(":")[0].strip().lower() == "test"
                         and l.partition(":")[2].split("·")[0].strip() == script)]
        item["sources"] = "\n".join(lines + [f"test: {script} · {text(r['database'])} · {result}"])
        tests[:] = [t for t in tests if (text(t.get("ref")), text(t.get("script"))) != (ref, script)]
        tests.append({"ref": item["ref"], "result": result, "script": script, "showed": text(r["showed"])})
        before = text(item.get("confidence"))
        if result == "FAIL":
            item["confidence"] = "Unverified"
            actions.append(f"ref {ref}: FAIL — correct the answer or explain the gap in To go further")
        elif not confidence_errors("", "Verified", text(item.get("priority")), text(item.get("answer")), item["sources"]):
            item["confidence"] = "Verified"
        if text(r.get("changed_after_fail")):
            actions.append(f"ref {ref}: test changed after a failure — {text(r['changed_after_fail'])} (say it in the final summary)")
        if text(r.get("proposed_answer")):
            actions.append(f"ref {ref}: answer to review — proposed: {text(r['proposed_answer'])}")
        minutes += float(r.get("minutes") or 0)
        why = "" if item["confidence"] == "Verified" or result == "FAIL" else f" ({', '.join(missing_proofs(item))})"
        report.append(f"ref {ref}: {result} · {before} -> {item['confidence']}{why}")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"merged {len(report)} results into {path.name}", *report, sep="\n  ")
    if actions:
        print("to do by the main agent:", *actions, sep="\n  ")
    if minutes:
        print(f"time reported by the sub-agents: {minutes:.0f} min for {len(report)} items "
              f"(estimate per item: {EST_ITEM_MINUTES} min)")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("fill")
    p.add_argument("workbook")
    p.add_argument("items")
    p.add_argument("output")
    p.add_argument("--clear-rows", help="rows of Items to clear first, e.g. 2-12 (after the user's validation)")
    p.add_argument("--overwrite", action="store_true")
    p = sub.add_parser("check")
    p.add_argument("workbook")
    p = sub.add_parser("stats")
    p.add_argument("items")
    p.add_argument("--sample", type=float, default=TEST_SAMPLE_RATE * 100, help="random sample size in %% (default 20)")
    p.add_argument("--base", help="existing workbook the JSON adds documents to (references/add-documents.md)")
    p = sub.add_parser("merge-tests")
    p.add_argument("items")
    p.add_argument("tests_dir")
    p = sub.add_parser("export")
    p.add_argument("workbook")
    p.add_argument("items")
    p.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    commands = {"fill": fill, "check": check, "stats": stats, "merge-tests": merge_tests, "export": export}
    try:
        return commands[args.command](args)
    except InputError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
