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

### C. MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines (Rev 21 — MAF Feedback Applied & Agents/Skills Synced to `main`)
- **Location:** `plugins/lead-electrical-engineer/skills/ee-sld-drawing-review/`:
  - **Core DXF->PDF Renderer (`scripts/sld_dxf_engine.py`):** Fixed PyMuPDF `Shape.finish(..., closePath=is_closed)` so open `LWPOLYLINE` entities (MCCB thermal U-notch, withdrawable draw-out chevrons, battery charger / UPS sine waves) never render erroneously closed; added `LW_CB_MAIN = 18` (`0.18 mm` AutoCAD DXF → exact `0.50 pt` in PDF) for all LV main CB power-path strokes.
  - **MV Switchgear (20/33 kV Metal-Clad):** `scripts/mv_sld_engine.py` + `resources/mv_sld_blocks.json` (**20 DXF blocks**):
    - Updated busbar labels to include `50Hz` as the last term (`BUS SECTION 1 - 20kV, 2500A, 25kA/3s, 50Hz`, `BUS SECTION 2 - 20kV, 2500A, 25kA/3s, 50Hz`, fallback `MAIN BUSBAR - 20kV, 2500A, 25kA/3s, 50Hz`).
    - Revised `MV_VCB_WITHDRAWABLE` & `MV_BUS_SECTION_CB`: `[##]` mechanism box linked via crisp dashed horizontal line to blade and dashed vertical line down to `(M)` motor drive below `[##]`; added short-circuit rating line (`cb_sc_rating`, e.g., `25kA/3s`) beneath `-Q0` & `In`.
    - Revised `MV_CT_2C` & `MV_CT_3C`: removed `/ 3` phase-count slash below `P1`; horizontally & vertically center-aligned every CT core spec block with its corresponding CT core circle.
    - Straightened CT-to-Relay (`-F1`) connection wire to a single horizontal line (zero jog).
    - Rotated all Wye (`Y`) symbols upright (`MV_VT_BUSBAR`, `MV_VT_FEEDER`, `MV_AUX_TRAFO`).
    - Compacted bottom `MV SWITCHGEAR SYMBOL LEGEND` (`103.5 mm`), `MV SWITCHGEAR TECHNICAL DATA` (`62.0 mm`), and `ANSI / IEEE C37.2 PROTECTION CODE KEY` (`62.0 mm`) tables to eliminate excess column whitespace.
  - **LV AC Distribution Board & UPS (400/230V AC + 230V UPS):** `scripts/lv_ac_sld_engine.py` + `resources/lv_ac_sld_blocks.json` (**34 DXF blocks**):
    - Rotated Wye (`Y`) symbol upright in `LV_AUX_TRAFO`; removed diagonal varistor/edge shape from `LV_SPD` & `LV_SPD_LEGEND`.
    - Rebuilt `LV_MCB_AUX`, `LV_MCB_SIMPLE` (`0.50 pt` / `lw=18` main CB power-path strokes; hairline NC `21/22`), and `draw_outgoing_feeders()` (applies to both ACDB & UPS) to the exact Siemens Energy outgoing DB feeder standard: upper & lower cable ticks + 3-line cable spec (`1Rx4(L1,L2,L3,N)` / `1Rx2(L1,N)`, `1Cx..mm2`, `PVC Insulation`), continuous top & bottom horizontal auxiliary signaling rails, MCB + mechanically linked NC auxiliary contact (`21`/`22`), left-aligned 4-line breaker spec (`Q1.x` / `In` / `AT-2P|4P` / `15kA`), and outgoing terminal circle (`-X1.x O (L1,N)` / `(L1,L2,L3,N)`).
    - Compacted bottom `LEGENDS` (`42.5 mm`) and `UPS SLD LEGENDS` (`96.0 mm`) column widths and reduced vertical whitespace between Note 3, `SUPPLY VOLTAGE`, and `CABLE COLOR CODE`.
  - **LV DC Distribution Board (110/125/48/24V DC + Battery/Charger):** `scripts/lv_dc_sld_engine.py` + `resources/lv_dc_sld_blocks.json` (**30 DXF blocks**):
    - Removed diagonal varistor/edge shape from `DC_SPD` & `DC_SPD_H`; open thermal U-notch fixed on `DC_MCCB_MOTORIZED_2P` / `DC_MCCB_MOTORIZED_2P_R`.
    - Rebuilt `DC_MCB_2P`, `DC_MCB_2P_LEGEND` (`0.50 pt` / `lw=18` main CB power-path strokes; hairline NC `21/22`), and `_draw_feeder_row()` to the exact Siemens Energy outgoing DB feeder standard (`1Rx2(L+,L-)` / `1Cx..mm2` / `PVC Insulation`, dual aux rails, NC `21`/`22` aux contact, left-aligned `Q1.x / In / AT-2P / 15kA`, and `-X1.x O (L+,L-)` terminal circle).
  - **Agent & Skill Knowledge Synced:** Updated `agents/substation-lead.md`, `rules/AGENTS.md`, `skills/ee-sld-drawing-review/SKILL.md`, and `references/mv_lv_sld_machines.md` (**84 MV/LV + 17 EHV/HV = 101 reusable DXF blocks** total; 100% portable cross-platform path resolution; zero hardcoded Windows user paths).
- **Verified Demo SLDs Regenerated (Rev1):**
  1. `MV_20kV_Switchgear_SLD_Rev1.dxf/.pdf`
  2. `LV_400V_ACDB_Switchgear_SLD_Rev1.dxf/.pdf`
  3. `LV_230V_UPS_Essential_SLD_Rev1.dxf/.pdf`
  4. `LV_110V_DCDB_SLD_Rev1.dxf/.pdf`
  - All 4 passed programmatic `test_suite.py` (12/12 suites) and high-DPI visual QA.

### D. Substation DC Battery Sizing — LinkedIn Promo Video Pack (Uploaded to Google Drive)
- **Repo / Branch:** `itsmealiffatih-creator/substation-dc-battery-sizing` (`feat/linkedin-promo-videos`).
- **Assets Created:** 5 Remotion 1080p MP4 promo videos (including Video 01 v3 `28s` with uniform `46px 76px` margins across all `<Sequence>` scenes, live 4-step input simulation `SimulationStepsScene.tsx`, top-right `WALKTHROUGH` & `STEP xx/yy` badges removed, and revised real-life top-terminal-only substation battery room `hero-01-substation-battery-room.jpg`), 5 poster PNGs, `README_LINKEDIN_CAPTIONS.md`, and 5 Nano Banana studio hero visuals.
- **Google Drive Backup (Private, 16/16 files verified):**
  - Main Folder: `https://drive.google.com/drive/folders/1KbE773e3q5WTsPGXwB6LgitGrJZgv4d_` (`Substation DC Battery Sizing - LinkedIn Promo Pack (2026-12-28)`)
  - `Hero_Visuals` Subfolder: `https://drive.google.com/drive/folders/1bjtIvUpDcyoMO9UM6rGsz_Q8h6CyTF_t`
  - Video 01 v3 (Preferred): `https://drive.google.com/file/d/1fgzHvMtd-em0IcA4VBnD1-wKR11lzn_r/view`

---

## 2. Open Items & Immediate Next Actions When Resuming
1. **MV / LV AC / LV DC SLD Rev1 Sign-Off:** All MAF Rev0 markup comments on MV 20kV, LV 400V ACDB, LV 230V UPS, and LV 110V DCDB have been applied in Rev 21 and pushed to `main`. Awaiting Alif's confirmation on the Rev1 PDFs or any further fine-tuning.
2. **Optional Git Push for Battery Sizing Promo Branch:** Local uncommitted Remotion/Nano Banana updates on `feat/linkedin-promo-videos` inside `substation-dc-battery-sizing` (on primary Windows workstation) can be committed & pushed to GitHub if Alif wants source-code sync in addition to the Google Drive render pack.
3. **Rule Reminder:** Never change any SLD equipment symbol geometry (`autocad_sld_blocks.json`, `mv_sld_blocks.json`, `lv_ac_sld_blocks.json`, `lv_dc_sld_blocks.json`) unless Alif explicitly requests it.
