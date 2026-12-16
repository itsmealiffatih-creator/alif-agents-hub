# Blank Skeletons

Fall-back structures [P] for when the attached source does not supply the form. If the source has its own form, use the source's. Fields in `<angle brackets>` are variable; `[TBC]` markers stay until the user provides the data.

## Contents
1. Document control block
2. Revision history
3. Approval matrix
4. Distribution list
5. Transmittal
6. Comment Resolution Sheet
7. Master Document Register (MDR/MDL)
8. Vendor Document Register (VDRL)
9. Transmittal / submission tracker
10. RFI / TQ
11. NCR
12. Minutes of Meeting
13. Hold register
14. Rule Baseline and Conformance Check
15. Document Control Summary

---

## 1. Document control block

| Field | Value |
|---|---|
| Project | `<project name>` |
| Client / Owner | `<client>` |
| Contract no. | `<contract>` |
| Document title | `<title>` |
| Document no. | `<number>` |
| Revision | `<rev>` |
| Status | `<IFR/IFA/IFC...>` |
| Discipline / type | `<code>` / `<code>` |
| Date | `<DD-MMM-YYYY>` |
| Classification | `<class>` |
| Originator | `<company>` |

## 2. Revision history

| Rev | Date | Status | Description of change | Prepared | Checked | Approved |
|---|---|---|---|---|---|---|
| `<first rev>` | `<date>` | `<status>` | First issue | `<name>` | `<name>` | `<name>` |

(Order and column names follow the source.)

## 3. Approval matrix

| Role | Name | Position | Signature | Date |
|---|---|---|---|---|
| Prepared by | `<name>` | | | |
| Checked by | `<name>` | | | |
| Reviewed by | `<name>` | | | |
| Approved by | `<name>` | | | |

Signature and date cells stay blank until signed by the person.

## 4. Distribution list

| Name / Function | Company | Copy type (E/H) | No. of copies |
|---|---|---|---|

## 5. Transmittal

**Header:** Transmittal No. `<[TBA]>` - Date - Project - Contract - Subject

**From:** `<name, role, company>`   **To:** `<name, role, company>`   **CC:** `<...>`
**Reason for issue:** `<IFR / IFA / IFI / IFC / Resubmission / As-built>`
**Response required by:** `<DD-MMM-YYYY per contract>`
**Previous transmittal / CRS reference (resubmissions):** `<...>`

| No. | Document no. | Title | Rev | Status | Format | Sheets/Pages | Remarks |
|---|---|---|---|---|---|---|---|

**Remarks:** `<...>`

**Sender:** `<name / signature as given>`   **Acknowledged by (recipient):** `<name / signature / date>`

## 6. Comment Resolution Sheet

Header: Document no. / title / revision reviewed / review code received / date received / CRS no.

| No. | Reviewer / Disc. | Section/Page | Comment (verbatim) | Contractor response `[from responsible engineer]` | Resolution type | Revised location (Rev ...) | Status | Remarks |
|---|---|---|---|---|---|---|---|---|

## 7. Master Document Register (MDR/MDL/DRL)

Columns: No. | Document number | Client number (if any) | Title | Type | Discipline | Area/Unit/System | Originator | Planned date (IFR) | Planned date (IFC) | Current rev | Current status | Actual issue date | Transmittal out | Date out | Review code | Transmittal in | Date in | Open comments | Hold (Y/N) | Responsible engineer | Remarks.

## 8. Vendor Document Register (VDRL)

Columns: PO no. | Vendor | Item/tag | Vendor doc no. | Project doc no. | Title | VDRL code (approval/information/record) | Required date | Submitted date | Rev | Review status/stamp | Review date | Returned date | Final certified (Y/N) | Overdue days | Remarks.

## 9. Submission tracker

Columns: Transmittal no. | Date | To | Doc count | Reason for issue | Due date | Response received date | Review code summary | CRS no. | Closed date | Remarks.

## 10. RFI / TQ

Header: RFI/TQ no. [TBA], date, project, discipline, from, to, document/drawing reference (number + rev), subject.
Body: Query (what and why) - Proposed solution (optional) - Impact if unanswered (schedule/cost/safety) - Response required by - Response - Responder - Date - Status - Follow-up documents (DCN/revision). Technical wording supplied by the responsible engineer.

## 11. NCR

Header: NCR no. [TBA], date, project, location/area, raised by, document/specification reference, item/tag.
Body: Description of non-conformance - Reference requirement - Evidence (photos/records) - Severity/classification - Immediate containment - Root cause - Corrective action - Preventive action - Disposition (use-as-is / repair / rework / reject - decided by the authorized person) - Verification and closure - Signatures. You track and format; the responsible QA/engineer supplies content and decisions.

## 12. Minutes of Meeting

Header: Meeting no./title, date, time, place/online, project, chair, minute-taker, attendees (name/company/role), apologies, distribution.
Body: agenda - discussion and decisions (numbered) - action register: No. | Action | Owner | Due | Status. Next meeting. Approved by.

## 13. Hold register

| Hold no. | Document no./rev | Description | Reason | Owner | Raised date | Target release | Release date | Released by |
|---|---|---|---|---|---|---|---|---|

## 14. Rule Baseline and Conformance Check

Rule Baseline: see `rule-extraction.md` section 3.

Conformance Check:

| Rule ID | Applied? | Where in new document | Note / deviation |
|---|---|---|---|

## 15. Document Control Summary (end of every document-producing reply)

1. **Document** - number | title | rev | status | file name | format
2. **Basis** - format master: `<file>`; rule sources: `<files>`; user rules applied: `<list>`
3. **Conformance** - `<n>` of `<N>` rules applied; deviations: `<list with reasons>`
4. **Open items** - `<placeholder / decision / owner>`
5. **Observations** - `<for the responsible engineer>`
6. **Next step** - `<IDC / approval / transmittal / register entry>`
