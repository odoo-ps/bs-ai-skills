#!/usr/bin/env python3
"""Build an Odoo data module that creates SOP articles in the Knowledge app.

Usage:
    build_knowledge_module.py SOP.json OUTPUT_DIR [--zip]

Creates OUTPUT_DIR/<module>/ (manifest + data/knowledge_articles.xml) and, with --zip, <module>.zip
next to it. See references/module.md for the JSON format.

Safety: the module only creates knowledge.article records with its own XML IDs, under its own root,
in a noupdate block. The script refuses anything that could touch an article it does not create.
Standard library only.
"""
import json
import pprint
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MODULE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ID_RE = re.compile(r"^sop_[a-z0-9_]+$")
FORBIDDEN_TAGS = {"script", "iframe", "object", "embed", "form", "input", "link", "meta", "style"}
PERMISSIONS = {"write", "read", "none"}


class Error(Exception):
    pass


def parse_body(art_id, html):
    """Return the list of top-level elements of an XHTML body, after checks."""
    if "%(" in html:
        raise Error(f"{art_id}: body contains '%(' (reserved by Odoo XML data); rephrase it")
    try:
        root = ET.fromstring(f"<body>{html}</body>")
    except ET.ParseError as e:
        raise Error(f"{art_id}: body is not well-formed XHTML ({e}); close every tag and write & as &amp;")
    if (root.text or "").strip() or any((c.tail or "").strip() for c in root):
        raise Error(f"{art_id}: body has text outside any tag; wrap it in <p>…</p>")
    if not len(root):
        raise Error(f"{art_id}: body is empty")
    for el in root.iter():
        if el.tag.lower() in FORBIDDEN_TAGS:
            raise Error(f"{art_id}: <{el.tag}> is not allowed in an article body")
        for attr in el.attrib:
            if attr.lower().startswith("on"):
                raise Error(f"{art_id}: event attribute '{attr}' is not allowed")
        href = el.attrib.get("href", "")
        if href.strip().lower().startswith("javascript:"):
            raise Error(f"{art_id}: javascript: links are not allowed")
    return list(root)


def add_record(data, art, parent_id, seq, ids, permission=None):
    art_id = art.get("id", "")
    if not ID_RE.match(art_id):
        raise Error(f"invalid id {art_id!r}: lowercase, digits and underscores, starting with 'sop_'")
    if art_id in ids:
        raise Error(f"duplicate id {art_id!r}")
    ids.add(art_id)
    name = (art.get("name") or "").strip()
    if not name:
        raise Error(f"{art_id}: missing name")
    rec = ET.SubElement(data, "record", {"id": art_id, "model": "knowledge.article"})
    ET.SubElement(rec, "field", {"name": "name"}).text = name
    if art.get("icon"):
        ET.SubElement(rec, "field", {"name": "icon"}).text = art["icon"]
    ET.SubElement(rec, "field", {"name": "sequence"}).text = str(seq)
    if parent_id:
        ET.SubElement(rec, "field", {"name": "parent_id", "ref": parent_id})
    else:
        ET.SubElement(rec, "field", {"name": "internal_permission"}).text = permission
    body = ET.SubElement(rec, "field", {"name": "body", "type": "html"})
    for el in parse_body(art_id, art.get("body", "")):
        el.tail = None
        body.append(el)
    return art_id


def build(spec, out_dir, make_zip):
    module = spec.get("module", "")
    if not MODULE_RE.match(module):
        raise Error(f"invalid module name {module!r}")
    root = spec.get("root") or {}
    permission = root.get("permission", "write")
    if permission not in PERMISSIONS:
        raise Error(f"root permission must be one of {sorted(PERMISSIONS)}")
    sections = spec.get("sections") or []
    if not sections:
        raise Error("no sections")

    odoo = ET.Element("odoo")
    data = ET.SubElement(odoo, "data", {"noupdate": "1"})
    ids = set()
    tree = []
    root_id = add_record(data, root, None, 100, ids, permission)
    tree.append(root.get("name"))
    for si, sec in enumerate(sections, 1):
        sec_id = add_record(data, sec, root_id, si * 10, ids)
        tree.append(f"  {sec.get('name')}")
        arts = sec.get("articles") or []
        if not arts:
            raise Error(f"{sec_id}: section without articles")
        for ai, art in enumerate(arts, 1):
            add_record(data, art, sec_id, ai * 10, ids)
            tree.append(f"    {art.get('name')}")

    ET.indent(odoo, space="    ")
    xml = '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(odoo, encoding="unicode") + "\n"
    ET.fromstring(xml.split("\n", 1)[1])  # round-trip check

    # A second external ID, `__import__.<module>_<id>`, that no module owns: Odoo then keeps the articles when the
    # module is uninstalled.
    keep = ET.Element("odoo")
    for art_id in sorted(ids):
        fn = ET.SubElement(keep, "function", {"model": "ir.model.data", "name": "_update_xmlids"})
        ET.SubElement(fn, "value", {"model": "knowledge.article", "eval":
                      f"[{{'xml_id': '__import__.{module}_{art_id}', 'record': obj(ref('{module}.{art_id}')), "
                      "'noupdate': True}]"})
    ET.indent(keep, space="    ")

    target = Path(out_dir) / module
    if target.exists():
        shutil.rmtree(target)
    (target / "data").mkdir(parents=True)
    (target / "data" / "knowledge_articles.xml").write_text(xml, encoding="utf-8")
    (target / "data" / "keep_records.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(keep, encoding="unicode") + "\n", encoding="utf-8")
    (target / "__init__.py").write_text("", encoding="utf-8")
    manifest = {
        "name": spec.get("title", module),
        "summary": "Standard Operating Procedures as Knowledge articles",
        "version": spec.get("version", "1.0.0"),
        "category": "Productivity/Knowledge",
        "author": spec.get("author", ""),
        "depends": ["knowledge"],
        "data": ["data/knowledge_articles.xml", "data/keep_records.xml"],
        "installable": True,
        "application": False,
        "license": "OEEL-1",
    }
    (target / "__manifest__.py").write_text(pprint.pformat(manifest, sort_dicts=False, width=100) + "\n",
                                            encoding="utf-8")
    if make_zip:
        shutil.make_archive(str(Path(out_dir) / module), "zip", root_dir=out_dir, base_dir=module)
    print(f"module {target} — {len(ids)} articles")
    print("\n".join(tree))


def main():
    args = [a for a in sys.argv[1:] if a != "--zip"]
    if len(args) != 2:
        sys.exit(__doc__)
    try:
        build(json.load(open(args[0], encoding="utf-8")), args[1], "--zip" in sys.argv)
    except Error as e:
        sys.exit(f"ERROR {e}")


if __name__ == "__main__":
    main()
