"""Check the finished deliverables against the plan's acceptance criteria. Usage: python verify.py"""
import re
import sys
import warnings

import openpyxl
from docx import Document
from pptx import Presentation

import scenario as s

warnings.filterwarnings("ignore", message="Data Validation extension")
import build_reports as b  # noqa: E402  (loads figures from the recalculated workbook)

ROOT, T, bad = b.ROOT, b.T, []


def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok: bad.append(name)


def docx_text(p):
    d = Document(p)
    return "\n".join([x.text for x in d.sections[0].header.paragraphs + d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])


def xlsx_text(p):
    return "\n".join(str(c) for ws in openpyxl.load_workbook(p, data_only=True) for row in ws.iter_rows(values_only=True) for c in row if c is not None)


def pptx_text(sl):
    return "\n".join([x.text_frame.text for x in sl.shapes if x.has_text_frame] + [c.text for x in sl.shapes if x.has_table for r in x.table.rows for c in r.cells])


rep = docx_text(ROOT / "04_reporting" / "CITADEL_Audit_Risk_Report.docx")
slides = [pptx_text(x) for x in Presentation(ROOT / "05_briefing" / "CITADEL_Executive_Briefing.pptx").slides]
deck, f = "\n".join(slides), b.FACTS

for name, lo, hi in (("tblAssets", 8, 12), ("tblRisk", 12, 15), ("tblControls", 18, 24), ("tblEvidence", 15, 25)): check(f"{name} has {len(T[name])} rows (target {lo}-{hi})", lo <= len(T[name]) <= hi)
check("all six CSF functions represented", len({p["Function"] for p in T["tblProfile"]}) == 6)
check("all four CAF objectives represented", {c["CAF Ref"][0] for c in T["tblCAF"]} == set("ABCD"))
check("every live workbook check passes", all(r["Verdict"] == "PASS" for r in T["tblChecks"] + T["tblScoreTests"] + T["tblTests"]))
check("report counts match workbook", f"scored {f['risks']} risks: {f['critical']} critical, {f['high']} high and {f['moderate']} moderate" in rep and f["rate"] in rep and f"{f['open_actions']} of {len(T['tblActions'])} actions are open" in rep)
check("report risk table matches workbook", all(b.calc(r, "Current") in rep and b.calc(r, "Target") in rep and r["Threat"] in rep for r in b.TOP))
check("briefing has 5 slides and matching counts", len(slides) == 5 and f["rate"] in slides[0] and f"{b.CS['Evidenced']} of {b.APP}" in slides[2] and f"Treat the {f['critical']} critical" in slides[3])
check("top five risks on slide 2", all(r["Risk ID"] in slides[1] for r in b.TOP[:5]))
files = sorted((ROOT / "02_evidence").glob("E*"))
check("each non-missing evidence record has its file, and no extras", {x.name for x in files} == {e["Source File"] for e in T["tblEvidence"] if e["Status"] != "Missing"})
texts = {x.name: xlsx_text(x) if x.suffix == ".xlsx" else docx_text(x) for x in files}
texts |= {"report": rep, "deck": deck, "workbook": xlsx_text(ROOT / "03_assessment" / "CITADEL_Risk_Assurance.xlsx")}
check("every file is marked as simulated", all("SIMULATED PORTFOLIO CASE STUDY" in x for x in texts.values()) and all("SIMULATED" in x for x in slides))
check("no email addresses in any file", not any(re.search(r"[\w.]+@[\w-]+\.\w", x) for x in texts.values()))

# five findings traced back to rows in the evidence files, read from disk
def rows(eid):
    p = next(ROOT.glob(f"02_evidence/{eid}_*.xlsx")); g = list(openpyxl.load_workbook(p).active.iter_rows(min_row=5, values_only=True)); return [dict(zip(g[0], r)) for r in g[1:]]


risk = {r["Finding ID"]: r["Weakness"] for r in T["tblFindings"]}
no_mfa, od, late = sum(r["MFA enforced"] == "No" for r in rows("E02")), sum(r["Within 12 months"] == "No" for r in rows("E07")), sum(r["Actual triage (h)"] > r["Triage target (h)"] for r in rows("E08"))
anon, enc = sum(r["Audience"] == "Anyone with the link" for r in rows("E16")), sum(r["Disk encryption"] == "Off" for r in rows("E15"))
for fid, start in (("F01", f"{no_mfa} of {len(rows('E02'))} accounts"), ("F05", f"{od} of 80 staff"), ("F06", f"{late} of 30 sampled"), ("F10", f"{anon} of 40 sharing"), ("F07", f"At baseline {enc} of 84")): check(f"{fid} traces to its evidence file ({start})", risk[fid].startswith(start))
sys.exit(1 if bad else 0)
