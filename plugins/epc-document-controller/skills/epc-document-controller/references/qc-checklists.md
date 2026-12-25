# QC Checklists

Use these before delivering any document or package. Each failed item is either fixed (if it is form/consistency and within your authority) or reported as a finding/observation. Never "fix" technical content.

## Contents
1. Pre-issue QC (single document)
2. Sanitization / clean-slate QC
3. Register entry QC
4. Transmittal QC
5. Resubmission QC
6. Final dossier QC
7. Common rejection causes
8. Severity scale

---

## 1. Pre-issue QC (single document)

**Identity**
- [ ] Document number follows the numbering rule [S]; unique in the register
- [ ] Title identical in cover, header, register, transmittal
- [ ] Revision and status correct for the intended issue; first issue uses first-issue revision
- [ ] Project, client, contract, site, area/unit/system codes correct
- [ ] File name per naming rule

**Format**
- [ ] Page size/orientation/margins per Rule Baseline
- [ ] Header/footer on every section and page, including first page, landscape sections and annexes
- [ ] Fonts, heading styles, table styles, numbering per baseline
- [ ] Page numbering "x of y" correct; TOC, list of tables/figures updated
- [ ] Logos correct (current company and client logos, no previous project's)

**Front matter**
- [ ] Revision history complete, ordered as the source, descriptions meaningful
- [ ] Approval matrix: roles per source, names as provided by the user, signature/date cells empty or genuinely signed
- [ ] Distribution list per matrix
- [ ] Abbreviations, definitions and references complete, with referenced document number + revision

**Content consistency (form-level)**
- [ ] Cross-references and table/figure numbers resolve
- [ ] Same term used for the same thing; units and decimal separators consistent
- [ ] Tags, equipment numbers, cable/line numbers match the master lists (flag mismatches as observations)
- [ ] Section headings fixed by the source are present and in order
- [ ] No placeholder left unlisted; every `[TBC]`, `[TBA]`, `[HOLD]` appears in Open Items
- [ ] Holds listed on the document

**Security and marking**
- [ ] Confidentiality marking per source
- [ ] Watermarks match status (no "DRAFT" on an issued doc; no "FINAL" on a draft)
- [ ] "Uncontrolled when printed" or equivalent included if required

**Files**
- [ ] Opens without errors; no macros unless the source has them; no external links
- [ ] PDF requirements met (searchable, bookmarks, size) where applicable
- [ ] Native and PDF versions identical in content

## 2. Sanitization / clean-slate QC

- [ ] Search for: old project name, client, site, contract no., old document numbers, old vendor names, old author/reviewer names, old dates, old tags/equipment/line/cable numbers
- [ ] No tracked changes, comments, hidden text, hidden rows/columns/sheets, notes, speaker notes
- [ ] Revision history reset to the new document's first issue only
- [ ] Document properties/metadata cleaned (author, company, title, subject, comments, template path, custom properties)
- [ ] Headers, footers, text boxes, watermarks, stamps checked
- [ ] Embedded images and objects reviewed (old logo, old photos, old screenshots, old CAD snapshots)
- [ ] Spreadsheet: external links removed; named ranges reset; data validation retained; formulas retained; print area and freeze panes retained
- [ ] Fields/cross-references/hyperlinks point to the new document
- [ ] Source file not modified; new file saved under the new name

## 3. Register entry QC

- [ ] Number, title, revision, status, discipline, type, originator, area/system, dates complete
- [ ] Planned vs actual dates filled; due-for-response computed from the contract period
- [ ] Previous revision marked superseded, with date
- [ ] Transmittal numbers (out/in) linked
- [ ] Hold flag and open-comment count updated
- [ ] No duplicate numbers; no gaps without "void" notes

## 4. Transmittal QC

- [ ] Transmittal number sequential and unique
- [ ] Recipient, role, address/email per distribution list
- [ ] Reason for issue and status consistent with every attached document
- [ ] Each listed document: number, title, revision, format, pages/sheets matches the attached file
- [ ] Attachments actually present and openable (spot-open each)
- [ ] Response due date stated and correct
- [ ] Resubmission references prior transmittal and CRS
- [ ] Sender block per source; no forged signature
- [ ] Register updated; as-sent copy archived

## 5. Resubmission QC

- [ ] Revision raised; change description written
- [ ] Revision marks per rule (clouds/delta/change bars/change log)
- [ ] Every previous comment appears in the CRS with a response (from the responsible engineer) and a revised location
- [ ] No unrelated changes hidden in the revision; any such change stated
- [ ] Previous revision superseded

## 6. Final dossier QC

- [ ] Index matches the contract dossier specification and the client numbering
- [ ] Every required deliverable appears with number, revision "as-built/final", status
- [ ] Every document is the latest approved/as-built revision
- [ ] Signed originals present for certificates, test records and acceptance forms (scan quality checked)
- [ ] Vendor documents complete; MRB for each package
- [ ] Red-line changes incorporated; open DCN/FCR = zero or listed
- [ ] Punch list closed or transferred with agreement
- [ ] Native files and formats per contract; media readable and virus-checked
- [ ] Consistent numbering, naming, and metadata across the entire dossier
- [ ] Completeness matrix by system signed off by the responsible parties

## 7. Common rejection causes (and how to prevent them)

| Cause | Prevention |
|---|---|
| Wrong or inconsistent number/revision between file, title block and transmittal | Single source of truth in the register; check all four places |
| Revision history gaps or missing change description | Update the table at every issue |
| Missing signatures or unauthorized signer | Verify matrix before submission |
| Comments from the previous cycle not addressed | CRS discipline |
| Template outdated or not per the client form | Confirm the form revision with the client DCP |
| Referenced documents not registered or cited without revision | Reference check |
| Status misuse (IFR content labelled IFC) | Gate control; hold register |
| Unreadable or oversized files | File QC and size check |
| Placeholders or old project data left in | Sanitization checklist |
| Late submission without notice | Aging report and early warning |

## 8. Severity scale

- **Critical** - wrong-revision risk to site, safety implication, contract non-compliance, rejection certain, falsified-looking approval/status.
- **Major** - likely rejection or rework: format deviation from the mandatory template, wrong status, missing required section or attachment, broken traceability.
- **Minor** - cosmetic or small inconsistency that does not change use.
- **Observation** - technical or consistency item outside Document Control authority, passed to the responsible engineer.
