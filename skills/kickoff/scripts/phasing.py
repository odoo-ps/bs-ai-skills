"""The phasing slide shown to the client: `.phasing.json` (+ the KO1 analysis) -> `PHASING_<slug>.html` + `.pdf`.

The rules the consultant asked for are enforced here, not left to the model (references/phasing.md):
phases are named "Phase 1, 2…" by position, project management has a fixed label and comes first, and the
PROVISIONAL banner is set from the open blocking points of the analysis, so a final phasing cannot hide one.
"""

import json
import re
from pathlib import Path

from common import LANGUAGES, esc

FILE = ".phasing.json"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
PALETTE = ("#714b67", "#2a9d8f", "#e9a23b", "#5b7fa6", "#c0567a", "#7a9e3b")
LATER = "#9aa3b5"
PM_SHARE = (0.10, 0.20)

LABELS = {
    "en": {"title": "Implementation plan", "golive": "Go-live", "start": "Go-live", "provisional": "PROVISIONAL",
           "waiting": "Waiting for: {topics}.", "phase": "Phase {n}", "pm": "Project management",
           "pm_does": "kick-off, documentation, follow-up",
           "pm_bar": "Kick-off, documentation and follow-up, throughout the project",
           "hours": "Hours: ~{total} h estimated for {pack} h",
           "pm_note": "Including ~{pm} h of project management ({does}).",
           "over": "About {over} h are missing: extend the pack.",
           "over_later": "About {over} h are missing: extend the pack, or postpone {later}.",
           "fits": "The plan fits in the pack.", "pack": "Pack",
           "footer": "Estimates in hours, order of magnitude · project management ~15% of the total",
           "edit": "✎ Edit", "done": "✓ Done", "pdf": "⤓ PDF",
           "hint": "To move, add or remove a phase, ask Claude in the chat."},
    "fr": {"title": "Plan de mise en place", "golive": "Démarrage le", "start": "Démarrage",
           "provisional": "PROVISOIRE",
           "waiting": "En attente : {topics}.", "phase": "Phase {n}", "pm": "Gestion de projet",
           "pm_does": "kick-off, documentation, suivi",
           "pm_bar": "Kick-off, documentation et suivi, tout au long du projet",
           "hours": "Heures : ~{total} h estimées pour {pack} h",
           "pm_note": "Dont ~{pm} h de gestion de projet ({does}).",
           "over": "Il manque environ {over} h : compléter le pack.",
           "over_later": "Il manque environ {over} h : compléter le pack, ou reporter la {later}.",
           "fits": "Le plan tient dans le pack.", "pack": "Pack",
           "footer": "Estimations en heures, ordre de grandeur · gestion de projet ~15 % du total",
           "edit": "✎ Modifier", "done": "✓ Terminer", "pdf": "⤓ PDF",
           "hint": "Pour déplacer, ajouter ou retirer une phase, demandez-le à Claude dans le chat."},
}

# Words that belong to the consultant's side, never on a slide shown to the client.
# "commercial" or "salesperson" are left out: a CRM phase may well say "sales follow-up".
INTERNAL = re.compile(r"\b(risk|risque|blocking|bloquant|upsell|dev|python|studio|module|hypothesis|hypothèse|"
                      r"todo|tbd)\b", re.I)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check(data, report):
    for key in ("client", "language", "golive", "months", "golive_at", "pack", "pm", "phases"):
        if key not in data:
            report.error(f"{FILE}: missing key '{key}'")
    if report.errors:
        return
    if data["language"] not in LANGUAGES:
        report.error(f"{FILE}: language must be one of {LANGUAGES}")
    n = len(data["months"]) if isinstance(data["months"], list) else 0
    if not n:
        report.error(f"{FILE}: months must list at least one month")
    if not _number(data["golive_at"]) or not 0 <= data["golive_at"] <= n:
        report.error(f"{FILE}: golive_at must be a month position between 0 and {n}")
    if not _number(data["pack"]) or data["pack"] <= 0:
        report.error(f"{FILE}: pack must be the hours sold")
    if not isinstance(data["phases"], list) or not data["phases"]:
        report.error(f"{FILE}: phases must be a non-empty list")
        return
    work = 0
    for i, phase in enumerate(data["phases"], 1):
        if not isinstance(phase, dict):
            report.error(f"{FILE}: phase {i} must be an object")
            continue
        if "name" in phase:
            report.error(f"{FILE}: phase {i} has a 'name': phases are named Phase 1, 2… by the renderer")
        missing = [key for key in ("apps", "does", "hours", "start", "end") if key not in phase]
        if missing:
            report.error(f"{FILE}: phase {i} has no {', '.join(missing)}")
            continue
        if not _number(phase["hours"]) or phase["hours"] <= 0:
            report.error(f"{FILE}: phase {i}: hours must be a positive number")
        else:
            work += phase["hours"]
        if not (_number(phase["start"]) and _number(phase["end"])) or not 0 <= phase["start"] < phase["end"] <= n:
            report.error(f"{FILE}: phase {i}: need 0 <= start < end <= {n}")
        for key in ("apps", "does"):
            hit = INTERNAL.search(phase[key])
            if hit:
                report.error(f"{FILE}: phase {i}: '{hit.group(0)}' is internal, the client sees this slide")
    pm = data["pm"].get("hours") if isinstance(data["pm"], dict) else None
    if not _number(pm) or pm <= 0:
        report.error(f"{FILE}: pm.hours (project management) is required")
    elif work:
        share = pm / (pm + work)
        if not PM_SHARE[0] <= share <= PM_SHARE[1]:
            report.warn(f"project management is {share:.0%} of the total, usually about 15%")


def provisional(data, analysis):
    """The banner text: set when the analysis still has blocking points, whatever the JSON says."""
    blocking = (analysis or {}).get("blocking", [])
    if not blocking:
        return ""
    # A blocking item without a topic (the analysis checker asks for one) still shows, cut to a few words.
    topics = ", ".join(item.get("topic") or " ".join(str(item.get("text", "?")).replace("*", "").split()[:4])
                       for item in blocking)
    return LABELS[data["language"]]["waiting"].format(topics=topics)


def payload(data, analysis):
    """What the slide script needs: names, colours and labels are decided here, never by the model."""
    lab = LABELS[data["language"]]
    palette = iter(PALETTE * 3)
    phases = []
    for n, phase in enumerate(data["phases"], 1):
        phases.append({**phase, "name": lab["phase"].format(n=n),
                       "color": LATER if phase.get("later") else next(palette)})
    return {"client": data["client"], "golive": data["golive"], "months": data["months"],
            "golive_at": data["golive_at"], "pack": data["pack"], "pm": {"hours": data["pm"]["hours"]},
            "phases": phases, "provisional": provisional(data, analysis), "labels": lab}


def render(data, analysis):
    lab = LABELS[data["language"]]
    css = (ASSETS / "phasing.css").read_text(encoding="utf-8")
    js = (ASSETS / "phasing.js").read_text(encoding="utf-8")
    blob = json.dumps(payload(data, analysis), ensure_ascii=False).replace("</", "<\\/")
    return (f"<!doctype html>\n<html lang=\"{data['language']}\"><head><meta charset=\"utf-8\">"
            f"<title>{esc(lab['title'])} — {esc(data['client'])}</title><style>{css}</style></head><body>"
            f"<div class=\"tools\"><span class=\"hint\">{esc(lab['hint'])}</span>"
            f"<button id=\"edit\" onclick=\"toggleEdit()\">{lab['edit']}</button>"
            f"<button onclick=\"window.print()\">{lab['pdf']}</button></div>"
            f"<div class=\"slide\" id=\"slide\"></div>"
            f"<script id=\"data\" type=\"application/json\">{blob}</script><script>{js}</script></body></html>\n")
