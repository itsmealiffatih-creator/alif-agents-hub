# Cross-Platform Session Handover & Continuity Memory

> **Last Updated:** 2026-12-28 (UTC+7)
> **Purpose:** Persistent working memory synced via `itsmealiffatih-creator/alif-agents-hub` so Alif can resume work seamlessly across platforms (Windows, macOS, Linux, Codespaces, Antigravity, Claude Code, Cursor, Codex). Whenever Alif says *"continue our previous session"* or *"recall our last conversation"*, read this file first.

---

## 1. Completed Workstreams (Session `2026-12-28`)

### A. EHV/HV Substation SLD Generator (`sld_dxf_engine.py` — Rev 18, Locked on `main`)
- **Location:** `plugins/lead-electrical-engineer/skills/ee-sld-drawing-review/scripts/sld_dxf_engine.py` & `resources/autocad_sld_blocks.json` (`6848d79`).
- **Locked Rules (DO NOT alter any equipment symbols unless explicitly requested):**
  - Tightened `ANSI SYMBOL` bottom table (`62.0 mm` width, `ANSI_TABLE_COL_WIDTHS_COMPACT = [9.5, 21.5, 9.5, 21.5]`, `H = 49.0 mm`, pure white flat tables, 100% Arial Regular no-bold, `0.00 / 0.15 / 0.25 mm` AutoCAD lineweights).
  - Exact `1. Circuit Breaker` bottom primary stem connection via `DXFDocument.cb_primary_bottom(y_top, scale)` (`-1350.0` native units; `(M)` motor bottom is `-1641.25`).
  - Full **500 kV EHV GIS 4-Diameter 1.5-CB Siemens 8DQ1** compartment topology: dedicated CB-only `-Q0` compartment, Bay A `[-Q1/-Q51/PD/-T1] | [-Q0] | [-T2] | [-Q52/PD/-Q6]`, Bay B `[-Q62/-Q52/PD] | [-T1] | [-Q0] | [-T2] | [-Q51/PD/-Q61]`, Bay C mirror of Bay A, `[Tee Node + PD]` bounded top & bottom + single vertical tee-link barrier, `-Q53` directly on vertical feeder shaft adjacent to `-Q9`, Feeder VT `-T5` facing **RIGHT** via `6. CVT` on clean horizontal stub, uniform `2.0 mm` symmetric barrier-to-symbol clearance.
  - Verified deliverables built on primary workstation: `GI_150kV_Karawah_Indah_GIS_SLD_Rev2.dxf/.pdf` (Double Busbar) and `GITET_500kV_Mandalika_GIS_1p5CB_SLD_Rev2.dxf/.pdf` (500 kV 1.5-CB).

### B. Engineering Drawing Review & CRS Engine (`sld_review_tools.py` — Rev 19, Locked on `main`)
- **Location:** `plugins/lead-electrical-engineer/skills/ee-sld-drawing-review/scripts/sld_review_tools.py` (`ed6a754`, `7416eab`).
- **Locked Standard:**
  - **Native Redline Markup PDF (`- MARKUP.pdf`):** Structured PyMuPDF rich-text (`richtext=True`) callout cards matching Alif's exact template: **BOLD** `[CRS-XXX SEVERITY] - TOPIC`, **BOLD** `1. SUBTOPIC`, indented **BOLD** `1a. WHAT:` / `1b. WHY:` / `1c. TO-DO:` + regular text, indented **ITALIC** *`Ref:`*, auto-scaled font (`5.5 -> 3.6 pt`) via `pymupdf.Story` so zero overlap occurs, plus `--crop-dir` auto-cropping of every annotated region.
  - **3-Tab Corporate Excel CRS (`.xlsx`):** 11-column `Comments Review Sheet` (`A..K`) with **`Col C: PDF Markup Screenshot`** immediately right of `Sheet / Ref` embedding real-PDF cropped PNGs, **bolded numbered issue headers** with blank-line separation (`CellRichText`) in `Reviewer Comment` (Col F) & `Recommended Resolution` (Col H), shifted Tab 1 dashboard formulas (Severity Col `E`, Status Col `J`), and leading `=` IEC 81346 tag protection.

### C. MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines (Rev 20 — Synced to `main`)
- **Location:** `plugins/lead-electrical-engineer/skills/ee-sld-drawing-review/`:
  - **MV Switchgear (20/33 kV Metal-Clad):** `scripts/mv_sld_engine.py` + `resources/mv_sld_blocks.json` (**20 DXF blocks** harvested from `DCI-SS-E-DR-602_R4`, `H2-AIS-STS-C.124`, `K006-E08-0031_B`).
  - **LV AC Distribution Board & UPS (400/230V AC + 230V UPS):** `scripts/lv_ac_sld_engine.py` + `resources/lv_ac_sld_blocks.json` (**34 DXF blocks** harvested from `DCI-SS-DR-E-603_R1`, `H2-AIS-STS-C.125`, `JKT02-SS-E-603-0`, `DCI-SS-DR-E-606_R1`, `H2-AIS-STS-C.128`, and native `K006-E08-0083` `.dwg`).
  - **LV DC Distribution Board (110/125/48/24V DC + Battery/Charger):** `scripts/lv_dc_sld_engine.py` + `resources/lv_dc_sld_blocks.json` (**30 DXF blocks** harvested from `DCI-SS-DR-E-604/605`, `H2-AIS-STS-C.126/127`, `JKT02-SS-E-604/605`, and native `K006-E08-0067` / `K006-E08-0100` `.dwg`).
  - **Reference Doc:** `references/mv_lv_sld_machines.md` (**84 new reusable DXF blocks** total; 100% portable cross-platform path resolution; zero hardcoded Windows user paths).
- **Verified Demo SLDs Generated (awaiting Alif's review/markup):**
  1. `MV_20kV_Switchgear_SLD_Rev0.dxf/.pdf` (10-cubicle 20 kV 2500A 25kA/3s Sectionalized Switchgear)
  2. `LV_400V_ACDB_Switchgear_SLD_Rev0.dxf/.pdf` (Dual-Busbar 400/230V ACDB: SST-1 + 315 kW Standby Genset + SST-2 + Bus Coupler `-Q03`, 36 feeders)
  3. `LV_230V_UPS_Essential_SLD_Rev0.dxf/.pdf` (Redundant Dual 10 kVA 230V AC UPS & Essential DB)
  4. `LV_110V_DCDB_SLD_Rev0.dxf/.pdf` (Dual-System 110V DCDB: 2×150A Chargers + 2×300Ah Ni-Cd Banks + Bus Coupler `-Q03`, 40 feeders)
  - All 4 passed programmatic & high-DPI visual QA (`420.0 × 297.0 mm` ISO A3, `['Arial Regular']`, `0.00/0.15/0.25 mm` lineweights, zero overlaps, zero path leaks).

### D. Substation DC Battery Sizing — LinkedIn Promo Video Pack (Uploaded to Google Drive)
- **Repo / Branch:** `itsmealiffatih-creator/substation-dc-battery-sizing` (`feat/linkedin-promo-videos`).
- **Assets Created:** 5 Remotion 1080p MP4 promo videos (including Video 01 v3 `28s` with uniform `46px 76px` margins across all `<Sequence>` scenes, live 4-step input simulation `SimulationStepsScene.tsx`, top-right `WALKTHROUGH` & `STEP xx/yy` badges removed, and revised real-life top-terminal-only substation battery room `hero-01-substation-battery-room.jpg`), 5 poster PNGs, `README_LINKEDIN_CAPTIONS.md`, and 5 Nano Banana studio hero visuals.
- **Google Drive Backup (Private, 16/16 files verified):**
  - Main Folder: `https://drive.google.com/drive/folders/1KbE773e3q5WTsPGXwB6LgitGrJZgv4d_` (`Substation DC Battery Sizing - LinkedIn Promo Pack (2026-12-28)`)
  - `Hero_Visuals` Subfolder: `https://drive.google.com/drive/folders/1bjtIvUpDcyoMO9UM6rGsz_Q8h6CyTF_t`
  - Video 01 v3 (Preferred): `https://drive.google.com/file/d/1fgzHvMtd-em0IcA4VBnD1-wKR11lzn_r/view`

---

## 2. Open Items & Immediate Next Actions When Resuming
1. **MV / LV AC / LV DC SLD Feedback & Refinement:** Alif has not yet sent visual review comments on the 4 new Rev0 demo SLDs (`MV_20kV_Switchgear_SLD_Rev0`, `LV_400V_ACDB_Switchgear_SLD_Rev0`, `LV_230V_UPS_Essential_SLD_Rev0`, `LV_110V_DCDB_SLD_Rev0`). When Alif provides marked-up PDFs or screenshots, apply revisions directly to `mv_sld_engine.py`, `lv_ac_sld_engine.py`, `lv_dc_sld_engine.py`, and their `*_sld_blocks.json` libraries inside `alif-agents-hub`, re-run `plugins/lead-electrical-engineer/scripts/test_suite.py`, and push to `main`.
2. **Optional Git Push for Battery Sizing Promo Branch:** Local uncommitted Remotion/Nano Banana updates on `feat/linkedin-promo-videos` inside `substation-dc-battery-sizing` (on primary Windows workstation) can be committed & pushed to GitHub if Alif wants source-code sync in addition to the Google Drive render pack.
3. **Rule Reminder:** Never change any SLD equipment symbol geometry (`autocad_sld_blocks.json`, `mv_sld_blocks.json`, `lv_ac_sld_blocks.json`, `lv_dc_sld_blocks.json`) unless Alif explicitly requests it.
