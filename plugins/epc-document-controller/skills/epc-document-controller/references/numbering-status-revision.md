# Numbering, Naming, Revision, Status and Review Codes (typical defaults)

**Everything in this file is [P] typical practice.** The attached source, the client DCP and the contract override it. Use it only to fill gaps or to propose a scheme when the user has none. Always say so when you apply a default.

## Contents
1. Numbering scheme pattern
2. Discipline codes
3. Document type codes
4. Revision schemes
5. Status ("reason for issue") codes
6. Client review codes
7. Metadata fields
8. File naming
9. Revision control rules
10. Superseding and distribution control
11. Date, language and unit defaults

---

## 1. Numbering scheme pattern

A typical structured number (segments are examples; the real scheme comes from the project DCP):

`<PROJECT>-<ORIGINATOR>-<AREA/UNIT/SYSTEM>-<DISCIPLINE>-<DOC TYPE>-<SEQUENCE>[-<SHEET>]`

Example (illustrative only): `PRJ123-ABC-GS01-E-DWG-0012-01`

Rules that hold on every well-run project [P]:
- One number per document; the number never changes across revisions.
- Sequence numbers are issued by Document Control from the register (never self-assigned), never reused, never skipped silently (a skipped number is recorded as "void").
- Multi-sheet drawings: same number, sheet suffix, "Sheet n of N" on every sheet.
- Vendor documents carry the vendor's own number *and* the project (EPC) number mapped in the register; the register holds both.
- The number appears identically in: document body/title block, header, file name, register, transmittal.
- Client numbering overlays: if the client requires its own document number, the register holds both numbers and the title block shows what the contract requires.

## 2. Discipline codes (typical)

| Code | Discipline |
|---|---|
| E | Electrical (primary, secondary, power) |
| P | Protection and control (if separate from E) |
| I | Instrumentation and control |
| T | Telecommunication |
| SC | SCADA / automation |
| C | Civil |
| S | Structural |
| A | Architectural / building services |
| M | Mechanical / rotating / static equipment |
| PR | Process |
| PI | Piping |
| PL | Pipeline |
| H | HVAC |
| HS | HSE |
| QA | Quality |
| PM | Project management / planning / cost |
| PC | Procurement / contracts |
| CN | Construction |
| CM | Commissioning |
| DC | Document control |

Use the project's own list when it exists; do not mix.

## 3. Document type codes (typical)

| Code | Type | Code | Type |
|---|---|---|---|
| DWG | Drawing | SPC | Specification |
| DS | Datasheet | CAL | Calculation |
| RPT | Report | PRC | Procedure |
| PLN | Plan | LST | List/Index |
| SCH | Schedule | MOM | Minutes of meeting |
| ITP | Inspection and test plan | MS | Method statement |
| TRN | Transmittal | LTR | Letter |
| RFI | Request for information | TQ | Technical query |
| NCR | Non-conformance report | SI | Site instruction |
| DCN | Design change notice | FCR | Field change request |
| CRS | Comment resolution sheet | REG | Register |
| MAN | Manual | CRT | Certificate |
| FRM | Form/checklist | DBK | Data book / dossier |
| BOQ | Bill of quantities | MTO | Material take-off |

## 4. Revision schemes

Two common schemes - use the one in the source:

**Scheme 1 - Letters then numbers**
- A, B, C ... : issued for review/comment/approval (pre-approval revisions).
- 0, 1, 2 ... : issued for construction/approved/as-built (post-approval revisions). Rev 0 = first approved issue.

**Scheme 2 - Numbers only**
- 00, 01, 02 ... with the status code carrying the meaning; first issue Rev 00 or 0A etc.

Rules:
- First issue is the first-issue revision of the scheme (e.g. Rev A, or Rev 00/0A) - **never Rev 0 for an unapproved document in Scheme 1**.
- Revisions are consecutive; no skipping, no re-use. A rejected revision stays on record.
- A revision increments whenever the document is re-issued with *any* content change after issue, however small. Typo fixes after issue still increment (or follow the project's "editorial change" rule if it has one).
- Revision history lists every revision: Rev | Date | Reason/status | Description of change | Prepared | Checked | Approved. Order (oldest first or newest first) follows the source.
- Drawings: revision clouds + delta symbol with revision letter at each change, cleared at the next approved issue if the DCP says so; revision block on the sheet.
- Documents: change summary in the revision table and/or change bars; for large rewrites say "Complete revision".

## 5. Status (reason for issue) codes - typical

| Code | Meaning | Typical use |
|---|---|---|
| IDC | Inter-discipline check | Internal; before client issue |
| IFR | Issued for review | To client/PMC/consultant for review |
| IFA | Issued for approval | To client for approval |
| IFI | Issued for information | No approval needed |
| IFB / IFT | Issued for bid / tender | Tender stage |
| IFP | Issued for purchase | Procurement |
| IFH | Issued for HAZOP | Process safety study |
| IFC | Issued for construction | Approved and released to site |
| AFC | Approved for construction | Equivalent client-approved status (project uses IFC or AFC) |
| IFCom | Issued for commissioning | Commissioning stage |
| AB / ASB | As-built | Final record |
| VOID / SUPERSEDED | Withdrawn / replaced | Register only |

Rules [P]:
- The status on the document must match the status in the register and the transmittal.
- Status moves forward through defined gates; going backwards needs a new revision with a reason.
- Documents must not be issued to site until IFC/AFC status is reached; "IFR" documents on site are an NCR-level breach.
- **Holds**: open items that restrict use (e.g. "HOLD 1: cable sizes pending vendor data") are listed on the document, tracked in the hold register, and block IFC release for the held part.

## 6. Client review codes - typical

Typical four-code scheme (Code numbers and wording differ by client - use the source/DCP wording):

| Code | Meaning | Contractor action |
|---|---|---|
| 1 | Approved / No comments | Proceed; issue final or IFC |
| 2 | Approved with comments (incorporate; no resubmission needed or resubmit for record) | Incorporate comments; resubmit per DCP |
| 3 | Not approved / Revise and resubmit | Do not proceed with dependent work; resubmit with CRS |
| 4 | For information / Review not required | File; no action |

Another common variant uses A/B/C/D (A approved, B approved as noted, C revise and resubmit, D not accepted/for information). Record the client's code exactly as given; never translate or infer a code.

## 7. Metadata fields (typical EDMS / register fields) - ISO 7200-type thinking [R]

Document number; title; revision; status/reason for issue; document type; discipline; originator (company); area/unit/system; project/contract/WBS; planned issue date; actual issue date; due-for-response date; client review code; transmittal number (out) and (in); file name; file format; number of sheets/pages; native-file availability; confidentiality class; supersedes (number/rev); related documents; hold flag; responsible engineer; document controller; remarks.

## 8. File naming

Default pattern [P]: `<Document Number>_<Rev>_<Short title>.<ext>`
Example: `PRJ123-ABC-GS01-E-DWG-0012-01_RevB_Single Line Diagram 150kV.pdf`

Rules:
- Same number and revision as the title block; no spaces/special characters if the EDMS bans them (use hyphen/underscore).
- Native file and PDF share the name apart from extension.
- No words like "final", "new", "copy", "latest", initials, or dates unless the DCP says dates go in the name.
- Vendor files keep an additional vendor-number column in the register - not in the file name unless the DCP says.

## 9. Revision control rules [P]

1. Only one current revision per document; all earlier ones are superseded the moment the new revision is issued.
2. A revision is only "issued" when registered and transmitted.
3. Never edit an issued document in place; always create the next revision.
4. Markups on site (red-lines) are controlled records tied to the IFC revision and consolidated into the as-built.
5. Document-to-document references quote the revision or say "latest approved revision, as listed in the MDR".
6. Version (working draft v0.1, v0.2) is not revision; draft versions stay in the working area and never go in the register as issued.

## 10. Superseding and distribution control

- Register the superseded revision with its supersede date and the replacing revision.
- Withdraw superseded copies from site/office; stamp retained copies "SUPERSEDED - FOR RECORD ONLY"; keep a collection log signed by the holder.
- Printed copies are uncontrolled unless stamped "CONTROLLED COPY" with copy number and holder.
- Distribution lists are per document type and discipline; maintained by Document Control; reviewed when personnel or subcontractors change.

## 11. Date, language and unit defaults [P]

- Date: `DD-MMM-YYYY` (e.g. 26-Nov-2026); ISO 8601 `YYYY-MM-DD` [R] in file names/metadata if the DCP requires.
- Language: English for international EPC/client documents; bilingual where the contract requires (see `locale-indonesia.md`).
- Units: SI; kV, MVA, mm, bar(g), degC - follow the source.
