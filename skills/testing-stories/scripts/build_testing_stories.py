#!/usr/bin/env python3
"""Build the testing-stories workbook (.xlsx) of a flow from a JSON file.

Usage:
    build_testing_stories.py STORIES.json OUTPUT.xlsx

See references/spreadsheet.md for the JSON format. Needs openpyxl (pip install openpyxl).
"""
import json
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

T = {
    "en": {"headers": ["ID", "Title", "Type", "Role", "Preconditions", "Steps", "Expected result", "Source",
                       "Priority", "Tester", "Test date", "Status", "Comments"],
           "status": ["To test", "Passed", "Failed", "Blocked"],
           "stories": "Stories", "summary": "Summary", "readme": "Read me", "total": "Total",
           "by_status": "Stories by status", "by_priority": "By priority", "passed": "Passed",
           "rule": "The flow is accepted when every story of the highest priority ({p}) is '{s}'.",
           "how": ["Run each story in the test database, in order.",
                   "Fill Tester, Test date and Status; describe any problem in Comments.",
                   "Status 'Failed': the result differs from the expected result. "
                   "'Blocked': the story cannot be run (missing data, previous story failed).",
                   "Send the file back to your consultant when all stories are tested."],
           "project": "Project", "flow": "Flow", "trigger": "Trigger"},
    "fr": {"headers": ["ID", "Titre", "Type", "Rôle", "Préconditions", "Étapes", "Résultat attendu", "Source",
                       "Priorité", "Testeur", "Date du test", "Statut", "Commentaires"],
           "status": ["À tester", "Réussi", "Échoué", "Bloqué"],
           "stories": "Scénarios", "summary": "Synthèse", "readme": "Mode d'emploi", "total": "Total",
           "by_status": "Scénarios par statut", "by_priority": "Par priorité", "passed": "Réussis",
           "rule": "Le flux est accepté quand tous les scénarios de priorité la plus haute ({p}) sont '{s}'.",
           "how": ["Exécutez chaque scénario dans la base de test, dans l'ordre.",
                   "Complétez Testeur, Date du test et Statut ; décrivez tout problème dans Commentaires.",
                   "Statut 'Échoué' : le résultat diffère du résultat attendu. "
                   "'Bloqué' : le scénario ne peut pas être exécuté (donnée manquante, scénario précédent échoué).",
                   "Renvoyez le fichier à votre consultant quand tous les scénarios sont testés."],
           "project": "Projet", "flow": "Flux", "trigger": "Déclencheur"},
    "nl": {"headers": ["ID", "Titel", "Type", "Rol", "Voorwaarden", "Stappen", "Verwacht resultaat", "Bron",
                       "Prioriteit", "Tester", "Testdatum", "Status", "Opmerkingen"],
           "status": ["Te testen", "Geslaagd", "Mislukt", "Geblokkeerd"],
           "stories": "Scenario's", "summary": "Overzicht", "readme": "Handleiding", "total": "Totaal",
           "by_status": "Scenario's per status", "by_priority": "Per prioriteit", "passed": "Geslaagd",
           "rule": "De flow is aanvaard wanneer alle scenario's met de hoogste prioriteit ({p}) '{s}' zijn.",
           "how": ["Voer elk scenario in volgorde uit in de testdatabase.",
                   "Vul Tester, Testdatum en Status in; beschrijf elk probleem in Opmerkingen.",
                   "Status 'Mislukt': het resultaat wijkt af van het verwachte resultaat. "
                   "'Geblokkeerd': het scenario kan niet worden uitgevoerd.",
                   "Stuur het bestand terug naar uw consultant wanneer alle scenario's getest zijn."],
           "project": "Project", "flow": "Flow", "trigger": "Aanleiding"},
    "es": {"headers": ["ID", "Título", "Tipo", "Rol", "Condiciones previas", "Pasos", "Resultado esperado",
                       "Fuente", "Prioridad", "Probador", "Fecha de prueba", "Estado", "Comentarios"],
           "status": ["Por probar", "Superado", "Fallido", "Bloqueado"],
           "stories": "Escenarios", "summary": "Resumen", "readme": "Instrucciones", "total": "Total",
           "by_status": "Escenarios por estado", "by_priority": "Por prioridad", "passed": "Superados",
           "rule": "El flujo se acepta cuando todos los escenarios de máxima prioridad ({p}) están '{s}'.",
           "how": ["Ejecute cada escenario en la base de pruebas, en orden.",
                   "Complete Probador, Fecha de prueba y Estado; describa cualquier problema en Comentarios.",
                   "Estado 'Fallido': el resultado difiere del esperado. "
                   "'Bloqueado': el escenario no se puede ejecutar.",
                   "Devuelva el archivo a su consultor cuando todos los escenarios estén probados."],
           "project": "Proyecto", "flow": "Flujo", "trigger": "Origen"},
}
WIDTHS = [9, 30, 13, 18, 34, 48, 38, 28, 10, 18, 13, 12, 34]
HEAD_FILL = PatternFill("solid", fgColor="4A3F6B")
FILL_FILL = PatternFill("solid", fgColor="FFF7D6")
THIN = Side(style="thin", color="D0D0D0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def main(src, out):
    spec = json.load(open(src, encoding="utf-8"))
    t = T.get(spec.get("language", "en"), T["en"])
    stories = spec.get("stories", [])
    if not stories:
        sys.exit("no stories")
    ids = [s.get("id") for s in stories]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        sys.exit(f"duplicate story ids: {', '.join(sorted(map(str, dupes)))}")

    wb = Workbook()
    ws = wb.active
    ws.title = t["stories"]
    ws.append(t["headers"])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(vertical="center", wrap_text=True)
        c.border = BORDER
    for s in stories:
        steps = s.get("steps", "")
        if isinstance(steps, list):
            steps = "\n".join(f"{i}. {x}" for i, x in enumerate(steps, 1))
        ws.append([s.get("id", ""), s.get("title", ""), s.get("type", ""), s.get("role", ""),
                   s.get("preconditions", ""), steps, s.get("expected", ""), s.get("source", ""),
                   s.get("priority", ""), s.get("tester", ""), None, t["status"][0], ""])
    n = len(stories) + 1
    for row in ws.iter_rows(min_row=2, max_row=n):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = BORDER
        for c in row[9:13]:
            c.fill = FILL_FILL
        row[10].number_format = "yyyy-mm-dd"
    for i, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:M{n}"
    ws.row_dimensions[1].height = 30

    dv = DataValidation(type="list", formula1='"' + ",".join(t["status"]) + '"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(f"L2:L{n}")
    dd = DataValidation(type="date", allow_blank=True)
    ws.add_data_validation(dd)
    dd.add(f"K2:K{n}")
    colors = ["FFFFFF", "C8F7C5", "FFCDD2", "FFE0B2"]
    for label, col in zip(t["status"], colors):
        ws.conditional_formatting.add(f"L2:L{n}", CellIsRule(operator="equal", formula=[f'"{label}"'],
                                                              fill=PatternFill("solid", fgColor=col)))

    # summary
    sm = wb.create_sheet(t["summary"])
    sheet = f"'{t['stories']}'"
    sm["A1"] = f"{spec.get('project', '')} — {spec.get('flow', '')}"
    sm["A1"].font = Font(bold=True, size=14)
    sm["A3"] = t["by_status"]
    sm["A3"].font = Font(bold=True)
    for i, label in enumerate(t["status"], 4):
        sm[f"A{i}"] = label
        sm[f"B{i}"] = f'=COUNTIF({sheet}!L2:L{n},A{i})'
    tot = 4 + len(t["status"])
    sm[f"A{tot}"] = t["total"]
    sm[f"B{tot}"] = f"=SUM(B4:B{tot - 1})"
    sm[f"A{tot}"].font = sm[f"B{tot}"].font = Font(bold=True)

    prios = []
    for s in stories:
        p = s.get("priority", "")
        if p and p not in prios:
            prios.append(p)
    r = tot + 2
    sm[f"A{r}"] = t["by_priority"]
    sm[f"B{r}"] = t["total"]
    sm[f"C{r}"] = t["passed"]
    for c in (sm[f"A{r}"], sm[f"B{r}"], sm[f"C{r}"]):
        c.font = Font(bold=True)
    for i, p in enumerate(prios, r + 1):
        sm[f"A{i}"] = p
        sm[f"B{i}"] = f'=COUNTIF({sheet}!I2:I{n},A{i})'
        sm[f"C{i}"] = f'=COUNTIFS({sheet}!I2:I{n},A{i},{sheet}!L2:L{n},"{t["status"][1]}")'
    if prios:
        rr = r + len(prios) + 2
        sm[f"A{rr}"] = t["rule"].format(p=prios[0], s=t["status"][1])
        sm[f"A{rr}"].font = Font(italic=True)
    sm.column_dimensions["A"].width = 28
    sm.column_dimensions["B"].width = 10
    sm.column_dimensions["C"].width = 10

    # read me
    rm = wb.create_sheet(t["readme"])
    rows = [(t["project"], spec.get("project", "")), (t["flow"], spec.get("flow", "")),
            (t["trigger"], spec.get("trigger", "")), ("", "")]
    for k, v in rows:
        rm.append([k, v])
    for i, line in enumerate(t["how"], 1):
        rm.append([f"{i}.", line])
    for c in rm["A"]:
        c.font = Font(bold=True)
    rm.column_dimensions["A"].width = 14
    rm.column_dimensions["B"].width = 100
    for row in rm.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    wb.move_sheet(rm, offset=-2)
    wb.active = 1
    wb.save(out)
    print(f"written {out} ({len(stories)} stories, priorities: {', '.join(prios) or '-'})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
