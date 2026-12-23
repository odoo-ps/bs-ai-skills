#!/usr/bin/env python3
"""Replay the imports of a workbook on a blank local database, sheet by sheet, the way the import screen does.

    test_import.py <import.json> <workbook.xlsx> [--db qs_import_<version>]
    test_import.py --fields <version> <model> [<model> ...] [--modules a,b] [--db ...]
                                   the importable fields of each model, as the import screen lists them: technical
                                   name, label, type, required, allowed values (selection) and target model

For each sheet after the README, in order: Odoo's own column matching (`parse_preview`, what the screen proposes)
must link every column to the field named in its header, then the sheet is imported (`execute_import`) so that the
next sheets find the records they point to. Everything is rolled back at the end: the database stays blank and is
reused for the next client. The database is created with the apps of import.json if missing (`/demo`'s run.py), and
missing apps are installed.

Exit 0 when every sheet passes. Run with any Python 3; Odoo runs in odev's environment for the version.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "demo" / "scripts"))
import run  # noqa: E402  (/demo's helpers: build, install, odoo-bin shell command)

MARK = "@@IMPORT_REPORT@@"

# Executed inside `odoo-bin shell` (env in scope). Never commits.
PROGRAM = r'''
import base64, json, traceback
WORKBOOK = base64.b64decode(%(workbook)r)
SHEETS = json.loads(%(sheets)r)
try:
    from odoo.tools import BinaryBytes        # saas-19.4 and later: binary fields take a BinaryBytes
    FILE = BinaryBytes(WORKBOOK)
except ImportError:
    FILE = WORKBOOK
report = []
try:
    for sheet in SHEETS:
        entry = {"sheet": sheet["title"], "model": sheet["model"], "mapping": [], "messages": [], "imported": 0}
        report.append(entry)
        if sheet["model"] not in env:
            entry["messages"].append({"type": "error", "message": "model %%s not installed" %% sheet["model"]})
            break
        # as the import screen does (/base_import/set_file): create, then write the file
        imp = env["base_import.import"].create({"res_model": sheet["model"]})
        imp.write({"file": FILE, "file_name": "import.xlsx",
                   "file_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"})
        options = {"has_headers": True, "advanced": True, "keep_matches": False, "sheet": sheet["title"],
                   "quoting": '"', "separator": "", "encoding": "", "date_format": "", "datetime_format": "",
                   "float_thousand_separator": ",", "float_decimal_separator": ".", "fallback_values": {},
                   "name_create_enabled_fields": {}, "import_skip_records": [], "import_set_empty_fields": [],
                   "skip": 0, "limit": 100000, "tracking_disable": True}
        preview = imp.parse_preview(dict(options))
        if preview.get("error"):
            entry["messages"].append({"type": "error", "message": preview["error"]})
            break
        headers = preview["headers"]
        matches = {int(k): v for k, v in (preview.get("matches") or {}).items()}
        fields = []
        for index, header in enumerate(headers):
            proposed = "/".join(matches.get(index) or [])
            wanted = header.split("@")[0]
            entry["mapping"].append([header, proposed])
            fields.append(wanted)
        result = imp.execute_import(fields, headers, dict(options))
        entry["messages"] += [{"type": m.get("type"), "message": str(m.get("message")),
                               "rows": m.get("rows"), "field": m.get("field")} for m in result.get("messages", [])]
        entry["imported"] = len(result.get("ids") or [])
        if sheet["model"] == "res.partner" and result.get("ids"):
            partners = env["res.partner"].browse(result["ids"])
            entry["persons"] = [p.name for p in partners if not p.is_company and not p.parent_id]
        if any(m["type"] == "error" for m in entry["messages"]):
            break
except Exception:
    report.append({"sheet": "?", "crash": traceback.format_exc()[-3000:]})
finally:
    env.cr.rollback()
print(%(mark)r + json.dumps(report, default=str))
'''


FIELDS_PROGRAM = r'''
import json
out = {}
for model in json.loads(%(models)r):
    if model not in env:
        out[model] = "not installed"
        continue
    tree = env["base_import.import"].get_fields_tree(model, depth=1)
    meta = env[model].fields_get(attributes=["selection", "relation"])
    rows = []
    for f in tree:
        if f["name"] == "id":
            continue
        m = meta.get(f["name"], {})
        rows.append([f["name"], f["string"], f["type"], bool(f.get("required")),
                     [k for k, _ in m.get("selection") or []], m.get("relation") or ""])
    out[model] = rows
env.cr.rollback()
print(%(mark)r + json.dumps(out, default=str))
'''


def fields(db, version, models):
    program = FIELDS_PROGRAM % {"models": json.dumps(models), "mark": MARK}
    result = subprocess.run(run.shell_command(db, version), input=program, capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if line.startswith(MARK):
            for model, rows in json.loads(line[len(MARK):]).items():
                print(f"== {model}")
                if isinstance(rows, str):
                    print("   " + rows)
                    continue
                for name, label, ftype, required, selection, relation in sorted(rows, key=lambda r: (not r[3], r[0])):
                    extra = f" -> {relation} (use {name}/id)" if relation else ""
                    extra += f" values: {', '.join(selection)}" if selection else ""
                    print(f"   {'*' if required else ' '} {name:32} {ftype:10} {label}{extra}")
            return
    run.fail("could not read the fields:\n" + (result.stdout + result.stderr)[-3000:])


def default_db(version):
    return "qs_import_" + re.sub(r"[^a-z0-9]+", "_", version.lower()).strip("_")


def installed(db, modules):
    names = ",".join("'%s'" % m.replace("'", "") for m in modules)
    out = subprocess.run(["psql", "-d", db, "-Atc",
                          f"SELECT name FROM ir_module_module WHERE state = 'installed' AND name IN ({names})"],
                         capture_output=True, text=True).stdout.split()
    return [m for m in modules if m not in out]


def prepare(db, version, modules):
    modules = sorted(set(["base_import"] + list(modules)))
    if not run.exists(db):
        run.build(db, version, ",".join(modules))
    else:
        missing = installed(db, modules)
        if missing:
            run.install(db, ",".join(missing))


def replay(db, version, data, workbook):
    import base64
    sheets = [{"title": run_title(n, s["name"]), "model": s["model"]} for n, s in enumerate(data["sheets"], 1)]
    program = PROGRAM % {"workbook": base64.b64encode(Path(workbook).read_bytes()).decode(),
                         "sheets": json.dumps(sheets), "mark": MARK}
    result = subprocess.run(run.shell_command(db, version), input=program, capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if line.startswith(MARK):
            return json.loads(line[len(MARK):])
    run.fail("the test did not finish:\n" + (result.stdout + result.stderr)[-3000:])


def run_title(number, name):
    sys.path.insert(0, str(HERE))
    import build
    return build.sheet_title(number, name)


def verdict(report, data):
    """Lines to show, and whether everything passed."""
    lines, ok = [], True
    expected = {run_title(n, s["name"]): [c[0] for c in s["columns"]] for n, s in enumerate(data["sheets"], 1)}
    for entry in report:
        if "crash" in entry:
            return lines + ["CRASH: " + entry["crash"]], False
        problems = []
        for header, proposed in entry["mapping"]:
            if proposed != header.split("@")[0]:
                problems.append(f"column {header!r}: the import screen proposes {proposed or 'nothing'!r}")
        for m in entry["messages"]:
            rows = m.get("rows") or {}
            where = f" (rows {rows.get('from', 0) + 2}-{rows.get('to', 0) + 2})" if rows else ""
            problems.append(f"{m['type']}: {m['message']}{where}")
        errors = [p for p in problems if not p.startswith("warning")]
        ok = ok and not errors
        state = "OK" if not errors else "FAIL"
        if entry.get("persons"):
            problems.append("warning: imported as persons, not companies (no parent and no valid VAT): "
                            + ", ".join(entry["persons"][:10]))
        lines.append(f"{state:4} {entry['sheet']}: {entry['imported']} records" +
                     ("".join(f"\n       {p}" for p in problems)))
    tested = {e["sheet"] for e in report}
    for title in expected:
        if title not in tested:
            ok = False
            lines.append(f"SKIP {title}: not tested (an earlier sheet failed)")
    return lines, ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--fields":
        parser = argparse.ArgumentParser()
        parser.add_argument("--fields", dest="version", required=True)
        parser.add_argument("models", nargs="+")
        parser.add_argument("--modules", default="")
        parser.add_argument("--db")
        args = parser.parse_args()
        db = args.db or default_db(args.version)
        run.guard(db)
        if run.running(db):
            run.stop(db)
        prepare(db, args.version, [m for m in args.modules.split(",") if m])
        fields(db, args.version, args.models)
        return 0
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec")
    parser.add_argument("workbook")
    parser.add_argument("--db")
    args = parser.parse_args()
    data = json.load(open(args.spec, encoding="utf-8"))
    version = data["version"]
    db = args.db or default_db(version)
    run.guard(db)
    if run.running(db):
        run.stop(db)
    prepare(db, version, data.get("modules", []))
    lines, ok = verdict(replay(db, version, data, args.workbook), data)
    print("\n".join(lines))
    print("ALL SHEETS PASS" if ok else "NOT READY: fix the sheets above, build and test again")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
