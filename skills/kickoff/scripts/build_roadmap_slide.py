#!/usr/bin/env python3
"""Build a one-slide project roadmap (Gantt) as a .pptx from a JSON phasing.

Usage:
    build_roadmap_slide.py PHASING.json OUTPUT.pptx

JSON:
    {
      "title": "Project roadmap",
      "subtitle": "phasing, budget, planning",          optional
      "date_format": "%d/%m",                           optional, strftime format of the date ticks
      "phases": [
        {"name": "Phase 1", "hours": "35h", "start": "2027-01-15", "end": "2027-02-02",
         "label": "From quote to sale", "color": "#2BB3A3"}   label and color optional
      ]
    }

Needs python-pptx (pip install python-pptx).
"""
import json
import sys
from datetime import date

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

PALETTE = ["#6C63FF", "#2BB3A3", "#F5A623", "#3FA9F5", "#F2545B", "#8E6C8A", "#7CB518"]
INK = RGBColor(0x2B, 0x2B, 0x2B)
GREY = RGBColor(0x8A, 0x8A, 0x8A)
ACCENT = RGBColor(0x3F, 0xA9, 0xF5)


def rgb(hex_):
    h = hex_.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def text(slide, x, y, w, h, value, size, bold=False, italic=False, color=INK,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, line in enumerate(str(value).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return box


def main(src, out):
    spec = json.load(open(src, encoding="utf-8"))
    phases = spec["phases"]
    if not phases:
        sys.exit("no phases")
    for p in phases:
        p["_s"] = date.fromisoformat(p["start"])
        p["_e"] = date.fromisoformat(p["end"])
        if p["_e"] < p["_s"]:
            sys.exit(f"{p['name']}: end before start")
    fmt = spec.get("date_format", "%d/%m")

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # title
    title = spec.get("title", "Project roadmap")
    tb = text(slide, Inches(0.6), Inches(0.35), Inches(12), Inches(0.8), "", 30)
    p = tb.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(32)
    r.font.color.rgb = INK
    if spec.get("subtitle"):
        r2 = p.add_run()
        r2.text = f"  ({spec['subtitle']})"
        r2.font.size = Pt(20)
        r2.font.color.rgb = GREY
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.12), Inches(1.6), Inches(0.07))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    # geometry
    left_col = Inches(0.6)
    chart_x0, chart_x1 = Inches(2.6), Inches(12.6)
    ticks_y = Inches(1.55)
    top = Inches(2.05)
    bottom = Inches(6.3)
    row_h = min(Inches(1.0), Emu(int((bottom - top) / len(phases))))
    d0 = min(p["_s"] for p in phases)
    d1 = max(p["_e"] for p in phases)
    span = max((d1 - d0).days, 1)

    def x_of(d):
        return Emu(int(chart_x0 + (chart_x1 - chart_x0) * (d - d0).days / span))

    # milestone ticks: every distinct start/end date
    marks = sorted({p["_s"] for p in phases} | {p["_e"] for p in phases})
    rows_bottom = Emu(top + row_h * len(phases))
    for d in marks:
        x = x_of(d)
        text(slide, Emu(x - Inches(0.5)), ticks_y, Inches(1.0), Inches(0.3), d.strftime(fmt), 11,
             bold=True, align=PP_ALIGN.CENTER)
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, Emu(ticks_y + Inches(0.32)), x, rows_bottom)
        ln.line.color.rgb = RGBColor(0xB5, 0xB5, 0xB5)
        ln.line.width = Pt(0.75)
        ln.line.dash_style = MSO_LINE_DASH_STYLE.DASH

    bar_h = Inches(0.26)
    for i, ph in enumerate(phases):
        y = Emu(top + row_h * i)
        mid = Emu(y + row_h // 2)
        text(slide, left_col, Emu(mid - Inches(0.32)), Inches(1.9), Inches(0.3), ph["name"], 14, bold=True)
        text(slide, left_col, Emu(mid - Inches(0.02)), Inches(1.9), Inches(0.3), ph.get("hours", ""), 12,
             italic=True, color=GREY)
        xs, xe = x_of(ph["_s"]), x_of(ph["_e"])
        width = max(Emu(xe - xs), Inches(0.15))
        shape = slide.shapes.add_shape(MSO_SHAPE.PENTAGON, xs, Emu(mid - bar_h // 2), width, bar_h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(ph.get("color") or PALETTE[i % len(PALETTE)])
        shape.line.fill.background()
        label = ph.get("label", "")
        if label:
            lines = label.count("\n") + 1
            lw = Inches(2.6)
            lx = Emu(max(chart_x0, min(xs + width // 2 - lw // 2, chart_x1 - lw)))
            if lines == 1:   # above the bar
                text(slide, lx, Emu(mid - bar_h // 2 - Inches(0.42)), lw, Inches(0.38), label, 11,
                     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
            else:            # several lines: below the bar
                text(slide, lx, Emu(mid + bar_h // 2 + Inches(0.06)), lw, Inches(0.2 * lines), label, 10,
                     align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)

    prs.save(out)
    print(f"written {out} ({len(phases)} phases, {d0} -> {d1})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
