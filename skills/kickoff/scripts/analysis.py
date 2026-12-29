"""The KO1 analysis: `.ko1.json` (+ the guide) -> `KO1_<slug>.html` (references/analysis.md).

Coverage is computed from the status of every guide question, never declared, and the phasing may only be final
when no blocking point is left (`ready`).
"""

from common import LANGUAGES, copy_page, esc, rich
from guide import DOMAIN_QUESTION, domain_key, question_keys

FILE = ".ko1.json"
STATUSES = ("answered", "missing", "skipped")

LABELS = {
    "en": {"title": "KO1 analysis", "status": "{done} of {total} questions covered · {blocking} blocking",
           "ready": "Nothing is blocking: the phasing can be final.",
           "not_ready": "Complete the blocking points (or set them aside) and the phasing comes out by itself.",
           "blocking": "Blocking: to get before the phasing", "missing": "Missing, not blocking",
           "touchy": "Tricky to set up", "documents": "Documents to prepare (client)"},
    "fr": {"title": "Analyse du KO1", "status": "{done} questions couvertes sur {total} · {blocking} bloquant(s)",
           "ready": "Plus rien de bloquant : le phasing peut être final.",
           "not_ready": "Complétez les points bloquants (ou écartez-les) et le phasing sortira tout seul.",
           "blocking": "Bloquant : à obtenir avant le phasing", "missing": "Manquant, mais pas bloquant",
           "touchy": "Points délicats à la mise en place", "documents": "Documents à préparer (client)"},
}

CSS = """
#doc .status { border-radius: 6px; padding: 8px 12px; margin: 10px 0 4px; }
#doc .status.open { background: #fdf1f1; border: 1px solid #e6a3a3; }
#doc .status.ready { background: #effaf3; border: 1px solid #9fd6b3; }
#doc h2.blocking { color: #c62828; } #doc h2.missing { color: #b26a00; } #doc h2.docs { color: #2a6f97; }
#doc .who { color: #777; }
"""


def coverage(analysis, guide):
    """(covered, total): a question is covered when it is answered or set aside by the consultant."""
    answers = analysis.get("answers", {})
    keys = question_keys(guide)
    return sum(answers.get(k) in ("answered", "skipped") for k in keys), len(keys)


def domain_reminder(analysis, guide):
    """The alias domain question as a missing point while it has no answer; a reminder, never blocking."""
    key = domain_key(guide)
    if key and analysis.get("answers", {}).get(key) in ("answered", "skipped"):
        return []
    listed = any(key and item.get("q") == key for group in ("blocking", "missing") for item in analysis.get(group, []))
    return [] if listed else [{"text": DOMAIN_QUESTION[analysis["language"]]}]


def ready(analysis):
    return not analysis.get("blocking")


def check(analysis, guide, report):
    if analysis.get("language") not in LANGUAGES:
        report.error(f"{FILE}: language must be one of {LANGUAGES}")
    keys = question_keys(guide)
    answers = analysis.get("answers", {})
    if not isinstance(answers, dict):
        report.error(f"{FILE}: answers must map each question key to its status")
        return
    for group in ("blocking", "missing", "touchy", "documents"):
        value = analysis.get(group, [])
        if not isinstance(value, list) or (group in ("blocking", "missing")
                                           and not all(isinstance(item, dict) for item in value)):
            report.error(f"{FILE}: '{group}' has the wrong shape (see references/analysis.md)")
    if report.errors:
        return
    for key in keys:
        if answers.get(key) not in STATUSES:
            report.error(f"{FILE}: question {key} needs a status ({', '.join(STATUSES)})")
    for key in answers:
        if key not in keys:
            report.error(f"{FILE}: question {key} is not in the guide")
    for group in ("blocking", "missing"):
        for item in analysis.get(group, []):
            if not item.get("text"):
                report.error(f"{FILE}: a {group} item has no text")
            if not item.get("who"):
                report.warn(f"{FILE}: say who answers: {item.get('text', '')[:60]}")
            if item.get("q") and item["q"] not in keys:
                report.error(f"{FILE}: {group} item refers to unknown question {item['q']}")
    for item in analysis.get("blocking", []):
        if not item.get("topic"):
            report.error(f"{FILE}: a blocking item needs a short 'topic' (shown on a provisional phasing)")
    referred = {item.get("q") for group in ("blocking", "missing") for item in analysis.get(group, [])}
    for key in keys:
        if answers.get(key) == "missing" and key not in referred:
            report.warn(f"question {key} is missing but listed nowhere: blocking, missing, or skipped?")
    if not analysis.get("documents"):
        report.warn(f"{FILE}: no document to prepare")


def _items(items):
    lines = []
    for item in items:
        who = f" <span class=\"who\">→ {esc(item['who'])}</span>" if item.get("who") else ""
        lines.append(f"<li>{rich(item['text'])}{who}</li>")
    return "<ul>" + "".join(lines) + "</ul>"


def _bullets(texts):
    return "<ul>" + "".join(f"<li>{rich(text)}</li>" for text in texts) + "</ul>"


def render(analysis, guide):
    lang = analysis["language"]
    lab = LABELS[lang]
    done, total = coverage(analysis, guide)
    blocking = analysis.get("blocking", [])
    state = "ready" if ready(analysis) else "open"
    status = lab["status"].format(done=done, total=total, blocking=len(blocking))
    advice = lab["ready"] if state == "ready" else lab["not_ready"]
    out = [f"<h1>{lab['title']} — {esc(guide['client'])}</h1>",
           f"<p class=\"status {state}\"><b>{status}</b><br>{advice}</p>"]
    if blocking:
        out.append(f"<h2 class=\"blocking\">{lab['blocking']}</h2>{_items(blocking)}")
    missing = analysis.get("missing", []) + domain_reminder(analysis, guide)
    if missing:
        out.append(f"<h2 class=\"missing\">{lab['missing']}</h2>{_items(missing)}")
    if analysis.get("touchy"):
        out.append(f"<h2>{lab['touchy']}</h2>" + _bullets(analysis["touchy"]))
    if analysis.get("documents"):
        out.append(f"<h2 class=\"docs\">{lab['documents']}</h2>" + _bullets(analysis["documents"]))
    return copy_page(lang, f"KO1 — {guide['client']}", "".join(out), CSS)
