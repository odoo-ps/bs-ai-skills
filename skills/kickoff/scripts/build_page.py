#!/usr/bin/env python3
"""Render the kick-off question guide of a client folder: <client>/.kickoff.json -> <client>/KICKOFF_<slug>.html.

Checks the guide first (ERROR = fix it, WARNING = read it), then writes the page, prints its file:// link and opens
it in the default browser when a desktop is reachable. The page's "Copy for the task" button copies the whole
guide, formatting kept, to paste into the "Kick off 1" Odoo task.

Usage:
    build_page.py <client folder> [--no-open]

Format of .kickoff.json: references/page.md. Standard library only.
"""

import argparse
import difflib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

LABELS = {
    "en": {"context": "Context (to confirm in 2 minutes)", "goal": "Goal", "planning": "Planning",
           "plan_rows": ["Phases", "Needs", "Hours", "Deadlines"], "copy": "Copy for the task",
           "copied": "✓ Copied — paste it in the task (Ctrl+V)", "manual": "Select all (Ctrl+A) and copy (Ctrl+C)"},
    "fr": {"context": "Contexte (à confirmer en 2 minutes)", "goal": "Objectif", "planning": "Planning",
           "plan_rows": ["Phases", "Besoins", "Heures", "Délais"], "copy": "Copy for the task",
           "copied": "✓ Copié — collez-le dans la tâche (Ctrl+V)", "manual": "Tout sélectionner (Ctrl+A) puis copier (Ctrl+C)"},
}

# Odoo vocabulary the client would not use; the consultant asks in everyday words.
JARGON = re.compile(
    r"\b(bill of materials|bom|manufacturing order|work ?order|work ?center|picking|pricelist|price list|"
    r"reordering rule|replenishment rule|operation type|route|valuation|journal|chart of accounts|module|studio|"
    r"nomenclature|ordre de fabrication|ordre de travail|poste de travail|liste de prix|règle de réapprovisionnement|"
    r"type d'opération|valorisation|plan comptable|lot tracking|suivi par lot|uom|unit of measure)\b", re.I)
CSS = """
body { font: 15px/1.5 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #1d1d1f; background: #f4f4f6; margin: 0; }
.bar { position: sticky; top: 0; background: #714b67; color: #fff; padding: 10px 20px; display: flex; justify-content: space-between; align-items: center; }
.bar button { background: #fff; color: #714b67; border: 0; border-radius: 6px; padding: 8px 16px; font-weight: 700; font-size: 14px; cursor: pointer; }
.bar span { margin-right: 12px; font-size: 13px; }
#task { max-width: 820px; margin: 20px auto 60px; background: #fff; padding: 24px 36px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }
#task h1 { font-size: 24px; margin: 0 0 4px; }
#task h2 { font-size: 20px; margin: 30px 0 2px; color: #714b67; border-bottom: 2px solid #eee; padding-bottom: 3px; }
#task h4 { font-size: 16px; margin: 14px 0 2px; }
#task p { margin: 2px 0; }
#task .goal { color: #777; font-style: italic; margin-bottom: 6px; }
#task .ans { color: #aaa; min-height: 1.5em; }
#task ul { margin: 4px 0; padding-left: 22px; }
"""

JS = """
function done(ok) { document.getElementById("ok").textContent = ok ? %(copied)s : %(manual)s; }
function copyBySelection(node) {
  var range = document.createRange(), sel = window.getSelection();
  range.selectNodeContents(node); sel.removeAllRanges(); sel.addRange(range);
  var ok = false; try { ok = document.execCommand("copy"); } catch (e) {}
  sel.removeAllRanges(); return ok;
}
function copyTask() {
  var node = document.getElementById("task");
  if (navigator.clipboard && window.ClipboardItem) {
    var item = new ClipboardItem({"text/html": new Blob([node.innerHTML], {type: "text/html"}),
                                  "text/plain": new Blob([node.innerText], {type: "text/plain"})});
    navigator.clipboard.write([item]).then(function () { done(true); }, function () { done(copyBySelection(node)); });
  } else { done(copyBySelection(node)); }
}
"""


def norm(text):
    return re.sub(r"[^\w]+", " ", text.lower()).strip()


def check(data):
    errors, warnings = [], []
    for key in ("client", "language", "sections"):
        if key not in data:
            errors.append(f"missing key: {key}")
    if errors:
        return errors, warnings
    if data["language"] not in LABELS:
        errors.append(f"language must be one of {sorted(LABELS)}")
    if not data["sections"]:
        errors.append("no section")
    seen = {}
    for i, section in enumerate(data["sections"], 1):
        title = section.get("title") or f"section {i}"
        if not section.get("title"):
            errors.append(f"section {i}: no title")
        if not section.get("goal"):
            errors.append(f"{title}: no goal")
        questions = section.get("questions") or []
        if not questions:
            errors.append(f"{title}: no question")
            continue
        for q in questions:
            key = norm(q)
            if key in seen:
                errors.append(f"asked twice ({seen[key]} and {title}): {q[:80]}")
            else:
                for other, where in seen.items():
                    if difflib.SequenceMatcher(None, key, other).ratio() > 0.85:
                        warnings.append(f"looks like a question of {where}: {q[:80]}")
                        break
                seen[key] = title
            hit = JARGON.search(q)
            if hit:
                errors.append(f"Odoo vocabulary '{hit.group(0)}', say it as the client would: {q[:80]}")
            if len(q) > 160:
                warnings.append(f"long question, cut it: {q[:60]}…")
    for line in data.get("context", []):
        if norm(line) in seen:
            errors.append(f"context line asked again as a question: {line[:80]}")
    return errors, warnings


def render(data):
    lab = LABELS[data["language"]]
    e = html.escape
    out = [f"<h1>KICK OFF 1 — {e(data['client'])}</h1>"]
    if data.get("header"):
        out.append(f"<p>{e(data['header'])}</p>")
    if data.get("context"):
        out.append(f"<h2>{lab['context']}</h2><ul>" + "".join(f"<li>{e(c)}</li>" for c in data["context"]) + "</ul>")
    for i, section in enumerate(data["sections"], 1):
        out.append(f"<h2>{i}. {e(section['title'])}</h2><p class=\"goal\">{lab['goal']} : {e(section['goal'])}</p>"
                   if data["language"] == "fr" else
                   f"<h2>{i}. {e(section['title'])}</h2><p class=\"goal\">{lab['goal']}: {e(section['goal'])}</p>")
        out += [f"<h4>{e(q)}</h4><p class=\"ans\">→</p>" for q in section["questions"]]
    out.append(f"<h2>{lab['planning']}</h2>" + "".join(f"<h4>{r}</h4><p class=\"ans\">→</p>" for r in lab["plan_rows"]))
    js = JS % {"copied": json.dumps(lab["copied"]), "manual": json.dumps(lab["manual"])}
    return (f"<!doctype html>\n<html lang=\"{data['language']}\"><head><meta charset=\"utf-8\">"
            f"<title>KICKOFF — {e(data['client'])}</title><style>{CSS}</style></head><body>"
            f"<div class=\"bar\"><b>KICKOFF · {e(data['client'])}</b><div><span id=\"ok\"></span>"
            f"<button onclick=\"copyTask()\">{lab['copy']}</button></div></div>"
            f"<div id=\"task\">{''.join(out)}</div><script>{js}</script></body></html>\n")


def open_viewer(page):
    opener = shutil.which("xdg-open") or shutil.which("open")
    if not opener or not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY") or sys.platform == "darwin"):
        return
    try:
        subprocess.Popen([opener, str(page)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("client_dir", type=Path)
    parser.add_argument("--no-open", action="store_true", help="do not open the page in the browser")
    args = parser.parse_args()
    source = args.client_dir / ".kickoff.json"
    if not source.exists():
        sys.exit(f"ERROR: {source} not found")
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"ERROR: {source}: {exc}")
    errors, warnings = check(data)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        sys.exit(1)
    page = args.client_dir / f"KICKOFF_{args.client_dir.resolve().name}.html"
    page.write_text(render(data), encoding="utf-8")
    questions = sum(len(s["questions"]) for s in data["sections"])
    print(f"written: {page} ({len(data['sections'])} sections, {questions} questions)")
    print(f"open: {page.resolve().as_uri()}")
    if not args.no_open:
        open_viewer(page)


if __name__ == "__main__":
    main()
