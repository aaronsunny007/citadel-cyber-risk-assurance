"""Recalculate the workbook in desktop Excel, run T01-T06 on it and save test_log.json. Windows with Excel only.

Edits made by the tests are never saved.
"""
import json
import re
import sys
import time
import zipfile
from pathlib import Path

import pywintypes
import win32com.client as com

import scenario as s
from build_workbook import ROOT, band



def busy_retry(fn):
    """Excel rejects calls while it is still starting up; wait and try again for up to 10 seconds."""
    for i in range(20):
        try: return fn()
        except pywintypes.com_error as e:
            if e.hresult != -2147418111 or i == 19: raise
            time.sleep(0.5)


path = ROOT / "03_assessment" / "CITADEL_Risk_Assurance.xlsx"
xl = com.DispatchEx("Excel.Application")
xl.Visible = xl.DisplayAlerts = False
try:
    wb = busy_retry(lambda: xl.Workbooks.Open(str(path))); busy_retry(xl.CalculateFull); busy_retry(lambda: wb.Save())
    T = {t.Name: t for w in wb.Worksheets for t in w.ListObjects}
    col = lambda t, c: T[t].ListColumns(c).DataBodyRange
    vals = lambda t, c: [r[0] for r in col(t, c).Value]
    cell = lambda t, key, c: col(t, c).Cells(vals(t, T[t].ListColumns(1).Name).index(key) + 1, 1)
    dash = wb.Worksheets("Dashboard")
    rate = lambda: dash.Range("I6").Value
    chk = lambda name: vals("tblChecks", "Actual")[vals("tblChecks", "Check").index(name)]

    # COM returns cell errors as large negative integers; reading whole ranges keeps this fast
    errors = [(w.Name, v) for w in wb.Worksheets for row in w.UsedRange.Value for v in row if isinstance(v, int) and v < -2146826200]
    sv, cv = vals("tblScoreTests", "Verdict"), vals("tblChecks", "Verdict")

    def attempt(t, key, c, new, read):
        x = cell(t, key, c); old = x.Value; x.Value = new; xl.Calculate(); got = read(); x.Value = old; xl.Calculate(); return got

    r1 = lambda: cell("tblRisk", "R01", "Current Band").Value
    t2 = {str(v): attempt("tblRisk", "R01", "Current L", v, r1) for v in (None, 0, 6)}
    dv_type = cell("tblRisk", "R01", "Current L").Validation.Type
    dup = attempt("tblRisk", "R02", "Risk ID", "R01", lambda: chk("Duplicate risk IDs"))
    orphan = attempt("tblRisk", "R02", "Evidence ID", "E99", lambda: chk("Risks with unknown evidence"))
    before = rate()
    to_missing = attempt("tblControls", "C10", "Status", "Missing", rate)
    na_in = attempt("tblControls", "C22", "Status", "Not assessed", rate)
    unassessed = attempt("tblControls", "C23", "Status", "Evidenced", rate)
    early = attempt("tblRisk", "R01", "Current L", 2, lambda: chk("Retested risks whose current score differs from the retest decision"))
    restored = rate() == before and all(v == "PASS" for v in vals("tblChecks", "Verdict"))

    # T06: recompute everything from the source data without using the workbook formulas
    cur = {r[0]: r[8][0] * r[8][1] for r in s.RISKS}
    got = dict(zip(vals("tblRisk", "Risk ID"), vals("tblRisk", "Current Score")))
    gb = dict(zip(vals("tblRisk", "Risk ID"), vals("tblRisk", "Current Band")))
    same = got == cur and all(gb[k] == band(v) for k, v in cur.items())
    crit = sum(v >= 16 for v in cur.values()); high = sum(10 <= v <= 15 for v in cur.values())
    kp = (dash.Range("C6").Value, dash.Range("E6").Value)
    wb.Close(False)
finally:
    xl.Quit()

# Excel stores the local folder path in the file; remove it so it is not published
with zipfile.ZipFile(path) as z: parts = [(i, z.read(i)) for i in z.infolist()]
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
    for i, data in parts: z.writestr(i, re.sub(rb"<mc:AlternateContent[^>]*>(?:(?!</mc:AlternateContent>).)*absPath.*?</mc:AlternateContent>", b"", data, flags=re.S) if i.filename == "xl/workbook.xml" else data)

ok = lambda c: "PASS" if c else "FAIL"
n = len(s.RISKS)
log = [
    ("T01", "Score boundaries", "1x1=1 Low; 2x4=8 Moderate; 3x5=15 High; 4x4=16 Critical; 5x5=25 Critical", "Live scoring rows below, including the band edges 4, 5, 9 and 10", f"{sv[:9].count('PASS')} of 9 rows match", ok(sv[:9] == ["PASS"] * 9), "None"),
    ("T02", "Incomplete inputs", "Blank or out-of-range likelihood gives Unrated, never zero", "Entered blank, 0 and 6 for R01 in Excel, then restored it. Five live rows below repeat the check", f"Blank: {t2['None']}; 0: {t2['0']}; 6: {t2['6']}. Live rows passing: {sv[9:].count('PASS')} of 5", ok(set(t2.values()) == {"Unrated"} and sv[9:] == ["PASS"] * 5 and dv_type == 1), "Pasting can bypass the 1-5 entry rule, so the formula also rejects bad values"),
    ("T03", "Evidence integrity", "All IDs resolve; duplicates are flagged; missing evidence is labelled", "Live checks, then a duplicate risk ID and an unknown evidence ID were entered on purpose", f"All live checks pass. Duplicate flagged {dup:.0f} rows; unknown evidence flagged {orphan:.0f} row. E17 is labelled Missing", ok(all(v == 'PASS' for v in cv) and dup == 2 and orphan == 1), "E17 is still outstanding"),
    ("T04", "Control assessment", "Missing or unassessed is not counted as Evidenced; Not applicable leaves the denominator", "Changed the status of C10, C22 and C23 one at a time and read the dashboard", f"Base {before:.1%}. C10 to Missing: {to_missing:.1%}. C22 to Not assessed: {na_in:.1%}. C23 to Evidenced: {unassessed:.1%}", ok([round(x, 6) for x in (before, to_missing, na_in, unassessed)] == [round(x, 6) for x in (5 / 23, 4 / 23, 5 / 24, 6 / 23)] and restored), "C23 has not been assessed"),
    ("T05", "Mitigation retest", "Current score changes only when a simulated retest meets its criterion; both snapshots kept", "Compared R01 and R07 retests, then lowered R01 without support", f"R01 failed its retest and stays at {got['R01']:.0f}. R07 met it and moved from 12 to {got['R07']:.0f}. The unsupported change was flagged ({early:.0f})", ok(got["R01"] == 16 and got["R07"] == 8 and early == 1), "R02 has no retest, so 8 is a target only"),
    ("T06", "Report consistency", "Dashboard and reports match the worksheets; risks and actions link to evidence and owners", f"Recomputed all {n} scores outside Excel. verify.py compares report and briefing figures", f"{n} of {n} scores and bands match. Critical {kp[0]:.0f}, high {kp[1]:.0f}" if same else "Mismatch", ok(same and kp == (crit, high) and not errors), "The five-row manual spot-check by a second person has not been done"),
]
(ROOT / "03_assessment" / "test_log.json").write_text(json.dumps(log, indent=1))
for r in log: print(r[0], r[5], "|", r[4])
print("formula errors:", errors, "| live checks failing:", [c for c, v in zip(range(99), cv) if v != "PASS"])
sys.exit(any(r[5] != "PASS" for r in log) or bool(errors))
