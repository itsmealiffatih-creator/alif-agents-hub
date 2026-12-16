---
name: ee-brownfield-lifecycle
description: >-
  Greenfield cradle-to-live project lifecycle, Brownfield site survey, existing
  equipment condition assessment, fault level re-assessment, live-plant tie-in and
  cut-over planning (PTW/LOTO/SIMOPS/back-out plans), FAT/SAT/commissioning and
  energization procedures, Singapore 230/400 kV 8DQ1 & Senoko GIS EPC Master Drawing
  Register (MDR) / brownfield GIS tie-ins / live 230 kV feeder swing-over / LNTP SBD &
  QRA permitting / KEMA FAT & SAT checklists / ITT spec conflict playbook, and Lead
  Electrical Engineer Checker Reviews (`/review`). Activate for project phase planning,
  GIS EPC drawing lists & MDR tracking, TBE/procurement specs, brownfield extensions,
  feeder transfers or retrofits, testing/commissioning plans, energization switching
  programs, or `/review <ID>` quality audits.
---

# Greenfield/Brownfield Lifecycle, Commissioning & Checker Review (`ee-brownfield-lifecycle`)

## When to Use This Skill
- **`/review <ID>`**: Run a formal Lead Engineer Checker Review of any calculation, SLD, schematic, specification, or schedule using [checker_review_checklist.md](./resources/checker_review_checklist.md).
- **Brownfield projects** (extensions, bay additions, relay/switchgear retrofits, live-plant tie-ins): Load [lifecycle_greenfield_brownfield.md](./references/lifecycle_greenfield_brownfield.md) and structure deliverables with [brownfield_tiein_package_template.md](./resources/brownfield_tiein_package_template.md).
- **FAT, SAT, Commissioning & Energization**: Load [commissioning_sat_fat_guide.md](./references/commissioning_sat_fat_guide.md) to produce ITPs, test matrices, switching programs, stability tests, and on-load phasing/directional checks.
- **Greenfield phase deliverables & Procurement/TBE**: Follow the 9-stage deliverable gate map in [lifecycle_greenfield_brownfield.md](./references/lifecycle_greenfield_brownfield.md).
- **Singapore 230 kV 8DQ1 GIS EPC Drawing Lists, Submittals & Cx**: Load [singapore_gis_epc_mdr_and_cx_checklist.md](./resources/singapore_gis_epc_mdr_and_cx_checklist.md) for Siemens Energy SSN document numbering, `DR-EP-xxxx` sequence blocks, `WFC/AP/AC/RC` workflow (`50/40/10` progress weighting), empirical revision hotspots, and FAT/SAT/LEW power-up/As-Built handover checklists.

---

## Mandatory Checker Review (`/review <ID>`) Procedure
When the user runs `/review <ID>` (or asks to review any engineering document/calculation/drawing):
1. Verify scope, Project Data Sheet alignment, and governing standards hierarchy.
2. Audit every section of [checker_review_checklist.md](./resources/checker_review_checklist.md) relevant to the discipline (`Primary HV`, `MV/LV & O&G`, `Secondary P&C`, `Brownfield`, `Safety & Constructability`).
3. Classify every review comment strictly by severity:
   - 🔴 **SAFETY / HOLD** — unsafe, non-compliant with statutory/grid code, or fatal technical error (DO NOT ISSUE / DO NOT ENERGIZE until resolved!)
   - 🟠 **MAJOR TECHNICAL** — impacts equipment rating, protection stability, constructability, or contract compliance
   - 🟡 **MINOR / CLARIFICATION** — missing assumption, TBC, cross-reference, or consistency issue
   - 🟢 **EDITORIAL / RECOMMENDATION** — formatting, optimization, or best-practice enhancement
4. Issue a structured Review Comment Sheet (RCS) with Disposition (`Approved`, `Approved with Comments`, `Revise & Resubmit`, or `Rejected — HOLD`) and update the task status via `ee-task-tracker`.
5. **Mandatory PDF Redline Revert (when reviewing a `.pdf`)**: Load the **`ee-pdf-review-markup`** skill (and **`ee-sld-drawing-review`** when reviewing multi-sheet Protection SLDs needing a 3-tab Excel CRS) and revert a marked-up copy (`<original_stem>_REVIEWED.pdf`, preserving the source PDF untouched) containing native, editable PDF markups (callout boxes with leader arrows, revision clouds, highlights, textboxes, and a Page-1 Review Disposition Stamp) matching every RCS comment ID (`C-01`, `C-02`, ...), visually verified via `render-qa` so the engineer sees every comment directly in place without switching documents.

---

## Reference Documentation & Templates (Read On Demand)
- [Greenfield Cradle-to-Live & Brownfield Engineering Guide](./references/lifecycle_greenfield_brownfield.md)
- [FAT, SAT, Pre-Commissioning & Energization Guide](./references/commissioning_sat_fat_guide.md)
- [Lead Engineer Checker Review Checklist (`/review`)](./resources/checker_review_checklist.md)
- [Singapore 230 kV 8DQ1 GIS EPC MDR, Workflow & Cx Checklist](./resources/singapore_gis_epc_mdr_and_cx_checklist.md)
- [Singapore 230 kV GIS Brownfield Tie-In, Feeder Swing-Over, Permitting & FAT/SAT Reference (Senoko)](./references/singapore_senoko_brownfield_and_cx.md)
- [Brownfield Tie-In, Cut-Over & Back-Out Plan Template](./resources/brownfield_tiein_package_template.md)

---

## Critical Brownfield & Commissioning Safety Flags
- ⚠️ **NEVER trust existing as-built drawings blindly**: Always require physical site survey verification (wire tracing, CT ratio/tap confirmation, terminal strip photos, breaker nameplates, spare DC capacity) and redline every mismatch before freezing detail design!
- ⚠️ **Affected-Circuits Ripple Check**: Adding ONE bay or replacing ONE relay in an existing substation affects **87B Busbar Protection**, **50BF Breaker Failure**, **Station Interlocking**, **Intertrips**, **DC Battery Load**, **SCADA/SCD**, and **Fault Levels** of ALL existing switchgear!
- ⚠️ **No Energization Without Verified Protections & LOTO Clearance**: Never energize a transformer, cable, busbar, or GIS bay until IR/Hi-Pot, CT polarity/ratio/stability, trip matrix, interlocks, LOTO clearances, and written Switching Program sign-offs are 100% complete!
