#!/usr/bin/env python3
"""Put several importable modules in one zip, so that the consultant imports a single file.

Usage:
    bundle_modules.py OUTPUT.zip MODULE.zip [MODULE.zip ...]

Takes the zips made by build_configuration_module.py (and build_knowledge_module.py). Each module keeps its own
folder, name and external IDs: importing the bundle or the modules one by one gives the same result, and Odoo installs
them in the order of their dependencies. Refuses modules for different Odoo versions, the same module twice, and two
modules that give different values to the same setting or the same field of a record. Standard library only.
"""
import ast
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


class Error(Exception):
    pass


def read(path):
    """Return (module name, manifest, {file name: bytes}) of a zip that holds one module."""
    if not zipfile.is_zipfile(path):
        raise Error(f"{path} is not a zip")
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    names = {n.split("/")[0] for n in files}
    if len(names) != 1:
        raise Error(f"{path} holds {len(names)} folders; give the modules one by one, not a bundle")
    name = names.pop()
    if f"{name}/__manifest__.py" not in files:
        raise Error(f"{path}: no __manifest__.py in {name}/")
    for n in files:
        if n.endswith(".py") and n not in (f"{name}/__manifest__.py", f"{name}/__init__.py") or \
                n == f"{name}/__init__.py" and files[n].strip():
            raise Error(f"{path}: {n} holds code; only data modules go in a bundle")
    return name, ast.literal_eval(files[f"{name}/__manifest__.py"].decode("utf-8")), files


def writes(name, files):
    """Yield (what, value) for each setting and each field written on a record of another module."""
    for n, content in files.items():
        if n != f"{name}/data/configuration.xml":
            continue
        for rec in ET.fromstring(content).iter("record"):
            xml_id = rec.get("id")
            if rec.get("model") == "res.config.settings":
                where = "setting"
            elif "." in xml_id:
                where = xml_id
            else:
                continue
            for field in rec.findall("field"):
                value = field.get("eval") or field.get("ref") or ET.tostring(field, encoding="unicode")
                yield f"{where} {field.get('name')}", value.strip()


def order(manifests):
    """Module names, a module after the ones it depends on."""
    done, waiting = [], sorted(manifests)
    while waiting:
        ready = [m for m in waiting if not set(manifests[m].get("depends", [])) & set(waiting)]
        if not ready:
            raise Error(f"these modules depend on each other: {', '.join(waiting)}")
        done += ready
        waiting = [m for m in waiting if m not in ready]
    return done


def bundle(out, paths):
    manifests, contents, seen, versions = {}, {}, {}, {}
    for path in paths:
        name, manifest, files = read(path)
        if name in manifests:
            raise Error(f"{name} is given twice")
        manifests[name], contents[name] = manifest, files
        found = re.search(r"Odoo (\d+\.\d+)", manifest.get("summary", ""))
        if found:
            versions.setdefault(found[1], []).append(name)
        for what, value in writes(name, files):
            other, previous = seen.setdefault(what, (name, value))
            if previous != value:
                raise Error(f"{other} and {name} give different values to '{what}': keep one, then rebuild")
    if len(versions) > 1:
        raise Error("modules built for different Odoo versions: " +
                    "; ".join(f"{v}: {', '.join(m)}" for v, m in sorted(versions.items())))
    names = order(manifests)
    if Path(out).resolve() in {Path(p).resolve() for p in paths}:
        raise Error("the output would replace one of the modules")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in names:
            for n in sorted(contents[name]):
                z.writestr(n, contents[name][n])
    apps = sorted({d for m in manifests.values() for d in m.get("depends", [])} - set(names))
    print(f"bundle {out} — {len(names)} modules, Odoo {next(iter(versions), 'version not written in the modules')}")
    for i, name in enumerate(names, 1):
        print(f"  {i}. {name} {manifests[name].get('version', '')} — {manifests[name].get('name', '')}")
    print(f"apps needed: {', '.join(apps)}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    try:
        bundle(sys.argv[1], sys.argv[2:])
    except (Error, OSError, SyntaxError, ValueError) as e:
        sys.exit(f"ERROR {e}")
