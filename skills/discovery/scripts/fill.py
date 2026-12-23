#!/usr/bin/env python3
"""Fill the Statement of Work of the [QS] Discovery Analysis template, and nothing else.

    fill.py fill  <discovery.json> <template.xlsx> <out.xlsx>   write a new workbook from the template
    fill.py clean <in.xlsx> <out.xlsx>                          copy without the AI suggestion columns (for the client)
    fill.py check <discovery.json>                              only run the checks
    fill.py diff  <before.json> <after.json>                    what a new workshop changed, item by item (by id)

The workbook is edited at the XML level, cell by cell: charts, pivot tables, notes, formulas and the other tabs
of the template stay byte for byte as they are (a spreadsheet library would rewrite or drop them).

Written: Statement of Work rows (one per item or section), the groups in Data (A4:B39), the assumptions in
Timeline (A68:A73). Days BA / Days DEV stay empty: the consultant fills them. The AI suggestions go to separate
columns Q:S, after a blank column, titled as not counted: no formula of the workbook reads them.

discovery.json:
{
  "client": "...", "language": "fr",
  "groups": ["Données & reprise", "CRM & ventes", ...],          # order = letters A, B, C...
  "items": [
    {"section": "PRIVÉ"},                                          # a separator row
    {"id": "pesee", "phase": "Phase 1", "group": "CRM & ventes", "need": "...", "type": "STD", "priority": "Must",
     "solution": "...", "technical": "", "ri": "", "suggest_ba": 0.5, "suggest_dev": 0, "basis": "..."}
  ],
  "assumptions": ["...", "..."]                                     # at most 6
}
"id" is stable from one workshop to the next (never in the workbook): `diff` uses it to list what changed.
Standard library only.
"""
import json
import re
import sys
import zipfile
from html import escape

SOW, TIMELINE, DATA = "xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/worksheets/sheet3.xml"
STYLES, WORKBOOK = "xl/styles.xml", "xl/workbook.xml"
TYPES = ("STD", "DEV", "INTG", "DATA")
PRIORITIES = ("Must", "Nice", "Drop", "To be clarified")
PHASES = ("Phase 1", "Phase 2", "Phase 3", "Phase 4")   # Timeline!B27 only adds up Phases 1 to 4
MAX_GROUPS = 9                                            # Pricing!D9:D17 only reads Data!A4:A12
MAX_ASSUMPTIONS = 6                                       # Timeline!A68:A73
# Band styles of the template (rows 3 and 4 of the Statement of Work), column by column.
BANDS = [
    dict(A=62, B=63, C=63, D=65, E=63, F=68, G=68, H=63, I=63, J=69, K=69, L=71, M=65, N=77, O=80),
    dict(A=83, B=85, C=85, D=87, E=85, F=89, G=89, H=85, I=85, J=93, K=93, L=96, M=87, N=77, O=80),
]
# Conditional colours (fill, text): Type as in the consultants' workbooks, plus one per priority.
COLOURS = {
    "F": {"STD": ("C9DAF8", "1C4587"), "DEV": ("F9CB9C", "783F04"), "INTG": ("D9D2E9", "20124D"),
          "DATA": ("B6D7A8", "274E13")},
    "G": {"Must": ("D9EAD3", "274E13"), "Nice": ("FFF2CC", "7F6000"), "Drop": ("EFEFEF", "7F7F7F"),
          "To be clarified": ("F4CCCC", "990000")},
}
SUGGEST_HEADERS = ("Suggested BA (AI) - NOT COUNTED", "Suggested DEV (AI) - NOT COUNTED",
                   "Why this suggestion (AI) - copy your own figures into Days BA / Days DEV")


class FillError(Exception):
    pass


# ---------------------------------------------------------------- checks

def priced_groups(data):
    """Groups holding at least one item Pricing counts (anything but Drop), in the order of data['groups']."""
    live = {it.get("group") for it in data.get("items", []) if "section" not in it and it.get("priority") != "Drop"}
    return [g for g in data.get("groups", []) if g in live]


def ordered_groups(data):
    """Priced groups first (they must sit in Data!A4:A12, read by Pricing), then groups with only dropped items."""
    priced = priced_groups(data)
    return priced + [g for g in data.get("groups", []) if g not in priced]


def quarter(x):
    return x is None or x == "" or abs(float(x) * 4 - round(float(x) * 4)) < 1e-9


# Words that make a client believe something happens on its own (see references/writing.md, section 4).
MATCHING = re.compile(r"lettrage|rapprochement|réconciliation|reconciliation|matching", re.I)
MANUAL = re.compile(r"manuel|à la main|by hand|manually|odoo propose|valide|validates", re.I)
PROMISES = re.compile(r"temps réel|real[- ]time|en quelques secondes|plus aucune|devient complète|tout est automatique"
                      r"|fully automatic|no more errors", re.I)
FUTURE = re.compile(r"(plus tard|est possible|later|could be added)", re.I)
OUT_OF_SCOPE = re.compile(r"hors (de cette )?estimation|hors scope|not (included|in this estimate)", re.I)


def writing_warnings(where, it):
    """Readability and protection: the client reads these lines as a roadmap."""
    need, sol, out = it.get("need", ""), it.get("solution", ""), []
    if len(need.split()) > 25:
        out.append(f"{where}: need over 25 words, split it or move detail to the solution")
    if len(sol.split()) > 70:
        out.append(f"{where}: solution over 70 words, two needs or detail for the Technical Comment?")
    if re.match(r"\s*(mise en place|gestion|setup|management)\b", need, re.I):
        out.append(f"{where}: need names a module, write the client's goal (Savoir…, Voir…, Être prévenu…)")
    if it.get("priority") == "Drop":
        return out
    sentences = re.split(r"(?<=[.;:!?])\s+|\s*\+\s*|,\s*(?=[A-ZÉÀ])", sol)
    if any(MATCHING.search(x) and not MANUAL.search(x) for x in sentences):
        out.append(f"{where}: matching/reconciliation without 'manuel' or who validates: the client will think it is automatic")
    if PROMISES.search(sol):
        out.append(f"{where}: promise {PROMISES.search(sol).group(0)!r}: say what it depends on (if every move is encoded…)")
    if FUTURE.search(sol) and not OUT_OF_SCOPE.search(sol):
        out.append(f"{where}: a future possibility without 'hors de cette estimation'")
    positive = re.sub(r"(pas d'|jamais |sans |not |never |no )\w*automati\w*", "", sol, flags=re.I)
    if re.search(r"automati", positive, re.I) and it.get("type") == "STD" and "automati" not in (it.get("technical") or "").lower():
        out.append(f"{where}: 'automatique' on a STD line: check it is standard behaviour, not a click or an automation")
    return out


def check(data):
    """Errors block the writing; warnings are for the consultant's review."""
    errors, warnings = [], []
    groups = data.get("groups", [])
    if not groups:
        errors.append("no groups")
    priced = priced_groups(data)
    if len(priced) > MAX_GROUPS:
        errors.append(f"{len(priced)} groups with items to price: Pricing only adds up {MAX_GROUPS} "
                      "(Data!A4:A12); merge scopes or extend Pricing first")
    if len(groups) > 36:
        errors.append("more than 36 groups (Data!A4:A39)")
    if len(set(groups)) != len(groups):
        errors.append("a group is listed twice")
    if len(data.get("assumptions", [])) > MAX_ASSUMPTIONS:
        errors.append(f"more than {MAX_ASSUMPTIONS} assumptions (Timeline!A68:A73)")
    used = set()
    for n, it in enumerate(data.get("items", []), 1):
        if "section" in it:
            continue
        where = f"item {n} ({it.get('need', '')[:40]!r})"
        if it.get("group") not in groups:
            errors.append(f"{where}: group {it.get('group')!r} not in groups")
        used.add(it.get("group"))
        if it.get("type") not in TYPES:
            errors.append(f"{where}: type must be one of {TYPES}")
        if it.get("priority") not in PRIORITIES:
            errors.append(f"{where}: priority must be one of {PRIORITIES}")
        if it.get("priority") != "Drop" and it.get("phase") not in PHASES:
            errors.append(f"{where}: phase must be one of {PHASES} (Timeline ignores Phase 5)")
        if not it.get("need") or not it.get("solution"):
            errors.append(f"{where}: need and solution are required")
        for key in ("suggest_ba", "suggest_dev"):
            if not quarter(it.get(key)):
                errors.append(f"{where}: {key} must be a multiple of 0.25")
        if it.get("type") == "DEV" and not it.get("technical"):
            warnings.append(f"{where}: DEV without technical comment")
        if it.get("type") in ("STD", "DATA") and float(it.get("suggest_dev") or 0):
            warnings.append(f"{where}: {it['type']} with development days suggested")
        if it.get("priority") == "To be clarified":
            warnings.append(f"{where}: still to be clarified")
        if it.get("priority") == "Drop" and not it.get("solution"):
            warnings.append(f"{where}: dropped without a reason")
        warnings += writing_warnings(where, it)
    for g in groups:
        if g not in used:
            warnings.append(f"group {g!r} has no item")
    return errors, warnings


# ---------------------------------------------------------------- xml helpers

def text_cell(ref, style, value):
    if value in (None, ""):
        return f'<c r="{ref}" s="{style}"/>'
    value = escape(str(value), quote=False)
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{value}</t></is></c>'


def num_cell(ref, style, value):
    if value in (None, ""):
        return f'<c r="{ref}" s="{style}"/>'
    return f'<c r="{ref}" s="{style}"><v>{float(value):g}</v></c>'


def formula_cell(ref, style, formula, string=False):
    t = ' t="str"' if string else ""
    return f'<c r="{ref}" s="{style}"{t}><f>{escape(formula, quote=False)}</f></c>'


def add_styles(styles):
    """Append the fonts, fills and cell formats the skill needs; return their indexes."""
    def append(tag, item, xml):
        m = re.search(rf'<{tag} count="(\d+)"([^>]*)>', xml)
        count = int(m.group(1))
        xml = xml.replace(m.group(0), f'<{tag} count="{count + 1}"{m.group(2)}>', 1)
        xml = xml.replace(f"</{tag}>", f"{item}</{tag}>", 1)
        return xml, count

    styles, f_grey = append("fonts", '<font><i/><sz val="10.0"/><color rgb="FF7F7F7F"/><name val="Roboto"/></font>', styles)
    styles, f_bold = append("fonts", '<font><b/><sz val="11.0"/><color rgb="FF714B67"/><name val="Roboto"/></font>', styles)
    styles, f_head = append("fonts", '<font><b/><i/><sz val="10.0"/><color rgb="FF7F7F7F"/><name val="Roboto"/></font>', styles)
    styles, fl_grey = append("fills", '<fill><patternFill patternType="solid"><fgColor rgb="FFF2F2F2"/><bgColor rgb="FFF2F2F2"/></patternFill></fill>', styles)
    styles, fl_sect = append("fills", '<fill><patternFill patternType="solid"><fgColor rgb="FFEFE6ED"/><bgColor rgb="FFEFE6ED"/></patternFill></fill>', styles)
    xf = '<xf borderId="0" fillId="{fill}" fontId="{font}" numFmtId="0" xfId="0" applyAlignment="1" applyFill="1" applyFont="1"><alignment horizontal="left" vertical="top" wrapText="1"/></xf>'
    styles, s_suggest = append("cellXfs", xf.format(fill=fl_grey, font=f_grey), styles)
    styles, s_suggest_head = append("cellXfs", xf.format(fill=fl_grey, font=f_head), styles)
    styles, s_section = append("cellXfs", xf.format(fill=fl_sect, font=f_bold), styles)
    dxf = {}
    for col, values in COLOURS.items():
        for value, (fill, font) in values.items():
            styles, dxf[col, value] = append("dxfs", f'<dxf><font><color rgb="FF{font}"/></font><fill><patternFill '
                                             f'patternType="solid"><fgColor rgb="FF{fill}"/><bgColor rgb="FF{fill}"/>'
                                             '</patternFill></fill></dxf>', styles)
    return styles, {"suggest": s_suggest, "suggest_head": s_suggest_head, "section": s_section, "dxf": dxf}


def col_index(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n


def set_cell(xml, ref, new_cell):
    """Replace a cell of a sheet, or insert it in column order (creating its row if needed)."""
    pattern = rf'<c r="{ref}"(?: [^>]*)?(?:/>|>.*?</c>)'
    if re.search(pattern, xml, re.S):
        return re.sub(pattern, lambda m: new_cell, xml, count=1, flags=re.S)
    row = int(re.search(r"\d+", ref).group(0))
    m = re.search(rf'<row r="{row}"[^>]*?(?:/>|>(.*?)</row>)', xml, re.S)
    if m:
        body = m.group(1) or ""
        cells = re.findall(r'<c r="([A-Z]+)\d+"(?: [^>]*)?(?:/>|>.*?</c>)', body, re.S)
        spans = [c.span() for c in re.finditer(r'<c r="[A-Z]+\d+"(?: [^>]*)?(?:/>|>.*?</c>)', body, re.S)]
        pos = next((spans[i][0] for i, c in enumerate(cells) if col_index(c) > col_index(ref)), len(body))
        body = body[:pos] + new_cell + body[pos:]
        open_tag = re.match(r'<row [^>]*?(?=/?>)', m.group(0)).group(0)
        return xml[:m.start()] + f"{open_tag}>{body}</row>" + xml[m.end():]
    later = next((r for r in re.finditer(r'<row r="(\d+)"', xml) if int(r.group(1)) > row), None)
    pos = later.start() if later else xml.index("</sheetData>")
    return xml[:pos] + f'<row r="{row}">{new_cell}</row>' + xml[pos:]


def cell_style(xml, ref):
    m = re.search(rf'<c r="{ref}" s="(\d+)"', xml)
    return m.group(1) if m else "0"


# ---------------------------------------------------------------- statement of work

def sow_rows(items, st):
    rows, band = [], 0
    for i, it in enumerate(items):
        r = i + 2
        if "section" in it:
            cells = text_cell(f"A{r}", st["section"], it["section"]) + "".join(
                f'<c r="{c}{r}" s="{st["section"]}"/>' for c in "BCDEFGHIJKLMNO")
            rows.append(f'<row r="{r}">{cells}</row>')
            band = 0
            continue
        s = BANDS[band % 2]
        band += 1
        ref = f'IF(C{r}="","",VLOOKUP(C{r},Data!$A$4:$B$39,2,FALSE)&"."&TEXT(COUNTIF(C$2:C{r},C{r}),"00"))'
        cost = f'IF(J{r}*Pricing!$F$2+K{r}*Pricing!$G$2=0,"",J{r}*Pricing!$F$2+K{r}*Pricing!$G$2)'
        cells = [
            formula_cell(f"A{r}", s["A"], ref, string=True),
            text_cell(f"B{r}", s["B"], it.get("phase", "")),
            text_cell(f"C{r}", s["C"], it["group"]),
            text_cell(f"D{r}", s["D"], it.get("ri", "")),
            text_cell(f"E{r}", s["E"], it["need"]),
            text_cell(f"F{r}", s["F"], it["type"]),
            text_cell(f"G{r}", s["G"], it["priority"]),
            text_cell(f"H{r}", s["H"], it["solution"]),
            text_cell(f"I{r}", s["I"], it.get("technical", "")),
            f'<c r="J{r}" s="{s["J"]}"/>', f'<c r="K{r}" s="{s["K"]}"/>',   # the consultant's figures
            text_cell(f"L{r}", s["L"], it.get("risk", "")),
            text_cell(f"M{r}", s["M"], it.get("asis_tobe", "")),
            formula_cell(f"N{r}", s["N"], cost, string=True),
            formula_cell(f"O{r}", s["O"], f"J{r}+K{r}"),
            num_cell(f"Q{r}", st["suggest"], it.get("suggest_ba")),
            num_cell(f"R{r}", st["suggest"], it.get("suggest_dev")),
            text_cell(f"S{r}", st["suggest"], it.get("basis", "")),
        ]
        rows.append(f'<row r="{r}">{"".join(cells)}</row>')
    return rows


def write_sow(xml, items, st):
    header = re.search(r'<row r="1"[^>]*>.*?</row>', xml, re.S).group(0)
    header = header.replace("</row>", "".join(
        text_cell(f"{c}1", st["suggest_head"], h) for c, h in zip("QRS", SUGGEST_HEADERS)) + "</row>")
    rows = sow_rows(items, st)
    last = len(items) + 1
    xml = re.sub(r"<sheetData>.*</sheetData>", lambda m: "<sheetData>" + header + "".join(rows) + "</sheetData>",
                 xml, count=1, flags=re.S)
    xml = xml.replace("</cols>", '<col customWidth="1" min="16" max="16" width="3.0"/>'
                      '<col customWidth="1" min="17" max="18" width="14.0"/>'
                      '<col customWidth="1" min="19" max="19" width="40.0"/></cols>', 1)
    xml = re.sub(r'<autoFilter ref="[^"]*"/>', f'<autoFilter ref="$A$1:$O${last}"/>', xml, count=1)
    # A section title spans the row (merged A:O), so a short column A does not cut it.
    merges = [f"A{i + 2}:O{i + 2}" for i, it in enumerate(items) if "section" in it]
    if merges:
        cells = "".join(f'<mergeCell ref="{m}"/>' for m in merges)
        if "<mergeCells" in xml:
            xml = re.sub(r'<mergeCells count="(\d+)">', lambda m: f'<mergeCells count="{int(m.group(1)) + len(merges)}">', xml)
            xml = xml.replace("</mergeCells>", cells + "</mergeCells>", 1)
        else:
            anchor = "</customSheetViews>" if "</customSheetViews>" in xml else f'<autoFilter ref="$A$1:$O${last}"/>'
            xml = xml.replace(anchor, anchor + f'<mergeCells count="{len(merges)}">{cells}</mergeCells>', 1)
    rules, prio = [], 1
    for (col, value), dxf_id in st["dxf"].items():
        rules.append(f'<conditionalFormatting sqref="{col}2:{col}{max(last, 146)}"><cfRule type="cellIs" dxfId="{dxf_id}" '
                     f'priority="{prio}" operator="equal"><formula>"{escape(value, quote=False)}"</formula></cfRule>'
                     '</conditionalFormatting>')
        prio += 1
    xml = xml.replace("<dataValidations", "".join(rules) + "<dataValidations", 1)
    xml = re.sub(r'sqref="([A-O])2:\1\d+"', lambda m: f'sqref="{m.group(1)}2:{m.group(1)}{max(last, 146)}"', xml)
    xml = re.sub(r'<dimension ref="[^"]*"/>', f'<dimension ref="A1:S{last}"/>', xml)
    return xml, last


def write_data(xml, groups):
    for i in range(36):                     # Data!A4:B39
        r = 4 + i
        name, letter = (groups[i], chr(65 + i)) if i < len(groups) else ("", "")
        xml = set_cell(xml, f"A{r}", text_cell(f"A{r}", cell_style(xml, f"A{r}"), name))
        xml = set_cell(xml, f"B{r}", text_cell(f"B{r}", cell_style(xml, f"B{r}"), letter))
    return xml


def write_assumptions(xml, assumptions):
    for i in range(MAX_ASSUMPTIONS):        # Timeline!A68:A73
        r = 68 + i
        value = assumptions[i] if i < len(assumptions) else ""
        xml = set_cell(xml, f"A{r}", text_cell(f"A{r}", cell_style(xml, f"A{r}"), value))
    return xml


def drop_cached_values(xml):
    """Remove the value saved with each formula: some apps (OnlyOffice) show it instead of recomputing, and the
    template's values belong to its example rows."""
    return re.sub(r"(<f[^>]*?(?:/>|>.*?</f>))<v>[^<]*</v>", r"\1", xml, flags=re.S)


# The columns the script writes, as the template titles them: if the department changes the template, stop
# rather than write in the wrong column.
EXPECTED_HEADERS = {"A": "Ref", "B": "Proposed phasing", "C": "Group", "E": "Need", "F": "Type", "G": "Must",
                    "H": "Solution", "I": "Technical", "J": "Days BA", "K": "Days DEV"}


def check_layout(parts_text):
    strings = []
    if "xl/sharedStrings.xml" in parts_text:
        for si in re.findall(r"<si>(.*?)</si>", parts_text["xl/sharedStrings.xml"].decode(), re.S):
            strings.append("".join(re.findall(r"<t[^>]*>([^<]*)</t>", si)))
    row = re.search(r'<row r="1"[ >].*?</row>', parts_text[SOW].decode(), re.S)
    found = {}
    for ref, attrs, value in re.findall(r'<c r="([A-Z]+)1"([^>]*)>(?:<v>([^<]*)</v>)?', row.group(0) if row else ""):
        found[ref] = strings[int(value)] if 't="s"' in attrs and value else value
    wrong = [f"{col}1 should start with {title!r}, found {found.get(col, '')!r}"
             for col, title in EXPECTED_HEADERS.items() if not (found.get(col) or "").strip().startswith(title)]
    if wrong:
        raise FillError("the template layout changed, update fill.py before using it:\n  " + "\n  ".join(wrong))


def fill(data, template, out):
    errors, warnings = check(data)
    if errors:
        raise FillError("not written:\n  " + "\n  ".join(errors))
    with zipfile.ZipFile(template) as z:
        parts = {i: z.read(i.filename) for i in z.infolist()}
        infos = z.infolist()
    names = {i.filename for i in infos}
    for part in (SOW, TIMELINE, DATA, STYLES, WORKBOOK):
        if part not in names:
            raise FillError(f"{part} missing: is this the [QS] Discovery Analysis template?")
    parts_text = {k.filename: v for k, v in parts.items()}
    sheet_names = re.findall(r'<sheet [^>]*name="([^"]+)"', parts_text[WORKBOOK].decode())
    if sheet_names[:3] != ["Statement of Work", "Timeline", "Data"]:
        raise FillError(f"unexpected tabs {sheet_names[:3]}: not the [QS] Discovery Analysis template")
    check_layout(parts_text)
    styles, st = add_styles(parts_text[STYLES].decode())
    sow, last = write_sow(parts_text[SOW].decode(), data["items"], st)
    workbook = parts_text[WORKBOOK].decode()
    workbook = re.sub(r"(_xlnm\._FilterDatabase\">'Statement of Work'!\$A\$1:\$O\$)\d+", rf"\g<1>{last}", workbook)
    # formulas recomputed on opening
    workbook, n = re.subn(r"<calcPr\b([^>]*?)/>", lambda m: "<calcPr" + re.sub(r'\s*fullCalcOnLoad="[^"]*"', "", m.group(1))
                          + ' fullCalcOnLoad="1"/>', workbook)
    if not n:
        workbook = workbook.replace("</workbook>", '<calcPr fullCalcOnLoad="1"/></workbook>')
    new = {name: drop_cached_values(body.decode()) for name, body in parts_text.items()
           if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")}
    new.update({SOW: sow, DATA: write_data(parts_text[DATA].decode(), ordered_groups(data)),
           TIMELINE: write_assumptions(parts_text[TIMELINE].decode(), data.get("assumptions", [])),
           STYLES: styles, WORKBOOK: workbook})
    if "xl/calcChain.xml" in parts_text:   # stale once cells change; drop it with its references, Excel rebuilds it
        for name, pattern in (("[Content_Types].xml", r'<Override [^>]*calcChain[^>]*/>'),
                              ("xl/_rels/workbook.xml.rels", r'<Relationship [^>]*calcChain[^>]*/>')):
            if name in parts_text:
                new[name] = re.sub(pattern, "", parts_text[name].decode())
    new[DATA] = drop_cached_values(new[DATA])
    new[TIMELINE] = drop_cached_values(new[TIMELINE])
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            if info.filename == "xl/calcChain.xml":
                continue
            body = new.get(info.filename)
            z.writestr(info, body.encode() if body is not None else parts_text[info.filename])
    return warnings


def clean(src, out):
    """The client's copy: the same workbook without the suggestion columns Q:S."""
    with zipfile.ZipFile(src) as z:
        infos = z.infolist()
        parts = {i.filename: z.read(i.filename) for i in infos}
    sow = parts[SOW].decode()
    sow = re.sub(r'<c r="[QRS]\d+"(?: [^>]*)?(?:/>|>.*?</c>)', "", sow, flags=re.S)
    sow = re.sub(r'<col customWidth="1" min="1[6-9]"[^>]*/>', "", sow)
    sow = re.sub(r'<dimension ref="A1:S(\d+)"/>', r'<dimension ref="A1:O\1"/>', sow)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            z.writestr(info, sow.encode() if info.filename == SOW else parts[info.filename])


FIELDS = ("phase", "group", "need", "type", "priority", "solution", "technical")


def diff(before, after):
    """Lines added, changed (field by field) and removed between two versions of the analysis, matched by id."""
    old = {it["id"]: it for it in before["items"] if "section" not in it and "id" in it}
    new = {it["id"]: it for it in after["items"] if "section" not in it and "id" in it}
    out = []
    for i, it in new.items():
        if i not in old:
            out.append(f"+ added   [{it.get('priority')}] {it['need']}")
            continue
        changes = [f"{k}: {old[i].get(k, '')!r} -> {it.get(k, '')!r}" for k in FIELDS if old[i].get(k, "") != it.get(k, "")]
        if changes:
            out.append(f"~ changed {it['need']}\n    " + "\n    ".join(changes))
    out += [f"- removed {it['need']}" for i, it in old.items() if i not in new]
    missing = [it.get("need", "")[:40] for it in after["items"] if "section" not in it and "id" not in it]
    if missing:
        out.append(f"! {len(missing)} item(s) without id cannot be followed: {missing}")
    return out


def main(argv):
    try:
        if len(argv) == 5 and argv[1] == "fill":
            warnings = fill(json.load(open(argv[2], encoding="utf-8")), argv[3], argv[4])
            print(f"written: {argv[4]}")
        elif len(argv) == 4 and argv[1] == "clean":
            clean(argv[2], argv[3])
            print(f"written: {argv[3]} (without the AI suggestion columns)")
            return 0
        elif len(argv) == 4 and argv[1] == "diff":
            lines = diff(*(json.load(open(a, encoding="utf-8")) for a in argv[2:4]))
            print("\n".join(lines) or "no change")
            return 0
        elif len(argv) == 3 and argv[1] == "check":
            errors, warnings = check(json.load(open(argv[2], encoding="utf-8")))
            for e in errors:
                print("ERROR:", e)
            if errors:
                return 1
        else:
            print(__doc__)
            return 2
    except (FillError, OSError, KeyError, json.JSONDecodeError, zipfile.BadZipFile) as e:
        print(f"fill.py: {e}", file=sys.stderr)
        return 1
    for w in warnings:
        print("CHECK:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
