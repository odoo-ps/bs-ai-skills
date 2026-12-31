#!/usr/bin/env python3
"""Build the project roadmap (phasing, hours, planning) as one HTML page from a JSON phasing.

Usage:
    build_roadmap.py PHASING.json roadmap.html

See references/roadmap.md for the JSON. The page needs no internet and no other file; it prints on one landscape
page. Standard library only.
"""
import json
import sys
from datetime import date, timedelta
from html import escape
from pathlib import Path

PALETTE = ["#714B67", "#017E84", "#D98A1E", "#2F7FB8", "#C8504F", "#5E7D2B", "#8A6BBE"]
T = {
    "en": {"phase": "Phase", "golive": "Go-live", "provisional": "Provisional", "until": "To be confirmed first:",
           "out": "Not included", "total": "Total", "proposal": "Dates and hours are a proposal.",
           "months": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec"},
    "fr": {"phase": "Phase", "golive": "Mise en service", "provisional": "Provisoire", "until": "À confirmer d'abord :",
           "out": "Non compris", "total": "Total", "proposal": "Les dates et les heures sont une proposition.",
           "months": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc."},
    "nl": {"phase": "Fase", "golive": "Livegang", "provisional": "Voorlopig", "until": "Eerst te bevestigen:",
           "out": "Niet inbegrepen", "total": "Totaal", "proposal": "Data en uren zijn een voorstel.",
           "months": "jan feb mrt apr mei jun jul aug sep okt nov dec"},
}
CSS = """
*{box-sizing:border-box}body{margin:0;background:#fff;color:#21272b;font:16px/1.45 Inter,"Segoe UI",Arial,sans-serif}
main{max-width:1320px;margin:0 auto;padding:36px 32px}h1{margin:0;font-size:32px;line-height:1.2}
.sub{color:#5b6166;margin:4px 0 24px}.warn{border:2px solid #d98a1e;background:#fff8ec;border-radius:10px;
padding:12px 18px;margin:0 0 24px}.warn b{color:#8a5200}.warn ul{margin:4px 0 0;padding-left:20px}
.scroll{overflow-x:auto}.chart{min-width:900px}.row{display:grid;grid-template-columns:330px 1fr;
border-top:1px solid #dfe2e5;break-inside:avoid}.row.head{border:0;color:#5b6166;font-size:14px}
.name{padding:14px 20px 14px 0}.name h2{margin:0;font-size:17px;display:flex;justify-content:space-between;gap:12px}
.name h2 span{font-weight:600;color:#5b6166;white-space:nowrap}.name ul{margin:4px 0 0;padding:0;list-style:none;
color:#3f464b;font-size:15px}.time{position:relative;min-height:44px}.month{position:absolute;top:0;bottom:0;
border-left:1px solid #e6e8ea}.head .month{border:0;padding:12px 0 0 6px;white-space:nowrap}
.bar{position:absolute;top:50%;height:30px;margin-top:-15px;border-radius:6px;min-width:6px}
.dates{position:absolute;top:50%;margin-top:17px;font-size:13px;color:#5b6166;white-space:nowrap}
.dates.end{transform:translateX(-100%)}
.live{position:absolute;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;background:#fff;border:3px solid #21272b;
transform:rotate(45deg)}.sum{font-weight:700;padding:14px 0;border-top:2px solid #21272b;display:flex;gap:24px;
flex-wrap:wrap}.sum span{font-weight:400;color:#5b6166}.out{margin-top:20px}.out h2{font-size:17px;margin:0 0 4px}
.out ul{margin:0;padding-left:20px}.key{display:inline-block;width:12px;height:12px;border:3px solid #21272b;
transform:rotate(45deg);margin:0 8px 0 2px}
@media print{@page{size:A4 landscape;margin:10mm}main{padding:0;max-width:none}.scroll{overflow:visible}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def day(value, where):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        sys.exit(f"ERROR {where}: {value!r} is not a date like 2027-01-15")


def main(src, out):
    spec = json.loads(Path(src).read_text(encoding="utf-8"))
    t, phases = T.get(spec.get("language", "en")), spec.get("phases") or []
    if not t or not phases:
        sys.exit(f"ERROR give phases, and a language among {', '.join(T)}")
    for p in phases:
        p["s"], p["e"] = day(p.get("start"), p.get("name")), day(p.get("end"), p.get("name"))
        p["g"] = day(p["golive"], p["name"]) if p.get("golive") else None
        if p["e"] < p["s"] or p["g"] and p["g"] < p["s"]:
            sys.exit(f"ERROR {p['name']}: it ends or goes live before it starts")
    first = min(p["s"] for p in phases).replace(day=1)
    last = max(max(p["e"], p["g"] or p["e"]) for p in phases)
    end = (last.replace(day=1) + timedelta(days=32)).replace(day=1)
    span = (end - first).days

    def x(d):
        return round((d - first).days / span * 100, 2)

    def short(d):
        return f"{d.day:02}/{d.month:02}"

    months, m = [], first
    while m < end:
        months.append(m)
        m = (m + timedelta(days=32)).replace(day=1)
    step = 1 if len(months) <= 12 else 3
    lines = "".join(f'<div class="month" style="left:{x(m)}%"></div>' for m in months)
    names = t["months"].split()
    heads = "".join(f'<div class="month" style="left:{x(m)}%">{names[m.month - 1]}'
                    f'{" " + str(m.year) if i == 0 or m.month == 1 else ""}</div>'
                    for i, m in enumerate(months) if i % step == 0)
    rows = []
    for i, p in enumerate(phases):
        flows = p.get("flows") or []
        left, right = x(p["s"]), x(p["e"] + timedelta(days=1))
        label = f"{short(p['s'])} – {short(p['e'])}"
        if p["g"]:
            label += f" · {t['golive']} {short(p['g'])}"
        side = f'class="dates end" style="left:{right}%"' if left > 60 else f'class="dates" style="left:{left}%"'
        live = f'<div class="live" style="left:{x(p["g"])}%"></div>' if p["g"] else ""
        rows.append(
            f'<div class="row"><div class="name"><h2>{escape(p["name"])}<span>{escape(str(p.get("hours", "")))}</span>'
            f'</h2><ul>{"".join(f"<li>{escape(f)}</li>" for f in flows)}</ul></div>'
            f'<div class="time" style="min-height:92px">{lines}<div class="bar" style="left:{left}%;'
            f'width:{round(right - left, 2)}%;background:{PALETTE[i % len(PALETTE)]}"></div>{live}'
            f'<div {side}>{label}</div></div></div>')
    items = spec.get("provisional") or []
    warn = (f'<div class="warn"><b>{t["provisional"]}.</b> {t["until"]}<ul>'
            f'{"".join(f"<li>{escape(b)}</li>" for b in items)}</ul></div>') if items else ""
    outs = spec.get("out_of_scope") or []
    excluded = (f'<div class="out"><h2>{t["out"]}</h2><ul>{"".join(f"<li>{escape(o)}</li>" for o in outs)}</ul></div>'
                if outs else "")
    total = f'{t["total"]}: {escape(str(spec["total"]))}' if spec.get("total") else ""
    page = f"""<!DOCTYPE html>
<html lang="{spec.get('language', 'en')}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(spec.get('title', 'Roadmap'))}</title>
<style>{CSS}</style></head><body><main>
<h1>{escape(spec.get('title', 'Project roadmap'))}</h1><p class="sub">{escape(spec.get('subtitle', ''))}</p>{warn}
<div class="scroll"><div class="chart"><div class="row head"><div></div><div class="time">{heads}</div></div>
{"".join(rows)}</div></div>
<div class="sum">{total}<span><i class="key"></i>{t['golive']}</span><span>{t['proposal']}</span></div>{excluded}
</main></body></html>
"""
    Path(out).write_text(page, encoding="utf-8")
    print(f"written {out} ({len(phases)} phases, {first} -> {last}{', PROVISIONAL' if items else ''})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
