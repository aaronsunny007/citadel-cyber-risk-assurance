"""CITADEL scenario data. Everything here is invented for a SIMULATED PORTFOLIO CASE STUDY.

Figures quoted in findings are computed from the evidence rows below, never typed in twice.
"""
from datetime import date as D, timedelta

BANNER = "SIMULATED PORTFOLIO CASE STUDY - fictional company, synthetic data, no real assurance given"
AS_OF = D(2026, 12, 30)
ASSESSOR = "Portfolio author (simulated assessor)"

# ---------------------------------------------------------------- evidence rows
E01 = [("Flow ID", "Source asset", "Destination asset", "Data", "Flow owner", "Last reviewed")] + [
    (f"DF{i:02}", s, d, data, owner, D(2026, 9, 14)) for i, (s, d, data, owner) in enumerate([
        ("A02", "A03", "Booking details", "Operations Director"), ("A03", "A04", "Dispatch schedule", "Operations Director"),
        ("A02", "A01", "Booking confirmations", "Operations Director"), ("A01", "A09", "Customer correspondence", "IT Manager"),
        ("A03", "A05", "Nightly database backup", "IT Manager"), ("A02", "A05", "Portal data backup", "IT Manager"),
        ("A04", "A06", "Endpoint security events", "IT Manager"), ("A01", "A06", "Sign-in events", "IT Manager"),
        ("A07", "A03", "Remote support sessions", "NOT RECORDED"), ("A09", "A07", "Fault reports with customer extracts", "NOT RECORDED"),
        ("A08", "A09", "Policies and approvals", "Compliance Lead"), ("A10", "A02", "Staff access to hosted portal", "IT Manager")], 1)]

_no_mfa = {4, 11, 19, 23, 31, 38, 46, 52, 67, 74}
E02 = [("Account ID", "Account type", "Role group", "MFA enforced", "Privileged", "Account status", "Employment/contract status", "Access expiry")]
for i in range(1, 81):
    grp = "Dispatch" if i <= 34 else "Customer service" if i <= 58 else "Finance and admin" if i <= 72 else "IT and management"
    E02.append((f"U{i:03}", "Staff", grp, "No" if i in _no_mfa else "Yes", "Yes" if i in (73, 74, 75) else "No", "Enabled",
                "Left" if i in (11, 38, 52) else "Current", "n/a"))
for i in range(1, 7):
    E02.append((f"S{i:02}", "Service/shared", "Integration", "No" if i in (2, 5) else "Yes", "Yes" if i in (1, 2) else "No", "Enabled", "Current", "n/a"))
for i in range(1, 7):
    E02.append((f"V{i:02}", "Supplier", "Third-party support", "No" if i in (3, 6) else "Yes", "Yes" if i <= 4 else "No", "Enabled", "Current",
                "None set" if i <= 5 else D(2027, 1, 31)))

E04 = [("Patch ID", "Asset", "Component", "Severity", "Released", "Applied", "Policy days", "Internet-facing", "Approved exception")]
for i, (a, c, sev, rel, lag, net) in enumerate([
        ("A02", "Portal web framework", "Critical", D(2026, 11, 3), None, "Yes"), ("A02", "Portal web server", "High", D(2026, 11, 10), None, "Yes"),
        ("A02", "Portal image library", "Medium", D(2026, 11, 17), 20, "Yes"), ("A02", "Portal TLS library", "High", D(2026, 10, 6), 9, "Yes"),
        ("A02", "Portal operating system", "High", D(2026, 10, 13), 11, "Yes"), ("A03", "Database engine", "High", D(2026, 11, 12), None, "No"),
        ("A03", "Database host OS", "High", D(2026, 10, 13), 12, "No"), ("A03", "Reporting connector", "Medium", D(2026, 9, 22), 25, "No"),
        ("A04", "Laptop OS cumulative update", "High", D(2026, 11, 10), 8, "No"), ("A04", "Laptop OS cumulative update", "High", D(2026, 10, 13), 7, "No"),
        ("A04", "Browser", "Critical", D(2026, 11, 19), 4, "No"), ("A04", "Browser", "High", D(2026, 10, 21), 5, "No"),
        ("A04", "PDF reader", "Medium", D(2026, 10, 14), 21, "No"), ("A04", "VPN client", "High", D(2026, 11, 5), None, "No"),
        ("A05", "Backup software", "High", D(2026, 11, 6), None, "No"), ("A05", "Backup host OS", "High", D(2026, 10, 13), 13, "No"),
        ("A06", "Log collector", "Medium", D(2026, 9, 30), 18, "No"), ("A06", "Log collector host OS", "High", D(2026, 10, 13), 13, "No"),
        ("A10", "Edge router firmware", "High", D(2026, 10, 2), 12, "Yes"), ("A10", "Wireless controller", "Medium", D(2026, 9, 18), 27, "No")], 1):
    E04.append((f"P{i:02}", a, c, sev, rel, rel + timedelta(lag) if lag else "Not applied", 14 if sev in ("Critical", "High") else 30, net,
                "Yes - expires 2027-01-15" if c == "VPN client" else "None"))

_bad_cfg = {"Legacy authentication blocked": ("A01", "Fail - enabled; exception expired (see E11)"),
            "Portal admin interface restricted to approved addresses": ("A02", "Fail - reachable from any address"),
            "Backup administration uses separate credentials": ("A05", "Fail - uses the everyday IT admin identity"),
            "Event records retained for 180 days": ("A06", "Fail - 30 days configured")}
E05 = [("Check ID", "Asset", "Expected setting", "Observed (simulated)", "Reviewed")] + [
    (f"K{i:02}", a, c, r, D(2026, 12, 4)) for i, (a, c, r) in enumerate(
        [(a, c, r) for c, (a, r) in _bad_cfg.items()] + [(a, c, "Pass") for a, c in [
            ("A01", "External email tagged"), ("A01", "Auto-forwarding to external addresses blocked"), ("A01", "Admin roles assigned by named group"),
            ("A02", "TLS enforced on all pages"), ("A02", "Default accounts disabled"), ("A02", "Session timeout set"),
            ("A03", "Database not reachable from the internet"), ("A03", "Application uses least-privilege account"), ("A04", "Screen lock at 10 minutes"),
            ("A04", "Host firewall on"), ("A04", "Endpoint protection on"), ("A05", "Backups encrypted at rest"), ("A05", "Backup failure alerts enabled"),
            ("A06", "Clock synchronisation enabled"), ("A10", "Guest wireless separated"), ("A10", "Router remote administration disabled")]], 1)]

E06 = [("Record ID", "Type", "Scope", "Date", "Result", "Target", "Notes")] + [
    (f"BK{m:02}", "Monthly backup job review", "A02 and A03", D(2026, m, 28), "Completed", "All jobs complete", "") for m in range(1, 13) if m < 12] + [
    ("RT01", "Restore test", "A02 and A03", D(2025, 8, 14), "Passed", "Restore within 8 h", "Restored in 6.5 h. Last successful full test."),
    ("RT02", "Restore test", "A02 and A03", D(2026, 2, 12), "NOT PERFORMED", "Restore within 8 h", "Postponed; no new date recorded."),
    ("RT03", "Restore test", "A03", D(2026, 8, 20), "FAILED", "Restore within 8 h", "Stopped at 11 h with the dispatch database still incomplete.")]

_overdue = {2, 5, 9, 14, 17, 22, 28, 33, 36, 41, 47, 50, 55, 60, 64, 70, 73, 79}
E07 = [("Staff ID", "Role group", "Last completed", "Within 12 months", "Outcome measure recorded")] + [
    (f"U{i:03}", E02[i][2], D(2025, 6, 1) + timedelta(i) if i in _overdue else D(2026, 3, 2) + timedelta(i), "No" if i in _overdue else "Yes", "None - completion only")
    for i in range(1, 81)]

_late, _blank = {3, 7, 11, 14, 18, 21, 22, 26, 29}, {7, 18, 22, 29}
E08 = [("Event ID", "Date", "Asset", "Category", "Priority", "Triage target (h)", "Actual triage (h)", "Reviewer role", "Escalated")]
for i in range(1, 31):
    pr = ("High", "Medium", "Low")[i % 3]
    tgt = {"High": 4, "Medium": 24, "Low": 72}[pr]
    E08.append((f"EV{i:02}", D(2026, 11, 1) + timedelta(i), ("A01", "A04", "A02", "A03", "A07")[i % 5],
                ("Unusual sign-in", "Malware blocked", "Repeated failed sign-in", "Privilege change", "Out-of-hours supplier session")[i % 5], pr, tgt,
                tgt * 3 if i in _late else tgt // 2, "NOT RECORDED" if i in _blank else "IT Support Analyst", "Yes" if pr == "High" and i not in _late else "No"))

E10 = [("Check ID", "Supplier check", "Expected", "Observed (simulated)", "Met")] + [
    (f"VR{i:02}", c, e, o, m) for i, (c, e, o, m) in enumerate([
        ("Contract has security clause", "Yes", "Present", "Yes"), ("Named supplier contact", "Yes", "Present", "Yes"),
        ("Incident notification period agreed", "Yes", "72 hours in contract", "Yes"), ("Support hours defined", "Yes", "Present", "Yes"),
        ("Confidentiality terms", "Yes", "Present", "Yes"), ("Sub-contractors declared", "Yes", "None declared, dated 2026-04", "Yes"),
        ("Annual security questionnaire", "Within 12 months", "Returned 2026-05", "Yes"),
        ("Privileged access review", "Quarterly", "No review on file", "No"), ("Access expiry dates set", "All supplier accounts", "Not set on most accounts", "No"),
        ("Session activity reviewed", "Monthly", "No record", "No"), ("Unique named support accounts", "All", "IDs issued per engineer", "Yes"),
        ("Exit and access-removal steps", "Documented", "Not documented", "No")], 1)]

E13 = [("Change ID", "Asset", "Change", "Date", "Approval recorded", "Rollback plan recorded", "Outcome")] + [
    (f"CH{i:02}", ("A02", "A03", "A10")[i % 3], ("Configuration", "Release", "Schema", "Access rule")[i % 4], D(2026, 9, 1) + timedelta(i * 6),
     "No" if i in (4, 9, 13) else "Yes", "No" if i in (4, 6, 9, 13) else "Yes", "Service interruption 70 min" if i == 9 else "Successful") for i in range(1, 16)]
E14 = [("Sample ID", "Booking ID (synthetic)", "Portal slot", "Dispatch slot", "Match", "Correction")] + [
    (f"Q{i:02}", f"BKG-{4100 + i * 7}", f"{8 + i % 9:02}:00", f"{8 + i % 9 + (1 if i in (6, 15, 21) else 0):02}:00", "No" if i in (6, 15, 21) else "Yes",
     "Corrected; cause not recorded" if i in (6, 15, 21) else "") for i in range(1, 26)]
_unenc, _lost = {8, 27, 44, 61, 80}, {27, 66}
E15 = [("Device ID", "Assigned to", "Disk encryption", "Seen in last 30 days")] + [
    (f"LT{i:03}", f"U{i:03}" if i <= 80 else "Spare", "Off" if i in _unenc else "On", "No" if i in _lost else "Yes") for i in range(1, 85)]
_anon = {2, 5, 8, 12, 17, 19, 23, 28, 31, 36, 39}
E16 = [("Link ID", "Folder class", "Audience", "Expiry", "Contains customer data")] + [
    (f"L{i:02}", ("Booking exports", "Customer correspondence", "Rates", "Internal")[i % 4], "Anyone with the link" if i in _anon else "Named people",
     "None" if i in _anon else D(2027, 1, 31), "Yes" if i % 4 in (0, 1) else "No") for i in range(1, 41)]
E19 = [("Account ID", "MFA at baseline (E02)", "MFA at simulated retest")] + [(r[0], r[3], "No" if r[0] in ("U067", "S02", "V06") else "Yes") for r in E02[1:]]
E20 = [("Device ID", "Encryption at baseline (E15)", "Encryption at simulated retest", "Device accounted for")] + [(r[0], r[2], "On", "Yes") for r in E15[1:]]
E21 = [("Outage ID", "Start date", "Duration (min)", "Effect", "Workaround used")] + [
    ("N01", D(2026, 4, 9), 95, "Office staff offline", "Mobile hotspots"), ("N02", D(2026, 7, 22), 40, "Office staff offline", "None needed"),
    ("N03", D(2026, 10, 30), 130, "Dispatch desk delayed", "Paper dispatch sheet")]


def n(rows, *conds):
    """Count rows where each (column name, value) pair matches."""
    h = rows[0]
    return sum(all(r[h.index(c)] == v for c, v in conds) for r in rows[1:])


overdue_patches = [r for r in E04[1:] if r[5] == "Not applied" and (AS_OF - r[4]).days > r[6]]
S = dict(accounts=len(E02) - 1, no_mfa=n(E02, ("MFA enforced", "No")), priv=n(E02, ("Privileged", "Yes")),
         priv_no_mfa=n(E02, ("Privileged", "Yes"), ("MFA enforced", "No")), leavers=n(E02, ("Employment/contract status", "Left")),
         sup=n(E02, ("Account type", "Supplier")), sup_priv=n(E02, ("Account type", "Supplier"), ("Privileged", "Yes")),
         sup_noexp=n(E02, ("Access expiry", "None set")), patches=len(E04) - 1, late=len(overdue_patches),
         late_net=sum(r[7] == "Yes" for r in overdue_patches), late_noexc=sum(r[8] == "None" for r in overdue_patches),
         cfg=len(E05) - 1, cfg_fail=len(_bad_cfg), staff=len(E07) - 1, train_od=n(E07, ("Within 12 months", "No")),
         train_disp=n(E07, ("Within 12 months", "No"), ("Role group", "Dispatch")), ev=len(E08) - 1,
         ev_late=sum(r[6] > r[5] for r in E08[1:]), ev_blank=n(E08, ("Reviewer role", "NOT RECORDED")), vr=len(E10) - 1, vr_no=n(E10, ("Met", "No")),
         ch=len(E13) - 1, ch_no=n(E13, ("Approval recorded", "No")), dq=len(E14) - 1, dq_no=n(E14, ("Match", "No")),
         lt=len(E15) - 1, lt_un=n(E15, ("Disk encryption", "Off")), lt_lost=n(E15, ("Seen in last 30 days", "No")),
         ln=len(E16) - 1, ln_any=n(E16, ("Audience", "Anyone with the link")),
         ln_cust=n(E16, ("Audience", "Anyone with the link"), ("Contains customer data", "Yes")),
         rt_mfa=n(E19, ("MFA at simulated retest", "No")), rt_enc=n(E20, ("Encryption at simulated retest", "On")),
         flows=len(E01) - 1, flow_no=n(E01, ("Flow owner", "NOT RECORDED")), out=len(E21) - 1, out_min=sum(r[2] for r in E21[1:]))

# documents: title -> list of (heading, paragraphs)
DOCS = {
    "E03": ("Access policy extract", [("Approval", ["Approved by the Managing Director (fictional role) on 2026-05-11. Next review 2027-05-11."]),
        ("Requirements", ["1. Multi-factor authentication applies to every account, including service and supplier accounts.",
            "2. Accounts of leavers are disabled within one working day.", "3. Privileged access is reviewed every quarter by the system owner.",
            "4. Supplier access has an expiry date no more than 90 days ahead.", "5. Exceptions need a risk owner, an expiry date and a compensating measure."])]),
    "E09": ("Incident response procedure", [("Document control", ["Version 1.3. Last reviewed 2025-03-10. Annual review was due 2026-03-10 and is not recorded."]),
        ("Roles", ["Incident lead: IT Manager. Deputy: not named. Communications: Operations Director."]),
        ("Steps", ["1. Record the event and set a priority.", "2. Contain the affected account, device or service.", "3. Tell the Operations Director if booking or dispatch is affected.",
            "4. Recover using the backup procedure.", "5. Hold a review within ten working days."]),
        ("Known gaps", ["Supplier contact route is blank. No criteria are given for contacting customers or regulators."])]),
    "E11": ("Risk acceptance form RA-07", [("Request", ["Keep legacy authentication enabled for a label-printing integration on A01."]),
        ("Justification", ["The integration could not use modern authentication when the form was raised."]),
        ("Terms", ["Raised 2026-06-24. Expired 2026-09-30. Compensating measure: sign-in alerts reviewed weekly.", "Risk owner signature: BLANK. No renewal is on file."])]),
    "E12": ("Management review record", [("Meeting", ["2026-10-06. Present: Managing Director, Operations Director, IT Manager, Compliance Lead (fictional roles)."]),
        ("Points recorded", ["Security incidents, training and backup status were discussed.", "Risk appetite was raised but no statement was agreed.",
            "Seven actions were recorded. Three have no named owner."]), ("Next review", ["2027-01-20."])]),
    "E18": ("Recovery objectives and manual dispatch workaround", [("Objectives", ["Booking portal (A02) and dispatch database (A03): recovery time 8 hours, recovery point 24 hours. Approved 2026-06-02."]),
        ("Workaround", ["Dispatch can run from printed schedules for about one shift (8 hours). After that, allocation errors are expected to rise and new bookings stop.",
            "The workaround was used during outage N03 in E21."]), ("Status", ["Design artefact. It shows what was planned, not that recovery works."])]),
}
SHEETS = dict(E01=E01, E02=E02, E04=E04, E05=E05, E06=E06, E07=E07, E08=E08, E10=E10, E13=E13, E14=E14, E15=E15, E16=E16, E19=E19, E20=E20, E21=E21)

SD, DA, SR = "Scenario data", "Design artefact", "Simulated retest"
# id, title, asset, control, date, creator role, type, status, description
_ev = [
    ("E01", "Asset and data-flow inventory", "A08", "C02", D(2026, 9, 14), "IT Manager", SD, "Available", "Data flows between in-scope assets"),
    ("E02", "Account and access roster", "A01", "C03", D(2026, 12, 7), "IT Manager", SD, "Available", "Staff, service and supplier accounts"),
    ("E03", "Access policy extract", "A08", "C21", D(2026, 5, 11), "Compliance Lead", DA, "Available", "Approved access requirements"),
    ("E04", "Patch status report", "A02", "C04", D(2026, 12, 7), "IT Manager", SD, "Available", "Patch release and application dates"),
    ("E05", "Configuration checklist", "A02", "C11", D(2026, 12, 4), "IT Manager", SD, "Available", "Expected and observed settings"),
    ("E06", "Backup and restore-test record", "A05", "C08", D(2026, 11, 28), "IT Manager", SD, "Available", "Backup job reviews and restore tests"),
    ("E07", "Training completion register", "A08", "C05", D(2026, 12, 1), "HR Manager", SD, "Available", "Security training by staff ID"),
    ("E08", "Security event-handling log", "A06", "C06", D(2026, 12, 2), "IT Manager", SD, "Available", "Sample of events with triage times"),
    ("E09", "Incident response procedure", "A08", "C07", D(2025, 3, 10), "IT Manager", DA, "Available", "Procedure with dated review"),
    ("E10", "Vendor review checklist", "A07", "C09", D(2026, 12, 3), "Compliance Lead", SD, "Available", "Checks on the support supplier"),
    ("E11", "Risk acceptance form", "A01", "C19", D(2026, 6, 24), "IT Manager", SD, "Available", "Legacy authentication exception"),
    ("E12", "Management review record", "A08", "C01", D(2026, 10, 6), "Compliance Lead", SD, "Available", "Review decisions and actions"),
    ("E13", "Change record sample", "A03", "C12", D(2026, 12, 2), "IT Manager", SD, "Available", "Changes with approval and rollback fields"),
    ("E14", "Booking-to-dispatch reconciliation", "A03", "C20", D(2026, 11, 30), "Operations Director", SD, "Available", "Sample comparison of booking slots"),
    ("E15", "Laptop encryption inventory", "A04", "C10", D(2026, 11, 16), "IT Manager", SD, "Available", "Baseline device state"),
    ("E16", "Shared-link register", "A09", "C13", D(2026, 12, 8), "IT Manager", SD, "Available", "External sharing links"),
    ("E17", "Incident tabletop exercise notes", "A08", "C17", None, "IT Manager", SD, "Missing", "Requested; no record was provided"),
    ("E18", "Recovery objectives and workaround", "A03", "C18", D(2026, 6, 2), "Operations Director", DA, "Available", "Recovery time and point targets"),
    ("E19", "MFA coverage retest", "A01", "C03", D(2026, 12, 18), ASSESSOR, SR, "Simulated", "All accounts after an MFA pilot"),
    ("E20", "Laptop encryption retest", "A04", "C10", D(2026, 12, 17), ASSESSOR, SR, "Simulated", "All laptops after remediation"),
    ("E21", "Connectivity outage log", "A10", "C24", D(2026, 11, 2), "IT Manager", SD, "Available", "Outages on the single office link"),
]


def fname(eid, title):
    return "" if eid == "E17" else f"{eid}_{title.replace(' ', '_').replace('-', '_')}." + ("xlsx" if eid in SHEETS else "docx")


EVIDENCE_NOTES = {
    "E01": f"{S['flow_no']} of {S['flows']} flows have no owner.", "E02": f"{S['no_mfa']} of {S['accounts']} accounts lack MFA; {S['leavers']} leavers still enabled.",
    "E03": "In date. Used as the criterion for C03, C09 and C14.", "E04": f"{S['late']} of {S['patches']} patches overdue.",
    "E05": f"{S['cfg_fail']} of {S['cfg']} checks fail.", "E06": "Backups ran; one restore test was missed and one failed.",
    "E07": f"{S['train_od']} of {S['staff']} staff overdue.", "E08": f"{S['ev_late']} of {S['ev']} events triaged late; {S['ev_blank']} have no reviewer.",
    "E09": "Annual review overdue since 2026-03-10.", "E10": f"{S['vr_no']} of {S['vr']} checks not met.", "E11": "Expired and unsigned.",
    "E12": "No risk appetite; 3 of 7 actions unowned.", "E13": f"{S['ch_no']} of {S['ch']} changes lack approval.", "E14": f"{S['dq_no']} of {S['dq']} samples mismatch.",
    "E15": f"{S['lt_un']} of {S['lt']} unencrypted; {S['lt_lost']} not seen in 30 days.", "E16": f"{S['ln_any']} of {S['ln']} links open to anyone.",
    "E17": "Missing evidence is recorded as an uncertainty, not as proof that no exercise happened.", "E18": "Shows design only.",
    "E19": f"{S['rt_mfa']} accounts still lack MFA, so the criterion was not met.", "E20": f"{S['rt_enc']} of {S['lt']} encrypted; criterion met.",
    "E21": f"{S['out']} outages, {S['out_min']} minutes in total."}

ASSETS = [("Asset ID", "Asset", "Function", "Owner", "Data Sensitivity", "Criticality", "Dependencies"),
    ("A01", "Microsoft 365 email and accounts", "Customer communications and staff identities", "IT Manager", "High", "High", "A10"),
    ("A02", "Customer booking portal", "Takes bookings; holds customer data", "Operations Director", "High", "Critical", "A03, A07"),
    ("A03", "Dispatch scheduling database", "Allocates vehicles and slots", "Operations Director", "Medium", "Critical", "A05, A07"),
    ("A04", "Managed staff laptops", "Staff access and data handling", "IT Manager", "Medium", "Medium", "A01"),
    ("A05", "Backup repository", "Restores booking and dispatch", "IT Manager", "High", "Critical", "A01"),
    ("A06", "Central security event records", "Detection, investigation and audit evidence", "IT Manager", "Medium", "High", "A01, A04"),
    ("A07", "Third-party support service", "Supports portal and database with privileged access", "Compliance Lead", "High", "High", "A01"),
    ("A08", "Policies, approvals and training records", "Governance and accountability", "Compliance Lead", "Low", "Medium", "A09"),
    ("A09", "Shared document storage", "Booking exports and customer correspondence", "IT Manager", "High", "Medium", "A01"),
    ("A10", "Office network and internet link", "Staff access to hosted services", "IT Manager", "Low", "High", "None")]

FINDINGS = [("Finding ID", "Asset ID", "Weakness", "Evidence ID", "Consequence", "Status", "Confidence"),
    ("F01", "A01", f"{S['no_mfa']} of {S['accounts']} accounts do not enforce MFA, including {S['priv_no_mfa']} privileged accounts.", "E02", "A stolen password could expose mailboxes and customer data.", "Open", "High"),
    ("F02", "A05", "The February 2026 restore test was not performed and the August test failed at 11 h against an 8 h target.", "E06", "Booking and dispatch could be down longer than the one-shift manual workaround.", "Open", "High"),
    ("F03", "A02", f"{S['late']} patches are past policy; {S['late_net']} are on the internet-facing portal. {S['late_noexc']} have no approved exception.", "E04", "Portal availability and customer data are exposed for longer than policy allows.", "Open", "High"),
    ("F04", "A07", f"No privileged access review is on file. {S['sup_priv']} of {S['sup']} supplier accounts are privileged and {S['sup_noexp']} have no expiry.", "E10", "Supplier access could be misused or remain after it is needed.", "Open", "High"),
    ("F05", "A01", f"{S['train_od']} of {S['staff']} staff are overdue for training, {S['train_disp']} of them in dispatch.", "E07", "Staff may disclose information or miss a suspicious message.", "Open", "Medium"),
    ("F06", "A06", f"{S['ev_late']} of {S['ev']} sampled events were triaged late and {S['ev_blank']} have no recorded reviewer.", "E08", "An incident could grow before anyone acts.", "Open", "Medium"),
    ("F07", "A04", f"At baseline {S['lt_un']} of {S['lt']} laptops were unencrypted and {S['lt_lost']} had not been seen for 30 days.", "E15", "A lost laptop could expose locally stored data.", "Closed by simulated retest", "High"),
    ("F08", "A03", f"{S['ch_no']} of {S['ch']} sampled changes have no recorded approval; one caused a 70-minute interruption.", "E13", "A faulty change could interrupt dispatch.", "Open", "Medium"),
    ("F09", "A03", f"{S['dq_no']} of {S['dq']} sampled bookings had a different slot in dispatch, with no cause recorded.", "E14", "Vehicles could be sent at the wrong time.", "Open", "Medium"),
    ("F10", "A09", f"{S['ln_any']} of {S['ln']} sharing links are open to anyone with no expiry; {S['ln_cust']} hold customer data.", "E16", "Customer data could be read by anyone who obtains a link.", "Open", "High"),
    ("F11", "A08", "No incident exercise record was provided, and the procedure review is overdue.", "E17", "It is unknown whether roles and escalation work in practice.", "Open - evidence missing", "Low"),
    ("F12", "A01", f"{S['leavers']} accounts belong to leavers but are still enabled.", "E02", "Former staff could still reach email and files.", "Open", "High"),
    ("F13", "A10", f"The office has one internet link with {S['out']} outages ({S['out_min']} minutes) in 2026.", "E21", "Dispatch slows until the workaround starts.", "Open", "Medium"),
    ("F14", "A08", "No risk appetite is agreed and 3 of 7 review actions have no owner.", "E12", "Risks may stay open without a decision.", "Open", "High"),
    ("F15", "A05", "Backup administration uses the everyday IT admin identity.", "E05", "One compromised identity could reach both live systems and backups.", "Open", "Medium"),
    ("F16", "A01", "The legacy authentication exception has expired and was never signed.", "E11", "A known weakness is running without an accountable owner.", "Open", "High")]

IT, OPS, COMP, HR, MD = "IT Manager", "Operations Director", "Compliance Lead", "HR Manager", "Managing Director"
RISK_H = ("Risk ID", "Asset ID", "Finding ID", "Evidence ID", "Control ID", "Threat", "Risk Scenario", "Inherent L", "Inherent I", "Inherent Score", "Current L", "Current I",
          "Current Score", "Current Band", "Target L", "Target I", "Target Score", "Target Band", "Owner", "Decision", "Treatment", "Due Date",
          "Verification Criterion", "Scoring Rationale", "Confidence", "Sort Key", "Rank")
# id asset finding evidence control threat scenario inherent current target owner decision treatment due criterion rationale confidence
RISKS = [
    ("R01", "A01", "F01", "E02", "C03", "Credential abuse", "A stolen password is used on an account without MFA, exposing mailboxes and customer data.", (5, 4), (4, 4), (2, 4), IT, "Mitigate", "Require MFA on every account and verify coverage.", D(2027, 1, 29), "Roster retest shows 0 enabled accounts without MFA.", f"L4: {S['no_mfa']} accounts lack MFA. I4: customer data and contracts affected. The E19 retest did not meet its criterion, so the score stays.", "High"),
    ("R02", "A05", "F02", "E06", "C08", "Service disruption", "A disruptive event takes out booking and dispatch, and recovery takes longer than the business can bridge.", (4, 5), (4, 5), (2, 4), OPS, "Mitigate", "Run scheduled restore exercises against agreed recovery targets.", D(2027, 2, 12), "Full restore of A02 and A03 within 8 h, data loss under 24 h, witnessed by Operations.", "L4: one test missed and one failed. I5: outage outlasts the one-shift workaround.", "High"),
    ("R03", "A02", "F03", "E04", "C04", "Application compromise", "A known weakness in the portal is exploited before it is patched.", (4, 5), (3, 5), (2, 5), IT, "Mitigate", "Name a patch owner and require approval for exceptions.", D(2027, 1, 22), "No internet-facing patch older than 14 days without an approved exception, for two monthly reports.", "L3: exposure exists but other portal settings pass. I5: portal outage and customer data.", "High"),
    ("R04", "A07", "F04", "E10", "C09", "Supplier access misuse", "A supplier account with standing privileged access is misused or taken over.", (4, 4), (3, 4), (2, 4), COMP, "Mitigate", "Time-limit supplier roles and review them every quarter.", D(2027, 2, 5), "Signed review covers all supplier accounts; every account has an expiry within 90 days.", "L3: standing access without review, but accounts are named and contract terms exist. I4: access reaches portal and database.", "High"),
    ("R05", "A01", "F05", "E07", "C05", "Phishing", "A member of staff discloses information or credentials to a convincing message.", (5, 3), (4, 3), (2, 3), HR, "Mitigate", "Refresh awareness training and publish one reporting channel.", D(2027, 2, 26), "At least 95% of staff in date, and a reporting exercise has been run and recorded.", "L4: training gaps in a target group. I3: material but recoverable.", "Medium"),
    ("R06", "A06", "F06", "E08", "C06", "Delayed detection", "A security event is not reviewed in time and the incident spreads.", (4, 4), (3, 4), (2, 4), IT, "Mitigate", "Assign an event review owner and test escalation.", D(2027, 2, 19), "30-event sample: every event has a reviewer and at least 95% meet the triage target.", "L3: most events are handled on time. I4: delay raises the effect of other risks.", "Medium"),
    ("R07", "A04", "F07", "E20", "C10", "Laptop loss or theft", "A lost laptop exposes locally stored customer or staff data.", (4, 4), (2, 4), (2, 4), IT, "Mitigate", "Encrypt all laptops and account for every device.", D(2026, 12, 17), "All laptops encrypted and accounted for.", "Baseline was 3 x 4 = 12 (E15). The E20 simulated retest met its criterion, so likelihood moved to 2. Snapshot kept in Retests.", "High"),
    ("R08", "A03", "F08", "E13", "C12", "Faulty or unauthorised change", "An unapproved change interrupts booking or dispatch.", (4, 4), (3, 4), (2, 4), IT, "Mitigate", "Require approval and a rollback plan before release.", D(2027, 2, 26), "20-change sample: all have approval and rollback recorded.", "L3: one interruption in the sample. I4: dispatch affected directly.", "Medium"),
    ("R09", "A03", "F09", "E14", "C20", "Data integrity error", "Booking and dispatch records disagree and vehicles are sent at the wrong time.", (4, 3), (3, 3), (2, 3), OPS, "Mitigate", "Find the cause of slot mismatches and fix the interface.", D(2027, 3, 12), "Two monthly 25-booking samples with no unexplained mismatch.", "L3: mismatches recur. I3: monthly reconciliation catches them.", "Medium"),
    ("R10", "A09", "F10", "E16", "C13", "Accidental data exposure", "Customer data is read through a sharing link that works for anyone.", (5, 4), (4, 4), (2, 4), COMP, "Mitigate", "Remove anonymous links and set expiry on external sharing.", D(2027, 1, 22), "Link register shows 0 anonymous links and an expiry on every external link.", "L4: exposure already exists. I4: customer data and contracts affected.", "High"),
    ("R11", "A08", "F11", "E17", "C17", "Uncoordinated incident response", "Roles and escalation are unclear during a real incident, which lengthens disruption.", (4, 4), (3, 4), (2, 4), OPS, "Mitigate", "Update the procedure and run a recorded tabletop exercise.", D(2027, 3, 5), "Exercise notes on file, a named deputy and supplier contact, and lessons assigned to owners.", "L3 is a cautious assumption because the evidence is missing. I4: affects booking and dispatch.", "Low"),
    ("R12", "A01", "F12", "E02", "C14", "Leaver account misuse", "A former member of staff, or someone with their password, uses an enabled account.", (4, 4), (3, 4), (1, 4), HR, "Mitigate", "Disable leaver accounts now and link HR notices to account closure.", D(2027, 1, 15), "Monthly HR-to-roster comparison shows 0 enabled leaver accounts.", f"L3: {S['leavers']} accounts are open. I4: mailbox and file access.", "High"),
    ("R13", "A10", "F13", "E21", "C24", "Connectivity loss", "The single internet link fails and dispatch slows.", (4, 3), (3, 3), (3, 3), OPS, "Accept", "Accept for 12 months. Keep hotspots and the paper process ready.", D(2027, 12, 17), "Review if there are more than 4 outages or any outage over 4 h in a rolling 12 months.", "L3: three outages in 2026. I3: longest was 130 minutes and the workaround held. A second link is not justified yet.", "Medium"),
    ("R14", "A08", "F14", "E12", "C01", "Weak risk governance", "Known risks stay open because nobody has authority or a deadline.", (4, 3), (3, 3), (2, 3), MD, "Mitigate", "Approve a risk appetite statement and name an owner for every action.", D(2027, 1, 20), "Review minutes show an approved statement and no unowned action.", "L3: unowned actions exist. I3: slows treatment of other risks.", "High"),
    ("R15", "A05", "F15", "E05", "C16", "Ransomware reaching backups", "One compromised admin identity is used to encrypt live systems and delete backups.", (4, 5), (3, 5), (2, 5), IT, "Mitigate", "Separate backup credentials and keep one copy that cannot be altered.", D(2027, 2, 12), "Everyday admin identity is refused by the backup system; one protected copy is restored in a test.", "L3: needs a prior compromise, which R01 makes credible. I5: removes the main recovery route.", "Medium")]

EV, PA, MI, NAS, NAP = "Evidenced", "Partial", "Missing", "Not assessed", "Not applicable"
CONTROL_H = ("Control ID", "Control", "Criterion", "Status", "Evidence ID", "Rationale", "Owner", "Reviewer", "Review Date", "Gap", "Remedial Action", "Applicability")
_rv = AS_OF
CONTROLS = [
    ("C01", "Risk governance and named owners", "Management review sets risk appetite and every action has an owner.", PA, "E12", "Review held, but no appetite agreed and 3 of 7 actions unowned.", MD, "No appetite; unowned actions", "Approve statement and assign owners"),
    ("C02", "Asset and data-flow inventory", "All in-scope assets and flows are listed with owners.", PA, "E01", f"All 10 assets appear; {S['flow_no']} of {S['flows']} flows have no owner.", IT, "Unowned supplier flows", "Assign flow owners"),
    ("C03", "Identity and MFA", "Policy E03: MFA on every account.", PA, "E02", f"{S['accounts'] - S['no_mfa']} of {S['accounts']} accounts comply. Retest E19 still shows {S['rt_mfa']} without MFA.", IT, "Incomplete MFA coverage", "Complete MFA enforcement"),
    ("C04", "Patch management", "Critical and high patches applied in 14 days, others in 30, or an approved exception.", PA, "E04", f"{S['late']} of {S['patches']} patches overdue; {S['late_noexc']} without exception.", IT, "Portal patches overdue", "Patch portal; name owner"),
    ("C05", "Security awareness and reporting", "All staff trained within 12 months.", PA, "E07", f"{S['staff'] - S['train_od']} of {S['staff']} staff in date. Only completion is measured.", HR, "Overdue staff; no outcome measure", "Refresh training; run reporting exercise"),
    ("C06", "Security event monitoring", "Events triaged in target time by a recorded reviewer.", PA, "E08", f"{S['ev'] - S['ev_late']} of {S['ev']} on time; {S['ev_blank']} with no reviewer.", IT, "Late and unattributed triage", "Assign review owner"),
    ("C07", "Incident response ownership", "Procedure reviewed yearly with roles and contacts complete.", PA, "E09", "Procedure exists. Review overdue; deputy and supplier contact blank.", OPS, "Out-of-date procedure", "Review and complete procedure"),
    ("C08", "Restore capability", "Six-monthly restore test meets the 8 h target.", MI, "E06", "No passing test since 2025-08-14. One test missed, one failed.", OPS, "Recovery not demonstrated", "Run full restore exercise"),
    ("C09", "Supplier privileged access review", "Quarterly review and expiry within 90 days.", MI, "E10", f"No review on file. {S['sup_noexp']} of {S['sup']} accounts have no expiry.", COMP, "Standing supplier access", "Review and time-limit access"),
    ("C10", "Laptop encryption", "All laptops encrypted and accounted for.", EV, "E20", f"Simulated retest: {S['rt_enc']} of {S['lt']} encrypted and accounted for.", IT, "None at retest", "Keep monthly check"),
    ("C11", "Secure configuration", "Baseline settings checked; failures fixed or excepted.", PA, "E05", f"{S['cfg'] - S['cfg_fail']} of {S['cfg']} checks pass.", IT, "Admin page, legacy sign-in, retention", "Fix failed settings"),
    ("C12", "Change control", "Every change has approval and a rollback plan.", PA, "E13", f"{S['ch'] - S['ch_no']} of {S['ch']} changes approved.", IT, "Unapproved changes", "Block release without approval"),
    ("C13", "Controlled external sharing", "External links are named and expire.", PA, "E16", f"{S['ln'] - S['ln_any']} of {S['ln']} links comply.", COMP, "Anonymous links", "Remove links; change default"),
    ("C14", "Joiner, mover and leaver process", "Policy E03: leavers disabled in one working day.", PA, "E02", f"{S['leavers']} leaver accounts still enabled.", HR, "Leaver accounts open", "Disable; add monthly comparison"),
    ("C15", "Backup execution", "Backup jobs for A02 and A03 complete and are reviewed monthly.", EV, "E06", "11 monthly reviews from January to November 2026 show completion.", IT, "None in sample", "Continue monthly review"),
    ("C16", "Backup isolation", "Backup administration is separate from everyday administration.", MI, "E05", "Checklist shows a shared identity.", IT, "Backups share an admin identity", "Separate credentials; protected copy"),
    ("C17", "Incident exercising", "Yearly exercise with notes and lessons.", MI, "E17", "No record provided. This is an uncertainty, not proof of absence.", OPS, "No exercise evidence", "Run recorded tabletop"),
    ("C18", "Recovery objectives and workaround", "Targets and a manual process are approved.", EV, "E18", "Approved 2026-06-02. Design evidence only; C08 covers operation.", OPS, "None in design", "Review after restore exercise"),
    ("C19", "Risk acceptance control", "Exceptions are signed, time-limited and in date.", PA, "E11", "Form exists but is unsigned and expired.", COMP, "Expired, unsigned exception", "Withdraw or renew with owner"),
    ("C20", "Booking and dispatch reconciliation", "Monthly sample compared and differences corrected.", EV, "E14", f"{S['dq']} samples checked; all {S['dq_no']} differences corrected. Root cause is tracked under R09.", OPS, "Cause not recorded", "Record cause of differences"),
    ("C21", "Access policy approved and in date", "Policy approved and reviewed within 12 months.", EV, "E03", "Approved 2026-05-11.", COMP, "None", "Review by 2027-05-11"),
    ("C22", "In-house secure development", "Secure development practice for code written by the company.", NAP, "", "The scenario portal is supplier-hosted and HarbourLink writes no code.", OPS, "", ""),
    ("C23", "Portal provider assurance", "Provider supplies recent independent security test summary.", NAS, "", "No evidence was requested in this exercise.", COMP, "Unknown", "Request summary from provider"),
    ("C24", "Connectivity resilience", "Loss of the office link does not stop dispatch.", PA, "E21", "Workaround held for 130 minutes. There is no second link.", OPS, "Single link", "Accept and review (R13)")]
CONTROLS = [(*c[:7], ASSESSOR, _rv, c[7], c[8], "No" if c[3] == NAP else "Yes") for c in CONTROLS]

ACTION_H = ("Action ID", "Risk ID", "Control ID", "Action", "Owner", "Priority", "Effort Days", "Due Date", "Status", "Verification ID", "Verification Criterion", "Next Review")
_rk = {r[0]: r for r in RISKS}
P = "PENDING"
_ac = [("R12", "C14", "Disable the leaver accounts and start a monthly HR comparison", HR, 1, None, "Not started", P),
    ("R14", "C01", "Approve a risk appetite statement and assign unowned actions", MD, 2, None, "In progress", P),
    ("R10", "C13", "Remove anonymous links, then make named sharing with expiry the default", COMP, 2, None, "Not started", P),
    ("R03", "C04", "Patch the portal, name a patch owner and start an exception log", IT, 3, None, "In progress", P),
    ("R03", "C11", "Restrict the portal admin page and correct the other failed settings", IT, 2, D(2027, 1, 22), "Not started", P),
    ("R01", "C03", f"Finish MFA enforcement on the remaining {S['rt_mfa']} accounts and retest all accounts", IT, 4, None, "In progress", "E19"),
    ("R01", "C19", "Withdraw the legacy sign-in exception, or renew it with an owner and expiry", COMP, 1, D(2027, 1, 29), "Not started", P),
    ("R04", "C09", "Review supplier roles, remove standing privilege and set expiry dates", COMP, 3, None, "Not started", P),
    ("R02", "C08", "Run a full restore exercise for portal and dispatch against the 8 h target", OPS, 5, None, "Not started", P),
    ("R15", "C16", "Separate backup credentials and add a protected copy", IT, 4, None, "Not started", P),
    ("R06", "C06", "Assign an event review owner, extend retention and test escalation", IT, 3, None, "Not started", P),
    ("R05", "C05", "Train overdue staff and run a reporting exercise", HR, 4, None, "In progress", P),
    ("R08", "C12", "Require approval and rollback fields before release", IT, 2, None, "Not started", P),
    ("R11", "C07", "Update the procedure with a deputy, supplier route and notification criteria", OPS, 2, D(2027, 2, 12), "Not started", P),
    ("R11", "C17", "Run and record a tabletop exercise", OPS, 2, None, "Not started", P),
    ("R09", "C20", "Trace slot mismatches and correct the interface", OPS, 5, None, "Not started", P),
    ("R04", "C02", "Assign owners to the two supplier data flows", COMP, 1, D(2027, 2, 5), "Not started", P),
    ("R03", "C23", "Request the portal provider's independent test summary", COMP, 1, D(2027, 2, 26), "Not started", P),
    ("R13", "C24", "Review the accepted connectivity risk against its triggers", OPS, 1, None, "Not started", P),
    ("R07", "C10", "Encrypt laptops and account for missing devices", IT, 3, None, "Complete", "E20")]


def prio(rid):
    s = _rk[rid][8][0] * _rk[rid][8][1]
    return "P1" if s >= 16 else "P2" if s >= 10 else "P3"


ACTIONS = [(f"ACT{i:02}", r, c, a, o, prio(r), d, due or _rk[r][13], st, v, _rk[r][14] if due is None else "Named output is on file and reviewed by " + _rk[r][10] + ".",
            (due or _rk[r][13]) + timedelta(30) if st != "Complete" else D(2027, 1, 29)) for i, (r, c, a, o, d, due, st, v) in enumerate(_ac, 1)]

RETEST_H = ("Risk ID", "Baseline Evidence", "Baseline Date", "Baseline L", "Baseline I", "Baseline Score", "Retest Evidence", "Retest Date", "Criterion", "Observed (simulated)", "Criterion Met", "Post L", "Post I", "Post Score", "Decision")
RETESTS = [("R01", "E02", D(2026, 12, 7), 4, 4, "E19", D(2026, 12, 18), "0 enabled accounts without MFA", f"{S['rt_mfa']} accounts still without MFA, one of them privileged", "No", 4, 4, "Keep current score of 16. Target of 8 stays a target."),
    ("R07", "E15", D(2026, 11, 16), 3, 4, "E20", D(2026, 12, 17), "All laptops encrypted and accounted for", f"{S['rt_enc']} of {S['lt']} encrypted; all accounted for", "Yes", 2, 4, "Lower likelihood from 3 to 2. Current score is now 8.")]

OPTION_H = ("Risk ID", "Option", "Effort Days", "Expected Effect", "Trade-off", "Estimated L", "Estimated I", "Estimated Score", "Recommended")
OPTIONS = [("R01", "Do nothing", 0, "Score unchanged", "Known exposure continues against approved policy", 4, 4, "No"),
    ("R01", "MFA for privileged accounts only", 1, "Protects the most powerful accounts", "Most exposed mailboxes stay unprotected", 3, 4, "No"),
    ("R01", "MFA for every account, with coverage retest", 5, "Closes the gap the policy describes", "Some support calls; service accounts need a different sign-in method", 2, 4, "Yes"),
    ("R02", "Do nothing", 0, "Score unchanged", "Recovery stays unproven", 4, 5, "No"),
    ("R02", "Restore exercise for A02 and A03 every six months", 5, "Shows whether the 8 h target is real", "One planned day of Operations time per exercise", 2, 4, "Yes"),
    ("R02", "Standby copy of portal and database", 25, "Shorter outage", "Highest effort, and still needs testing", 1, 4, "No"),
    ("R04", "Do nothing", 0, "Score unchanged", "Standing privileged access continues", 3, 4, "No"),
    ("R04", "Quarterly review and 90-day expiry", 4, "Removes unused access and limits its duration", "Supplier must request renewal", 2, 4, "Yes"),
    ("R04", "Remove supplier access; staff supervise every session", 15, "Strongest restriction", "Slower fault fixing; staff may lack the skills", 1, 4, "No")]

# ---------------------------------------------------------------- framework mapping
CSF_URL = "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf"
CAF_URL = "https://www.ncsc.gov.uk/collection/cyber-assessment-framework"
ISO_URL = "https://www.iso.org/standard/27001"
CSF = {"C01": ("GV.RM-02", "Risk appetite and tolerance"), "C02": ("ID.AM-03", "Network communication and data flows"), "C03": ("PR.AA-03", "Users, services and hardware authenticated"),
    "C04": ("PR.PS-02", "Software maintained by risk"), "C05": ("PR.AT-01", "Awareness and training"), "C06": ("DE.AE-02", "Adverse events analysed"),
    "C07": ("RS.MA-01", "Response plan executed with third parties"), "C08": ("RC.RP-03", "Backup integrity verified before restoration"), "C09": ("GV.SC-07", "Supplier risks monitored"),
    "C10": ("PR.DS-01", "Data at rest protected"), "C11": ("PR.PS-01", "Configuration management"), "C12": ("ID.RA-07", "Changes and exceptions managed"),
    "C13": ("PR.AA-05", "Access permissions managed"), "C14": ("PR.AA-01", "Identities and credentials managed"), "C15": ("PR.DS-11", "Backups created and tested"),
    "C16": ("PR.IR-01", "Protection from unauthorised logical access"), "C17": ("ID.IM-02", "Improvements from tests and exercises"), "C18": ("GV.OC-04", "Critical services understood"),
    "C19": ("ID.RA-06", "Risk responses chosen and tracked"), "C20": ("PR.DS-10", "Data in use protected"), "C21": ("GV.PO-01", "Policy established"),
    "C23": ("GV.SC-04", "Suppliers known and prioritised"), "C24": ("PR.IR-03", "Resilience mechanisms")}
CAFM = {"C01": "A2.a Risk Management Process", "C02": "A3.a Asset Management", "C03": "B2.a Identity Verification, Authentication and Authorisation", "C04": "B4.d Vulnerability Management",
    "C05": "B6.b Cyber Security Training", "C06": "C1.d Triage of Security Alerts", "C07": "D1.a Response Plan", "C08": "D1.c Testing and Exercising", "C09": "B2.c Privileged User Management",
    "C10": "B3.d Mobile Data", "C11": "B4.b Secure Configuration", "C12": "B4.c Secure Management", "C13": "B3.a Understanding Data", "C14": "B2.d Identity and Access Management",
    "C15": "B5.c Backups", "C16": "B5.c Backups", "C17": "D1.c Testing and Exercising", "C18": "B5.a Resilience Preparation", "C19": "A2.a Risk Management Process",
    "C21": "B1.a Policy, Process and Procedure Development", "C23": "A4.a Supply Chain", "C24": "B5.b Design for Resilience"}
ISOT = {"C01": "ISMS leadership and risk accountability", "C02": "Asset governance", "C03": "Access management", "C04": "Vulnerability management", "C05": "Awareness and communication",
    "C06": "Monitoring and event review", "C07": "Incident management", "C08": "Business continuity and recovery", "C09": "Supplier relationships", "C10": "Device protection",
    "C11": "Secure configuration", "C12": "Change management", "C13": "Information handling", "C14": "Access management", "C15": "Business continuity and recovery",
    "C16": "Business continuity and recovery", "C17": "Incident management", "C18": "Business continuity and recovery", "C19": "Risk treatment and acceptance", "C20": "Information handling",
    "C21": "Documented policy", "C23": "Supplier relationships", "C24": "Business continuity and recovery"}
ATTACK = [("R01", "T1078", "Valid Accounts", "Accounts without MFA are easier to misuse once a password is known."), ("R01", "T1110", "Brute Force", "Password guessing is more likely to work where MFA is absent."),
    ("R03", "T1190", "Exploit Public-Facing Application", "The overdue patches are on the internet-facing portal."), ("R04", "T1199", "Trusted Relationship", "Supplier access is a trusted route into the portal and database."),
    ("R04", "T1078", "Valid Accounts", "Standing supplier accounts could be taken over."), ("R05", "T1566", "Phishing", "Training gaps raise the chance that a message succeeds."),
    ("R10", "T1213", "Data from Information Repositories", "Shared storage holds customer data."), ("R12", "T1078", "Valid Accounts", "Leaver accounts remain valid."),
    ("R15", "T1486", "Data Encrypted for Impact", "Describes the encryption stage of the scenario."), ("R15", "T1490", "Inhibit System Recovery", "Describes loss of backups in the scenario."),
    ("R02", "T1486", "Data Encrypted for Impact", "One plausible cause of the outage; hardware or human error could also cause it.")]
MAP_H = ("Map ID", "Item ID", "Framework", "Version", "Reference", "Reference Name", "Source Link", "Mapping Rationale")
MAPPING = []
for c in CONTROLS:
    k = c[0]
    if k in CSF: MAPPING.append((k, "NIST CSF", "2.0", CSF[k][0], CSF[k][1] + " (short label)", CSF_URL, f"{c[1]} contributes to this outcome."))
    if k in CAFM:
        ref, nm = CAFM[k].split(" ", 1)
        MAPPING.append((k, "NCSC CAF", "4.0", ref, nm, CAF_URL, f"{c[1]} informs this contributing outcome."))
    if k in ISOT: MAPPING.append((k, "ISO/IEC 27001 theme", "2022", "Theme", ISOT[k], ISO_URL, "Project-designed theme from the public overview. Not a clause or Annex A number."))
for r, t, nm, why in ATTACK:
    MAPPING.append((r, "MITRE ATT&CK", "Enterprise v20.2", t, nm, f"https://attack.mitre.org/techniques/{t}/", why))
MAPPING = [(f"M{i:03}", *m) for i, m in enumerate(MAPPING, 1)]

CAF_H = ("CAF Ref", "Contributing Outcome", "Objective", "Evidence ID", "Indicator Considered (paraphrased)", "Observation (simulated)", "Indicative View")
NA_, ND = "Not achieved", "Not determined"
CAF = [("A2.a", "Risk Management Process", "A - Managing security risk", "E12", "No systematic way to make sure identified risks are managed", "3 of 7 actions have no owner", NA_),
    ("A3.a", "Asset Management", "A - Managing security risk", "E01", "Inventory is incomplete or lacks detail", f"{S['flow_no']} of {S['flows']} flows have no owner", NA_),
    ("A4.a", "Supply Chain", "A - Managing security risk", "E10", "Supplier access is unrestricted or not monitored", "No access review or session review on file", NA_),
    ("B2.c", "Privileged User Management", "B - Protecting against cyber attack", "E10", "Privileged user list not reviewed recently, for example within 12 months", "No supplier privileged review on file", NA_),
    ("B2.d", "Identity and Access Management (IdAM)", "B - Protecting against cyber attack", "E02", "Access stays active after people leave", f"{S['leavers']} leaver accounts enabled", NA_),
    ("B4.d", "Vulnerability Management", "B - Protecting against cyber attack", "E04", "Externally exposed vulnerabilities are not dealt with promptly", f"{S['late_net']} overdue patches on the portal", NA_),
    ("B5.c", "Backups", "B - Protecting against cyber attack", "E06", "Restoration does not bring the function back in a suitable time", "Test stopped at 11 h against an 8 h target", NA_),
    ("B6.b", "Cyber Security Training", "B - Protecting against cyber attack", "E07", "Success is measured only by the number of people reached", "Register records completion only", NA_),
    ("C1.d", "Triage of Security Alerts", "C - Detecting cyber security events", "E08", "Alerts not categorised, or no triage records kept", f"Events are categorised; {S['ev_blank']} of {S['ev']} lack a reviewer. No indicator is clearly met either way", ND),
    ("D1.a", "Response Plan", "D - Minimising the impact of incidents", "E09", "Plan undocumented, or not understood by relevant staff", "Plan is documented. Staff understanding is untested", ND),
    ("D1.c", "Testing and Exercising", "D - Minimising the impact of incidents", "E06", "Exercises cover only one part of the process, such as backups", "Only backup restore tests are on record; no wider exercise evidence was provided (E17)", NA_)]
