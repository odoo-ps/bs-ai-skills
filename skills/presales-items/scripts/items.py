#!/usr/bin/env python3
"""Write and check the Items sheet of the Discovery Analysis workbook.

  items.py fill <workbook.xlsx> <items.json> <output.xlsx> [--clear-rows 2-12] [--overwrite]
  items.py check <workbook.xlsx>

fill   writes Readme values, Items rows and Integrations rows from the JSON
       (format: references/template-structure.md) with the skill's formatting,
       then checks the result. Nothing is saved if a check fails.
check  checks a workbook and prints the counts for the final summary.

Exit code: 0 OK, 1 check errors, 2 usage or input error.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from openpyxl import load_workbook
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import column_index_from_string
except ImportError:
    sys.exit("openpyxl is missing: run `python3 -m pip install openpyxl`")

# Colours of the skill, applied whatever the template (hex RGB).
BLACK = "000000"
HEADER_FILL = "DEF5FF"
ODD_FILL, EVEN_FILL = "F3F3F3", "FFFFFF"
UNVERIFIED = "FC787D"
TAGS = {"ASSUMPTION": "4A86E8", "OPEN POINT": "FBB130", "RECOMMENDATION": "714B67", "RISK": "CC0000"}
FONT_NAME, FONT_SIZE = "Inter", 10
TAG_RE = re.compile(r"\[(%s)\]" % "|".join(TAGS))

# JSON key -> start of the normalised column header.
ITEM_COLS = {
    "ref": "ref", "phase": "phase", "group": "group", "related": "r.i.",
    "need": "business need", "type": "type of work", "priority": "must / nice",
    "answer": "functional answer", "technical": "technical comment",
    "further": "to go further", "sources": "sources", "risk": "adoption risk",
}
HUMAN_COLS = {"days_ba": "days ba", "days_dev": "days dev", "verified_by": "verified by"}
BOLD_KEYS = ("type", "priority", "risk")
ITEM_KEYS = set(ITEM_COLS) | {"header", "unverified"}
INTG_COLS = {
    "ref": "ref", "phase": "phase", "software": "software", "description": "description",
    "models": "odoo target model", "direction": "direction", "protocol": "interface protocol",
    "format": "format", "frequency": "frequency", "responsible": "responsible",
    "comment": "comment",
}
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


def check_item_input(i, item):
    where = f"items[{i}]"
    unknown = set(item) - ITEM_KEYS
    if unknown:
        raise InputError(f"{where}: unknown keys {sorted(unknown)} (Days BA, Days DEV and Verified by are never filled)")
    need = text(item.get("need"))
    if not need:
        raise InputError(f"{where}: 'need' is required")
    if item.get("header"):
        if item.get("ref") not in (None, ""):
            raise InputError(f"{where}: a group header row has no 'ref'")
        return
    for key in ("ref", "group", "type", "priority", "answer"):
        if text(item.get(key)) == "":
            raise InputError(f"{where}: '{key}' is required")
    title = need.partition("\n")[0].strip()
    if not (title.startswith("[") and title.endswith("]")):
        raise InputError(f"{where} (ref {item['ref']}): 'need' must start with '[Short title]' on its own line")
    if item["priority"] == "Drop":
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
            cell.value = answer_rich(str(value), bool(values.get("unverified")))
        else:
            cell.value = cell_value(value) if key == "ref" else value
            if key in BOLD_KEYS:
                cell.font = Font(name=FONT_NAME, size=FONT_SIZE, bold=True, color="FF" + BLACK)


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

    wb = load_workbook(src, rich_text=True)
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
    next_row = max(items.used_rows(), default=items.header_row) + 1
    seen = set()
    for i, item in enumerate(data.get("items") or []):
        check_item_input(i, item)
        ref = text(item.get("ref"))
        if ref:
            if ref in seen:
                raise InputError(f"items[{i}]: ref {ref} used twice in the JSON")
            seen.add(ref)
        if ref in existing:
            row = existing[ref]
        else:
            row, next_row = next_row, next_row + 1
        if row > items.last_row:
            raise InputError(f"Items: row {row} is beyond the lists (last row {items.last_row}); ask the user to extend the range")
        write_item(items, row, item)

    intg_rows = data.get("integrations") or []
    if intg_rows:
        intg = Sheet(wb, "Integrations", INTG_COLS)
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

    errors, summary = check_workbook(wb)
    if errors:
        print("NOT SAVED: fix the JSON and run again", *errors, sep="\n- ")
        return 1
    wb.save(out)
    print(f"Saved: {out}")
    print(summary)
    return 0


# ---------------------------------------------------------------- check

def is_unverified(value):
    if not isinstance(value, CellRichText):
        return False
    return any(isinstance(b, TextBlock) and b.font is not None and b.font.color is not None
               and str(b.font.color.rgb).upper().endswith(UNVERIFIED) for b in value)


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

    refs, by_type, by_group = Counter(), Counter(), Counter()
    clarify, unverified, assumptions, open_points = [], [], [], []
    for r in items.used_rows():
        g = lambda k: text(items.get(r, k))
        ref, need, answer = g("ref"), g("need"), g("answer")
        label = f"Items row {r}" + (f" (ref {ref})" if ref else "")
        if r > items.last_row:
            errors.append(f"{label}: beyond the lists (last row {items.last_row})")
        if EXAMPLE_MARK in need.lower():
            errors.append(f"{label}: example row of the template left")
        for key in HUMAN_COLS:
            if g(key):
                errors.append(f"{label}: {HUMAN_COLS[key]} must stay empty")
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
        if is_unverified(items.get(r, "answer")):
            unverified.append(ref)
        if "[ASSUMPTION]" in answer:
            assumptions.append(ref)
        if "[OPEN POINT]" in answer:
            open_points.append(ref)
    errors += [f"Items: ref {ref} used {n} times" for ref, n in refs.items() if n > 1]
    for ref in sorted(intg_refs - set(refs)):
        errors.append(f"Integrations: ref {ref or '(empty)'} is not an item")

    summary = "\n".join([
        f"items: {sum(refs.values())} · " + ", ".join(f"{k} {n}" for k, n in sorted(by_type.items())),
        "groups: " + ", ".join(f"{k} {n}" for k, n in by_group.items()),
        refs_line("to be clarified", clarify),
        refs_line(f"unverified answers (#{UNVERIFIED})", unverified),
        refs_line("items with [ASSUMPTION]", assumptions),
        refs_line("items with [OPEN POINT]", open_points),
    ])
    return errors, summary


def check(args):
    errors, summary = check_workbook(load_workbook(args.workbook, rich_text=True))
    print("ERRORS" if errors else "OK", *errors, sep="\n- " if errors else "\n")
    print(summary)
    return 1 if errors else 0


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
    args = parser.parse_args()
    try:
        return fill(args) if args.command == "fill" else check(args)
    except InputError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
