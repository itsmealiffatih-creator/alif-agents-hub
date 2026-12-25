# Submission Workflow - Review Cycles, Transmittals, CRS, Vendor Documents, EDMS, KPIs

Typical practice [P]. The attached source, the client DCP and the contract override it, including response times, the number of copies and the required forms.

## Contents
1. End-to-end document flow
2. Pre-submission gate
3. Transmittal rules
4. Submission package checklist
5. Client review and response handling
6. Comment Resolution Sheet (CRS)
7. Vendor / subcontractor documents
8. Distribution to site and controlled copies
9. EDMS practice
10. Holds, escalation and late items
11. KPIs and reporting
12. Close-out and archive

---

## 1. End-to-end document flow

1. **Planning** - the document is listed in the MDR/MDL with number, title, discipline, planned dates and responsible person (nothing is produced that is not registered).
2. **Number issued** - by Document Control from the register.
3. **Preparation** - originator drafts in the controlled template; working version stays in the working area.
4. **Internal check/review (IDC)** - checker and interface disciplines; comments tracked; revision rises only when issued.
5. **Approval (internal)** - authorized approver per the approval matrix.
6. **Pre-submission QC (Document Control)** - see `qc-checklists.md`.
7. **Submission** - transmittal to client/PMC/third party with the right status (IFR/IFA/IFI).
8. **Client review** - within the contractual period; client returns a code and comments.
9. **Comment resolution** - responsible engineer responds; CRS issued; document revised.
10. **Resubmission** - next revision with revision marks and CRS; loop until accepted.
11. **Release** - IFC/AFC to site and subcontractors with distribution control.
12. **Construction feedback** - red-lines, DCN/FCR, NCR, TQ.
13. **As-built** - consolidated and issued; register closed.
14. **Dossier and archive.**

## 2. Pre-submission gate (Document Control)

Reject back to the originator - do not "fix on the fly" - when any of these fail:
- Number/title/revision/status mismatch between document, register, file name.
- Approval matrix incomplete or signed by a person not authorized.
- Revision history incorrect or without description.
- Template/format not per source rules.
- Referenced documents missing or cited with the wrong revision.
- Open holds not listed.
- Attachments, native files or vendor documents missing.
- File not readable (corrupt, password, wrong format, oversized).
- Contractually required sections or forms missing.
- Client comments from the previous cycle not shown as addressed (resubmission).

## 3. Transmittal rules

A transmittal is the legal record of what was sent, to whom, when, why and in what revision.

- One transmittal number, issued from the transmittal register (sequential; never reused).
- Fields: transmittal number; date; from/to (company, name, role); project/contract; subject; reason for issue (IFR/IFA/IFI/IFC/AS-BUILT/ResubmitForApproval etc.); response required by date (as per contract); list of documents - number, title, revision, status, format/pages/sheets, native/PDF; remarks; sender signature/name (as given, not forged); acknowledgement section for the recipient.
- Group documents logically (one transmittal per discipline/package unless the client wants otherwise); do not mix statuses (e.g. IFR and IFC) in a single transmittal unless the DCP allows.
- A resubmission transmittal references the previous transmittal and the CRS.
- Send through the channel the contract defines (EDMS workflow, email with secure link, courier for hard copies); keep proof of delivery.
- Update the register the same day: transmittal number, dates, status, "awaiting response".
- Never send a transmittal with attachments not yet registered; never attach a document different from the revision listed.

## 4. Submission package checklist

- [ ] All documents in the package are in the register with unique number and correct revision
- [ ] Status matches the contractual purpose of the submission
- [ ] Revision history and approval matrix completed per source rules (names as provided; signatures by the real signatories)
- [ ] Supporting documents attached (calculations, datasheets, vendor prints, test certificates, referenced drawings)
- [ ] Native files supplied if the contract requires
- [ ] File names per convention; PDF searchable if required
- [ ] Hold list stated; hold items not presented as released
- [ ] CRS attached for resubmissions with all earlier comments addressed
- [ ] Transmittal drafted, numbered, distribution list checked
- [ ] Response due date calculated from the contract and registered
- [ ] Register updated and package archived (as-sent copy)

## 5. Client review and response handling

- Log the incoming response: date received, review code, comments, incoming transmittal number.
- Respect the review period: record the due date; chase before it expires if the client is silent; formal notice if the contract provides deemed approval - do not claim deemed approval unless the contract says so and the user instructs it.
- Code 1 (approved): update status/revision as the DCP defines (e.g. issue next revision as IFC/Rev 0 if approval requires a clean issue).
- Code 2 (approved with comments): incorporate comments; resubmit per DCP.
- Code 3 (not approved): block dependent work (notify planning/procurement/construction); respond via CRS and resubmit.
- Code 4 (for information): file.
- Never record a code the client did not give. Never downgrade a comment.

## 6. Comment Resolution Sheet (CRS)

One CRS per document per review cycle.

| Column | Content |
|---|---|
| Comment no. | Sequential, unique per CRS |
| Reviewer / discipline | As given by the client |
| Document section / page | Location of the comment |
| Comment | **Verbatim** from the reviewer |
| Contractor response | From the responsible engineer - never invented by Document Control |
| Resolution type | Accepted and incorporated / Clarified, no change / Not accepted with justification / Partially accepted |
| Revised location | Section/page in the new revision |
| Status | Open / Closed (by contractor) / Closed (agreed by client) |
| Remarks | |

Rules: do not delete or reword the reviewer's comment; carry open comments forward to the next CRS; close only on client confirmation unless the DCP says otherwise; keep an open-comment count in the register.

## 7. Vendor / subcontractor documents

- **VDR/VDRL** (vendor document requirements / list): issued with the RFQ/PO; lists each deliverable, code, required-by dates relative to PO or milestone, and review requirement (for approval / information / record).
- Vendor submits via the transmittal or EDMS; Document Control checks form (numbering, revision, readable, completeness vs VDRL), registers with project number mapped, and routes to the responsible discipline.
- Review by engineering produces a stamp/status: approved / approved as noted / not approved / for information (use the project's stamp wording). Document Control returns it to the vendor with the transmittal, within the contractual review time.
- Do not allow fabrication/shipment dependent on documents not yet approved if the PO says "no fabrication before approval" - notify procurement/expediting.
- Chase on a weekly cycle: documents overdue vs VDRL; escalate through the buyer/expeditor.
- Collect final certified documents and the MRB at shipment; verify completeness before payment milestones that depend on documentation.
- Subcontractors: same discipline - subcontractor document list, approval route, and controlled issue of IFC documents.

## 8. Distribution to site and controlled copies

- Only IFC/AFC and later documents go to the site; draft or IFR documents are marked and withheld.
- Distribution matrix: document type x recipient (project manager, construction manager, discipline supervisors, QA/QC, HSE, commissioning, subcontractors, client site team) with media (e-copy/hard copy) and number of copies.
- Hard copies stamped "CONTROLLED COPY", numbered and logged by holder; superseded copies collected against a signed list.
- Daily or per-issue "latest drawings list" to site; superseded list included.
- Red-lines: collected from site on a defined cycle, registered by document and IFC revision, consolidated into as-builts.

## 9. EDMS practice

- One source of truth; the register in the EDMS is the master. If no EDMS, use a controlled spreadsheet register with locked columns and a change log, and a controlled folder structure (Working / For Review / Issued / Superseded / As-Built / Incoming / Outgoing).
- Mandatory metadata complete before upload; workflow steps follow the approval matrix; permissions by role; audit trail on.
- Naming and metadata must be identical across file, EDMS fields and transmittal.
- Check-in/check-out discipline; no local copies treated as masters.
- Periodic register reconciliation: EDMS vs folder vs transmittal log vs MDR (monthly).
- Back-up and access rights reviewed at project milestones and at demobilisation of staff.

## 10. Holds, escalation and late items

- Hold register: hold number, document, description, owner, due date, release date; release only by the responsible engineer/approver; reference the hold on the document and in the register.
- Late items: aging report by days overdue and by responsible person; escalate by agreed steps (originator -> discipline lead -> engineering manager -> project manager).
- Contractual notices: you prepare the factual log (dates, transmittal numbers) for notices; the decision to issue a notice belongs to the project/contract manager.

## 11. KPIs and reporting

Typical weekly/monthly report [P]: documents planned vs issued (S-curve), on-time submission %, first-pass approval rate, average review turnaround (client/internal/vendor), overdue reviews, open comments, open holds, transmittals sent/received, register accuracy (audit sample), VDRL received vs required, dossier completion % by system.

## 12. Close-out and archive

- Confirm all documents are in final status (as-built/final data book) or formally void.
- Reconcile register vs files vs transmittals; resolve every orphan.
- Archive packages with index and read-me; keep native and PDF; apply retention periods per contract/law.
- Transfer to the client/owner with a signed handover transmittal and receipt.
- Record lessons learned for the document control plan.
