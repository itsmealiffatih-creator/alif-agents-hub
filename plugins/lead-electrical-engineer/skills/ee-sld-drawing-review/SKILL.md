---
name: ee-sld-drawing-review
description: >-
  End-to-end Single-Line Diagram (SLD) Drafting AND Protection SLD / Engineering Drawing
  Checker Review workflow. For SLD CREATION, enforces the mandatory DXF-first -> Publish-PDF
  workflow via pure-Python sld_dxf_engine.py (never using AutoCAD MCP), strictly following
  the Senoko ISO A3 CAD Drawing Template (420x297mm, 1-8 / H-A zone grid, right-hand white
  flat title block), official AutoCAD 2026 Insert Ribbon DXF BLOCK equipment symbols + exact
  reference GIS Gas-Tight Bushing, UHF PD ('PD' on top), horizontal LA (-F1), twin-flange
  inverted-trapezoid Cable Sealing End (-Z1), enlarged 2W (YNyn0+d w/ overlapping +d circle) &
  3W (Dyn1yn1 w/ straight LV exits) Power Transformers, official 1-core Neutral CTs (8. R-CT (1C))
  + NGR chains (Y-apex tapped, earth-limit aligned), enlarged ~80% fill motor 'M', left-facing
  equipment (LA right), left-side DS node with exact-middle jumper barrier, full left-side ratings /
  right-side CT CORE lines / VT core-edge labels, compact 49mm reference 3-table bottom strip (ANSI
  SYMBOL, 11-row SYMBOL/DESIGNATION/DESCRIPTION incl. -T1/-T2, DESCRIPTION), exact AutoCAD lineweights
  (0.00mm general/symbols/tables, 0.15mm busbars, 0.25mm outer title block), 100% white flat tables,
  and 100% Arial Regular (no bold).
  For SLD REVIEW, combines PyMuPDF coordinate extraction, bay-by-bay CT loading audits, 12-category
  IEC/EPC QC, 3-tab Excel CRS, and native PDF redline markup. Activate whenever creating, drafting,
  reviewing, auditing, or marking up any Key SLD, Protection SLD, GIS SLD, or electrical schematic DXF/PDF.
---

# Single-Line Diagram (SLD) Drafting & Checker Review (`ee-sld-drawing-review`)

## Part A — Mandatory Standing SLD Drafting Standard (DXF-First → Publish PDF)

**Standing Rule (Mandatory for all SLD creation until superseded — Agents & Skills only, NO AutoCAD MCP):**
Whenever creating or regenerating any Single-Line Diagram (Key SLD, Protection & Metering SLD, GIS SLD, or Auxiliary SLD), you **MUST**:
1. **Design `.dxf` First, Then Publish `.pdf` (`no_bold=True`):** Author a native AutoCAD AC1015 `.dxf` (`420 × 297 mm` ISO A3 Landscape) using [sld_dxf_engine.py](./scripts/sld_dxf_engine.py) (`DXFDocument(no_bold=True)`), then publish the `.pdf` directly from the saved `.dxf` via `publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)`. **Never call MCP AutoCAD.**
2. **Strict Senoko Drawing Template & Compact Larger Layout:** Follow the Senoko ISO A3 Landscape (`420 × 297 mm`) frame (`1–8` / `H–A` zone grids, clean unboxed bay headers, vertical rotated bay ID boxes `=E01`, right-hand vertical white flat Title Block & clean `NOTES` sidebar with `include_sidebar_legends=False` when the bottom reference Symbol Table is used). Keep vertical conductor segments tight and compact (zero long empty wires) at large readable block scale (`S ≈ 0.0056`). Never leak local file paths.
3. **Strict AutoCAD Lineweights (DXF Code `370` & Published PDF):**
   - **`0.00 mm` (`lw = 0`, PDF `0.15 pt` hairline):** ALL general lines, conductors, equipment symbols, auxiliary contacts (`21/22`), dashed earth leads, inner title block dividers, and flat white table grids.
   - **`0.15 mm` (`lw = 15`, PDF `0.4252 pt`):** Main HV/MV/LV Busbars (`BUSBAR-1`, `BUSBAR-2`, bus-coupler & bus-tie trunks).
   - **`0.18 mm` (`lw = 18` / `LW_CB_MAIN`, PDF exact `0.50 pt`):** Main CB power-path strokes (top stem, `X` contact, open blade, bottom stem) on **all LV system SLDs** (`LV_MCB_AUX`, `LV_MCB_SIMPLE`, `DC_MCB_2P`, `DC_MCB_2P_LEGEND` across 400/230V ACDB, 230V UPS, and 110/125/48/24V DCDB); NC `21/22` aux contacts & signaling rails remain hairline (`0.15 pt`).
   - **`0.25 mm` (`lw = 25`, PDF `0.7087 pt`):** Outer drawing border and outer title block frame.
   - **Open `LWPOLYLINE` Fidelity:** `publish_dxf_to_pdf()` enforces `closePath=is_closed` so MCCB thermal trip U-notches, withdrawable draw-out chevrons, and charger/UPS sine waves render cleanly open.
4. **Official AutoCAD 2026 Insert Ribbon Blocks + Exact Reference GIS Symbols (`resources/autocad_sld_blocks.json` via `register_autocad_insert_blocks()`):**
   - `1. Circuit Breaker` (`-Q01`): open blade + `×` contact + **`+`-crosshair spring square** + `(M)`
   - `2. Disconnecting Switch` (`-Q1/-Q2/-Q91`, ALL facing LEFT!) & `2. Disconnecting Switch reverse`
   - `3. ISOLATED EARTHING SWITCH` (`-Q1.1/-Q61.1`, with black tap node dot) & `4. NON-ISOLATED EARTHING SWITCH` (`-Q15`, facing LEFT)
   - `5. HIGH-SPEED EARTHING SWITCH` (`-Q81`, **MUST include black primary tap node dot** just like `-Q1.1`/`-Q61.1`)
   - `6. CVT` / `6. CVT (L)` (3-winding clover with internal `Y` wye symbols + isolator) & `7. CVT (2 OUTGOING)`
   - `8. CT (2C..5C)` (`P2` top), `8. R-CT (2C..5C)` (`P1` top), **`8. R-CT (1C)` / `8. R-CT (1C) (L)`** (official 1-core neutral CT for transformer NGR chains), + `ATS`; all motor `'M'` letters enlarged (`1.45 × R`, ~80% circle fill, zero overlap).
   - Exact reference companion blocks: `SYM_GIS_CABLE_Z1` (twin-flange + hollow inverted trapezoid Cable Sealing End), `SYM_GIS_OHL_Z1`, `SYM_ARRESTER_R` (horizontal hollow rect + solid filled triangle pointing to 3-bar earth, facing RIGHT), `SYM_GAS_BARRIER_H`/`V` (single crisp solid bar), `SYM_PD_U`/`R` (conductor dot + gap + plate + stem + dot + **`PD` on top**), **`SYM_TX_2W_YNyn0d`** (enlarged 2W trafo with overlapping `+d` tertiary circle & Y-apex horizontal neutral taps), **`SYM_TX_3W_Dyn1yn1`** (enlarged 3W trafo with Y-apex neutral taps & straight vertical LV outgoing leads), and **`SYM_NGR`**.
5. **Equipment Orientation, Left-Side DS Node, Full Ratings & GIS Gas/PD Sectionizing (Mandatory):**
   - **Orientation:** ALL switchgear faces **LEFT**, except Surge Arrester (`-F1`) facing **RIGHT** — and on **1.5-CB EHV GIS feeder branches**, Feeder VT (`-T5`) also faces **RIGHT** (`6. CVT`) cleanly on the right side of the feeder trunk. Always connect CB bottom primary trunks to `DXFDocument.cb_primary_bottom(y_top, scale)` (`-1350.0` native units, NEVER `-1641.25` which is the `(M)` motor circle bottom).
   - **Left-Side DS Node (Double Busbar):** Main vertical bay shaft drops directly under the left-side DS (`-Q1`) with a junction node dot on the `-Q1` vertical trunk so the `-Q1`/`-Q2` **vertical gas-tight bushing sits in the exact middle** of the horizontal jumper.
   - **Ratings & Placement:** Every bay line has voltage-level designation (`=E01`..`=E08` or `=C01`..`=C04`) + description. All equipment designations & ratings go on the **LEFT** (CB/DS: designation + `Ir` + `Ik/tk`; ES/HSES: designation + `Ik/tk`; Power Transformers: 6-line stack — designation, voltage level, MVA, cooling, vector group, `Uk%`), EXCEPT: **CT** (`-CT1`/`-CT2`/`-T1`..`-T4` on LEFT, core ratings on RIGHT strictly as `CORE [N]: [ratio].[class] ([purpose])`) and **Feeder VT** (designation & ratio on **BOTTOM**, core classes `W1`/`W2`/`W3` beside outer edge of each core; Busbar VT designation/ratio on **LEFT** + core classes beside core edges). Transformer neutral NGR chains extend horizontally from the exact `Y`/`y` star apex through official `8. R-CT (1C)` (`64REF`) → `SYM_NGR` → `8. R-CT (1C)` (`51N`) → 3-bar Earth, positioned clear of straight outgoing MV switchgear lines/labels with the earth bottom aligned cleanly near the MV label baseline.
   - **GIS Gas-Tight Sectionizing & UHF PD:** Vertical busbar gas-tight bushings between every bay & end module; functional compartments ONLY (never box bare 3-way Tee dots into empty compartments!) with **uniform symmetric barrier-to-symbol clearance (`2.0 mm`)** across the entire drawing (measured to true symbol edges including ES/HSES `(M)` motor top `es_motor_top_y()`). UHF PD sensors (`PD` on top) across all major compartments: BB1/BB2 bay modules, every CB compartment, every feeder termination, plus Tee/DS and feeder CT compartments on 1.5-CB schemes.
6. **Compact Reference 3-Table Bottom Strip (`H = 49.0 mm`), White Flat Tables & 100% Arial Regular (ZERO Bold):**
   - Pure flat white (`#FFFFFF`) tables (`0.00 mm` thin black grid lines, zero colored fills) following the exact 3-table reference bottom layout with **dramatically tightened `ANSI SYMBOL` description columns** (`62 / 62 / 52 mm`, `ANSI_TABLE_COL_WIDTHS_COMPACT = [9.5, 21.5, 9.5, 21.5]`, `H = 49.0 mm`, `y = 58.0..9.0 mm`): **Left `ANSI SYMBOL`** (4-col paired protection codes), **Center `SYMBOL | DESIGNATION | DESCRIPTION`** (11 rows, live CAD blocks in Col 1), **Right `DESCRIPTION`** (12-row GIS technical parameters).
   - **100% embedded TrueType Arial Regular ONLY (`['Arial Regular']` — NO BOLD TEXT anywhere on the drawing page).** Always inspect published PDF high-DPI PNG crops via `read_file`.
7. **MV Switchgear & LV ACDB / UPS / DCDB SLD Machines (Rev 21 Locked — `mv_sld_engine.py`, `lv_ac_sld_engine.py`, `lv_dc_sld_engine.py` + 84 DXF blocks):**
   - **Cross-Drawing Locked Rules:** Upright Wye (`Y`) on all VTs & transformers (`MV_VT_BUSBAR`, `MV_VT_FEEDER`, `MV_AUX_TRAFO`, `LV_AUX_TRAFO`); clean rectangle SPD with **no diagonal/edge shape** (`LV_SPD`, `LV_SPD_LEGEND`, `DC_SPD`, `DC_SPD_H`); open thermal U-notch on all motorized/manual MCCBs; exact **`0.50 pt` (`lw=18`)** main CB power-path strokes on all LV outgoing/input MCBs.
   - **MV Switchgear (`mv_sld_engine.py`):** Busbar labels end with frequency (`BUS SECTION 1 - 20kV, 2500A, 25kA/3s, 50Hz`); VCB `-Q0` has `[##]` with dashed horizontal link to blade, dashed vertical link down to `(M)` below `[##]`, and 3rd short-circuit rating line (`cb_sc_rating`); CTs have no `/ 3` slash and center-align every core spec with its CT core circle; straight horizontal wire from CT tap to `-F1` relay box; compact bottom tables (`103.5 mm` Legend, `62.0 mm` Tech Data & ANSI Key).
   - **LV ACDB, UPS & DCDB (`lv_ac_sld_engine.py`, `lv_dc_sld_engine.py`):** Every outgoing DB feeder uses the exact Siemens Energy standard — upper & lower cable ticks + 3-line cable spec (`1Rx4(L1,L2,L3,N)` / `1Rx2(L1,N)` / `1Rx2(L+,L-)`, `1Cx..mm2`, `PVC Insulation`), continuous top & bottom horizontal aux signaling rails, `0.50 pt` main CB + hairline NC `21/22` aux contact, left-aligned `Q1.x / In / AT-2P|4P / 15kA`, and outgoing terminal circle (`-X1.x O (L1,N)/(L1,L2,L3,N)/(L+,L-)`); compact bottom `LEGENDS` (`42.5 mm` ACDB, `96.0 mm` UPS) & tightened bottom notes spacing.

See full geometry specifications in [Senoko Reference Template & Equipment Symbol Standard](./references/senoko_sld_template_and_symbols.md) and [MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines](./references/mv_lv_sld_machines.md).

---

## Part B — Protection SLD & Engineering Drawing Checker Review

Proven multi-sheet checker review workflow (battle-tested on 230 kV GIS 1.5-CB Diameter Protection SLDs under Singapore EMA / SP PowerGrid & IEC standards). Produces **two synchronized client/contractor-ready deliverables** from any multi-sheet PDF drawing:
1. **3-Tab Corporate Excel Comments Review Sheet (`.xlsx`)** — `Summary & Dashboard` (live `COUNTIF`/`COUNTIFS` referencing Severity Col `E` & Status Col `J` + Disposition Code 1–4), `Comments Review Sheet` (**11 columns `A..K`**, including **`Col C: PDF Markup Screenshot`** immediately to the right of `Sheet / Ref` with real-PDF cropped screenshots embedded cleanly inside each row, **bolded numbered issue titles** with blank-line whitespace between multiple issues via `CellRichText` in `Reviewer Comment` & `Recommended Resolution`, color-coded `HOLD` / `MAJOR` / `MINOR` / `REC` + contractor response dropdowns, and automatic string protection for leading `=` IEC 81346 tags), and `Feeder & CT Audit` (live bay current & CT loading % formulas).
2. **Non-Destructive Redline-Annotated Markup PDF (`- MARKUP.pdf`)** — native editable PDF annotations (compatible with PDF-XChange Editor, Adobe Acrobat, Bluebeam Revu, and Edge): translucent highlight box directly over each offending part, crisp leader arrow, non-overlapping **native rich-text (`richtext=True`) callout card** strictly following the structured template (**BOLD** `[CRS-XXX SEVERITY] - TOPIC`, **BOLD** `1. SUBTOPIC`, indented **BOLD** `1a. WHAT:` / `1b. WHY:` / `1c. TO-DO:` + regular explanation, indented **ITALIC** *`Ref: ...`*) with `pymupdf.Story` auto-fit font scaling (`5.5→3.6 pt`) so zero text clips or overlaps commented SLD symbols, auto-cropped `--crop-dir` PNGs for Excel Col C embedding, full text in the Comments Pane, and top status disposition stamp.

---

## Bundled CLI Tooling (`scripts/sld_review_tools.py`)

Run directly via Python (`pymupdf` + `openpyxl`):

```powershell
$SLD_TOOL = "~/.gemini/config\plugins\lead-electrical-engineer\skills\ee-sld-drawing-review\scripts\sld_review_tools.py"
```

### Stage 1 — Extract Coordinates, Text Blocks & High-DPI Visual Crops
Never review a multi-sheet SLD from low-res thumbnails alone. Extract every text block with `(x0, y0, x1, y1)` bounding boxes and render high-DPI quadrant crops for visual verification:
```powershell
python $SLD_TOOL inspect --pdf "<drawing.pdf>" --out-dir "<scratch/sld_inspect>" --dpi 220 [--pages 1,5,6,8]
```
Outputs:
- `all_text_blocks.json` — exact text + coordinates per page for cross-sheet diffing and precise PDF markup placement.
- `page_XX_full.png` & high-DPI crops (`top_left`, `bottom_left`, `right_panel`) to inspect with `read_file`.

### Stage 2 — Machine-Verify Bay Feeder Currents & CT Ratio Loading
Verify every feeder/GSU/transformer circuit against its drawn CT primary rating at `1.0 pu` and minimum operating voltage (e.g., `0.90 pu`, PF `0.85` per grid code):
```powershell
python $SLD_TOOL audit-ct --input "<feeders.json>" [--json]
```
Flags **`OVERLOAD (>100%)`**, **`HIGH (>80%)`**, and **`UNDERLOAD (<15%)`** automatically. Also run `ee-secondary-pc/scripts/secondary_calcs.py ct-check` whenever CT knee-point ($V_k$), burden, or actual $ALF'$ data is present.

### Stage 3 — Systematic Technical & Document Control Audit
Walk every sheet against [Protection SLD & EPC Doc Control Audit Checklist](./references/sld_protection_review_checklist.md):
- Busbar naming & bus-section tagging (`1A/1B`, `2A/2B`)
- Bay CT primary sizing, core accuracy class (`5P20`/`PX`/`TPY` vs `0.2S`/`0.5`), `1A` vs `5A` consistency, HRR vs LMD core wiring, and **zero unequal hardwired CT paralleling**
- 87B / 50BF Central Unit port-mapping reconciliation across ALL sheets + `CORE 1` vs `CORE 2` verification
- Bus Section (`=D05` / coupler) overlapping CTs (CB dead zone), 50BF, BCU (`25`), backup `50/51`, and maintenance earthing switches
- Busbar VT sectioning & Synchrocheck (`25`) out-of-phase closing hazard across open bus sections
- Double-sided maintenance earthing switches on every CB (`.A`, `.B`, `.C`, bus section)
- Shunt reactor / dual-GSU tee protection zones & feeder VT placement (line side vs tee side) + dual `3P` windings / VT MCBs / `60` VTFF
- Revenue metering accuracy (`Cl. 0.2S` CT `FS<=5` / `Cl. 0.2` VT per EMA/PLN/TNB metering codes)
- IEC 81346 tag uniqueness & `-Q` vs `-T` polarity/inversion
- EPC Pre-Issue Doc Control QC (Title Block blanks, 3-way Rev mismatch PDF/DWG/Title Block, date sanity, blank Refs/Notes, Checker ≠ Approver, local file-path plot-stamp leak, Symbol Legend 1-for-1 check, CAD typos)

Classify every finding strictly as:
- 🔴 **`HOLD`** — Life/equipment safety hazard, guaranteed protection maloperation, or severe overload/code violation → **Code 3 (`REJECTED — HOLD / REVISE & RESUBMIT`)**
- 🟠 **`MAJOR`** — Major technical, utility/grid-code compliance, or EPC Document Control failure
- 🟡 **`MINOR`** — Drafting, legend, or cross-sheet label inconsistency
- 🟢 **`REC`** — Editorial cleanup or best-practice engineering notes

### Stage 4 — Generate 3-Tab Excel CRS & Native Redline Markup PDF
1. **Build the 3-Tab Excel CRS (`.xlsx`)** from a structured JSON review file:
   ```powershell
   python $SLD_TOOL build-crs --spec "<crs_spec.json>" --output "<CRS - Project - Drawing.xlsx>"
   ```
2. **Build the Native Redline Markup PDF (`- MARKUP.pdf`)** without modifying the original PDF:
   ```powershell
   python $SLD_TOOL annotate-pdf --pdf "<drawing.pdf>" --spec "<markup_spec.json>" --output "<drawing - MARKUP.pdf>" --preview-dir "<scratch/markup_previews>" --preview-pages 1,5,6
   ```
3. **Mandatory Visual QA**: Open the rendered preview PNGs (`--preview-dir`) with `read_file` to verify zero overlapping callout boxes, zero clipped text, accurate target highlight alignment, and legible leader arrows before issuing!

---

## Reference Documentation
- [Senoko Reference Template & Equipment Symbol Standard](./references/senoko_sld_template_and_symbols.md) — Mandatory standing SLD drafting specification (ISO A3 Senoko frame, official AutoCAD 2026 Insert blocks, GIS gas sectionizing & PD sensors, horizontal LA & Cable Sealing End, left-side DS node, full ratings & reference 3-table bottom layout, flat white tables, 100% Arial Regular no-bold) paired with `scripts/sld_dxf_engine.py`.
- [MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines](./references/mv_lv_sld_machines.md) — Complete spec-driven MV (`scripts/mv_sld_engine.py` + `resources/mv_sld_blocks.json`, 20 blocks), LV ACDB & UPS (`scripts/lv_ac_sld_engine.py` + `resources/lv_ac_sld_blocks.json`, 34 blocks), and LV DCDB (`scripts/lv_dc_sld_engine.py` + `resources/lv_dc_sld_blocks.json`, 30 blocks) DXF-first → Publish-PDF generator suite (84 reusable blocks harvested from Siemens Energy reference SLDs & native `.dwg` blocks).
- [Protection SLD & EPC Doc Control Audit Checklist](./references/sld_protection_review_checklist.md) — Complete 12-category technical, safety, and document-control audit checklist + Severity/Disposition criteria + JSON schema examples for `sld_review_tools.py`.
