#!/usr/bin/env python3
"""Draw business flows as one readable HTML board, from a JSON description.

Usage:
    build_flows.py FLOWS.json flows.html

One file. A button in the page downloads the same board as an Excalidraw file, to move and edit the blocks by hand.

The script places everything, so the board stays readable: one band per flow, steps from left to right, exceptions
under the step they leave, and arrows only between neighbours. A link to another flow or to a step further away is
written, never drawn. See references/flow-whiteboard.md. Standard library only.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

COLUMNS = 7
STATES = ("decided", "open", "neutral", "later")
LIMITS = {"label": 45, "doc": 75, "place": 50, "open": 80}
T = {
    "en": {"decided": "Decided", "open": "To decide", "neutral": "Outside Odoo", "later": "Later",
           "move": "Goods move from A to B", "if": "If", "from": "Comes from", "to": "Continues in", "back": "Back to",
           "check": "Check", "rules": "Decided rules", "also": "Also to decide", "points": "Everything still to decide",
           "head": ["No.", "Step or flow", "Question", "Who answers", "Reference"], "general": "Whole project",
           "laters": "Later or out of scope", "map": "Business flows", "all": "Show everything", "only": "Open points only", "edit": "Download for Excalidraw"},
    "fr": {"decided": "Décidé", "open": "À décider", "neutral": "Hors d'Odoo", "later": "Plus tard",
           "move": "Les marchandises vont de A à B", "if": "Si", "from": "Vient de", "to": "Continue dans",
           "back": "Retour à", "check": "Contrôle", "rules": "Règles décidées", "also": "Aussi à décider",
           "points": "Tout ce qui reste à décider",
           "head": ["N°", "Étape ou flux", "Question", "Qui répond", "Référence"], "general": "Tout le projet",
           "laters": "Plus tard ou hors périmètre", "map": "Les flux", "all": "Tout afficher",
           "only": "Points ouverts seulement", "edit": "Télécharger pour Excalidraw"},
    "nl": {"decided": "Beslist", "open": "Te beslissen", "neutral": "Buiten Odoo", "later": "Later",
           "move": "Goederen gaan van A naar B", "if": "Als", "from": "Komt uit", "to": "Gaat verder in",
           "back": "Terug naar", "check": "Controle", "rules": "Besliste regels", "also": "Ook te beslissen",
           "points": "Alles wat nog te beslissen is",
           "head": ["Nr.", "Stap of flow", "Vraag", "Wie antwoordt", "Referentie"], "general": "Hele project",
           "laters": "Later of buiten scope", "map": "De flows", "all": "Alles tonen", "only": "Alleen open punten", "edit": "Downloaden voor Excalidraw"},
}
CSS = """
*{box-sizing:border-box}body{margin:0;background:#fff;color:#21272b;font:15px/1.4 Inter,"Segoe UI",Arial,sans-serif}
main{max-width:1640px;margin:0 auto;padding:32px}h1{margin:0 0 12px;font-size:30px;line-height:1.2}
h2{margin:0;font-size:21px}.sub{color:#5b6166;margin:-6px 0 14px}
.legend{display:flex;gap:8px 20px;flex-wrap:wrap;align-items:center;margin:0 0 20px}
.legend i{display:inline-block;width:16px;height:16px;border-radius:4px;vertical-align:-3px;margin-right:8px}
.legend button{font:inherit;font-weight:600;padding:4px 12px;border:1px solid #714b67;border-radius:8px;
background:#fff;color:#714b67;cursor:pointer}
.decided{background:#e3f4e7;border:2px solid #2e7d32}.open{background:#fde3e3;border:2px solid #c62828}
.neutral{background:#f1f2f4;border:2px solid #9aa0a6}.later{background:#fff;border:2px dashed #9aa0a6;color:#5b6166}
nav{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 28px}nav a{padding:7px 14px;border-radius:8px;background:#714b67;
color:#fff;text-decoration:none;font-weight:600}
.flow{border:1px solid #d5d8dc;border-radius:14px;padding:20px 22px;margin:0 0 24px;break-inside:avoid}
.top{display:flex;align-items:baseline;gap:4px 14px;flex-wrap:wrap;margin-bottom:4px}
.phase{background:#714b67;color:#fff;border-radius:6px;padding:1px 10px;font-weight:700;font-size:14px}
.goal{color:#5b6166}.link{color:#714b67;font-weight:600;text-decoration:none}.scroll{overflow-x:auto}
.grid{display:grid}.cell{position:relative;padding:12px 17px;display:flex;align-items:center}
.card{position:relative;z-index:1;width:100%;border-radius:10px;padding:10px 12px;overflow-wrap:break-word}
.card .no{font-size:13px;color:#5b6166;display:flex;justify-content:space-between;gap:8px}
.card b{display:block;line-height:1.3}.card .doc{font-size:14px;color:#3f464b}
.card .why{margin-top:6px;font-weight:600;color:#a01c1c;font-size:14px}
.card .cond{margin:-10px -12px 8px;padding:5px 12px;background:#fff;border-bottom:1px solid #9aa0a6;
border-radius:9px 9px 0 0;font-size:14px;font-weight:600}.card .chip{margin-top:6px;font-size:14px}
.card .place{margin:8px -12px -10px;padding:5px 12px;background:#fff;border-top:1px solid #9aa0a6;
border-radius:0 0 9px 9px;font-size:14px;font-weight:600;color:#21272b}
.in::before{content:"";position:absolute;left:-17px;width:28px;top:50%;border-top:2px solid #5b6166}
.in::after{content:"";position:absolute;left:8px;top:50%;margin-top:-6px;border:6px solid transparent;
border-left:9px solid #5b6166;border-right:0}
.down::before{content:"";position:absolute;left:50%;top:0;bottom:0;border-left:2px solid #5b6166}
.exit::before{top:50%}.end::before{bottom:50%}
.end::after,.join::after{content:"";position:absolute;left:50%;right:0;top:50%;border-top:2px solid #5b6166}
.under{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:8px 40px;margin:10px 17px 0}
.under h3{margin:0;font-size:15px}.under ul{margin:2px 0 0;padding-left:18px}.red{color:#a01c1c}
.only .card:not(.open),.only .rules{opacity:.25}
table{border-collapse:collapse;width:100%;margin-top:8px}td,th{border-top:1px solid #d5d8dc;padding:8px 16px 8px 0;
vertical-align:top;text-align:left}th{border:0;color:#5b6166;font-size:14px}
td:first-child{white-space:nowrap;font-weight:700;color:#a01c1c}.flow>ul{margin:6px 0 0;padding-left:20px}
@media print{.legend button{display:none}@page{size:A3 landscape;margin:10mm}main{padding:0;max-width:none;zoom:.85}
.scroll{overflow:visible}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def fail(message):
    sys.exit(f"ERROR {message}")


class Board:
    def __init__(self, spec):
        self.spec, self.t = spec, T.get(spec.get("language", "en"))
        if not self.t:
            fail(f"language must be one of {', '.join(T)}")
        self.flows = spec.get("flows") or []
        self.number = {f.get("id"): i for i, f in enumerate(self.flows, 1)}
        if not self.flows or None in self.number or len(self.number) != len(self.flows):
            fail("give flows, each with its own id")
        self.open, self.warnings, self.layout = [], [], []

    def name(self, where, flow_id):
        if flow_id not in self.number:
            fail(f"{where}: unknown flow {flow_id!r}")
        return f"{self.number[flow_id]}. {self.flows[self.number[flow_id] - 1]['name']}"

    def links(self, key, flow):
        """Names of the flows before ('from') or after ('to') this one."""
        ids = flow.get(key) or []
        return [(i, self.name(f"flow {flow['id']}", i)) for i in
                sorted([ids] if isinstance(ids, str) else ids, key=lambda i: self.number.get(i, 0))]

    def card(self, step, no, where, numbers, cond=""):
        """Check a step, and return its blocks: (kind, text), from top to bottom."""
        t = self.t
        state = "open" if step.get("open") else step.get("state", "decided")
        if state not in STATES:
            fail(f"{where}: state must be one of {', '.join(STATES)}")
        if not step.get("label"):
            fail(f"{where}: a step needs a label")
        if state == "open" and not step.get("open"):
            fail(f"{where}: say in 'open' what must be decided on '{step['label']}'")
        for key, most in LIMITS.items():
            if len(step.get(key, "")) > most:
                fail(f"{where}: {key} '{step[key][:30]}…' is over {most} characters: keep the idea, the detail goes in "
                     "the questionnaire or the minutes")
        blocks = [("cond", f"{t['if']} {cond}")] if cond else []
        role = " · ".join(x for x in (t["check"] if step.get("check") else "", step.get("who", "")) if x)
        blocks += [("no", (no, role)), ("label", step["label"])]
        if step.get("doc"):
            blocks.append(("doc", step["doc"]))
        if step.get("open"):
            blocks.append(("why", f"? {step['open']}"))
            self.open.append((no, step["label"], step["open"], step.get("answers", ""), step.get("ref", "")))
        if step.get("back_to"):
            if step["back_to"] not in numbers:
                fail(f"{where}: back_to names an unknown step {step['back_to']!r}")
            blocks.append(("chip", f"↩ {t['back']} {numbers[step['back_to']]}"))
        if step.get("to"):
            blocks.append(("chip", f"→ {t['to']} {self.name(where, step['to'])}"))
        if step.get("place"):
            blocks.append(("place", step["place"]))
        return state, blocks

    @staticmethod
    def html(state, blocks):
        out = ""
        for kind, value in blocks:
            if kind == "no":
                out += f'<div class="no"><span>{value[0]}</span><span>{escape(value[1])}</span></div>'
            elif kind == "label":
                out += f"<b>{escape(value)}</b>"
            else:
                out += f'<div class="{kind}">{escape(value)}</div>'
        return f'<div class="card {state}">{out}</div>'

    def path(self, steps, n):
        """Warn when goods jump: a move must start where the previous one ended."""
        last = None
        for i, s in enumerate(steps, 1):
            ends = [p.strip() for p in re.split("→|->", s.get("place", ""))]
            if len(ends) == 2:
                if last and last[1].lower() != ends[0].lower():
                    self.warnings.append(f"goods end in '{last[1]}' at {last[0]} but leave from '{ends[0]}' at {n}.{i}")
                last = (f"{n}.{i}", ends[1])

    def flow(self, flow, n):
        t, where = self.t, f"flow {flow['id']}"
        steps, branches = flow.get("steps") or [], flow.get("branches") or []
        if not steps or not flow.get("name"):
            fail(f"{where}: needs a name and steps")
        if len(steps) > COLUMNS:
            fail(f"{where}: {len(steps)} steps; more than {COLUMNS} cannot be read in one line. Split it into two flows "
                 "that follow each other ('to')")
        ids = [s.get("id") for s in steps]
        for b in branches:
            if not b.get("from") or b["from"] not in ids or not b.get("if") or not b.get("steps"):
                fail(f"{where}: a branch needs 'from' (the id of a main step), 'if' and 'steps'")
            if ids.index(b["from"]) + 1 + len(b["steps"]) > COLUMNS:
                fail(f"{where}: the branch '{b['if']}' is too long; make it a flow of its own ('to')")
        numbers = {s["id"]: f"{n}.{i}" for i, s in enumerate(steps, 1) if s.get("id")}
        self.path(steps, n)
        first = len(self.open)
        # A branch that leaves later goes higher: no line ever crosses another one.
        order = sorted(branches, key=lambda b: ids.index(b["from"]))
        rows = sorted(branches, key=lambda b: -ids.index(b["from"]))
        cells, cards, lines = [], [], []

        def put(step, row, col, no, cond=""):
            state, blocks = self.card(step, no, where, numbers, cond)
            cards.append({"line": row - 1, "col": col, "no": no, "state": state, "blocks": blocks})
            cells.append(f'<div class="cell{" in" if col > 1 else ""}" style="grid-row:{row};grid-column:{col}">'
                         f"{self.html(state, blocks)}</div>")

        def line(row, col, cls):
            cells.append(f'<div class="cell down {cls}" style="grid-row:{row};grid-column:{col}"></div>')

        for c, step in enumerate(steps, 1):
            if step.get("id") and any(b["from"] == step["id"] for b in branches):
                line(1, c, "exit")
            put(step, 1, c, f"{n}.{c}")
        for r, b in enumerate(rows, 2):
            col = ids.index(b["from"]) + 1
            line(r, col, "join" if any(x["from"] == b["from"] for x in rows[r - 1:]) else "end")
            for other in {ids.index(x["from"]) + 1 for x in rows[r - 1:]} - {col}:
                line(r, other, "")          # the line of a branch further down goes through this row
            lines.append((r - 1, col))
            letter = chr(97 + order.index(b))
            for i, step in enumerate(b["steps"], 1):
                put(step, r, col + i, f"{n}.{col}{letter}{i if len(b['steps']) > 1 else ''}", b["if"] if i == 1 else "")
        self.open[first:] = sorted(self.open[first:], key=lambda row: row[0])
        rules, points = flow.get("rules") or [], flow.get("points") or []
        for p in points:
            self.open.append((str(n), flow["name"], p["open"], p.get("answers", ""), p.get("ref", "")))
        self.layout.append({"n": n, "flow": flow, "cards": cards, "lines": lines})
        top = f"<h2>{n}. {escape(flow['name'])}</h2>"
        if flow.get("phase"):
            top += f'<span class="phase">{escape(flow["phase"])}</span>'
        if flow.get("goal"):
            top += f'<span class="goal">{escape(flow["goal"])}</span>'
        for key in ("from", "to"):
            linked = ", ".join(f'<a class="link" href="#f{self.number[i]}">{escape(x)}</a>' for i, x in self.links(key, flow))
            top += f'<span class="goal">{t[key]} {linked}</span>' if linked else ""
        under = ""
        if rules:
            under += f'<div class="rules"><h3>{t["rules"]}</h3><ul>{"".join(f"<li>{escape(x)}</li>" for x in rules)}</ul></div>'
        if points:
            items = "".join(f'<li>{escape(p["open"])}</li>' for p in points)
            under += f'<div class="red"><h3>{t["also"]}</h3><ul>{items}</ul></div>'
        width = max(c["col"] for c in cards)
        size = "1fr" if width > 4 else "320px"
        return (f'<section class="flow" id="f{n}"><div class="top">{top}</div><div class="scroll"><div class="grid" '
                f'style="grid-template-columns:repeat({width},minmax(190px,{size}))">{"".join(cells)}</div></div>'
                f'{f"<div class={chr(34)}under{chr(34)}>{under}</div>" if under else ""}</section>')

    def page(self):
        t, spec = self.t, self.spec
        flows = "".join(self.flow(f, i) for i, f in enumerate(self.flows, 1))
        for p in spec.get("points") or []:      # questions that belong to no flow
            self.open.append(("–", t["general"], p["open"], p.get("answers", ""), p.get("ref", "")))
        nav = "".join(f'<a href="#f{i}">{i}. {escape(f["name"])}</a>' for i, f in enumerate(self.flows, 1))
        states = {c["state"] for x in self.layout for c in x["cards"]}
        legend = "".join(f'<span><i class="{s}"></i>{t[s]}</span>' for s in STATES if s in states)
        if any(kind == "place" for x in self.layout for c in x["cards"] for kind, _v in c["blocks"]):
            legend += f'<span><b>A → B</b>&nbsp; {t["move"]}</span>'
        last = ""
        if self.open:
            legend += (f'<button type="button" onclick="var o=document.body.classList.toggle(\'only\');this.textContent='
                       f'o?\'{t["all"]}\':\'{t["only"]}\'">{t["only"]}</button>')
            cols = 5 if any(row[4] for row in self.open) else 4
            head = "".join(f"<th>{x}</th>" for x in t["head"][:cols])
            body = "".join("<tr>" + "".join(f"<td>{escape(x)}</td>" for x in row[:cols]) + "</tr>" for row in self.open)
            last += (f'<section class="flow"><h2>{t["points"]}</h2><div class="scroll"><table><tr>{head}</tr>{body}</table>'
                     "</div></section>")
        if spec.get("later"):
            last += (f'<section class="flow"><h2>{t["laters"]}</h2><ul>{"".join(f"<li>{escape(x)}</li>" for x in spec["later"])}'
                     "</ul></section>")
        legend += f'<button type="button" id="edit">{t["edit"]}</button>'
        drawing = json.dumps(Drawing(self).build(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        name = re.sub(r"\W+", "-", spec.get("title", t["map"])).strip("-").lower() + ".excalidraw"
        script = (f'<script type="application/json" id="drawing">{drawing}</script><script>'
                  "document.getElementById('edit').onclick=function(){var a=document.createElement('a');"
                  "a.href=URL.createObjectURL(new Blob([document.getElementById('drawing').textContent],"
                  f"{{type:'application/json'}}));a.download='{name}';document.body.appendChild(a);a.click();a.remove()}}</script>")
        title = escape(spec.get("title", t["map"]))
        sub = f'<p class="sub">{escape(spec["subtitle"])}</p>' if spec.get("subtitle") else ""
        return (f'<!DOCTYPE html>\n<html lang="{spec.get("language", "en")}"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
                f'<style>{CSS}</style></head><body><main><h1>{title}</h1>{sub}<div class="legend">{legend}</div>'
                f'{f"<nav>{nav}</nav>" if len(self.flows) > 1 else ""}{flows}{last}</main>{script}</body></html>\n')


class Drawing:
    """The same board as an Excalidraw file: each step is a group, and the arrows stay attached to the steps."""

    CARD, PITCH, GAP = 220, 264, 24
    FILL = {"decided": ("#e3f4e7", "#2e7d32"), "open": ("#fde3e3", "#c62828"), "neutral": ("#f1f2f4", "#9aa0a6"),
            "later": ("#ffffff", "#9aa0a6")}

    def __init__(self, board):
        self.board, self.items, self.rects = board, [], {}

    def add(self, kind, x, y, w, h, **more):
        n = len(self.items) + 1
        item = {"id": f"e{n}", "type": kind, "x": round(x, 1), "y": round(y, 1), "width": round(w, 1),
                "height": round(h, 1), "angle": 0, "strokeColor": "#21272b", "backgroundColor": "transparent",
                "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid", "roughness": 0, "opacity": 100,
                "groupIds": [], "frameId": None, "roundness": None, "seed": n, "version": 1, "versionNonce": n,
                "isDeleted": False, "boundElements": [], "updated": 1, "link": None, "locked": False, **more}
        self.items.append(item)
        return item

    @staticmethod
    def size(text, font):
        """Approximate width of a text in Helvetica."""
        return sum(0.3 if c in "iljtfrI.,:;'|! ()/" else 0.86 if c in "mwMW→" else 0.7 if c.isupper() else 0.56
                   for c in text) * font

    def wrap(self, text, width, font):
        lines = [""]
        for word in re.sub(r" ([?!:;»])", "\u00a0\\1", text.replace("« ", "«\u00a0")).split(" "):
            longer = f"{lines[-1]} {word}".strip()
            if lines[-1] and self.size(longer, font) > width:
                lines.append(word)
            else:
                lines[-1] = longer
        return lines

    def text(self, x, y, value, width, font=13, color="#21272b", group=()):
        """Write a wrapped text; return the height it takes."""
        lines = [line for part in value.split("\n") for line in self.wrap(part, width, font)]
        height = len(lines) * font * 1.25
        self.add("text", x, y, width, height, strokeColor=color, text="\n".join(lines), originalText=value,
                 fontSize=font, fontFamily=2, textAlign="left", verticalAlign="top", containerId=None, lineHeight=1.25,
                 autoResize=False, groupIds=list(group))
        return height

    def rect(self, x, y, w, h, state, group=()):
        fill, line = self.FILL[state]
        return self.add("rectangle", x, y, w, h, backgroundColor=fill, strokeColor=line, roundness={"type": 3},
                        strokeStyle="dashed" if state == "later" else "solid", groupIds=list(group))

    STYLE = {"cond": (13, "#21272b"), "no": (12, "#5b6166"), "label": (16, "#21272b"), "doc": (13, "#3f464b"),
             "why": (13, "#a01c1c"), "chip": (13, "#21272b"), "place": (13, "#21272b")}

    def parts(self, card):
        """(text, font size, colour) of each block of a step, from top to bottom."""
        for kind, value in card["blocks"]:
            yield ("  ·  ".join(x for x in value if x) if kind == "no" else value, *self.STYLE[kind])

    def height(self, blocks, width):
        return sum(len(self.wrap(text, width, font)) * font * 1.25 for text, font, _c in blocks)

    def arrow(self, points, start, end, dashed=False):
        x, y = points[0]
        xs, ys = [p[0] - x for p in points], [p[1] - y for p in points]
        item = self.add("arrow", x, y, max(xs) - min(xs), max(ys) - min(ys), strokeColor="#5b6166", strokeWidth=2,
                        strokeStyle="dashed" if dashed else "solid", points=[list(p) for p in zip(xs, ys)],
                        lastCommittedPoint=None, startArrowhead=None, endArrowhead="triangle", elbowed=False,
                        startBinding={"elementId": start["id"], "focus": 0, "gap": 2},
                        endBinding={"elementId": end["id"], "focus": 0, "gap": 2})
        for rect in (start, end):
            rect["boundElements"].append({"id": item["id"], "type": "arrow"})

    def band(self, y, title, draw):
        """A frame with a title; `draw` fills it and returns where it ends."""
        back = self.add("rectangle", 0, y, self.full, 10, strokeColor="#d5d8dc", roundness={"type": 3}, locked=True)
        end = draw(y + 16 + self.text(20, y + 16, title, self.full - 40, 20))
        back["height"] = round(end + 18 - y, 1)
        return end + 18 + 22

    def bullets(self, x, y, title, lines, width, color):
        h = self.text(x, y, title, width, 15, color)
        return y + h + self.text(x, y + h + 2, "\n".join(f"• {line}" for line in lines), width, 14, color) + 2

    def flow(self, lane):
        def draw(y):
            t, flow, inner = self.board.t, lane["flow"], self.CARD - 24
            links = [f"{t[k]} {', '.join(x for _i, x in self.board.links(k, flow))}" for k in ("from", "to") if flow.get(k)]
            about = "   ·   ".join(x for x in (flow.get("phase"), flow.get("goal"), *links) if x)
            top, rects = y + 16 + (self.text(20, y + 2, about, self.full - 40, 14, "#5b6166") if about else 0), {}
            for line in range(max(c["line"] for c in lane["cards"]) + 1):
                cards = [c for c in lane["cards"] if c["line"] == line]
                heights = {c["no"]: self.height(self.parts(c), inner) + 22 for c in cards}
                tall = max(heights.values())
                for c in cards:
                    x, group = 24 + (c["col"] - 1) * self.PITCH, [f"g{c['no']}"]
                    at = top + (tall - heights[c["no"]]) / 2
                    rects[line, c["col"]] = self.rect(x, at, self.CARD, heights[c["no"]], c["state"], group)
                    at += 11
                    for value, font, color in self.parts(c):
                        at += self.text(x + 12, at, value, inner, font, color, group)
                top += tall + self.GAP
            for (line, col), rect in rects.items():
                if (line, col - 1) in rects:
                    left, mid = rects[line, col - 1], rect["y"] + rect["height"] / 2
                    self.arrow([(left["x"] + self.CARD + 2, mid), (rect["x"] - 2, mid)], left, rect)
            for line, col in lane["lines"]:
                start, end = rects[0, col], rects[line, col + 1]
                x, mid = start["x"] + self.CARD / 2, end["y"] + end["height"] / 2
                self.arrow([(x, start["y"] + start["height"] + 2), (x, mid), (end["x"] - 2, mid)], start, end)
            half, end = (self.full - 72) / 2, top - self.GAP
            points = [p["open"] for p in flow.get("points") or []]
            if flow.get("rules"):
                end = self.bullets(24, top - 4, t["rules"], flow["rules"], half, "#21272b")
            if points:
                x = 48 + half if flow.get("rules") else 24
                end = max(end, self.bullets(x, top - 4, t["also"], points, half, "#a01c1c"))
            return end
        return draw

    def build(self):
        board = self.board
        self.full = 48 + max(c["col"] for x in board.layout for c in x["cards"]) * self.PITCH - (self.PITCH - self.CARD)
        y = self.text(0, 0, board.spec.get("title", board.t["map"]), 1200, 28) + 4
        if board.spec.get("subtitle"):
            y += self.text(0, y, board.spec["subtitle"], 1200, 14, "#5b6166")
        y += 18
        for lane in board.layout:
            y = self.band(y, f"{lane['n']}. {lane['flow']['name']}", self.flow(lane))
        last = [(board.t["points"], [f"{no}  {what}{f' ({who})' if who else ''}" for no, _s, what, who, _r in board.open]),
                (board.t["laters"], board.spec.get("later") or [])]
        for title, lines in last:
            if lines:
                y = self.band(y, title, lambda at, lines=lines: at + 6 + self.text(
                    24, at + 6, "\n".join(f"• {x}" for x in lines), self.full - 48, 14))
        self.items.sort(key=lambda e: not e["locked"])      # the frames stay behind a step that is moved over them
        return {"type": "excalidraw", "version": 2, "source": "build_flows.py", "elements": self.items,
                "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    board = Board(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    Path(sys.argv[2]).write_text(board.page(), encoding="utf-8")
    print(f"written {sys.argv[2]}: {len(board.flows)} flows, {len(board.open)} open points")
    print("flows: " + " · ".join(f["name"] for f in board.flows) + " — is every flow of the project here?")
    for w in board.warnings:
        print("CHECK:", w)
