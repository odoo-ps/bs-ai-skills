#!/usr/bin/env python3
"""Check a client data file before an Odoo import and write a corrected copy.

Generic: it knows nothing about Odoo models. It finds the mechanical issues (encoding, spaces,
duplicates, empty required values, number and date formats, values outside an allowed list), fixes
the safe ones in a corrected copy, and lists the rest. Field names and relations are checked
afterwards against the database.

Usage:
    check_import.py FILE [--sheet NAME] [--key COL] [--required COL,COL]
                         [--allowed COL=values.txt ...] [--date-cols COL,COL] [--number-cols COL,COL]
                         [--out CORRECTED.csv]

Reads .csv (any common encoding and separator) and .xlsx (needs openpyxl).
Writes the corrected copy as UTF-8 CSV with a comma separator, next to the file unless --out is given.
Exit code: 0 no blocking issue, 1 blocking issues found, 2 the file could not be read.
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ENCODINGS = ("utf-8-sig", "utf-8", "cp1252", "latin-1")
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%m/%d/%Y", "%Y/%m/%d",
                "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M")


def read_csv(path):
    raw = path.read_bytes()
    for enc in ENCODINGS:
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("unknown encoding")
    try:
        dialect = csv.Sniffer().sniff(text[:5000], delimiters=",;\t|")
        sep = dialect.delimiter
    except csv.Error:
        sep = ","
    rows = list(csv.reader(io.StringIO(text), delimiter=sep))
    return rows, f"encoding {enc}, separator {sep!r}"


def read_xlsx(path, sheet):
    try:
        import openpyxl
    except ImportError:
        raise ValueError("openpyxl is required for .xlsx (pip install openpyxl)")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    rows = []
    for row in ws.iter_rows(values_only=True):
        out = []
        for v in row:
            if v is None:
                out.append("")
            elif isinstance(v, datetime):
                out.append(v.strftime("%Y-%m-%d %H:%M:%S") if (v.hour or v.minute or v.second)
                           else v.strftime("%Y-%m-%d"))
            elif isinstance(v, float) and v.is_integer():
                out.append(str(int(v)))
            else:
                out.append(str(v))
        rows.append(out)
    return rows, f"sheet {ws.title!r}"


def clean_text(v):
    v2 = v.replace(" ", " ").replace("\t", " ")
    v2 = re.sub(r" {2,}", " ", v2).strip()
    return v2


def norm_number(v):
    """Return (normalised, changed) for a number written with spaces, thousands or comma decimals."""
    s = v.replace(" ", "").replace(" ", "")
    if not s:
        return v, False
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return s, s != v
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):      # 1.234,56
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):    # 1,234.56
        s = s.replace(",", "")
    elif re.fullmatch(r"-?\d+,\d+", s):                      # 12,5
        s = s.replace(",", ".")
    else:
        return None, False
    return s, True


def norm_date(v):
    s = v.strip()
    if not s:
        return v, False
    for fmt in DATE_FORMATS:
        try:
            d = datetime.strptime(s, fmt)
        except ValueError:
            continue
        out = d.strftime("%Y-%m-%d") if " " not in fmt else d.strftime("%Y-%m-%d %H:%M:%S")
        return out, out != v
    return None, False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--sheet")
    ap.add_argument("--key", help="column whose values must be unique (id, default_code, barcode…)")
    ap.add_argument("--required", default="", help="comma-separated columns that must not be empty")
    ap.add_argument("--allowed", action="append", default=[], help="COL=file.txt, one allowed value per line")
    ap.add_argument("--date-cols", default="")
    ap.add_argument("--number-cols", default="")
    ap.add_argument("--out")
    a = ap.parse_args()

    path = Path(a.file)
    try:
        rows, how = read_xlsx(path, a.sheet) if path.suffix.lower() in (".xlsx", ".xlsm") else read_csv(path)
    except (OSError, ValueError, KeyError) as e:
        print(f"ERROR cannot read {path}: {e}")
        return 2

    blocking, fixed, questions = [], [], []
    rows = [r for r in rows]
    if not rows:
        print("ERROR empty file")
        return 2

    header = [clean_text(h) for h in rows[0]]
    width = len(header)
    # drop fully empty trailing columns
    while width and not header[width - 1] and all(len(r) < width or not r[width - 1].strip() for r in rows[1:]):
        width -= 1
    header = header[:width]
    if any(not h for h in header):
        blocking.append("header: empty column name(s) at position(s) "
                        + ", ".join(str(i + 1) for i, h in enumerate(header) if not h))
    dupes = [h for h, n in Counter(header).items() if h and n > 1]
    if dupes:
        blocking.append(f"header: duplicate column(s) {', '.join(dupes)}")

    col = {h: i for i, h in enumerate(header)}

    def cols(arg, label):
        names = [c.strip() for c in arg.split(",") if c.strip()]
        missing = [c for c in names if c not in col]
        if missing:
            blocking.append(f"{label}: column(s) not in the file: {', '.join(missing)}")
        return [c for c in names if c in col]

    required = cols(a.required, "--required")
    date_cols = cols(a.date_cols, "--date-cols")
    number_cols = cols(a.number_cols, "--number-cols")
    allowed = {}
    for spec in a.allowed:
        c, _, f = spec.partition("=")
        if c not in col:
            blocking.append(f"--allowed: column {c!r} not in the file")
            continue
        allowed[c] = {clean_text(l) for l in Path(f).read_text(encoding="utf-8").splitlines() if l.strip()}

    data, empty_rows, seen = [], 0, {}
    exact_dupes = 0
    for n, r in enumerate(rows[1:], start=2):
        r = (r + [""] * width)[:width]
        if not any(v.strip() for v in r):
            empty_rows += 1
            continue
        out = []
        for i, v in enumerate(r):
            c = clean_text(v)
            if c != v:
                fixed.append(f"row {n} {header[i]!r}: spaces cleaned")
            out.append(c)
        sig = tuple(out)
        if sig in seen:
            exact_dupes += 1
            fixed.append(f"row {n}: identical to row {seen[sig]}, removed")
            continue
        seen[sig] = n
        data.append((n, out))
    if empty_rows:
        fixed.append(f"{empty_rows} empty row(s) removed")

    for n, r in data:
        for c in required:
            if not r[col[c]]:
                blocking.append(f"row {n} {c!r}: empty required value")
        for c in number_cols:
            v = r[col[c]]
            nv, ch = norm_number(v)
            if nv is None:
                blocking.append(f"row {n} {c!r}: {v!r} is not a number")
            elif ch:
                r[col[c]] = nv
                fixed.append(f"row {n} {c!r}: {v!r} -> {nv}")
        for c in date_cols:
            v = r[col[c]]
            nv, ch = norm_date(v)
            if nv is None:
                blocking.append(f"row {n} {c!r}: {v!r} is not a recognised date")
            elif ch:
                r[col[c]] = nv
                fixed.append(f"row {n} {c!r}: {v!r} -> {nv}")
        for c, values in allowed.items():
            v = r[col[c]]
            if v and v not in values:
                close = [x for x in values if x.lower() == v.lower()]
                if close:
                    r[col[c]] = close[0]
                    fixed.append(f"row {n} {c!r}: {v!r} -> {close[0]!r} (case)")
                else:
                    blocking.append(f"row {n} {c!r}: {v!r} is not an allowed value")

    if a.key and a.key in col:
        where = defaultdict(list)
        for n, r in data:
            k = r[col[a.key]]
            if k:
                where[k].append(n)
            else:
                questions.append(f"row {n}: empty key {a.key!r}")
        for k, ns in where.items():
            if len(ns) > 1:
                blocking.append(f"key {a.key!r} = {k!r} on rows {', '.join(map(str, ns))} (different content)")
    elif a.key:
        blocking.append(f"--key: column {a.key!r} not in the file")

    out_path = Path(a.out) if a.out else path.with_name(path.stem + "_corrected.csv")
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(r for _, r in data)

    print(f"FILE {path.name} — {how} — {len(rows) - 1} row(s) read, {len(data)} kept, {width} column(s)")
    print(f"CORRECTED COPY {out_path}")
    for title, items in (("BLOCKING", blocking), ("TO ASK", questions), ("FIXED", fixed)):
        print(f"\n{title} ({len(items)})")
        for it in items[:200]:
            print(f"  - {it}")
        if len(items) > 200:
            print(f"  … {len(items) - 200} more")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
