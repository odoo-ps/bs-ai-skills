#!/usr/bin/env python3
"""Build an importable Odoo data module from a validated configuration.

Usage:
    build_configuration_module.py CONFIG.json OUTPUT_DIR

Creates OUTPUT_DIR/<module>/ and OUTPUT_DIR/<module>.zip, and prints what the module creates and
updates. See references/module-format.md for the JSON format.

The module holds data only: no Python, no view, no custom field, no code action, no deletion, no
password or key. The script refuses anything else. Standard library only.
"""
import csv
import json
import pprint
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
XMLID_RE = re.compile(r"^[a-z][a-z0-9_]*\.[A-Za-z0-9_\-]+$")
MODEL_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9_]+)*$")
SECRET_RE = re.compile(r"passw|secret|token|api_?key|private_?key|credential", re.I)
# Customisation, not configuration: these go through gap-to-spec
FORBIDDEN_MODELS = {"ir.ui.view", "ir.model", "ir.model.fields", "ir.model.fields.selection",
                    "ir.model.data", "ir.module.module", "ir.attachment", "ir.asset", "res.users"}


class Error(Exception):
    pass


def check_model(where, model):
    if not isinstance(model, str) or not MODEL_RE.match(model):
        raise Error(f"{where}: invalid model {model!r}")
    if model in FORBIDDEN_MODELS or model.startswith("ir.qweb"):
        raise Error(f"{where}: {model} is not configuration data; handle it outside this module "
                    "(customisation: gap-to-spec; users: created by the consultant)")


def keep_functions(module, owned, before):
    """XML that gives each record a second external ID, `__import__.<module>_<id>`, owned by no module.

    Odoo deletes the records of an uninstalled module only when no other external ID points to them: with this one
    the module can be uninstalled and its records stay. `before` is the reverse, run first: when the module comes
    back after an uninstall, it finds its own records again instead of creating them twice.
    """
    odoo = ET.Element("odoo")
    for own, model in owned:
        mine, neutral = f"{module}.{own}", f"__import__.{module}_{own}"
        new, old = (mine, neutral) if before else (neutral, mine)
        call = f"[{{'xml_id': '{new}', 'record': obj(ref('{old}')), 'noupdate': {not before}}}]"
        if before:
            call += (f" if ref('{old}', raise_if_not_found=False)"
                     f" and not ref('{new}', raise_if_not_found=False) else []")
        fn = ET.SubElement(odoo, "function", {"model": "ir.model.data", "name": "_update_xmlids"})
        ET.SubElement(fn, "value", {"model": model, "eval": call})
    ET.indent(odoo, space="    ")
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(odoo, encoding="unicode") + "\n"


class Builder:
    def __init__(self, spec, base):
        self.spec, self.base = spec, base
        self.module = spec.get("module", "")
        self.depends = spec.get("depends") or []
        self.known = set()      # own XML IDs already defined, in order
        self.owned = []         # (own XML ID, model) of the records that must survive an uninstall
        self.report = []

    def ref(self, where, value):
        """Check a reference; it must exist before the record that uses it."""
        if not isinstance(value, str) or not value:
            raise Error(f"{where}: empty reference")
        if value.startswith(self.module + "."):
            value = value.split(".", 1)[1]
        if "." not in value:
            if value not in self.known:
                raise Error(f"{where}: '{value}' is not defined earlier in this module")
            return value
        if not XMLID_RE.match(value):
            raise Error(f"{where}: '{value}' is not a usable XML ID (records created by hand or by an "
                        "import have none that is stable between databases)")
        return value

    def field(self, rec, where, name, value):
        if not NAME_RE.match(name):
            raise Error(f"{where}: invalid field name {name!r}")
        if SECRET_RE.search(name):
            raise Error(f"{where}: '{name}' looks like a password or key; the consultant enters it by hand")
        where = f"{where}.{name}"
        el = ET.SubElement(rec, "field", {"name": name})
        if value is None or isinstance(value, bool):
            el.set("eval", str(bool(value)))
        elif isinstance(value, (int, float)):
            el.set("eval", repr(value))
        elif isinstance(value, str):
            el.text = value
        elif isinstance(value, dict) and len(value) == 1:
            (kind, val), = value.items()
            if kind == "ref":
                el.set("ref", self.ref(where, val))
            elif kind in ("set", "add"):
                if not isinstance(val, list):
                    raise Error(f"{where}: '{kind}' needs a list of XML IDs")
                refs = [f"ref('{self.ref(where, v)}')" for v in val]
                if kind == "set":
                    el.set("eval", f"[(6, 0, [{', '.join(refs)}])]")
                else:
                    el.set("eval", "[" + ", ".join(f"(4, {r})" for r in refs) + "]")
            elif kind == "html":
                el.set("type", "html")
                try:
                    body = ET.fromstring(f"<b>{val}</b>")
                except ET.ParseError as e:
                    raise Error(f"{where}: HTML is not well-formed ({e})")
                el.text = body.text
                el.extend(list(body))
            else:
                raise Error(f"{where}: unknown value type '{kind}' (ref, set, add, html)")
        else:
            raise Error(f"{where}: unsupported value {value!r}")

    def settings(self, data):
        values = self.spec.get("settings") or {}
        if not values:
            return
        rec = ET.SubElement(data, "record", {"id": "settings", "model": "res.config.settings"})
        for name, value in values.items():
            if name.startswith("module_"):
                raise Error(f"settings.{name} installs an app; add the app to 'depends' instead, after "
                            "the consultant has agreed to it")
            self.field(rec, "settings", name, value)
            self.report.append(f"SETTING  {name} = {value}")
        ET.SubElement(data, "function", {"model": "res.config.settings", "name": "execute",
                                         "eval": "[ref('settings')]"})
        self.known.add("settings")

    @staticmethod
    def protect(data, xml_id, on):
        module, name = xml_id.split(".", 1)
        fn = ET.SubElement(data, "function", {"model": "ir.model.data", "name": "write"})
        ET.SubElement(fn, "value", {"model": "ir.model.data",
                                    "search": f"[('module', '=', '{module}'), ('name', '=', '{name}')]"})
        ET.SubElement(fn, "value", {"eval": f"{{'noupdate': {on}}}"})

    def record(self, data, item, n):
        own, foreign = item.get("id"), item.get("update")
        where = own or foreign or f"record #{n}"
        if bool(own) == bool(foreign):
            raise Error(f"{where}: give either 'id' (create) or 'update' (existing record)")
        model, fields = item.get("model"), item.get("fields") or {}
        check_model(where, model)
        if not fields:
            raise Error(f"{where}: no fields")
        if model == "ir.actions.server" and (fields.get("state") == "code" or "code" in fields):
            raise Error(f"{where}: a code action is a development; use gap-to-spec")
        if own:
            if not NAME_RE.match(own):
                raise Error(f"invalid id {own!r}: lowercase letters, digits, underscores")
            if own in self.known:
                raise Error(f"duplicate id {own!r}")
        else:
            if not XMLID_RE.match(foreign) or foreign.startswith(self.module + "."):
                raise Error(f"{where}: 'update' needs the XML ID of a record of another module")
            if foreign.split(".")[0] not in self.depends and foreign.split(".")[0] != "base":
                raise Error(f"{where}: add '{foreign.split('.')[0]}' to 'depends'")
        if item.get("why"):
            data.append(ET.Comment(f" {str(item['why']).replace('--', '- -')} "))
        # Odoo marks many standard records "do not update": without this, a second version of the module would
        # silently leave them as they are. Protected again afterwards, so that an app update keeps the setting.
        unlock = foreign and self.spec.get("kind", "configuration") == "configuration"
        if unlock:
            self.protect(data, foreign, False)
        rec = ET.SubElement(data, "record", {"id": own or foreign, "model": model})
        for name, value in fields.items():
            self.field(rec, where, name, value)
        if unlock:
            self.protect(data, foreign, True)
        if own:
            self.known.add(own)
            self.owned.append((own, model))
        self.report.append(f"{'CREATE ' if own else 'UPDATE '}  {model}  {where}  "
                           f"({', '.join(fields)}){'  <- ' + item['why'] if item.get('why') else ''}")

    def csv_file(self, target, item):
        model = item.get("model")
        check_model("csv", model)
        src = self.base / item.get("file", "")
        if not src.is_file():
            raise Error(f"csv {model}: file {src} not found")
        with src.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh))
        if len(rows) < 2 or "id" not in rows[0]:
            raise Error(f"csv {model}: needs a header with an 'id' column and at least one row")
        for col in rows[0]:
            if SECRET_RE.search(col):
                raise Error(f"csv {model}: column '{col}' looks like a password or key")
        if model == "ir.actions.server":
            raise Error("csv: server actions go in 'records'")
        pos = rows[0].index("id")
        for i, row in enumerate(rows[1:], 2):
            if len(row) != len(rows[0]):
                raise Error(f"csv {model} row {i}: {len(row)} values for {len(rows[0])} columns")
            if not NAME_RE.match(row[pos]):
                raise Error(f"csv {model} row {i}: invalid id {row[pos]!r}")
            if row[pos] in self.known:
                raise Error(f"csv {model} row {i}: duplicate id {row[pos]!r}")
            self.known.add(row[pos])
            self.owned.append((row[pos], model))
        name = f"data/{model}.csv"
        with (target / name).open("w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows(rows)
        self.report.append(f"CREATE   {model}  {len(rows) - 1} records from {src.name}")
        return name

    def build(self, out_dir):
        s = self.spec
        if not NAME_RE.match(self.module):
            raise Error(f"invalid module name {self.module!r}")
        if not re.match(r"^\d+\.\d+$", str(s.get("odoo_version", ""))):
            raise Error("odoo_version is required, e.g. \"20.0\" or \"19.1\"")
        if not re.match(r"^\d+\.\d+\.\d+$", s.get("version", "")):
            raise Error("version is required, e.g. \"1.0.0\"")
        if not self.depends or not all(isinstance(d, str) and NAME_RE.match(d) for d in self.depends):
            raise Error("depends: list the technical names of the apps the configuration needs")
        kind = s.get("kind", "configuration")
        if kind not in ("configuration", "data"):
            raise Error("kind must be 'configuration' or 'data'")
        if not (s.get("settings") or s.get("records") or s.get("csv")):
            raise Error("nothing to build: no settings, records or csv")
        if kind == "data" and s.get("settings"):
            raise Error("settings belong to a 'configuration' module")

        odoo = ET.Element("odoo")
        data = ET.SubElement(odoo, "data", {"noupdate": "1"} if kind == "data" else {})
        self.settings(data)
        for n, item in enumerate(s.get("records") or [], 1):
            self.record(data, item, n)

        target = Path(out_dir) / self.module
        if target.exists():
            if not (target / "__manifest__.py").is_file():
                raise Error(f"{target} exists and is not a module; choose another output folder")
            shutil.rmtree(target)
        (target / "data").mkdir(parents=True)
        files, csv_files = [], []
        if len(data):
            ET.indent(odoo, space="    ")
            (target / "data" / "configuration.xml").write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(odoo, encoding="unicode") + "\n",
                encoding="utf-8")
            files.append("data/configuration.xml")
        for item in s.get("csv") or []:
            csv_files.append(self.csv_file(target, item))
        last = []
        if self.owned:
            for name, before in (("find_records", True), ("keep_records", False)):
                (target / "data" / f"{name}.xml").write_text(keep_functions(self.module, self.owned, before),
                                                             encoding="utf-8")
            files.insert(0, "data/find_records.xml")
            last = ["data/keep_records.xml"]
        (target / "__init__.py").write_text("", encoding="utf-8")
        manifest = {
            "name": s.get("title", self.module),
            "summary": f"Configuration for Odoo {s['odoo_version']}",  # read by bundle_modules.py
            "version": s["version"],
            "category": "Customizations",
            "author": s.get("author", ""),
            "depends": self.depends,
            "data": files + (csv_files + last if kind == "configuration" or not csv_files else []),
            "installable": True,
            "application": False,
            "license": "OEEL-1",
        }
        if kind == "data" and csv_files:
            manifest["init_xml"] = csv_files + last  # loaded as noupdate: a re-import keeps the client's edits
        (target / "__manifest__.py").write_text(
            pprint.pformat(manifest, sort_dicts=False, width=100) + "\n", encoding="utf-8")
        zip_path = Path(out_dir) / f"{self.module}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(target.rglob("*")):
                if f.is_file():
                    z.write(f, f"{self.module}/{f.relative_to(target).as_posix()}")
        print(f"module {zip_path} — Odoo {s['odoo_version']}, needs: {', '.join(self.depends)}")
        print("\n".join(self.report))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    try:
        spec = json.loads(src.read_text(encoding="utf-8"))
        Builder(spec, src.parent).build(sys.argv[2])
    except (Error, OSError, json.JSONDecodeError) as e:
        sys.exit(f"ERROR {e}")


if __name__ == "__main__":
    main()
