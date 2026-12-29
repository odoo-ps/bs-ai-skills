#!/usr/bin/env python3
"""Render the kick-off documents of a client folder, after checking them (ERROR = fix it, WARNING = read it).

Usage:
    render.py guide    <client folder> [--open]     .kickoff.json            -> KICKOFF_<slug>.html
    render.py analysis <client folder> [--open]     .ko1.json (+ guide)      -> KO1_<slug>.html
    render.py phasing  <client folder> [--open]     .phasing.json (+ .ko1)   -> PHASING_<slug>.html + .pdf
    render.py status   <client folder>               coverage of the KO1 and whether the phasing can be final

Each written file is printed with its file:// link and opened in the default application when a desktop is
reachable. Formats: references/page.md, references/analysis.md, references/phasing.md. Standard library only.
"""

import argparse
import json
import sys
from pathlib import Path

import analysis
import guide
import phasing
from common import Report, export_pdf, load, open_viewer, slug, write


def run_guide(folder, report):
    data = load(folder, guide.FILE)
    guide.check(data, report)
    if not report.show():
        return []
    target = Path(folder) / f"KICKOFF_{slug(folder)}.html"
    if guide.add_domain_question(data):
        (Path(folder) / guide.FILE).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("added: the alias domain question, forgotten in the guide")
    write(target, guide.render(data))
    print(f"{len(data['sections'])} sections, {len(guide.question_keys(data))} questions")
    return [target]


def run_analysis(folder, report):
    data, guide_data = load(folder, analysis.FILE), load(folder, guide.FILE)
    analysis.check(data, guide_data, report)
    if not report.show():
        return []
    target = Path(folder) / f"KO1_{slug(folder)}.html"
    write(target, analysis.render(data, guide_data))
    print_status(data, guide_data)
    return [target]


def run_phasing(folder, report):
    data, ko1 = load(folder, phasing.FILE), load(folder, analysis.FILE, required=False)
    phasing.check(data, report)
    if not report.show():
        return []
    page = Path(folder) / f"PHASING_{slug(folder)}.html"
    write(page, phasing.render(data, ko1))
    if phasing.provisional(data, ko1):
        print("PROVISIONAL: blocking points are still open in the KO1 analysis")
    pdf = export_pdf(page, page.with_suffix(".pdf"))
    print(f"written: {pdf}" if pdf else "WARNING: no Chrome found, PDF not produced (the page has a PDF button)")
    return [page]


def print_status(data, guide_data):
    done, total = analysis.coverage(data, guide_data)
    blocking = len(data.get("blocking", []))
    state = "final" if analysis.ready(data) else "provisional only"
    print(f"coverage: {done}/{total} · blocking: {blocking} · phasing: {state}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("document", choices=("guide", "analysis", "phasing", "status"))
    parser.add_argument("client_dir", type=Path)
    parser.add_argument("--open", action="store_true", help="open the result once it is final (default: do not open)")
    parser.add_argument("--no-open", action="store_true", help=argparse.SUPPRESS)   # the default now; kept for old calls
    args = parser.parse_args()
    if args.document == "status":
        print_status(load(args.client_dir, analysis.FILE), load(args.client_dir, guide.FILE))
        return
    runner = {"guide": run_guide, "analysis": run_analysis, "phasing": run_phasing}[args.document]
    written = runner(args.client_dir, Report())
    if not written:
        sys.exit(1)
    if args.open:
        for path in written:
            open_viewer(path)


if __name__ == "__main__":
    main()
