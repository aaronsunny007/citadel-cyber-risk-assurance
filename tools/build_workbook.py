"""Build the evidence pack and CITADEL_Risk_Assurance.xlsx. Usage: python build_workbook.py"""
import json
from datetime import date
from pathlib import Path

import docx
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableFormula, TableStyleInfo

import scenario as s

ROOT = Path(__file__).resolve().parent.parent
NAVY, TEAL, PALE = "1A2B3C", "00796B", "EAF3F2"
BANDS = {"Low": "C8E6C9", "Moderate": "FFF3C4", "High": "FFCC99", "Critical": "F4A6A0", "Unrated": "D9D9D9"}
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Border(*[Side(style="thin", color="C9D3D8")] * 4)


def band(score):
    return "Low" if score <= 4 else "Moderate" if score <= 9 else "High" if score <= 15 else "Critical"


def head(ws, title, note=""):
    ws["A1"], ws["A2"], ws["A3"] = title, s.BANNER, note
    ws["A1"].font, ws["A2"].font, ws["A3"].font = Font(bold=True, size=16, color=NAVY), Font(bold=True, color="B00020"), Font(italic=True, color="55656F")
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.page_setup.paperSize = 9
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddHeader.center.text = "SIMULATED PORTFOLIO CASE STUDY"


def table(ws, name, rows, top=5, widths=None, formulas=None, left=1):
    """Write rows as a named Excel Table. formulas: {column: formula using [@[Col]]}."""
    hdr = rows[0]
    for r, row in enumerate(rows, top):
        for c, v in enumerate(row, left):
            f = (formulas or {}).get(hdr[c - left]) if r > top else None
            cell = ws.cell(r, c, "=" + f.replace("[@", f"{name}[[#This Row],").replace("[#This Row],[", "[#This Row],[") if f else v)
            cell.alignment, cell.border = WRAP, THIN
            if isinstance(v, date): cell.number_format = "yyyy-mm-dd"
            if r == top: cell.fill, cell.font = fill(NAVY), Font(bold=True, color="FFFFFF")
    t = Table(displayName=name, ref=f"{L(left)}{top}:{L(left + len(hdr) - 1)}{top + len(rows) - 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
    t._initialise_columns()
    for col, h in zip(t.tableColumns, hdr):
        col.name = h
        if formulas and h in formulas:  # new rows inherit the formula
            col.calculatedColumnFormula = TableFormula(attr_text=formulas[h].replace("[@", f"{name}[[#This Row],"))
    ws.add_table(t)
    for i in range(len(hdr)):
        ws.column_dimensions[L(left + i)].width = widths[i] if widths else max(12, min(34, max(len(str(r[i])) for r in rows) + 3))
    return top + 1, top + len(rows) - 1


def validate(ws, rng, dv):
    ws.add_data_validation(dv)
    dv.add(rng)


def colour_bands(ws, rng):
    for b, c in BANDS.items():
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{b}"'], fill=fill(c)))


def evidence_pack():
    out = ROOT / "02_evidence"
    for old in out.glob("E*"): old.unlink()
    for eid, title, asset, ctrl, dt, role, typ, status, desc in s._ev:
        if eid in s.SHEETS:
            wb = Workbook(); ws = wb.active; ws.title = eid
            head(ws, f"{eid} {title}", f"{typ} | {role} (fictional role) | dated {dt} | linked to {asset}, {ctrl} | status: {status}")
            table(ws, f"tbl{eid}", s.SHEETS[eid]); ws.freeze_panes = "A6"
            wb.save(out / s.fname(eid, title))
        elif eid in s.DOCS:
            d = docx.Document()
            d.sections[0].header.paragraphs[0].text = "SIMULATED PORTFOLIO CASE STUDY"
            d.add_heading(f"{eid} {s.DOCS[eid][0]}", 1); d.add_paragraph(s.BANNER)
            d.add_paragraph(f"{typ} | {role} (fictional role) | dated {dt} | linked to {asset}, {ctrl} | status: {status}")
            for h, ps in s.DOCS[eid][1]:
                d.add_heading(h, 2)
                for p in ps: d.add_paragraph(p)
            d.save(out / s.fname(eid, title))


def score(l, i):  # anything other than whole numbers 1-5 stays unrated, never zero
    return f'IF(COUNT([@[{l}]],[@[{i}]])<2,"",IF(AND([@[{l}]]>=1,[@[{l}]]<=5,[@[{i}]]>=1,[@[{i}]]<=5,INT([@[{l}]])=[@[{l}]],INT([@[{i}]])=[@[{i}]]),[@[{l}]]*[@[{i}]],""))'


def rating(c):
    return f'IF([@[{c}]]="","Unrated",IF([@[{c}]]<=4,"Low",IF([@[{c}]]<=9,"Moderate",IF([@[{c}]]<=15,"High","Critical"))))'


def workbook(log):
    wb = Workbook()
    ws = wb.active; ws.title = "README"
    head(ws, "CITADEL - Cyber Risk and Assurance Workbook", f"Version 1.0 | position as of {s.AS_OF} | HarbourLink Services is a fictional UK logistics support firm with 80 staff")
    lines = [("Purpose", "Turn synthetic security evidence into scored risks, a control assessment and a treatment plan that management can decide on."),
        ("Scope", "10 assets that support booking and dispatch. No live systems, scanning, real people or client data."),
        ("How to read it", "Dashboard for the summary. Follow an ID from Risks to Findings, Evidence, Controls and Actions for the reasoning."),
        ("Risk score", "Likelihood x impact, each a whole number from 1 to 5. Low 1-4, Moderate 5-9, High 10-15, Critical 16-25. It is a ranking aid, not a probability or a cost."),
        ("Inherent", "Estimated position with no controls."), ("Current", "Position supported by the simulated evidence."),
        ("Target", "Estimate after treatment. It becomes current only when a simulated retest meets its criterion (see Retests)."),
        ("Escalation (proposed)", "Scores of 10 or more go to the risk owner. Critical risks need urgent planning and accountable review."),
        ("Control status", "Evidenced: evidence supports the criterion. Partial: supports part of it. Missing: required evidence is absent or shows the control did not work. Not assessed: not looked at. Not applicable: outside the scenario."),
        ("Evidenced rate", "Evidenced controls divided by all applicable controls. Only Not applicable is left out."),
        ("Frameworks", "NIST CSF 2.0 and NCSC CAF 4.0 describe outcomes. ISO/IEC 27001 sets management system requirements. MITRE ATT&CK describes adversary behaviour. The mapping helps tracing. It does not show equivalence or compliance."),
        ("ISO limits", "Themes were designed for this project from the public overview. The full standard was not accessed. No clause or Annex A numbers are claimed."),
        ("CAF limits", "The CAF sheet gives indicative views on 11 of 41 outcomes. It is not an official CAF assessment."),
        ("Assumptions", "Scores, effort days, dates and owners are project assumptions. Owners are roles, not people."),
        ("To edit", "Change blue input columns only (L, I and status). Add rows inside the tables so formulas and checks extend."),
        ("Limitations", "One author created the scenario, evidence and assessment, so there is no independence. Ordinal scores hide differences within a band.")]
    for r, (a, b) in enumerate(lines, 5):
        ws.cell(r, 1, a).font = Font(bold=True, color=TEAL); ws.cell(r, 2, b)
        for c in (1, 2): ws.cell(r, c).alignment = WRAP
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 24, 120

    dash = wb.create_sheet("Dashboard")

    ws = wb.create_sheet("Lookups"); head(ws, "Lookups", "Scales, bands and allowed values")
    table(ws, "tblScale", [("Rating", "Likelihood Anchor", "Impact Anchor"), (1, "Rare: unlikely under scenario conditions", "Minor inconvenience; no major service effect"),
        (2, "Unlikely: limited plausible exposure", "Small internal disruption, recoverable quickly"), (3, "Possible: credible conditions exist", "Material service or data impact; managed recovery"),
        (4, "Likely: recurring exposure or weak safeguards", "Serious disruption, contractual or customer impact"), (5, "Very likely: persistent or significant exposure", "Severe interruption or sensitive-data impact")], widths=[10, 46, 48])
    table(ws, "tblBands", [("Band", "From", "To"), ("Low", 1, 4), ("Moderate", 5, 9), ("High", 10, 15), ("Critical", 16, 25)], top=13, widths=[18, 46, 48])
    colour_bands(ws, "A14:A17")
    lists = {"Control Status": [s.EV, s.PA, s.MI, s.NAS, s.NAP], "Evidence Status": ["Available", "Missing", "Simulated"], "Action Status": ["Not started", "In progress", "Complete"],
             "Decision": ["Mitigate", "Avoid", "Transfer/share", "Accept"], "Owner Role": [s.IT, s.OPS, s.COMP, s.HR, s.MD]}
    for c, (h, vals) in enumerate(lists.items(), 1):
        for r, v in enumerate([h] + vals, 21):
            x = ws.cell(r, c, v); x.alignment = WRAP
            if r == 21: x.font, x.fill = Font(bold=True, color="FFFFFF"), fill(NAVY)
    ws.column_dimensions["D"].width = ws.column_dimensions["E"].width = 22

    def sheet(title, name, rows, widths, note="", formulas=None, freeze="B6"):
        w = wb.create_sheet(title); head(w, title, note)
        a, b = table(w, name, rows, widths=widths, formulas=formulas); w.freeze_panes = freeze
        return w, a, b

    def pick(col, count): return DataValidation(type="list", formula1=f"Lookups!${col}$22:${col}${21 + count}", allow_blank=True, showErrorMessage=True)

    sheet("Assets", "tblAssets", s.ASSETS, [10, 34, 44, 22, 14, 12, 16])
    ev = [("Evidence ID", "Title", "Asset ID", "Control ID", "Source File", "Date", "Creator Role", "Type", "Status", "Records Reviewed", "Description", "Notes")]
    for e in s._ev:
        ev.append((e[0], e[1], e[2], e[3], s.fname(e[0], e[1]) or "None - not provided", e[4] or "Not available", e[5], e[6], e[7],
                   len(s.SHEETS[e[0]]) - 1 if e[0] in s.SHEETS else 0 if e[0] == "E17" else 1, e[8], s.EVIDENCE_NOTES[e[0]]))
    w, a, b = sheet("Evidence", "tblEvidence", ev, [11, 30, 9, 10, 46, 13, 20, 16, 12, 11, 34, 44], "Source files are in the 02_evidence folder")
    validate(w, f"I{a}:I{b}", pick("B", 3))
    for r in range(a, b + 1):
        if w.cell(r, 5).value.startswith("E"): w.cell(r, 5).hyperlink = f"../02_evidence/{w.cell(r, 5).value}"; w.cell(r, 5).font = Font(color="0563C1", underline="single")
    sheet("Findings", "tblFindings", s.FINDINGS, [10, 9, 56, 11, 50, 20, 12])

    rows = [s.RISK_H]
    for (rid, a_, f_, e_, c_, th, sc, inh, cur, tgt, own, dec, tr, due, ver, why, conf) in s.RISKS:
        rows.append((rid, a_, f_, e_, c_, th, sc, *inh, None, *cur, None, None, *tgt, None, None, own, dec, tr, due, ver, why, conf, None, None))
    fx = {"Inherent Score": score("Inherent L", "Inherent I"), "Current Score": score("Current L", "Current I"), "Current Band": rating("Current Score"),
          "Target Score": score("Target L", "Target I"), "Target Band": rating("Target Score"),
          "Sort Key": 'IF([@[Current Score]]="",0,[@[Current Score]]*1000+[@[Current I]]*100+100-ROW())', "Rank": "COUNTIF(tblRisk[Sort Key],\">\"&[@[Sort Key]])+1"}
    w, a, b = sheet("Risks", "tblRisk", rows, [8, 8, 9, 10, 9, 20, 40, 9, 9, 9, 9, 9, 9, 11, 8, 8, 8, 11, 20, 11, 34, 12, 42, 46, 11, 9, 7],
                    "Inherent = no controls. Current = supported by evidence. Target = estimate, not a verified result.", fx, "C6")
    for cols in ("H", "I", "K", "L", "O", "P"):
        validate(w, f"{cols}{a}:{cols}{b}", DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True, showErrorMessage=True, error="Enter a whole number from 1 to 5"))
        for r in range(a, b + 1): w[f"{cols}{r}"].font = Font(color="0000FF")
    validate(w, f"T{a}:T{b}", pick("D", 4)); validate(w, f"S{a}:S{b}", pick("E", 5))
    for c in "NR": colour_bands(w, f"{c}{a}:{c}{b}")

    w, a, b = sheet("Controls", "tblControls", [s.CONTROL_H] + s.CONTROLS, [10, 30, 40, 14, 11, 46, 20, 24, 12, 30, 32, 13], "Each control appears once. Framework links are on the Mapping sheet.")
    validate(w, f"D{a}:D{b}", pick("A", 5)); validate(w, f"G{a}:G{b}", pick("E", 5))
    for r in range(a, b + 1): w[f"D{r}"].font = Font(color="0000FF")
    sheet("Mapping", "tblMapping", [s.MAP_H] + s.MAPPING, [9, 9, 20, 17, 12, 42, 48, 60], "Traceability only. Risks with no ATT&CK row have no clear adversary technique in the scenario.")

    names = {c[0]: c[1] for c in s.CONTROLS}
    prof = [("Function", "CSF Outcome", "Short Label", "Control ID", "Control", "Current Profile", "Target Profile", "Gap", "Target Date")]
    fn = {"GV": "Govern", "ID": "Identify", "PR": "Protect", "DE": "Detect", "RS": "Respond", "RC": "Recover"}
    due = {a_[2]: a_[7] for a_ in s.ACTIONS}
    for c, (ref, lab) in sorted(s.CSF.items(), key=lambda kv: (list(fn).index(kv[1][0][:2]), kv[1][0])):
        prof.append((fn[ref[:2]], ref, lab, c, names[c], None, s.EV, None, due.get(c, "Maintain")))
    sheet("CSF Profile", "tblProfile", prof, [12, 13, 44, 10, 38, 16, 14, 10, 13], "Current profile is read from the Controls sheet. C22 is not applicable, so it is left out.",
          {"Current Profile": "INDEX(tblControls[Status],MATCH([@[Control ID]],tblControls[Control ID],0))", "Gap": 'IF([@[Current Profile]]=[@[Target Profile]],"None","Gap")'})
    sheet("CAF View", "tblCAF", [s.CAF_H] + s.CAF, [9, 36, 38, 11, 50, 50, 16],
          "Selected outcomes only. CAF guidance: one 'not achieved' indicator is normally enough for that result. Indicative, not an official assessment.")

    w, a, b = sheet("Actions", "tblActions", [s.ACTION_H] + s.ACTIONS, [10, 8, 10, 50, 20, 9, 9, 12, 13, 13, 50, 12], "Effort is an assumed number of working days, for comparison only.")
    validate(w, f"I{a}:I{b}", pick("C", 3)); validate(w, f"E{a}:E{b}", pick("E", 5))
    for r in range(a, b + 1): w[f"I{r}"].font = Font(color="0000FF")
    sheet("Options", "tblOptions", [s.OPTION_H] + [(*o[:7], None, o[7]) for o in s.OPTIONS], [8, 46, 9, 38, 50, 11, 11, 11, 14], "Treatment choices for the three management risk cases. All values are estimates.",
          {"Estimated Score": score("Estimated L", "Estimated I")})
    rt = [s.RETEST_H] + [(*r[:5], None, *r[5:12], None, r[12]) for r in s.RETESTS]
    rt = [rt[0]] + [tuple(x) for x in rt[1:]]
    sheet("Retests", "tblRetests", rt, [8, 11, 12, 10, 10, 10, 10, 12, 34, 40, 10, 8, 8, 8, 44], "Baseline and retest snapshots are both kept. A current score changes only when the criterion is met.",
          {"Baseline Score": score("Baseline L", "Baseline I"), "Post Score": score("Post L", "Post I")})

    # ------------------------------------------------------------ tests
    ws = wb.create_sheet("Tests"); head(ws, "Tests", "Recorded results come from running this workbook in desktop Excel. Live checks below recalculate as you edit.")
    _, b = table(ws, "tblTests", [("Test ID", "Objective", "Expected Result", "Method", "Actual Result", "Verdict", "Unresolved Issue")] + [tuple(x) for x in log], widths=[26, 34, 44, 44, 60, 12, 46])
    top = b + 3
    ws.cell(top - 1, 1, "T01 and T02 live scoring rows").font = Font(bold=True, color=TEAL, size=12)
    cases = [(1, 1, 1, "Low"), (2, 4, 8, "Moderate"), (3, 5, 15, "High"), (4, 4, 16, "Critical"), (5, 5, 25, "Critical"), (1, 5, 5, "Moderate"), (2, 5, 10, "High"), (1, 4, 4, "Low"), (3, 3, 9, "Moderate"),
             (None, 4, "", "Unrated"), (4, None, "", "Unrated"), (0, 4, "", "Unrated"), (6, 4, "", "Unrated"), (2.5, 4, "", "Unrated")]
    _, b = table(ws, "tblScoreTests", [("L", "I", "Expected Score", "Expected Band", "Actual Score", "Actual Band", "Verdict")] + [(*c, None, None, None) for c in cases], top=top, widths=[26, 34, 44, 44, 60, 12, 46],
                 formulas={"Actual Score": score("L", "I"), "Actual Band": rating("Actual Score"), "Verdict": 'IF(AND([@[Actual Score]]&""=[@[Expected Score]]&"",[@[Actual Band]]=[@[Expected Band]]),"PASS","FAIL")'})
    top = b + 3
    ws.cell(top - 1, 1, "T03 to T06 live integrity checks").font = Font(bold=True, color=TEAL, size=12)
    orphan = lambda child, parent: f"SUMPRODUCT(--(COUNTIF({parent},{child})=0))"
    dup = lambda col: f"SUMPRODUCT(--(COUNTIF({col},{col})>1))"
    checks = [("T03", "Risks with unknown asset", orphan("tblRisk[Asset ID]", "tblAssets[Asset ID]")), ("T03", "Risks with unknown finding", orphan("tblRisk[Finding ID]", "tblFindings[Finding ID]")),
        ("T03", "Risks with unknown evidence", orphan("tblRisk[Evidence ID]", "tblEvidence[Evidence ID]")), ("T03", "Risks with unknown control", orphan("tblRisk[Control ID]", "tblControls[Control ID]")),
        ("T03", "Findings with unknown asset or evidence", orphan("tblFindings[Asset ID]", "tblAssets[Asset ID]") + "+" + orphan("tblFindings[Evidence ID]", "tblEvidence[Evidence ID]")),
        ("T03", "Evidence with unknown asset or control", orphan("tblEvidence[Asset ID]", "tblAssets[Asset ID]") + "+" + orphan("tblEvidence[Control ID]", "tblControls[Control ID]")),
        ("T03", "Actions with unknown risk or control", orphan("tblActions[Risk ID]", "tblRisk[Risk ID]") + "+" + orphan("tblActions[Control ID]", "tblControls[Control ID]")),
        ("T03", "Mapping rows with unknown control or risk", "SUMPRODUCT(--(COUNTIF(tblControls[Control ID],tblMapping[Item ID])+COUNTIF(tblRisk[Risk ID],tblMapping[Item ID])=0))"),
        ("T03", "Duplicate risk IDs", dup("tblRisk[Risk ID]")), ("T03", "Duplicate evidence IDs", dup("tblEvidence[Evidence ID]")), ("T03", "Duplicate control IDs", dup("tblControls[Control ID]")),
        ("T03", "Evidence with no source file that is not labelled Missing", 'COUNTIFS(tblEvidence[Source File],"None*",tblEvidence[Status],"<>Missing")'),
        ("T04", "Applicable controls minus the five-status breakdown", 'COUNTIF(tblControls[Status],"<>Not applicable")-SUM(COUNTIF(tblControls[Status],{"Evidenced","Partial","Missing","Not assessed"}))'),
        ("T04", "Evidenced controls that rest on missing evidence", 'SUMPRODUCT((tblControls[Status]="Evidenced")*(COUNTIFS(tblEvidence[Evidence ID],tblControls[Evidence ID],tblEvidence[Status],"<>Missing")=0))'),
        ("T05", "Retested risks whose current score differs from the retest decision", "SUMPRODUCT(--(SUMIF(tblRisk[Risk ID],tblRetests[Risk ID],tblRisk[Current Score])<>tblRetests[Post Score]))"),
        ("T05", "Failed retests where the score was lowered anyway", 'SUMPRODUCT((tblRetests[Criterion Met]="No")*(tblRetests[Post Score]<>tblRetests[Baseline Score]))'),
        ("T05", "Risks already at target without a passed retest or acceptance", 'SUMPRODUCT((tblRisk[Current Score]<=tblRisk[Target Score])*(tblRisk[Decision]<>"Accept")*(COUNTIFS(tblRetests[Risk ID],tblRisk[Risk ID],tblRetests[Criterion Met],"Yes")=0))'),
        ("T06", "High or critical risks missing an owner, treatment, target, date or criterion", 'SUMPRODUCT((tblRisk[Current Score]>=10)*(((tblRisk[Owner]="")+(tblRisk[Treatment]="")+(tblRisk[Target Score]="")+(tblRisk[Due Date]="")+(tblRisk[Verification Criterion]=""))>0))'),
        ("T06", "Risks with no action", orphan("tblRisk[Risk ID]", "tblActions[Risk ID]")),
        ("T06", "Partial, missing or unassessed controls with no action", 'SUMPRODUCT(((tblControls[Status]="Partial")+(tblControls[Status]="Missing")+(tblControls[Status]="Not assessed"))*(COUNTIF(tblActions[Control ID],tblControls[Control ID])=0))'),
        ("T06", "Completed actions without verification evidence", 'COUNTIFS(tblActions[Status],"Complete",tblActions[Verification ID],"PENDING")'),
        ("T06", "Heatmap total minus number of rated risks", "SUM(Dashboard!C15:G19)-COUNT(tblRisk[Current Score])")]
    table(ws, "tblChecks", [("Test ID", "Check", "Expected", "Method", "Actual", "Verdict", "Note")] + [(t, c, 0, "Live formula", "=" + f, None, "") for t, c, f in checks], top=top,
          widths=[26, 40, 34, 34, 60, 12, 46], formulas={"Verdict": 'IF(ISNUMBER([@[Actual]]),IF([@[Actual]]=[@[Expected]],"PASS","FAIL"),"FAIL")'})
    for v, c in (("PASS", BANDS["Low"]), ("FAIL", BANDS["Critical"])):
        for col in "FG": ws.conditional_formatting.add(f"{col}6:{col}80", CellIsRule(operator="equal", formula=[f'"{v}"'], fill=fill(c)))

    # ------------------------------------------------------------ dashboard
    ws = dash; head(ws, "Executive dashboard", f"HarbourLink Services (fictional) | position as of {s.AS_OF} | every figure is a live formula")
    for i in range(1, 19): ws.column_dimensions[L(i)].width = 13
    ws.column_dimensions["A"].width, ws.column_dimensions["I"].width = 30, 20

    def put(ref, v, bold=False, bg=None, fg="000000", size=11, align="center", fmt=None):
        x = ws[ref]; x.value = v; x.font = Font(bold=bold, color=fg, size=size); x.alignment = Alignment(horizontal=align, vertical="center", wrap_text=bool(bg))
        if bg: x.fill = fill(bg); x.border = THIN
        if fmt: x.number_format = fmt

    kpis = [("Risks assessed", "=ROWS(tblRisk[Risk ID])"), ("Critical now", '=COUNTIF(tblRisk[Current Band],"Critical")'), ("High now", '=COUNTIF(tblRisk[Current Band],"High")'),
            ("High or critical at target", '=COUNTIF(tblRisk[Target Band],"High")+COUNTIF(tblRisk[Target Band],"Critical")'),
            ("Controls evidenced", '=COUNTIF(tblControls[Status],"Evidenced")/COUNTIF(tblControls[Status],"<>Not applicable")'), ("Open actions", '=COUNTIF(tblActions[Status],"<>Complete")'),
            ("Workbook checks failing", '=COUNTIF(tblChecks[Verdict],"FAIL")+COUNTIF(tblScoreTests[Verdict],"FAIL")')]
    for i, (lab, f) in enumerate(kpis):
        c1, c2 = L(1 + i * 2 if i else 1), L(2 + i * 2 if i else 2)
        ws.merge_cells(f"{c1}5:{c2}5"); ws.merge_cells(f"{c1}6:{c2}7")
        put(f"{c1}5", lab, True, NAVY, "FFFFFF", 10); put(f"{c1}6", f, True, PALE, NAVY, 22, fmt="0.0%" if lab == "Controls evidenced" else "0")
    put("A9", "The evidenced rate divides Evidenced controls by all applicable controls. Partial, Missing and Not assessed count against it.", align="left", fg="55656F")

    def heat(top, lcol, title, lk, ik):
        c0 = ord(lcol) - 64
        put(f"{lcol}{top}", title, True, align="left", fg=TEAL, size=12)
        put(f"{lcol}{top + 1}", "Likelihood (down) by impact (across)", align="left", fg="55656F")
        for i in range(1, 6): put(f"{L(c0 + 1 + i)}{top + 2}", i, True, NAVY, "FFFFFF")
        for r, l in enumerate(range(5, 0, -1), top + 3):
            put(f"{L(c0 + 1)}{r}", l, True, NAVY, "FFFFFF")
            for i in range(1, 6): put(f"{L(c0 + 1 + i)}{r}", f"=COUNTIFS(tblRisk[{lk}],${L(c0 + 1)}{r},tblRisk[{ik}],{L(c0 + 1 + i)}${top + 2})", True, BANDS[band(l * i)], size=13, fmt="0;;")
    heat(12, "A", "Current risk heatmap", "Current L", "Current I"); heat(12, "I", "Target heatmap (estimate)", "Target L", "Target I")

    def grid(top, left, title, heads, rows_):
        put(f"{L(left)}{top}", title, True, align="left", fg=TEAL, size=12)
        for j, h in enumerate(heads): put(f"{L(left + j)}{top + 1}", h, True, NAVY, "FFFFFF", 10)
        for r, row in enumerate(rows_, top + 2):
            for j, v in enumerate(row): put(f"{L(left + j)}{r}", v, bg="FFFFFF", align="left" if j == 0 else "center")
    bands_ = ["Low", "Moderate", "High", "Critical"]
    grid(22, 1, "Risks by band", ["Band", "Current", "Target"], [(b_, f'=COUNTIF(tblRisk[Current Band],$A{24 + i})', f'=COUNTIF(tblRisk[Target Band],$A{24 + i})') for i, b_ in enumerate(bands_ + ["Unrated"])])
    grid(22, 5, "Controls", ["Status", "Count"], [(x, f"=COUNTIF(tblControls[Status],E{24 + i})") for i, x in enumerate(lists["Control Status"])])
    grid(22, 9, "Current risks by owner and band", ["Owner"] + bands_ + ["Total"], [(o, *[f"=COUNTIFS(tblRisk[Owner],$I{24 + i},tblRisk[Current Band],{c}$23)" for c in "JKLM"], f"=SUM(J{24 + i}:M{24 + i})") for i, o in enumerate(lists["Owner Role"])])
    grid(31, 9, "Actions by status and priority", ["Status", "P1", "P2", "P3", "Total", "Effort days"], [(x, *[f'=COUNTIFS(tblActions[Status],$I{33 + i},tblActions[Priority],{c}$32)' for c in "JKL"], f"=SUM(J{33 + i}:L{33 + i})", f"=SUMIF(tblActions[Status],$I{33 + i},tblActions[Effort Days])") for i, x in enumerate(lists["Action Status"])])
    put("A31", "Top five current risks", True, align="left", fg=TEAL, size=12)
    for c, h in zip("ABCDEFG", ["Threat", "Rank", "Risk ID", "Score", "Band", "Target", "Due"]): put(f"{c}32", h, True, NAVY, "FFFFFF", 10)
    for i in range(1, 6):
        r = 32 + i; g = lambda col: f"=INDEX(tblRisk[{col}],MATCH($B{r},tblRisk[Rank],0))"
        for c, v in zip("ABCDEFG", [g("Threat"), i, g("Risk ID"), g("Current Score"), g("Current Band"), g("Target Score"), g("Due Date")]): put(f"{c}{r}", v, bg="FFFFFF", align="left" if c == "A" else "center", fmt="yyyy-mm-dd" if c == "G" else None)
    colour_bands(ws, "E33:E37"); colour_bands(ws, "A24:A28")
    for anchor, title, cols, cats, colours in (("A40", "Risks by band: current and target", (2, 3), 1, (NAVY, "7FB8B0")), ("I40", "Control status", (6, 6), 5, (TEAL,))):
        ch = BarChart(); ch.type, ch.title, ch.height, ch.width, ch.gapWidth = "col", title, 7.5, 17, 60
        ch.add_data(Reference(ws, min_col=cols[0], max_col=cols[1], min_row=23, max_row=27 if cats == 1 else 28), titles_from_data=True)
        ch.set_categories(Reference(ws, min_col=cats, min_row=24, max_row=27 if cats == 1 else 28))
        for se, c in zip(ch.series, colours):
            se.graphicalProperties.solidFill = c
            se.dLbls = DataLabelList(); se.dLbls.showVal = True
            se.dLbls.showSerName = se.dLbls.showCatName = se.dLbls.showLegendKey = se.dLbls.showPercent = False
        ch.y_axis.delete, ch.x_axis.delete, ch.y_axis.majorGridlines = True, False, None
        if cats == 5: ch.legend = None
        else: ch.legend.position, ch.legend.overlay = "t", False
        ch.title.overlay = False
        ws.add_chart(ch, anchor)
    ws.page_setup.fitToHeight = 1
    wb.move_sheet("Lookups", offset=len(wb.sheetnames) - 3)
    for w in wb: w.sheet_properties.tabColor = TEAL if w.title in ("README", "Dashboard") else NAVY
    wb.active = 1
    for w in wb: w.sheet_view.tabSelected = w.title == "Dashboard"
    wb.properties.title, wb.properties.creator = "CITADEL Risk and Assurance Workbook (simulated)", "CITADEL portfolio project"
    wb.save(ROOT / "03_assessment" / "CITADEL_Risk_Assurance.xlsx")


if __name__ == "__main__":
    p = ROOT / "03_assessment" / "test_log.json"
    evidence_pack()
    workbook(json.loads(p.read_text()) if p.exists() else [("T00", "Not yet run", "", "", "", "", "")])
