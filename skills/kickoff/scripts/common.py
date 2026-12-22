"""Helpers shared by the kick-off renderers: loading, reporting, page shell with the copy button, opening, PDF."""

import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LANGUAGES = ("en", "fr")


class Report:
    """Collects ERROR / WARNING lines; a renderer only writes its output when there is no error."""

    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)

    def show(self):
        for line in self.warnings:
            print(f"WARNING: {line}")
        for line in self.errors:
            print(f"ERROR: {line}")
        return not self.errors


def load(folder, name, required=True):
    """Read `<folder>/<name>` as JSON; None when it is absent and not required."""
    path = Path(folder) / name
    if not path.exists():
        if required:
            raise SystemExit(f"ERROR: {path} not found")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"ERROR: {path}: {exc}") from exc


def slug(folder):
    return Path(folder).resolve().name


def esc(text):
    return html.escape(str(text))


def rich(text):
    """Escape, then honour **bold** only."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(text))


def norm(text):
    return re.sub(r"[^\w]+", " ", str(text).lower()).strip()


COPY_LABELS = {
    "en": ("Copy for the task", "✓ Copied — paste it in the task (Ctrl+V)",
           "Select all (Ctrl+A) and copy (Ctrl+C)"),
    "fr": ("Copy for the task", "✓ Copié — collez-le dans la tâche (Ctrl+V)",
           "Tout sélectionner (Ctrl+A) puis copier (Ctrl+C)"),
}

ASSETS = Path(__file__).resolve().parent.parent / "assets"

_COPY_JS = """
function done(ok) { document.getElementById("ok").textContent = ok ? %(copied)s : %(manual)s; }
function copyBySelection(node) {
  var range = document.createRange(), sel = window.getSelection();
  range.selectNodeContents(node); sel.removeAllRanges(); sel.addRange(range);
  var ok = false; try { ok = document.execCommand("copy"); } catch (e) {}
  sel.removeAllRanges(); return ok;
}
function copyDoc() {
  var node = document.getElementById("doc");
  if (navigator.clipboard && window.ClipboardItem) {
    var item = new ClipboardItem({"text/html": new Blob([node.innerHTML], {type: "text/html"}),
                                  "text/plain": new Blob([node.innerText], {type: "text/plain"})});
    navigator.clipboard.write([item]).then(function () { done(true); }, function () { done(copyBySelection(node)); });
  } else { done(copyBySelection(node)); }
}
"""


def copy_page(language, title, body, extra_css=""):
    """A page whose top bar copies the whole document (formatting kept) for an Odoo task."""
    button, copied, manual = COPY_LABELS[language]
    js = _COPY_JS % {"copied": json.dumps(copied), "manual": json.dumps(manual)}
    css = (ASSETS / "page.css").read_text(encoding="utf-8")
    return (f"<!doctype html>\n<html lang=\"{language}\"><head><meta charset=\"utf-8\"><title>{esc(title)}</title>"
            f"<style>{css}{extra_css}</style></head><body>"
            f"<div class=\"bar\"><b>{esc(title)}</b><div><span id=\"ok\"></span>"
            f"<button onclick=\"copyDoc()\">{button}</button></div></div>"
            f"<div id=\"doc\">{body}</div><script>{js}</script></body></html>\n")


def write(path, content):
    Path(path).write_text(content, encoding="utf-8")
    print(f"written: {path}")
    print(f"open: {Path(path).resolve().as_uri()}")


def open_viewer(path):
    """Open a file in the desktop's default application, detached; silent when no desktop is reachable."""
    opener = shutil.which("xdg-open") or shutil.which("open")
    desktop = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY") or sys.platform == "darwin"
    if not opener or not desktop:
        return
    try:
        subprocess.Popen([opener, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def chrome_binary():
    for name in (os.environ.get("SKO_CHROME"), "google-chrome", "chromium", "chromium-browser", "chrome"):
        if name and shutil.which(name):
            return shutil.which(name)
    found = sorted(glob.glob(os.path.expanduser("~/odev/browsers/chrome/*/chrome/*/chrome-linux64/chrome")))
    return found[-1] if found else None


def export_pdf(source, target):
    """HTML -> PDF with headless Chrome (keeps the print CSS and runs the page's script). None without Chrome."""
    chrome = chrome_binary()
    if not chrome:
        return None
    target = Path(target)
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        for extra in ([], ["--no-sandbox"]):
            command = [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=3000",
                       *extra, f"--user-data-dir={profile}", f"--print-to-pdf={target}",
                       Path(source).resolve().as_uri()]
            subprocess.run(command, capture_output=True, timeout=120, check=False)
            if target.exists() and target.stat().st_size:
                return target
    return None
