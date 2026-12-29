"""The kick-off question guide: `.kickoff.json` -> `KICKOFF_<slug>.html` (references/page.md)."""

import difflib
import re

from common import LANGUAGES, copy_page, esc, norm

FILE = ".kickoff.json"

LABELS = {
    "en": {"context": "What we already know (not asked again)", "goal": "Goal", "planning": "Planning",
           "plan_rows": ["Phases", "Needs", "Hours", "Deadlines"]},
    "fr": {"context": "Ce qu'on sait déjà (pas à redemander)", "goal": "Objectif", "planning": "Planning",
           "plan_rows": ["Phases", "Besoins", "Heures", "Délais"]},
}

# Odoo vocabulary the client would not use; the consultant asks in everyday words. Words that are also everyday
# French ("route", "journal") are left out on purpose.
JARGON = re.compile(
    r"\b(bill of materials|bom|manufacturing order|work ?order|work ?center|picking|pricelist|price list|"
    r"reordering rule|replenishment rule|operation type|valuation|chart of accounts|module|studio|"
    r"nomenclature|ordre de fabrication|ordre de travail|poste de travail|liste de prix|règle de réapprovisionnement|"
    r"type d'opération|valorisation|plan comptable|lot tracking|suivi par lot|uom|unit of measure)\b", re.I)

# Asked at every kick-off (references/sections/company.md).
DOMAIN = re.compile(r"\balias domaine?\b", re.I)
DOMAIN_QUESTION = {"en": "Alias domain: Odoo or private?", "fr": "Alias domaine : Odoo ou privé ?"}

CSS = """
#doc .goal { color: #777; font-style: italic; margin-bottom: 6px; }
#doc .ans { color: #aaa; min-height: 1.5em; }
"""


def question_keys(data):
    """Stable key of every question, `<section>.<question>` from 1, as the KO1 analysis refers to them."""
    return [f"{s}.{q}" for s, section in enumerate(data.get("sections", []), 1)
            for q, _ in enumerate(section.get("questions", []), 1)]


def domain_key(data):
    """Key of the alias domain question, None when the guide has none (guides from before it was added)."""
    texts = [q for section in data.get("sections", []) for q in section.get("questions", [])]
    return next((key for key, q in zip(question_keys(data), texts) if DOMAIN.search(q)), None)


def add_domain_question(data):
    """Put the alias domain question at the end of the first section when it was forgotten; True when added."""
    if domain_key(data):
        return False
    data["sections"][0]["questions"].append(DOMAIN_QUESTION[data["language"]])
    return True


def check(data, report):
    for key in ("client", "language", "sections"):
        if key not in data:
            report.error(f"{FILE}: missing key '{key}'")
    if report.errors:
        return
    if data["language"] not in LANGUAGES:
        report.error(f"{FILE}: language must be one of {LANGUAGES}")
    if not isinstance(data["sections"], list) or not data["sections"]:
        report.error(f"{FILE}: sections must be a non-empty list")
        return
    seen = {}
    for i, section in enumerate(data["sections"], 1):
        if not isinstance(section, dict):
            report.error(f"section {i}: must be an object with title, goal and questions")
            continue
        title = section.get("title") or f"section {i}"
        if not section.get("title"):
            report.error(f"section {i}: no title")
        if not section.get("goal"):
            report.error(f"{title}: no goal")
        questions = section.get("questions") or []
        if not questions:
            report.error(f"{title}: no question")
        for q in questions:
            key = norm(q)
            if key in seen:
                report.error(f"asked twice ({seen[key]} and {title}): {q[:80]}")
            else:
                close = next((where for other, where in seen.items()
                              if difflib.SequenceMatcher(None, key, other).ratio() > 0.85), None)
                if close:
                    report.warn(f"looks like a question of {close}: {q[:80]}")
                seen[key] = title
            hit = JARGON.search(q)
            if hit:
                report.error(f"Odoo vocabulary '{hit.group(0)}', say it as the client would: {q[:80]}")
            if len(q) > 160:
                report.warn(f"long question, cut it: {q[:60]}…")
    for line in data.get("context", []):
        if norm(line) in seen:
            report.error(f"context line asked again as a question: {line[:80]}")


def render(data):
    lab = LABELS[data["language"]]
    sep = " : " if data["language"] == "fr" else ": "
    out = [f"<h1>KICK OFF 1 — {esc(data['client'])}</h1>"]
    if data.get("header"):
        out.append(f"<p>{esc(data['header'])}</p>")
    for i, section in enumerate(data["sections"], 1):
        goal = f"{lab['goal']}{sep}{esc(section['goal'])}"
        out.append(f"<h2>{i}. {esc(section['title'])}</h2><p class=\"goal\">{goal}</p>")
        out += [f"<h4>{esc(q)}</h4><p class=\"ans\">→</p>" for q in section["questions"]]
    rows = "".join(f"<h4>{row}</h4><p class=\"ans\">→</p>" for row in lab["plan_rows"])
    out.append(f"<h2>{lab['planning']}</h2>{rows}")
    # what is known goes last: the top of the page is only what is still to ask
    if data.get("context"):
        out.append(f"<h2>{lab['context']}</h2><ul>" + "".join(f"<li>{esc(c)}</li>" for c in data["context"]) + "</ul>")
    return copy_page(data["language"], f"KICKOFF — {data['client']}", "".join(out), CSS)
