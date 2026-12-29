"""Annotated screenshots of a running test database, for a presales answer.

Run with the python of odev's virtualenv for the version (it has websocket-client, requests and Pillow):
    ~/odev/virtualenvs/<version>/bin/python shoot.py <shots.json>

shots.json:
{
  "base": "http://localhost:8070", "db": "qs_presales_x", "login": "admin", "password": "admin",
  "out_dir": "/abs/folder/for/images",
  "shots": [{
    "name": "s1_form",                     # written as <out_dir>/s1_form.jpg
    "url": "/odoo/sales/1",                 # relative to base
    "wait": ".o_form_view .o_data_row",     # CSS that must exist before the shot
    "click": [{"selector": "...", "contains": "text"}],   # optional clicks, in order
    "boxes": [{"selector": "css", "contains": "text", "all": false,
               "label": "what to look at", "color": "main|warn|ok|info or #hex", "pos": "above|below|left|right"}],
    "clip": "css of the area to keep", "clip_contains": "text"   # optional; else the viewport
  }]
}

Every box must find its element: a missing one stops the run (exit 1), so a picture never claims
something the screen does not show. Images are JPEG, at most 1000 px wide, light enough to paste in a ticket.
"""
import base64
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

import requests
import websocket
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from browser import chrome_binary  # noqa: E402

MAX_WIDTH = 1000
COLORS = {"main": "#714b67", "warn": "#e8930c", "ok": "#2a9d55", "info": "#2a7f9d"}


class ShotError(Exception):
    pass


class Page:
    """Minimal Chrome DevTools client: one tab, synchronous calls."""

    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=60, suppress_origin=True)
        self.n = 0

    def call(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise ShotError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def js(self, expression):
        res = self.call("Runtime.evaluate", expression=expression, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in res:
            raise ShotError(f"script error: {res['exceptionDetails'].get('text')} in {expression[:80]}")
        return res.get("result", {}).get("value")

    def wait(self, selector, timeout=30):
        end = time.time() + timeout
        while time.time() < end:
            if self.js(f"document.readyState === 'complete' && !!document.querySelector({json.dumps(selector)})"):
                return
            time.sleep(0.25)
        raise ShotError(f"timeout waiting for {selector!r}")

    def goto(self, url, selector):
        # Mark the old document, so the wait cannot succeed on it before the new one is loaded.
        self.js("window.__qsOld = true")
        self.call("Page.navigate", url=url)
        end = time.time() + 30
        while time.time() < end and self.js("window.__qsOld === true"):
            time.sleep(0.2)
        self.wait(selector)
        # Let the web client settle (lazy widgets, fonts).
        self.js("new Promise(r => requestAnimationFrame(() => setTimeout(r, 600)))")


FIND_JS = """(sel, contains) => [...document.querySelectorAll(sel)]
    .filter(e => !contains || e.textContent.includes(contains))"""

BOX_JS = """(boxes) => {
  const find = %s;
  document.querySelectorAll('.qs-box').forEach(e => e.remove());
  const missing = [];
  boxes.forEach(b => {
    let els = find(b.selector, b.contains);
    if (!b.all) els = els.slice(0, 1);
    if (!els.length) { missing.push(b.selector + (b.contains ? ' / ' + b.contains : '')); return; }
    const rs = els.map(e => e.getBoundingClientRect());
    const r = {left: Math.min(...rs.map(x => x.left)), top: Math.min(...rs.map(x => x.top)),
               right: Math.max(...rs.map(x => x.right)), bottom: Math.max(...rs.map(x => x.bottom))};
    const c = b.color;
    const d = document.createElement('div'); d.className = 'qs-box';
    Object.assign(d.style, {position: 'fixed', left: (r.left - 4) + 'px', top: (r.top - 4) + 'px',
      width: (r.right - r.left + 8) + 'px', height: (r.bottom - r.top + 8) + 'px', border: '3px solid ' + c,
      borderRadius: '6px', zIndex: 99999, pointerEvents: 'none', boxShadow: '0 0 0 2px rgba(255,255,255,.7)'});
    document.body.appendChild(d);
    if (!b.label) return;
    const l = document.createElement('div'); l.className = 'qs-box'; l.textContent = b.label;
    Object.assign(l.style, {position: 'fixed', background: c, color: '#fff', font: '600 14px sans-serif',
      padding: '4px 10px', borderRadius: '5px', zIndex: 99999, pointerEvents: 'none', whiteSpace: 'nowrap'});
    document.body.appendChild(l);
    const w = l.offsetWidth, h = l.offsetHeight, pos = b.pos || (r.top > h + 8 ? 'above' : 'below');
    const at = {above: [r.left - 4, r.top - h - 8], below: [r.left - 4, r.bottom + 8],
                left: [r.left - w - 12, (r.top + r.bottom - h) / 2], right: [r.right + 12, (r.top + r.bottom - h) / 2]}[pos];
    l.style.left = Math.max(2, Math.min(at[0], innerWidth - w - 2)) + 'px';
    l.style.top = Math.max(2, at[1]) + 'px';
  });
  return missing;
}""" % FIND_JS

# Area to keep: the clip element plus every box, label and open menu drawn on it, with a small margin.
CLIP_JS = """(sel, contains) => {
  const find = %s;
  const el = find(sel, contains)[0];
  if (!el) return null;
  const open = [...document.querySelectorAll('.dropdown-menu.show, .o-dropdown--menu, .o_popover')];
  const rs = [el, ...document.querySelectorAll('.qs-box'), ...open].map(e => e.getBoundingClientRect());
  const x = Math.max(0, Math.min(...rs.map(r => r.left)) - 12), y = Math.max(0, Math.min(...rs.map(r => r.top)) - 12);
  const right = Math.min(innerWidth, Math.max(...rs.map(r => r.right)) + 12);
  const bottom = Math.min(innerHeight, Math.max(...rs.map(r => r.bottom)) + 12);
  return {x, y, width: right - x, height: bottom - y};
}""" % FIND_JS


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def session_cookie(spec):
    """Log in through the JSON route: more robust than filling the login form."""
    r = requests.post(f"{spec['base']}/web/session/authenticate", timeout=30, json={
        "jsonrpc": "2.0", "params": {"db": spec["db"], "login": spec["login"], "password": spec["password"]}})
    r.raise_for_status()
    if r.json().get("error") or "session_id" not in r.cookies:
        raise ShotError(f"login failed for {spec['login']} on {spec['db']}")
    return r.cookies["session_id"]


def save_jpeg(png_b64, path):
    im = Image.open(io.BytesIO(base64.b64decode(png_b64))).convert("RGB")
    if im.width > MAX_WIDTH:
        im = im.resize((MAX_WIDTH, round(im.height * MAX_WIDTH / im.width)), Image.LANCZOS)
    im.save(path, "JPEG", quality=82, optimize=True)


def take(page, spec, shot):
    page.goto(spec["base"] + shot["url"], shot.get("wait", "body"))
    for click in shot.get("click", []):
        ok = page.js(f"(() => {{ const e = ({FIND_JS})({json.dumps(click['selector'])}, {json.dumps(click.get('contains'))})[0];"
                     " if (!e) return false; e.click(); return true; })()")
        if not ok:
            raise ShotError(f"{shot['name']}: nothing to click for {click}")
        page.js("new Promise(r => setTimeout(r, 700))")
    boxes = [{**b, "color": COLORS.get(b.get("color", "warn"), b.get("color"))} for b in shot.get("boxes", [])]
    missing = page.js(f"({BOX_JS})({json.dumps(boxes)})")
    if missing:
        raise ShotError(f"{shot['name']}: boxes not found on screen: {missing}")
    params = {"format": "png"}
    if shot.get("clip"):
        rect = page.js(f"({CLIP_JS})({json.dumps(shot['clip'])}, {json.dumps(shot.get('clip_contains'))})")
        if not rect:
            raise ShotError(f"{shot['name']}: clip area not found: {shot['clip']}")
        params["clip"] = {**rect, "scale": 1}
    out = os.path.join(spec["out_dir"], shot["name"] + ".jpg")
    save_jpeg(page.call("Page.captureScreenshot", **params)["data"], out)
    return out


def run(spec):
    os.makedirs(spec["out_dir"], exist_ok=True)
    cookie = session_cookie(spec)
    port, profile = free_port(), tempfile.mkdtemp(prefix="qs-shoot-")
    width, height = spec.get("width", 1400), spec.get("height", 900)
    proc = subprocess.Popen([chrome_binary(), "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                             f"--remote-debugging-port={port}", "--remote-allow-origins=*", f"--user-data-dir={profile}",
                             f"--window-size={width},{height}", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        targets = None
        for _ in range(60):
            try:
                targets = requests.get(f"http://127.0.0.1:{port}/json", timeout=1).json()
                break
            except requests.RequestException:
                time.sleep(0.25)
        if not targets:
            raise ShotError("Chrome did not start")
        page = Page(next(t for t in targets if t["type"] == "page")["webSocketDebuggerUrl"])
        page.call("Page.enable")
        page.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1.5, mobile=False)
        page.call("Network.enable")
        page.call("Network.setCookie", name="session_id", value=cookie, url=spec["base"])
        for shot in spec["shots"]:
            yield take(page, spec, shot)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(profile, ignore_errors=True)


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        for path in run(json.load(open(argv[1]))):
            print("shot:", path)
    except (ShotError, requests.RequestException) as e:
        print(f"shoot.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
