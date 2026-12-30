# CITADEL: Cyber Risk and Assurance Laboratory

**SIMULATED PORTFOLIO CASE STUDY.** HarbourLink Services is a fictional UK logistics support firm. All evidence is synthetic. Nothing here is real assurance, certification or client work.

CITADEL takes a small firm's security evidence and turns it into scored risks, a control assessment and a decision for management.

![Executive dashboard](03_assessment/dashboard.png)

## Deliverables

| File | What it holds |
|---|---|
| [CITADEL_Risk_Assurance.xlsx](03_assessment/CITADEL_Risk_Assurance.xlsx) | Registers, scoring, framework mapping, actions, tests and dashboard |
| [CITADEL_Audit_Risk_Report.docx](04_reporting/CITADEL_Audit_Risk_Report.docx) | Audit report with three risk cases |
| [CITADEL_Executive_Briefing.pptx](05_briefing/CITADEL_Executive_Briefing.pptx) | Five board slides with speaker notes |
| [02_evidence](02_evidence) | 20 synthetic evidence files. A 21st record, E17, is deliberately missing |
| [01_research](01_research) | Scope and source log |

## Result

- 15 risks: 3 critical, 8 high, 4 moderate.
- 5 of 23 applicable controls are evidenced (21.7%). 13 are partial, 4 missing and 1 not assessed.
- The top risk is recovery (R02, score 20). The restore test failed, so its target of 8 stays a target.
- Two simulated retests show the scoring rule. R07 passed and moved from 12 to 8. R01 failed and stayed at 16.

## Method

Risk score is likelihood x impact on 1 to 5 scales. Scores rank risks. They are not probabilities or costs. A current score changes only when a simulated retest meets its written criterion.

NIST CSF 2.0 and NCSC CAF 4.0 describe outcomes, ISO/IEC 27001 sets management system requirements, and MITRE ATT&CK describes adversary behaviour. The mapping supports tracing between them. It does not show equivalence or compliance. ISO entries are project-designed themes, because the full standard was not accessed.

## Limits

One author made the scenario, the evidence and the assessment, so there is no independence. The manual spot-check of five rows by a second person has not been done.

## Rebuilding

The workbook uses ordinary formulas and has no macros. You only need `tools/` to regenerate the files, which **overwrites manual edits**. It needs Windows, desktop Excel, Python 3.12 and `pip install openpyxl python-docx python-pptx pywin32`.

```
cd tools
python build_workbook.py    # evidence pack and workbook
python recalc_and_test.py   # runs T01-T06 in Excel, saves test_log.json
python build_workbook.py    # writes the recorded results into the Tests sheet
python recalc_and_test.py   # recalculates the final workbook
python build_reports.py     # report and briefing, using workbook figures
python verify.py            # acceptance checks across all files
```
