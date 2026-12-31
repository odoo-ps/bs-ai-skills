#!/usr/bin/env python3
"""The kick-off questionnaire: one Excel file, from the questions to the answers.

Usage:
    questionnaire.py build  QUESTIONS.json kickoff-questionnaire.xlsx     before the kick-off
    questionnaire.py update ANSWERS.json   kickoff-questionnaire.xlsx     after it, and after every new answer
    questionnaire.py status kickoff-questionnaire.xlsx                    what is still open

`update` completes the same file in place. It never erases what somebody typed: a new answer is added under the old
one. See references/questionnaire.md for the JSON. Needs openpyxl (pip install openpyxl).
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

COLUMNS = ["no", "section", "question", "known", "blocking", "status", "answer", "info", "who", "due", "source"]
WIDTHS = [7, 22, 52, 34, 11, 13, 52, 40, 18, 13, 20]
FOLLOW = ["type", "text", "way_out", "who", "due", "state"]
FOLLOW_WIDTHS = [18, 60, 52, 20, 13, 14]
STATUS = ["to_ask", "answered", "partial", "missing", "skipped"]
TYPES = ["tricky", "document", "scope"]
COLORS = {"to_ask": "FFFFFF", "answered": "D5F0DC", "partial": "FDEBC8", "missing": "FAD4D4", "skipped": "E6E6E6"}
T = {
    "en": {"title": "Kick-off questionnaire", "overview": "Overview", "questions": "Questions", "follow": "Follow-up",
           "head": ["No.", "Section", "Question", "What we already know", "Blocks the phasing", "Status", "Answer",
                    "More information", "Who answers", "By when", "Source"],
           "status": ["To ask", "Answered", "Partial", "Missing", "Skipped"],
           "fhead": ["Type", "Point or document", "Way out, or what we need exactly", "Who", "By when", "State"],
           "types": ["Tricky point", "Document to send", "Scope"], "open": "Open", "done": "Done",
           "total": "Questions", "blocking": "Blocking and still open", "facts": "What we know", "src": "Source",
           "client": "Client", "yes": "Yes"},
    "fr": {"title": "Questionnaire de kick-off", "overview": "Synthèse", "questions": "Questions", "follow": "Suivi",
           "head": ["N°", "Section", "Question", "Ce qu'on sait déjà", "Bloque le phasing", "Statut", "Réponse",
                    "Informations en plus", "Qui répond", "Pour quand", "Source"],
           "status": ["À poser", "Répondu", "Partiel", "Manquant", "Écarté"],
           "fhead": ["Type", "Point ou document", "Solution, ou ce qu'il nous faut exactement", "Qui", "Pour quand",
                     "État"],
           "types": ["Point délicat", "Document à envoyer", "Périmètre"], "open": "Ouvert", "done": "Fait",
           "total": "Questions", "blocking": "Bloquant et encore ouvert", "facts": "Ce qu'on sait", "src": "Source",
           "client": "Client", "yes": "Oui"},
    "nl": {"title": "Kick-off vragenlijst", "overview": "Overzicht", "questions": "Vragen", "follow": "Opvolging",
           "head": ["Nr.", "Onderdeel", "Vraag", "Wat we al weten", "Blokkeert de fasering", "Status", "Antwoord",
                    "Extra informatie", "Wie antwoordt", "Tegen wanneer", "Bron"],
           "status": ["Te vragen", "Beantwoord", "Gedeeltelijk", "Ontbreekt", "Overgeslagen"],
           "fhead": ["Type", "Punt of document", "Oplossing, of wat we precies nodig hebben", "Wie", "Tegen wanneer",
                     "Stand"],
           "types": ["Aandachtspunt", "Te bezorgen document", "Scope"], "open": "Open", "done": "Klaar",
           "total": "Vragen", "blocking": "Blokkerend en nog open", "facts": "Wat we weten", "src": "Bron",
           "client": "Klant", "yes": "Ja"},
}
PLUM, WRAP = "714B67", Alignment(wrap_text=True, vertical="top")
LINE = Border(*[Side(style="thin", color="D9D9D9")] * 4)
LAST = 1000     # rows covered by the lists, colours and counts, so that added rows are included


def text(value):
    """A cell text; a leading space keeps Excel from reading it as a formula."""
    value = "" if value is None else str(value).strip()
    return " " + value if value.startswith("=") else value


def header(ws, row, labels, widths=None):
    for c, label in enumerate(labels, 1):
        cell = ws.cell(row, c, label)
        cell.font, cell.fill = Font(name="Calibri", bold=True, color="FFFFFF"), PatternFill("solid", fgColor=PLUM)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        if widths:
            ws.column_dimensions[get_column_letter(c)].width = widths[c - 1]


def put(ws, row, values):
    for c, value in enumerate(values, 1):
        cell = ws.cell(row, c, text(value))
        cell.alignment, cell.border = WRAP, LINE


def last_row(ws):
    row = ws.max_row
    while row > 1 and all(ws.cell(row, c).value in (None, "") for c in (1, 2, 3)):
        row -= 1
    return row


def build(spec, out):
    if Path(out).exists():
        sys.exit(f"ERROR {out} exists and may hold answers: use update, or another file name")
    lang = spec.get("language", "en")
    if lang not in T:
        sys.exit(f"ERROR language must be one of {', '.join(T)}")
    t, sections = T[lang], spec.get("sections") or []
    if not sections or not all(s.get("title") and s.get("questions") for s in sections):
        sys.exit("ERROR each section needs a title and questions")
    wb = Workbook()
    ov, qs, fu = wb.active, wb.create_sheet(t["questions"]), wb.create_sheet(t["follow"])
    ov.title = t["overview"]
    header(qs, 1, t["head"], WIDTHS)
    header(fu, 1, t["fhead"], FOLLOW_WIDTHS)
    row = 1
    for i, sec in enumerate(sections, 1):
        for j, q in enumerate(sec["questions"], 1):
            q = {"question": q} if isinstance(q, str) else q
            if not q.get("question"):
                sys.exit(f"ERROR {i}.{j}: empty question")
            row += 1
            put(qs, row, [f"{i}.{j}", f"{i}. {sec['title']}", q["question"], q.get("known"),
                          t["yes"] if q.get("blocking") else "", t["status"][0], "", "", q.get("who"), "", ""])
            if j == 1:
                for c in range(1, len(COLUMNS) + 1):
                    qs.cell(row, c).border = Border(left=LINE.left, right=LINE.right, bottom=LINE.bottom,
                                                    top=Side(style="medium", color=PLUM))
    lists(qs, "F", t["status"])
    lists(qs, "E", [t["yes"]])
    lists(fu, "F", [t["open"], t["done"]])
    for key, label in zip(STATUS[1:], t["status"][1:]):
        qs.conditional_formatting.add(f"F2:F{LAST}", FormulaRule(
            formula=[f'$F2="{label}"'], fill=PatternFill("solid", bgColor=COLORS[key], fgColor=COLORS[key])))
    qs.conditional_formatting.add(f"E2:E{LAST}", FormulaRule(formula=[f'$E2="{t["yes"]}"'],
                                                             font=Font(bold=True, color="C62828")))
    for ws, ref in ((qs, "K"), (fu, "F")):
        ws.auto_filter.ref = f"A1:{ref}{LAST}"
        ws.freeze_panes = "D2" if ws is qs else "A2"
        ws.page_setup.orientation, ws.page_setup.fitToHeight = "landscape", 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "1:1"
    overview(ov, spec, t, [f"{i}. {s['title']}" for i, s in enumerate(sections, 1)])
    for item in spec.get("follow_up") or []:
        follow(fu, item, t)
    wb.properties.keywords = f"kickoff:{lang}"
    wb.save(out)
    print(f"written {out}: {row - 1} questions, {len(sections)} sections")


def lists(ws, col, values):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}2:{col}{LAST}")


def overview(ws, spec, t, titles):
    for col, width in zip("ABCDEFGH", (34, 14, 14, 14, 14, 14, 14, 24)):
        ws.column_dimensions[col].width = width
    ws["A1"] = f"{t['title']} — {spec.get('client', '')}"
    ws["A1"].font = Font(name="Calibri", bold=True, size=16, color=PLUM)
    ws["A2"] = "🔒 Client data used — use to be covered by the project's GDPR agreement"
    header(ws, 4, [t["head"][1], t["total"], *t["status"], t["blocking"]])
    ref, open_ = f"'{t['questions']}'!", [t["status"][i] for i in (0, 2, 3)]
    for r, title in enumerate([*titles, None], 5):
        put(ws, r, [title or "Total"])
        mine = f"{ref}$B$2:$B${LAST},$A{r}," if title else ""
        ws.cell(r, 2, f"=COUNTIF({ref}$B$2:$B${LAST},$A{r})" if title else f"=SUM(B5:B{r - 1})")
        for c, label in enumerate(t["status"], 3):
            ws.cell(r, c, f'=COUNTIFS({mine}{ref}$F$2:$F${LAST},"{label}")')
        ws.cell(r, 8, "=" + "+".join(f'COUNTIFS({mine}{ref}$E$2:$E${LAST},"{t["yes"]}",{ref}$F$2:$F${LAST},"{s}")'
                                     for s in open_))
        for c in range(1, 9):
            ws.cell(r, c).border = LINE
            if not title:
                ws.cell(r, c).font = Font(name="Calibri", bold=True)
    r += 2
    header(ws, r, [t["facts"], "", "", "", "", "", "", t["src"]])
    ws.merge_cells(start_row=r, end_row=r, start_column=1, end_column=7)
    for fact in spec.get("facts") or []:
        r += 1
        fact = {"text": fact} if isinstance(fact, str) else fact
        add_fact(ws, r, fact)
    ws.page_setup.orientation, ws.page_setup.fitToHeight = "landscape", 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def add_fact(ws, r, fact):
    ws.cell(r, 1, text(fact["text"]))
    ws.cell(r, 8, text(fact.get("source")))
    ws.merge_cells(start_row=r, end_row=r, start_column=1, end_column=7)
    ws.row_dimensions[r].height = 15 * (1 + len(fact["text"]) // 105)
    for c in (1, 8):
        ws.cell(r, c).alignment = WRAP


def follow(ws, item, t):
    """Add a follow-up line, or complete the one with the same text."""
    if item.get("type") not in TYPES or not item.get("text"):
        sys.exit(f"ERROR follow_up needs a text and a type among {', '.join(TYPES)}: {item}")
    state = t["done"] if item.get("done") else t["open"]
    values = [t["types"][TYPES.index(item["type"])], item["text"], item.get("way_out"), item.get("who"),
              item.get("due"), state]
    end = last_row(ws)
    for r in range(2, end + 1):
        if str(ws.cell(r, 2).value or "").strip() == item["text"].strip():
            for c, value in enumerate(values, 1):
                if value and (c == 6 and "done" in item or not ws.cell(r, c).value):
                    ws.cell(r, c, text(value))
            return
    put(ws, end + 1, values)


def opened(path):
    wb = load_workbook(path)
    lang = (wb.properties.keywords or "").removeprefix("kickoff:")
    if lang not in T or T[lang]["questions"] not in wb.sheetnames:
        sys.exit(f"ERROR {path} was not made by this script")
    return wb, T[lang]


def join(old, new, source):
    """Keep what is there; add what is new under it."""
    old, new = str(old or "").strip(), str(new or "").strip()
    if not new or new in old:
        return old
    return f"{old}\n[{source or 'update'}] {new}" if old else new


def update(data, path):
    wb, t = opened(path)
    qs, fu, ov = wb[t["questions"]], wb[t["follow"]], wb[t["overview"]]
    col = {name: i for i, name in enumerate(COLUMNS, 1)}
    rows = {str(qs.cell(r, 1).value): r for r in range(2, last_row(qs) + 1)}
    source, answers = data.get("source", ""), dict(data.get("answers") or {})
    unknown = [n for n in answers if n not in rows]
    if unknown:
        sys.exit(f"ERROR no question {', '.join(unknown)} in the file; nothing was changed")
    added = []
    for q in data.get("new_questions") or []:
        sec = str(q.get("section", ""))
        numbers = [n for n in rows if n.split(".")[0] == sec]
        if not numbers or not q.get("question"):
            sys.exit(f"ERROR new question needs a text and the number of an existing section: {q}")
        same = [n for n in numbers if str(qs.cell(rows[n], col["question"]).value).strip() == q["question"].strip()]
        no = same[0] if same else f"{sec}.{max(int(n.split('.')[1]) for n in numbers) + 1}"
        if not same:
            rows[no] = last_row(qs) + 1
            put(qs, rows[no], [no, qs.cell(rows[numbers[0]], 2).value, q["question"], q.get("known"),
                               t["yes"] if q.get("blocking") else "", t["status"][0], "", "", q.get("who"), "", ""])
            added.append(no)
        answers[no] = {k: v for k, v in q.items() if k not in ("section", "question", "blocking", "known")}
    for no, a in answers.items():
        a = {"answer": a} if isinstance(a, str) else a
        r, status = rows[no], a.get("status") or ("answered" if a.get("answer") else "missing")
        if status not in STATUS:
            sys.exit(f"ERROR {no}: status must be one of {', '.join(STATUS)}")
        if status in ("answered", "partial") and not (a.get("answer") or qs.cell(r, col["answer"]).value):
            sys.exit(f"ERROR {no}: {status} without an answer")
        qs.cell(r, col["status"], t["status"][STATUS.index(status)])
        for name in ("answer", "info"):
            qs.cell(r, col[name], text(join(qs.cell(r, col[name]).value, a.get(name), source)))
        for name in ("who", "due"):
            if a.get(name):
                qs.cell(r, col[name], text(a[name]))
        if source and (a.get("answer") or a.get("info")):
            old = str(qs.cell(r, col["source"]).value or "")
            qs.cell(r, col["source"], old if source in old else f"{old}, {source}".strip(", "))
        if "blocking" in a:
            qs.cell(r, col["blocking"], t["yes"] if a["blocking"] else "")
    if not data.get("keep_to_ask"):     # the meeting is over: a question nobody answered is missing
        for r in rows.values():
            if qs.cell(r, col["status"]).value in (t["status"][0], None, ""):
                qs.cell(r, col["status"], t["status"][STATUS.index("missing")])
    for item in data.get("follow_up") or []:
        follow(fu, item, t)
    known = {str(ov.cell(r, 1).value) for r in range(1, ov.max_row + 1)}
    for fact in data.get("facts") or []:
        fact = {"text": fact} if isinstance(fact, str) else fact
        if text(fact["text"]) not in known:
            add_fact(ov, ov.max_row + 1, {"source": source, **fact})
    wb.save(path)
    print(f"updated {path}: {len(answers)} questions" + (f", new: {', '.join(added)}" if added else ""))
    show(path)


def show(path):
    wb, t = opened(path)
    qs, fu = wb[t["questions"]], wb[t["follow"]]
    count, blocking, open_ = dict.fromkeys(t["status"], 0), [], []
    for r in range(2, last_row(qs) + 1):
        no, _s, q, _k, block, state, *_ = [qs.cell(r, c).value for c in range(1, 12)]
        state = state if state in count else t["status"][0]
        count[state] += 1
        if state in (t["status"][0], t["status"][2], t["status"][3]):
            (blocking if block else open_).append(f"  {no} [{state}] {q}")
    print(" · ".join(f"{k}: {v}" for k, v in count.items()))
    print("\n".join(["BLOCKING:", *blocking] if blocking else ["BLOCKING: none, the phasing can be final"]))
    if open_:
        print("\n".join(["OPEN, NOT BLOCKING:", *open_]))
    todo = [fu.cell(r, 2).value for r in range(2, last_row(fu) + 1) if fu.cell(r, 6).value == t["open"]]
    if todo:
        print("\n".join(["FOLLOW-UP:", *(f"  {x}" for x in todo)]))


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "status":
        return show(args[1])
    if len(args) != 3 or args[0] not in ("build", "update"):
        sys.exit(__doc__)
    data = json.loads(Path(args[1]).read_text(encoding="utf-8"))
    (build if args[0] == "build" else update)(data, args[2])


if __name__ == "__main__":
    main()
