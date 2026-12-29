"""Render a presales answer: one HTML page (with the "Copy answer" button) and the same content as a PDF.

    python3 render.py <answer.json> [--out <folder>] [--no-pdf]

answer.json (see references/page.md):
{
  "kind": "feature | estimate | integration",
  "title": "...", "client": "...", "version": "saas-19.4", "date": "23/12/2026", "lang": "en",
  "verdict": {"level": "standard | studio | light_dev | dev | estimate | integration | questions", "text": "..."},
  "sections": [{"title": "...", "blocks": [...]}],     # for the consultant, not copied
  "answer_title": "3. Functional Specification",         # optional
  "answer": [...]                                         # blocks copied into the ticket
}
Blocks: {"p": "text, **bold**"} {"list": ["..."]} {"steps": ["..."]} {"img": "s1.jpg"}
        {"table": {"head": [...], "rows": [["cell", {"text": "...", "tone": "yes|no|warn"}]]}}
        {"note": "..."}  {"flow": [{"box": "Shop"}, {"arrow": "webhook: order paid"}, {"box": "Odoo: sale order"}]}
Images are paths relative to the JSON file; they are embedded, so the page and the copy carry them.
Writes PRESALES_<slug>.html and .pdf next to the JSON file, or in --out.
"""
import argparse
import base64
import html
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from browser import chrome_binary  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
COPY_JS = ASSETS.parent.parent / "sko" / "assets" / "copy.js"      # one copy button for all the skills
KINDS = {"feature", "estimate", "integration"}
LEVELS = {
    "standard": ("STANDARD", "ok"), "studio": ("STUDIO", "info"), "light_dev": ("LIGHT DEV", "warn"),
    "dev": ("DEVELOPMENT", "no"), "estimate": ("ESTIMATE", "info"), "integration": ("INTEGRATION", "info"),
    "questions": ("QUESTIONS FIRST", "warn"),
}
LABELS = {
    "en": {"ticket": "Presales ticket", "answer": "Answer for the ticket", "copy": "Copy answer"},
    "fr": {"ticket": "Ticket presales", "answer": "Réponse pour le ticket", "copy": "Copier la réponse"},
}


class RenderError(Exception):
    pass


def inline(text):
    """Escape, then allow **bold** only: the content is ours, but never trusted as HTML."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(str(text)))


def data_uri(path):
    if not path.is_file():
        raise RenderError(f"image not found: {path}")
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def cell(c):
    if isinstance(c, dict):
        tone = c.get("tone", "")
        return f'<td class="{html.escape(tone)}">{inline(c.get("text", ""))}</td>'
    return f"<td>{inline(c)}</td>"


def block(b, base):
    """One block as HTML. In the copied answer every block stays a plain <p>, <ul>, <table> or <img>:
    the Odoo editor keeps those when pasted (styles and list numbering are dropped, so steps are paragraphs)."""
    if "p" in b:
        return f"<p>{inline(b['p'])}</p>"
    if "list" in b:
        return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in b["list"]) + "</ul>"
    if "steps" in b:
        return "".join(f"<p>{n}. {inline(s)}</p>" for n, s in enumerate(b["steps"], b.get("start", 1)))
    if "img" in b:
        return f'<p><img class="img-fluid" src="{data_uri(base / b["img"])}" alt=""></p>'
    if "table" in b:
        t = b["table"]
        head = "".join(f"<th>{inline(h)}</th>" for h in t.get("head", []))
        rows = "".join("<tr>" + "".join(cell(c) for c in r) + "</tr>" for r in t["rows"])
        return f"<table>{'<tr>' + head + '</tr>' if head else ''}{rows}</table>"
    if "flow" in b:
        # A chain of boxes and labelled arrows, drawn as a one-row table: it prints well and survives a paste.
        cells = []
        for step in b["flow"]:
            if "box" in step:
                cells.append(f'<td class="box">{inline(step["box"])}</td>')
            elif "arrow" in step:
                cells.append(f'<td class="arrow">{inline(step["arrow"])}<br><span class="arr">&#10230;</span></td>')
            else:
                raise RenderError(f"flow step needs box or arrow: {step}")
        return f'<table class="flow"><tr>{"".join(cells)}</tr></table>'
    if "note" in b:
        return f'<p class="note">{inline(b["note"])}</p>'
    raise RenderError(f"unknown block: {sorted(b)}")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "answer"


def page(data, base):
    for key in ("kind", "title", "version", "verdict", "answer"):
        if not data.get(key):
            raise RenderError(f"missing key: {key}")
    if data["kind"] not in KINDS:
        raise RenderError(f"kind must be one of {sorted(KINDS)}")
    level = data["verdict"].get("level")
    if level not in LEVELS:
        raise RenderError(f"verdict.level must be one of {sorted(LEVELS)}")
    lang = data.get("lang", "en")
    t = LABELS.get(lang, LABELS["en"])
    badge, tone = LEVELS[level]
    meta = " · ".join(html.escape(x) for x in (t["ticket"], data.get("client", ""), f"Odoo {data['version']}",
                                                 data.get("date", "")) if x)
    sections = "".join(
        f"<h2>{inline(s['title'])}</h2>" + "".join(block(b, base) for b in s.get("blocks", []))
        for s in data.get("sections", []))
    answer = "".join(block(b, base) for b in data["answer"])
    answer_title = inline(data.get("answer_title") or t["answer"])
    css = (ASSETS / "page.css").read_text()
    js = COPY_JS.read_text()
    return f"""<!DOCTYPE html><html lang="{html.escape(lang)}"><head><meta charset="utf-8">
<title>{html.escape(data['title'])}</title><style>{css}</style></head><body>
<h1>{inline(data['title'])}</h1>
<div class="meta">{meta}</div>
<div class="verdict {tone}"><span class="badge">{badge}</span><div>{inline(data['verdict'].get('text', ''))}</div></div>
{sections}
<h2>{answer_title}</h2>
<div class="answer"><button type="button" class="copy">{html.escape(t['copy'])}</button>
<div id="answer" data-copy>{answer}</div></div>
<script>{js}</script>
</body></html>"""


def to_pdf(html_path, pdf_path):
    with tempfile.TemporaryDirectory(prefix="qs-pdf-") as profile:
        subprocess.run([chrome_binary(), "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


def render(json_path, out=None, pdf=True):
    json_path = Path(json_path).resolve()
    data = json.loads(json_path.read_text())
    out = Path(out).resolve() if out else json_path.parent
    out.mkdir(parents=True, exist_ok=True)
    name = f"PRESALES_{slug(data.get('client') or data['title'])}"
    html_path = out / f"{name}.html"
    html_path.write_text(page(data, json_path.parent))
    written = [html_path]
    if pdf:
        to_pdf(html_path, out / f"{name}.pdf")
        written.append(out / f"{name}.pdf")
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json")
    ap.add_argument("--out")
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args(argv)
    try:
        for p in render(args.json, args.out, not args.no_pdf):
            print("written:", p)
    except (RenderError, OSError, json.JSONDecodeError, subprocess.SubprocessError) as e:
        print(f"render.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
