#!/usr/bin/env python3
"""Replay the imports of a workbook on a blank LOCAL database, sheet by sheet, the way the import screen does.

    test_import.py <import.json> <workbook.xlsx> [options]
    test_import.py --fields <version> <model> [<model> ...] [--modules sale_management,stock] [options]
                     the importable fields of each model: technical name, label, type, required, values, target

Where Odoo is (option, else environment variable, else an odev worktree in ~/odev for the version):
    --odoo-bin PATH   ODOO_BIN      the odoo-bin file of the client's version
    --python PATH     ODOO_PYTHON   the Python that runs it (default: python3)
    --addons PATHS    ODOO_ADDONS   addons folders, comma separated (add Enterprise here)
    --odoo-args ARGS  ODOO_ARGS     anything else odoo-bin needs, e.g. "--db_port=5433 --db_user=odoo"
    --db NAME                       default impl_import_<version>; the name must start with impl_import_

The database is created with the apps of import.json when missing, and reused. For each sheet, Odoo's own column
matching must link every column to the field named in its header, then the sheet is imported so that the next ones
find the records they point to. Everything is rolled back at the end. Never point this at a client database.

Exit 0 when every sheet passes, 1 when one fails, 2 when Odoo could not run (nothing was tested).
"""
import argparse
import base64
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_import import sheet_title  # noqa: E402

MARK = "@@IMPORT_REPORT@@"
PREFIX = "impl_import_"
LOCAL = ("localhost", "127.0.0.1", "::1")

INSTALLED = r'''
import json
print(%(mark)r + json.dumps(env["ir.module.module"].search([("state", "=", "installed")]).mapped("name")))
'''

FIELDS = r'''
import json
out = {}
for model in json.loads(%(models)r):
    if model not in env:
        out[model] = "not installed: add its app with --modules"
        continue
    meta = env[model].fields_get(attributes=["selection", "relation"])
    out[model] = [[f["name"], f["string"], f["type"], bool(f.get("required")),
                   [k for k, _ in meta.get(f["name"], {}).get("selection") or []],
                   meta.get(f["name"], {}).get("relation") or ""]
                  for f in env["base_import.import"].get_fields_tree(model, depth=1) if f["name"] != "id"]

env.cr.rollback()
print(%(mark)r + json.dumps(out, default=str))
'''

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


class Odoo:
    """A local Odoo of the client's version and its blank test database."""

    def __init__(self, version, args):
        tree = Path("~/odev/worktrees").expanduser() / version
        venv = Path("~/odev/virtualenvs").expanduser() / version / "bin" / "python"
        binary = args.odoo_bin or os.environ.get("ODOO_BIN") or str(tree / "odoo" / "odoo-bin")
        if not Path(binary).exists():
            stop(f"no Odoo {version} found at {binary}. Give --odoo-bin (see --help), or test the workbook by hand on "
                 "a local database")
        release = Path(binary).resolve().parent / "odoo" / "release.py"
        found = re.search(r"^version_info\s*=\s*\(\s*'?([^',]+)'?\s*,\s*(\d+)", release.read_text(encoding="utf-8"),
                          re.M) if release.exists() else None
        if found:
            actual = f"{found[1].replace('~', '-')}.{found[2]}"
            if actual.removeprefix("saas-") != version.removeprefix("saas-"):
                stop(f"{binary} is Odoo {actual}, the client runs {version}: field names differ between versions")
        self.python = args.python or os.environ.get("ODOO_PYTHON") or (str(venv) if venv.exists() else "python3")
        self.binary = binary
        self.db = args.db or PREFIX + re.sub(r"[^a-z0-9]+", "_", version.lower()).strip("_")
        if not re.fullmatch(PREFIX + r"[a-z0-9_]+", self.db):
            stop(f"the test database must be named {PREFIX}<something>, so that no other database is ever used")
        addons = args.addons or os.environ.get("ODOO_ADDONS")
        if not addons:
            root = Path(binary).resolve().parent
            paths = [root / "addons", root / "odoo" / "addons", root.parent / "enterprise"]
            addons = ",".join(str(p) for p in paths if p.exists())
        self.options = ["-d", self.db, "--no-http", f"--addons-path={addons}"]
        extra = shlex.split(args.odoo_args or os.environ.get("ODOO_ARGS") or "")
        host = os.environ.get("PGHOST", "")
        for i, item in enumerate(extra):
            if item.startswith("--db_host"):
                host = item.split("=", 1)[1] if "=" in item else (extra + [""])[i + 1]
            if item == "-d" or item.startswith("--database"):
                stop("use --db for the database name")
        if host and host not in LOCAL and not host.startswith("/"):
            stop(f"{host} is not this computer: the test only runs on a local database")
        self.options += extra

    def shell(self, program, required=True):
        result = subprocess.run([self.python, self.binary, "shell", *self.options, "--log-level=error"], input=program,
                                capture_output=True, text=True)
        for line in result.stdout.splitlines():
            if MARK in line:
                return json.loads(line.split(MARK, 1)[1])
        if required:
            stop("the test did not finish:\n" + (result.stdout + result.stderr)[-3000:])
        return None

    def prepare(self, modules):
        """Create the database, or install the apps it misses."""
        wanted = sorted(set(["base_import", *modules]))
        installed = self.shell(INSTALLED % {"mark": MARK}, required=False)
        missing = [m for m in wanted if m not in (installed or [])]
        if not missing:
            return
        print(f"{self.db}: installing {', '.join(missing)}, about a minute the first time", flush=True)
        result = subprocess.run([self.python, self.binary, *self.options, "-i", ",".join(missing), "--stop-after-init",
                                 "--log-level=warn"], capture_output=True, text=True)
        installed = self.shell(INSTALLED % {"mark": MARK}, required=False)
        still = [m for m in wanted if m not in (installed or [])]
        if still:
            stop(f"could not install {', '.join(still)}:\n" + (result.stdout + result.stderr)[-3000:])


def stop(message):
    print("NOT TESTED:", message)
    sys.exit(2)


def show_fields(tree):
    for model, rows in tree.items():
        print(f"== {model}")
        if isinstance(rows, str):
            print("   " + rows)
            continue
        for name, label, ftype, required, selection, relation in sorted(rows, key=lambda r: (not r[3], r[0])):
            extra = f" -> {relation} (use {name}/id)" if relation else ""
            extra += f" values: {', '.join(map(str, selection))}" if selection else ""
            print(f"   {'*' if required else ' '} {name:32} {ftype:10} {label}{extra}")


def verdict(report, data):
    """Lines to show, and whether everything passed."""
    lines, ok = [], True
    expected = {sheet_title(n, s["name"]): [c[0] for c in s["columns"]] for n, s in enumerate(data["sheets"], 1)}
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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fields", metavar="VERSION", help="list the importable fields of the models that follow")
    parser.add_argument("--modules", default="", help="apps to install, comma separated (with --fields)")
    for option in ("--odoo-bin", "--python", "--addons", "--odoo-args", "--db"):
        parser.add_argument(option)
    parser.add_argument("items", nargs="+", help="models with --fields, else import.json and the workbook")
    args = parser.parse_args()

    if args.fields:
        odoo = Odoo(args.fields, args)
        odoo.prepare([m for m in args.modules.split(",") if m])
        show_fields(odoo.shell(FIELDS % {"models": json.dumps(args.items), "mark": MARK}))
        return 0

    if len(args.items) != 2:
        parser.error("give import.json and the workbook")
    data = json.loads(Path(args.items[0]).read_text(encoding="utf-8"))
    odoo = Odoo(data["version"], args)
    odoo.prepare(data.get("modules", []))
    sheets = [{"title": sheet_title(n, s["name"]), "model": s["model"]} for n, s in enumerate(data["sheets"], 1)]
    report = odoo.shell(PROGRAM % {"workbook": base64.b64encode(Path(args.items[1]).read_bytes()).decode(),
                                   "sheets": json.dumps(sheets), "mark": MARK})
    lines, ok = verdict(report, data)
    print("\n".join(lines))
    print("ALL SHEETS PASS" if ok else "NOT READY: fix the sheets above, build and test again")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
