"""Write the Word report and PowerPoint briefing from the recalculated workbook. Usage: python build_reports.py"""
from collections import Counter

import openpyxl
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor as PC
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt as PPt

import scenario as s
from build_workbook import BANDS, NAVY, PALE, ROOT, TEAL, band


def load():
    """Read every named table, with calculated values, from the workbook."""
    wb = openpyxl.load_workbook(ROOT / "03_assessment" / "CITADEL_Risk_Assurance.xlsx", data_only=True)
    out = {}
    for ws in wb:
        for t in ws.tables.values():
            rows = [[c.value for c in r] for r in ws[t.ref]]
            out[t.name] = [dict(zip(rows[0], r)) for r in rows[1:]]
    return out


T = load()
R = {r["Risk ID"]: r for r in T["tblRisk"]}
TOP = sorted(R.values(), key=lambda r: r["Rank"])
CUR, TGT = Counter(r["Current Band"] for r in TOP), Counter(r["Target Band"] for r in TOP)
CS = Counter(c["Status"] for c in T["tblControls"])
APP = len(T["tblControls"]) - CS["Not applicable"]
RATE = f"{CS['Evidenced'] / APP:.1%}"
ACT = Counter(a["Status"] for a in T["tblActions"])
OPEN = len(T["tblActions"]) - ACT["Complete"]
OPEN_DAYS = sum(a["Effort Days"] for a in T["tblActions"] if a["Status"] != "Complete")
P1 = [a for a in T["tblActions"] if a["Priority"] == "P1" and a["Status"] != "Complete"]
JAN = [a for a in T["tblActions"] if a["Status"] != "Complete" and a["Due Date"].date() <= s.D(2027, 1, 31)]
JAN_DAYS = sum(a["Effort Days"] for a in JAN)
ATTACKED = len({m["Item ID"] for m in T["tblMapping"] if m["Framework"] == "MITRE ATT&CK"})
CAFC = Counter(c["Indicative View"] for c in T["tblCAF"])
day = lambda d: f"{d.day} {d:%b %Y}"
calc = lambda r, k: f"{r[k + ' L']} x {r[k + ' I']} = {r[k + ' Score']}"
FACTS = {"risks": len(TOP), "critical": CUR["Critical"], "high": CUR["High"], "moderate": CUR["Moderate"], "rate": RATE, "open_actions": OPEN, "open_days": OPEN_DAYS}

CASES = [
    ("R01", "Identity: accounts without MFA", {
        "Decision requested": "Approve MFA on every account, including service and supplier accounts, by the due date.",
        "Business objective": "Keep customer communication running and protect customer data.",
        "Scenario and evidence": f"{s.S['no_mfa']} of {s.S['accounts']} accounts had no MFA (E02), against a policy that requires it on all accounts (E03). After a pilot, {s.S['rt_mfa']} still had none (E19).",
        "Uncertainty": "The roster shows enforcement, not whether anyone has misused an account.",
        "Verification": R["R01"]["Verification Criterion"], "Decision record": "Simulated: treatment proposed, not accepted. Review when the next retest is available."}),
    ("R02", "Operational recovery: restore not proven", {
        "Decision requested": "Fund a full restore exercise and release one day of Operations time.",
        "Business objective": "Restore booking and dispatch within 8 hours.",
        "Scenario and evidence": "The February restore test was not performed. The August test was stopped at 11 hours with dispatch incomplete (E06). The manual process covers about one shift (E18).",
        "Uncertainty": "The cause of the slow restore is not recorded, so the first exercise may also fail.",
        "Verification": R["R02"]["Verification Criterion"], "Decision record": "Simulated: treatment proposed. The score stays at 20 until a restore meets the criterion. 8 is a target only."}),
    ("R04", "Supplier access: standing privilege", {
        "Decision requested": "Approve quarterly supplier access review and a 90-day expiry rule.",
        "Business objective": "Keep specialist support without leaving permanent access open.",
        "Scenario and evidence": f"{s.S['sup_priv']} of {s.S['sup']} supplier accounts are privileged and {s.S['sup_noexp']} have no expiry (E02). No review is on file (E10).",
        "Uncertainty": "Session activity was not reviewed, so use of the access is unknown.",
        "Verification": R["R04"]["Verification Criterion"] + " Exit steps are documented.", "Decision record": "Simulated: treatment proposed. Closure needs the signed review and the expiry list."})]


# -------------------------------------------------------------------- Word
def shade(cell, hex_):
    e = OxmlElement("w:shd"); e.set(qn("w:val"), "clear"); e.set(qn("w:fill"), hex_); cell._tc.get_or_add_tcPr().append(e)


def report():
    d = Document(); sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = d.styles["Normal"]; st.font.name, st.font.size = "Calibri", Pt(10.5); st.paragraph_format.space_after = Pt(5)
    for i, (sz, c) in enumerate([(15, NAVY), (12, TEAL)], 1):
        h = d.styles[f"Heading {i}"]; h.font.name, h.font.size, h.font.color.rgb, h.font.bold = "Calibri", Pt(sz), RGBColor.from_string(c), True
        f = h.element.rPr.rFonts
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): f.attrib.pop(qn(a), None); h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(11), Pt(4)
    sec.header.paragraphs[0].text = "SIMULATED PORTFOLIO CASE STUDY | fictional company and synthetic evidence"
    fp = sec.footer.paragraphs[0]; fp.add_run("CITADEL audit and risk case report | page ")
    for typ, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        run = fp.add_run()
        e = OxmlElement("w:fldChar" if typ else "w:instrText")
        if typ: e.set(qn("w:fldCharType"), typ)
        else: e.text = txt
        run._r.append(e)

    H = lambda t, l=1: d.add_heading(t, l)
    P = lambda t, style=None: d.add_paragraph(t, style)

    def tab(heads, rows, widths, colour=None, size=9):
        t = d.add_table(rows=1, cols=len(heads)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        e = OxmlElement("w:tblHeader"); t.rows[0]._tr.get_or_add_trPr().append(e)
        for r, row in enumerate([heads] + rows):
            cells = t.rows[0].cells if r == 0 else t.add_row().cells
            e = OxmlElement("w:cantSplit"); t.rows[r]._tr.get_or_add_trPr().append(e)
            for c, v in enumerate(row):
                cells[c].width = Cm(widths[c]); p = cells[c].paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = len(rows) < 12 and r < len(rows); run = p.add_run(str(v)); run.font.size = Pt(size)
                if r == 0: shade(cells[c], NAVY); run.bold = True; run.font.color.rgb = RGBColor(255, 255, 255)
                elif colour and c == colour: shade(cells[c], BANDS[band(int(str(v).split("=")[-1].split()[0]))])
        d.add_paragraph().paragraph_format.space_after = Pt(2)

    t = d.add_paragraph(); r = t.add_run("CITADEL: audit and risk case report"); r.bold, r.font.size, r.font.color.rgb = True, Pt(22), RGBColor.from_string(NAVY)
    P(f"HarbourLink Services (fictional) | position as of {day(s.AS_OF)} | version 1.0 | prepared by the portfolio author as a simulated assessor")
    H("1. Summary")
    P(f"HarbourLink can take bookings and dispatch vehicles, but it has not shown that it can recover those services within its own 8-hour target. That is the highest risk. Accounts without MFA and customer files shared by open link come next.")
    P(f"This exercise scored {len(TOP)} risks: {CUR['Critical']} critical, {CUR['High']} high and {CUR['Moderate']} moderate. Evidence supports {CS['Evidenced']} of {APP} applicable controls ({RATE}). A further {CS['Partial']} are partial, {CS['Missing']} are missing and {CS['Not assessed']} was not assessed.")
    P(f"Management is asked to approve {len(JAN)} actions due in January 2027 ({JAN_DAYS} estimated working days) and one full restore exercise by {day(R['R02']['Due Date'])}. If every treatment works, {TGT['High']} risks would still be high: portal compromise and ransomware reaching backups. Those targets are estimates until they are retested.")
    H("2. Scope and method")
    P("HarbourLink is an invented UK logistics support firm with 80 staff. The scope is the 10 assets behind booking and dispatch: email and accounts, the hosted portal, the dispatch database, laptops, backups, event records, supplier support, governance records, shared storage and the office network. There was no scanning, live system, real person or client data.")
    P("Each risk is scored as likelihood x impact on 1 to 5 scales. Low is 1-4, moderate 5-9, high 10-15 and critical 16-25. Inherent scores assume no controls. Current scores rest on the simulated evidence. Target scores are estimates. A target becomes the current score only when a simulated retest meets its criterion. The scores rank risks. They are not probabilities or costs.")
    P("Each control was checked against one written criterion and marked Evidenced, Partial, Missing, Not assessed or Not applicable. Only Not applicable controls are left out of the evidenced rate.")
    P("Applicability note: a fictional logistics firm does not automatically fall under the NIS Regulations 2018 or defence security requirements. Scope depends on sector, service and size thresholds. The Cyber Security and Resilience Bill was reported to be awaiting Royal Assent in December 2026, so a real firm would need to check its position. The CAF is used here as guidance on resilience. It is not a declaration of statutory compliance.")
    H("3. Evidence")
    ec = Counter(e["Status"] for e in T["tblEvidence"])
    P(f"The pack holds {len(T['tblEvidence'])} records: {ec['Available']} available, {ec['Simulated']} simulated retests and {ec['Missing']} missing. The author created all of them. The records that drive the main conclusions are below.")
    ev = {e["Evidence ID"]: e for e in T["tblEvidence"]}
    tab(["ID", "Record", "Reviewed", "What it shows"], [[k, ev[k]["Title"], ev[k]["Records Reviewed"], ev[k]["Notes"]] for k in ("E02", "E04", "E06", "E10", "E12", "E16", "E17", "E19", "E20")], [1.3, 5.2, 1.9, 8.6])
    P("E17, the incident exercise notes, was requested but not provided. This is recorded as an uncertainty and lowers confidence in R11. It does not prove that no exercise took place.")
    H("4. Key risks")
    tab(["ID", "Risk", "Current", "Target", "Owner", "Due"], [[r["Risk ID"], r["Threat"], calc(r, "Current"), calc(r, "Target"), r["Owner"], day(r["Due Date"])] for r in TOP], [1.2, 5.2, 2.5, 2.5, 3.4, 2.2], colour=2)
    P("R07 shows how a score moves. Laptop encryption was 3 x 4 = 12 at baseline. The simulated retest found all 84 laptops encrypted and accounted for, so the current score is now 8. R01 shows the opposite: its retest still found 3 accounts without MFA, so it stays at 16.")
    P("R13, loss of the single office internet link, is proposed for acceptance at 9. Three outages in 2026 lasted 265 minutes in total and the paper process covered the longest. The acceptance should be reviewed if there are more than 4 outages, or one longer than 4 hours, in 12 months.")
    H("5. Control and framework findings")
    P(f"The {CS['Missing']} missing controls are restore capability (C08), supplier privileged access review (C09), backup isolation (C16) and incident exercising (C17). Three of the four concern recovery or response, which supports R02 as the first priority.")
    fx = {}
    for p in T["tblProfile"]: fx.setdefault(p["Function"], Counter())[p["Current Profile"]] += 1
    tab(["NIST CSF 2.0 function", "Outcomes selected", "Evidenced", "Partial", "Missing", "Not assessed"], [[k, sum(v.values()), v["Evidenced"], v["Partial"], v["Missing"], v["Not assessed"]] for k, v in fx.items()], [4.6, 3.2, 2.3, 2.1, 2.1, 2.7])
    P(f"The CAF 4.0 view covers {len(T['tblCAF'])} of 41 contributing outcomes across all four objectives. NCSC guidance says one 'not achieved' indicator would normally justify that result. On that basis the indicative view is not achieved for {CAFC['Not achieved']} outcomes and not determined for {CAFC['Not determined']} (alert triage and the response plan). This is an indicative reading of synthetic evidence, not an official CAF assessment.")
    P(f"ISO/IEC 27001:2022 is used only for broad themes from the public overview, such as access management and supplier relationships. The full standard was not accessed, and no clause or Annex A numbers are claimed. MITRE ATT&CK Enterprise v20.2 gives threat context for {ATTACKED} risks. For example, R03 maps to T1190, Exploit Public-Facing Application. A mapping describes plausible behaviour, not something that happened.")
    H("6. Risk cases for management")
    for rid, title, f in CASES:
        r = R[rid]; H(f"{rid} {title}", 2)
        body = dict(f); ver, rec = body.pop("Verification"), body.pop("Decision record")
        rows = [[k, v] for k, v in body.items()] + [["Current score", f"{calc(r, 'Current')}, {r['Current Band'].lower()}. {r['Scoring Rationale']}"], ["Target residual risk", f"{calc(r, 'Target')}, {r['Target Band'].lower()} (estimate)"],
            ["Owner and due date", f"{r['Owner']}, {day(r['Due Date'])}"], ["Verification criteria", ver], ["Decision", rec]]
        tab(["Item", "Record"], rows, [3.8, 13.2])
        tab(["Option", "Effort (days)", "Estimated score", "Trade-off"], [[o["Option"] + (" (recommended)" if o["Recommended"] == "Yes" else ""), o["Effort Days"], o["Estimated Score"], o["Trade-off"]] for o in T["tblOptions"] if o["Risk ID"] == rid], [6, 2.2, 2.6, 6.2], colour=2)
    H("7. Action plan")
    P(f"{OPEN} of {len(T['tblActions'])} actions are open, with an estimated {OPEN_DAYS} working days of effort. Priority follows the current risk score: P1 for critical, P2 for high, P3 for moderate. Actions due by the end of February are listed here. The workbook holds the full list and the verification criteria.")
    tab(["ID", "Risk", "Action", "Owner", "Priority", "Days", "Due"], [[a["Action ID"], a["Risk ID"], a["Action"], a["Owner"], a["Priority"], a["Effort Days"], day(a["Due Date"])] for a in sorted(T["tblActions"], key=lambda a: (a["Due Date"], a["Priority"])) if a["Status"] != "Complete" and a["Due Date"].date() <= s.D(2027, 2, 28)], [1.6, 1.2, 6.6, 3.2, 1.5, 1.1, 2.2], size=8.5)
    H("8. Limitations")
    for x in ("One author created the company, the evidence and the assessment. There is no independence and no assurance is given.", "Scores, effort and dates are assumptions. A different assessor could reasonably choose scores one point higher or lower.",
              "Small samples, such as 15 changes and 25 bookings, cannot show how often a problem occurs.", "The workbook checks confirm links and arithmetic. They cannot confirm that a judgement is right.", "A manual spot-check of five rows by a second person is still outstanding."):
        P(x, "List Bullet")
    H("9. Sources")
    for x in (f"NIST Cybersecurity Framework 2.0, CSWP 29 (2024): {s.CSF_URL}", f"NCSC Cyber Assessment Framework 4.0 (August 2025): {s.CAF_URL}", f"ISO/IEC 27001:2022 public overview: {s.ISO_URL}", "MITRE ATT&CK Enterprise v20.2: https://attack.mitre.org/",
              "Government Cyber Security Strategy 2022 to 2030: https://www.gov.uk/government/publications/government-cyber-security-strategy-2022-to-2030"): P(x, "List Bullet")
    P("Access dates, versions and limits are in 01_research/source_log.md.")
    d.core_properties.title, d.core_properties.author = "CITADEL audit and risk case report (simulated)", "CITADEL portfolio project"
    d.save(ROOT / "04_reporting" / "CITADEL_Audit_Risk_Report.docx")


# -------------------------------------------------------------- PowerPoint
def briefing():
    pr = Presentation(); pr.slide_width, pr.slide_height = Inches(13.333), Inches(7.5)
    C = lambda h: PC.from_string(h)

    def text(sl, x, y, w, h, paras, size=16, color=NAVY, bold=False, align=None, anchor=None, bg=None):
        b = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)) if bg else sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if bg: b.fill.solid(); b.fill.fore_color.rgb = C(bg); b.line.fill.background(); b.shadow.inherit = False
        tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor or MSO_ANCHOR.TOP
        for i, p_ in enumerate([paras] if isinstance(paras, str) else paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align or PP_ALIGN.LEFT; p.space_after = PPt(6)
            r = p.add_run(); r.text = p_; r.font.size, r.font.bold, r.font.color.rgb, r.font.name = PPt(size), bold, C(color), "Calibri"
        return b

    def slide(title, notes, k):
        sl = pr.slides.add_slide(pr.slide_layouts[5])
        t = sl.shapes.title; t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.4), Inches(12.1), Inches(1.0)
        t.text = title; p = t.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT; t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE; t.text_frame.word_wrap = True
        p.runs[0].font.size, p.runs[0].font.bold, p.runs[0].font.color.rgb, p.runs[0].font.name = PPt(28), True, C(NAVY), "Calibri"
        text(sl, 0.6, 7.0, 12.1, 0.35, f"SIMULATED PORTFOLIO CASE STUDY | HarbourLink Services is fictional | position as of {day(s.AS_OF)} | {k}", 11, "55656F")
        sl.notes_slide.notes_text_frame.text = notes
        return sl

    def tbl(sl, x, y, widths, rows, size=13, rowh=0.45, colour=None):
        g = sl.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(rowh * len(rows))).table
        for c, w in enumerate(widths): g.columns[c].width = Inches(w)
        for r, row in enumerate(rows):
            g.rows[r].height = Inches(rowh)
            for c, v in enumerate(row):
                ce = g.cell(r, c); ce.text = str(v); ce.vertical_anchor = MSO_ANCHOR.MIDDLE; ce.margin_top = ce.margin_bottom = Inches(0.03); ce.fill.solid()
                ce.fill.fore_color.rgb = C(NAVY if r == 0 else BANDS[band(int(v))] if colour and c in colour else "FFFFFF" if r % 2 else "F4F7F8")
                f = ce.text_frame.paragraphs[0].runs[0].font; f.size, f.bold, f.name, f.color.rgb = PPt(size), r == 0, "Calibri", C("FFFFFF" if r == 0 else NAVY)

    sl = slide("We need a decision on recovery, sign-in security and file sharing",
        f"HarbourLink is a fictional firm of 80 staff. The question for the board is whether to approve the January actions and the restore exercise. Of {len(TOP)} risks, {CUR['Critical']} are critical. The restore test failed at 11 hours against an 8-hour target, and the manual process lasts about one shift. All evidence is synthetic.", 1)
    text(sl, 0.6, 1.5, 6.2, 0.4, "Where the business stands", 18, TEAL, True)
    text(sl, 0.6, 2.0, 6.2, 3.6, ["HarbourLink has 80 staff. Booking and dispatch depend on a hosted portal, one database and one support supplier.",
        "The last restore attempt was stopped at 11 hours. The target is 8 hours, and paper dispatch lasts about one shift.", f"{s.S['no_mfa']} of {s.S['accounts']} accounts had no second sign-in step. {s.S['ln_any']} of {s.S['ln']} file links worked for anyone."], 18)
    for i, (n_, lab) in enumerate([(CUR["Critical"], "critical risks"), (CUR["High"], "high risks"), (RATE, "of applicable controls evidenced")]):
        text(sl, 7.3 + i * 1.85, 1.5, 1.7, 1.0, str(n_), 30, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, PALE); text(sl, 7.3 + i * 1.85, 2.5, 1.7, 0.7, lab, 13, "55656F", align=PP_ALIGN.CENTER)
    text(sl, 7.3, 3.4, 5.4, 2.9, ["Decision requested", f"1. Approve {len(JAN)} January actions, about {JAN_DAYS} working days.", f"2. Release Operations for a full restore exercise by {day(R['R02']['Due Date'])}.", "3. Agree a risk appetite statement at the 20 January review."], 18, "FFFFFF", False, None, MSO_ANCHOR.MIDDLE, NAVY)

    sl = slide("Recovery is the highest risk, and three risks are critical", "Read the grid from bottom left to top right. Each number is a count of risks. The top five are on the right. A score ranks risks; it is not a probability or a cost. R02 stays at 20 because no restore test has met the criterion.", 2)
    text(sl, 0.6, 1.5, 5.4, 0.4, "Current risks by likelihood and impact", 18, TEAL, True)
    grid = Counter((r["Current L"], r["Current I"]) for r in TOP)
    for l in range(5, 0, -1):
        y = 2.1 + (5 - l) * 0.78
        text(sl, 0.95, y, 0.4, 0.72, str(l), 14, "55656F", True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        for i in range(1, 6): text(sl, 1.4 + (i - 1) * 0.92, y, 0.86, 0.72, str(grid[l, i] or ""), 20, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, BANDS[band(l * i)])
    for i in range(1, 6): text(sl, 1.4 + (i - 1) * 0.92, 6.0, 0.86, 0.35, str(i), 14, "55656F", True, PP_ALIGN.CENTER)
    text(sl, 1.4, 6.35, 4.6, 0.35, "Impact (1 to 5)", 13, "55656F", align=PP_ALIGN.CENTER)
    v = text(sl, -1.35, 3.85, 4.0, 0.35, "Likelihood (1 to 5)", 13, "55656F", align=PP_ALIGN.CENTER); v.rotation = -90
    effect = {"R02": "Bookings stop; dispatch runs on paper for one shift", "R01": "Customer mail and data exposed", "R10": "Customer files readable by anyone with a link", "R03": "Portal down or customer data taken", "R15": "Live systems and backups lost together"}
    tbl(sl, 6.5, 1.6, [0.7, 2.2, 0.8, 2.5], [["ID", "Risk", "Score", "What it means"]] + [[r["Risk ID"], r["Threat"], r["Current Score"], effect[r["Risk ID"]]] for r in TOP[:5]], 14, 0.78, {2})

    sl = slide(f"Only {CS['Evidenced']} of {APP} applicable controls are fully evidenced", "Partial means some of the criterion is supported. Missing means the evidence is absent or shows the control did not work. We did not assess one control. The four missing controls are listed. Framework links to NIST CSF, CAF and ISO themes are in the workbook. This is not a compliance result.", 3)
    cd = CategoryChartData(); cats = ["Evidenced", "Partial", "Missing", "Not assessed"]; cd.categories = cats; cd.add_series("Controls", [CS[c] for c in cats])
    text(sl, 0.6, 1.5, 5.5, 0.4, "Applicable controls by status", 18, TEAL, True)
    ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(2.0), Inches(5.6), Inches(4.6), cd).chart
    ch.has_legend = ch.has_title = False; ch.value_axis.visible = ch.value_axis.has_major_gridlines = False; pl = ch.plots[0]; pl.gap_width = 60; pl.has_data_labels = True
    pl.data_labels.font.size = PPt(16); pl.data_labels.font.bold = True; ch.category_axis.tick_labels.font.size = PPt(14); pl.series[0].format.fill.solid(); pl.series[0].format.fill.fore_color.rgb = C(TEAL)
    names = {c["Control ID"]: c for c in T["tblControls"]}
    text(sl, 6.7, 1.5, 6, 0.4, "The four missing controls", 18, TEAL, True)
    tbl(sl, 6.7, 2.0, [2.5, 3.5], [["Control", "What we found"], ["Restore capability", "No passing test since August 2025"], ["Supplier access review", "No review on file; 5 of 6 accounts never expire"], ["Backup isolation", "Backups use the everyday admin identity"], ["Incident exercise", "No record provided, so this is unknown"]], 14, 0.6)
    text(sl, 6.7, 5.3, 6.0, 1.3, "Governance gap: no risk appetite is agreed, and 3 of 7 review actions had no owner.", 18, NAVY, False, None, MSO_ANCHOR.MIDDLE, PALE)

    sl = slide(f"Treat the {CUR['Critical']} critical risks first", "These actions address the three critical risks. We compared options. MFA for administrators only is cheaper but leaves most exposed mailboxes unprotected. A standby platform would shorten outages, but it takes about five times the effort of a restore exercise and would still need testing. Effort is an assumption.", 4)
    tbl(sl, 0.6, 1.6, [0.8, 6.2, 2.2, 1.2, 1.6], [["Risk", "Action", "Owner", "Days", "Due"]] + [[a["Risk ID"], a["Action"], a["Owner"], a["Effort Days"], day(a["Due Date"])] for a in sorted(P1, key=lambda a: a["Due Date"])], 15, 0.62)
    text(sl, 0.6, 5.0, 5.85, 1.6, ["Why not only protect administrators?", "It costs 1 day instead of 5, but most of the exposed mailboxes stay open."], 16, NAVY, False, None, MSO_ANCHOR.MIDDLE, PALE)
    text(sl, 6.75, 5.0, 5.85, 1.6, ["Why not buy a standby platform?", "It takes about 25 days instead of 5, and recovery would still need testing."], 16, NAVY, False, None, MSO_ANCHOR.MIDDLE, PALE)

    sl = slide(f"{TGT['High']} risks stay high even if every treatment works", f"The target bars are estimates. They become current only after a retest. R03 and R15 stay at 10 because their impact is severe. R13 is proposed for acceptance at 9 with review triggers. There are {OPEN} open actions with about {OPEN_DAYS} working days of effort.", 5)
    cd = CategoryChartData(); bs = ["Low", "Moderate", "High", "Critical"]; cd.categories = bs; cd.add_series("Current", [CUR[b] for b in bs]); cd.add_series("Target (estimate)", [TGT[b] for b in bs])
    text(sl, 0.6, 1.5, 6, 0.4, "Number of risks by band", 18, TEAL, True)
    ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(2.0), Inches(5.8), Inches(4.6), cd).chart
    ch.has_title = False; ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False; ch.legend.font.size = PPt(14); ch.value_axis.visible = ch.value_axis.has_major_gridlines = False
    pl = ch.plots[0]; pl.gap_width = 60; pl.has_data_labels = True; pl.data_labels.font.size = PPt(14); ch.category_axis.tick_labels.font.size = PPt(14)
    for se, c in zip(pl.series, (NAVY, "7FB8B0")): se.format.fill.solid(); se.format.fill.fore_color.rgb = C(c)
    text(sl, 6.8, 1.5, 6, 0.4, "Owners and review", 18, TEAL, True)
    own = Counter(a["Owner"] for a in T["tblActions"] if a["Status"] != "Complete"); od = Counter()
    for a in T["tblActions"]:
        if a["Status"] != "Complete": od[a["Owner"]] += a["Effort Days"]
    tbl(sl, 6.8, 2.0, [3.0, 1.4, 1.4], [["Owner", "Open actions", "Days"]] + [[k, v, od[k]] for k, v in own.most_common()], 14, 0.4)
    text(sl, 6.8, 4.6, 5.8, 2.0, ["Still high at target: portal compromise (R03) and ransomware reaching backups (R15), both 10.", "Accept with triggers: single internet link (R13), 9.", "Next review: 20 January 2027. Scores change only after a retest."], 16, NAVY, False, None, MSO_ANCHOR.MIDDLE, PALE)
    pr.core_properties.title = "CITADEL executive briefing (simulated)"; pr.core_properties.author = pr.core_properties.last_modified_by = "CITADEL portfolio project"
    pr.save(ROOT / "05_briefing" / "CITADEL_Executive_Briefing.pptx")


if __name__ == "__main__":
    report(); briefing(); print(FACTS, len(JAN), JAN_DAYS, len(P1))
