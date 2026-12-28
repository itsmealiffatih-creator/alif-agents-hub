# Mandatory SLD Drafting Standard — Senoko Reference Template & Equipment Symbols

> **Effective Standing Rule (User Mandate — Rev 17 Approved Baseline):** For all Single Line Diagram (SLD) drafting work from this point forward until superseded, `substation-lead` (`Ir. Lead EE`) and `ee-sld-drawing-review` **MUST** follow the **DXF-first → Publish-PDF** workflow using the bundled pure-Python engine (`scripts/sld_dxf_engine.py`, **never** calling AutoCAD MCP), strictly matching the Senoko ISO A3 frame, official AutoCAD 2026 Insert Ribbon blocks (with enlarged ~80% fill `'M'` inside motor circles, exact `-1350.0` CB primary terminal connection via `cb_primary_bottom()`, and official `8. R-CT (1C)` neutral CTs) + exact reference GIS Gas-Tight Bushing / UHF PD / Horizontal LA / Cable Sealing End / Enlarged 2W (`YNyn0+d` with overlapping `+d` circle) & 3W (`Dyn1yn1` with straight vertical LV exits) Power Transformer / NGR blocks, functional GIS gas sectionizing with uniform barrier-to-symbol clearance (`GAP_GB = 2.0 mm`, zero empty dot compartments), tightened compact 3-table bottom strip (`H = 49.0 mm`, `ANSI SYMBOL` width `62.0 mm` `[9.5, 21.5, 9.5, 21.5]`), **exact AutoCAD lineweights (`0.00 mm` / `0.15 mm` / `0.25 mm`)**, **white flat tables**, and **100% Arial Regular (ZERO bold text)**.
> **Reusable Engine:** `scripts/sld_dxf_engine.py` (Pure-Python AutoCAD R2000/AC1015 `.dxf` generator + direct DXF-to-PDF publisher embedding Windows `Arial Regular` with `no_bold=True`).

---

## 1. Drawing Sheet Template & Layout Geometry

- **Default Sheet Size:** **ISO A3 Landscape** (`1191.0 × 842.0 pt` / `420.2 × 297.0 mm`), matching the reference drawing. *(If a complex multi-bay Protection SLD requires higher sheet capacity, scale proportionally to ISO A2/A1 landscape while preserving the exact border, grid, and right-hand title-block column proportions — or split cleanly across multiple ISO A3 sheets.)*
- **Outer Drawing Frame:**
  - Outer heavy black border: `(9.2, 15.8)` to `(1178.8, 835.6)` (`lw = 1.4 pt`).
  - Schematic workspace: `x = 9.9` to `x = 1043.5`, `y = 16.5` to `y = 835.0`.
  - Right-hand vertical Title Block & Sidebar Column: `x = 1043.5` to `x = 1178.0` (width `134.5 pt`).
- **Sheet Zone Grid:**
  - **Horizontal zones (Top & Bottom margins):** `1` through `8` (left to right) with short border tick marks.
  - **Vertical zones (Left & Right margins):** `H` down to `A` (top to bottom — exact reference convention!).
- **Right-Hand Sidebar & Title Block Stack (`x = 1043.5..1178.0`, top to bottom):**
  1. **`REFERENCE DRAWING`** (`y = 16.5..78.9`) — centered bold Arial header + flat white grid rows (Document No. | Title).
  2. **`NOTES`** (`y = 78.9..400.0`) — centered bold Arial header + `Legends:` (drawn 1-for-1 equipment symbols!) + numbered engineering notes.
  3. **Revision Table** (`y = 400.0..432.6`) — classic CAD bottom-up revision grid (`Rev | Description | Established/Date | Checked/Date | Approved/Date`).
  4. **`Client :`** (`y = 432.6..500.8`)
  5. **`Project Management Consultant (PMC) :`** (`y = 500.8..548.1`)
  6. **`Lead Consultant :`** (`y = 548.1..586.7`)
  7. **`Design and Build:`** (`y = 586.7..635.7`) — Originator / EPC block (never embed unauthorized third-party logos).
  8. **`Project :`** (`y = 635.7..684.8`) — Centered uppercase Arial project title.
  9. **`Drawing Title :`** (`y = 684.8..741.4`) — Centered uppercase Arial drawing title.
  10. **Metadata & Approval Grid** (`y = 741.4..835.0`):
      - `Designed By:` | `Drawn By:`
      - `Date:` | `Approved By:` *(enforce EPC segregation: Prepared ≠ Checked ≠ Approved)*
      - `Scale:` (`NTS`) | `Sheet:` (`1 of N`)
      - `Project Identifier:`
      - `Drawing Number:` | `Revision:`
      - `Job No.:` | `Drawing Status:`
- **Hygiene Rule:** **NEVER** print local file paths or CAD plot stamps along the bottom margin.

---

## 2. Typography, Orientation, Ratings & Flat White Table Rules (NON-NEGOTIABLE)

1. **100% Arial Regular Font (ZERO Bold Text Anywhere on the Drawing Page):**
   - Every single text string on the drawing (titles, headers, bay labels, equipment tags, ratings, CT/VT specs, notes, tables, grid letters/numbers, motor `(M)` inside symbols) **MUST** use embedded TrueType **Arial Regular** (`C:\Windows\Fonts\arial.ttf`) ONLY (`DXFDocument(no_bold=True)` and `publish_dxf_to_pdf(..., no_bold=True)` → verified `['Arial Regular']` only!).
   - Never use bold text, Helvetica, Courier, Times, or fallback SHX fonts.
2. **White Flat Tables Only & Reference 3-Table Bottom Layout:**
   - All tables on the drawing **MUST** be **flat white (`#FFFFFF`)** with crisp `0.00 mm` thin black grid lines and crisp black Arial Regular text — **zero colored header bars, zero tinted background fills, zero zebra shading, zero drop shadows.**
   - Bottom 3-table strip strictly follows the reference protection SLD layout (**tightened compact column widths & row heights**, total height **`49.0 mm`** at `y = 58.0..9.0 mm`, widths **`62 / 62 / 52 mm`** — zero wasted whitespace in `ANSI SYMBOL` description columns, all 3 tables top- and bottom-aligned):
     1. **Left (`ANSI SYMBOL`):** 4-column paired protection function code table (`col_widths = [9.5, 21.5, 9.5, 21.5]` = `62.0 mm`, 17 rows `21/21N`–`87N`, `row_h = 2.40 mm`).
     2. **Center (`SYMBOL | DESIGNATION | DESCRIPTION`):** 11-row live CAD equipment legend (`-Q01`, `-Q1/-Q2/-Q91`, `-Q81`, `-CT1/-CT2`, `-T5/-T15`, `-Q1.1/-Q61.1/-Q15`, `GAS TIGHT BUSHING`, `-Z1` Cable Sealing End / OHL, `-F1` Surge Arrester, `PD` UHF Partial Discharge Sensor, **`-T1, -T2` Power Transformer (2W / 3W)**, `row_h = 4.10 mm`). When used, set `include_sidebar_legends=False` in `draw_senoko_template_frame()` so the right-hand `NOTES` box cleanly displays `General Notes:` without duplicating symbols.
     3. **Right (`DESCRIPTION`):** 12-row GIS technical parameters table (`Rated voltage`, `Rated frequency`, `LIWV`, `PFWV`, `Rated current busbar`, `Rated current bay`, `Short-time withstand`, `Short-circuit breaking`, `Control DC`, `CB motor AC`, `DS/ES motor DC`, `Heater AC`, `row_h = 3.70 mm`).
3. **Equipment Orientation, Compact Routing & Left-Side DS Node:**
   - **Facing:** ALL equipment symbols face **LEFT**, **EXCEPT Surge Arrester (`-F1`) facing RIGHT**.
   - **Left-Side DS Node:** On every double-busbar bay, drop the main vertical bay trunk directly under the **left-side DS (`-Q1`)** with a crisp black junction node dot on the `-Q1` vertical shaft so the horizontal jumper from `-Q2` meets `-Q1` cleanly and the **vertical gas-tight bushing sits in the exact middle** of the `-Q1`/`-Q2` jumper.
   - **Compact Larger Scale:** Keep block scale large (`S ≈ 0.0056` for 8-bay A3) and tighten all vertical conductor stubs (eliminating overly long empty wires) so both the SLD and bottom 3 tables render large and crisp.
4. **Mandatory Equipment Designations & Ratings Placement:**
   - **Every Bay Line:** Voltage-level IEC 81346 designation (`=E01` for 150 kV, `=D01` for 230 kV, `=C01` for 500 kV, etc.) + bay description + MVA/termination above `BUSBAR-1`, plus rotated vertical bay ID box beside CB.
   - **CB & DS (`-Q01`, `-Q1`, `-Q2`, `-Q91`):** Placed on **LEFT** — 3 lines: designation, full-load current (`A`), short-circuit withstand (`kA/1s`).
   - **ES & HSES (`-Q1.1`, `-Q61.1`, `-Q2.1`, `-Q81`, `=BB1/2-Q15`):** Placed on **LEFT** — 2 lines: designation, short-circuit withstand (`kA/1s`).
   - **CT (`-CT1`, `-CT2`):** Designation on **LEFT**; core ratings on **RIGHT** strictly formatted as `CORE [core-number]: [core-rating].[ct-core-class] ([protection-purpose])`.
   - **VT (`-T5`, `=BB1/2-T15`):** Each winding core class (`W1: 15VA.3P`, `W2: 15VA.3P`, `W3: 15VA.0.2`) directly beside the **outer edge of each secondary core**; designation & ratio on **BOTTOM** for feeder VTs, and on **LEFT** for busbar VTs.
   - **LA (`-F1`):** Ratings on **LEFT** (`-F1 (LA)` / `Ur kV, In kA`).
   - **Power Transformers (`-T1`, `-T2`) & Neutral Grounding Chains:**
     - Rating & designation stack on **LEFT** in exact 6-line order: (1) designation (`-T1`/`-T2`), (2) voltage level (`150 / 20 kV` or `150 / 20 / 20 kV`), (3) MVA ratings (`100 / 120 MVA` or `100 / 60 / 60 MVA`), (4) cooling (`ONAN / ONAF`), (5) winding configuration (`YNyn0+d` or `Dyn1yn1`), (6) impedance (`Uk = 12.5%`).
     - Enlarged symbol scale proportional to real transformer physical dominance (`r = 4.2 mm` HV/LV for 2W; `r = 4.2 mm` HV + `3.8 mm` twin LV for 3W); for `+d` stabilizing tertiary on 2W transformers, enclose the delta `Δ` in a circle (`r = 2.85 mm`) **overlapping both HV and LV winding circles**; for 3W transformers, route both MV outgoing lines **straight vertically** directly from the bottom of LV1/LV2 circles (no stepped jogs).
     - Extend every neutral horizontal connection **all the way to the exact `Y`/`y` star apex** inside the winding circle; construct every NGR chain using the **official global 1-core CT block (`8. R-CT (1C)` / `8. R-CT (1C) (L)`)** on both sides of the NGR (`Y apex → Upper Neutral CT (64REF) → SYM_NGR → Lower Neutral CT (51N) → 3-bar Earth`), offset horizontally clear of outgoing MV switchgear lines/labels, with the bottom of the earth symbol cleanly aligned near the outgoing switchgear label baseline (never dangling into the bottom tables).
5. **Strict AutoCAD Lineweight Discipline (DXF Group Code `370` & Published PDF — NON-NEGOTIABLE):**
   - **All general lines, primary bay conductors, equipment symbols, dashed ground links, inner title block dividers, and flat white table grids:** **`0.00 mm`** (AutoCAD DXF `370 = 0`, published PDF hairline `0.15 pt`).
   - **Main HV Busbars (`BUSBAR-1`, `BUSBAR-2`):** **`0.15 mm`** (AutoCAD DXF `370 = 15`, published PDF `0.4252 pt`).
   - **Outer Drawing Frame & Outer Title Block Border:** **`0.25 mm`** (AutoCAD DXF `370 = 25`, published PDF `0.7087 pt`).
6. **Pure Agent & Skill Workflow (No AutoCAD MCP):**
   - Author the `.dxf` natively in `420.0 × 297.0 mm` ISO A3 CAD coordinates using `DXFDocument` (`scripts/sld_dxf_engine.py`), then publish `.pdf` directly via `publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)`. **Do not call AutoCAD MCP tools** for SLD drafting.

---

## 3. Official AutoCAD 2026 Insert Ribbon Equipment Blocks (`resources/autocad_sld_blocks.json`)

Every equipment symbol drawn on any SLD **MUST** be inserted directly from the official AutoCAD 2026 Insert Block library extracted from the live AutoCAD 2026 session (`00.150kV GIS GI TINGATINGA - 261026.dwg` / AutoCAD 2026 Insert Ribbon `RecentBlocks` / `230kV GIS Senoko PP - Protection SLD - 261102.dwg`) and stored verbatim in `resources/autocad_sld_blocks.json`, loaded via `DXFDocument.register_autocad_insert_blocks(scale=0.0052)`:

| Official AutoCAD Block Name | Equipment / Usage | Exact Extracted Geometry & Native Attributes |
|---|---|---|
| **`1. Circuit Breaker`** | SF6 Circuit Breaker (`-Q01`/`-Q0`) | Primary conductor `(0,0) -> (0,-1350.0)` (ALWAYS connect bottom primary trunk at `cb_primary_bottom(y_top, scale)`, NEVER at `-1641.25` which is the `(M)` circle bottom!); open blade + `×` contact + **`+`-crosshair spring square** + `(M)` motor drive below. Attrs: `KKS_NUM`, `RATING_(A)`, `RATING_(KA)`. |
| **`2. Disconnecting Switch`** | Busbar / Line Disconnector (`-Q1`, `-Q91`) | Vertical `(0,0) -> (0,-1417.5)`; top T-bar + open blade + `(M)` on left. Mirror-safe right variant: `2. Disconnecting Switch (R)`. |
| **`2. Disconnecting Switch reverse`** | Reversed-blade Disconnector | Vertical `(0,0) -> (0,-1417.5)`; bottom T-bar + upward blade + `(M)` on left. |
| **`3. ISOLATED EARTHING SWITCH`** | Maintenance ES with Test Isolation Link (`-Q1.1`, `-Q61.1`) | Taps left from node dot `(0,0)` to `-2592.5`; open blade + test-isolation link break + 3-bar earth + `(M)` **above** blade. |
| **`4. NON-ISOLATED EARTHING SWITCH`** | Direct Maintenance ES (`-Q15`, `-Q53`) | Taps left from node dot `(0,0)` to `-1717.5`; open blade + direct solid link to 3-bar earth + `(M)` **above** blade. |
| **`5. HIGH-SPEED EARTHING SWITCH`** | Make-Proof FES (`-Q81`) | Taps left from **crisp black primary node dot `(0,0)`** (auto-added by `register_autocad_insert_blocks()`, matching `-Q1.1`/`-Q61.1`) to `-3092.5`; make-proof hinge + blade + test-isolation break + 3-bar earth + **`+`-crosshair spring square** coupled horizontally to `(M)` **above** blade. |
| **`6. CVT`** (`6. CVT (L)`) | 3-Winding Busbar / Feeder CVT/VT (`-T5`, `-T15`) | Taps from node dot `(0,0)` to `2675.0`; disconnectable plug isolator (`-Q65`/`-Q66`) + 4 interlocking clover circles each containing an **internal `Y` wye winding symbol** + 3 secondary leads. |
| **`7. CVT (2 OUTGOING)`** | 2-Winding Vertical CVT | Taps down from `(0,0)` to `(0,-2608.0)`; isolator + 3 interlocking clover circles with internal `Y` wye symbols. |
| **`8. CT (2C)` / `(3C)` / `(4C)` / `(5C)`** | Stacked Current Transformer (`P2` Top / `P1` Bottom) | Vertical `(0,0) -> (0,-1500..-3000)` (`500` units/core); solid `P2`/`P1` dots + touching circles + right taps. Attrs: `KKS_NUM`, `CORE_1_RATING..CORE_5_RATING`. |
| **`8. R-CT (2C)` / `(3C)` / `(4C)` / `(5C)`** | Reversed-Polarity CT (`P1` Top / `P2` Bottom) | Identical geometry with **`P1` at top (busbar side) / `P2` at bottom (feeder side)** — standard orientation for bays below top busbars. |
| **`8. R-CT (1C)` / `8. R-CT (1C) (L)`** | Official 1-Core Neutral CT (`-CTN1`, `-CTN2`) | Single-core derivative of official `8. R-CT` (`P1` top / `P2` bottom, right or left secondary tap) used on all transformer NGR neutral grounding chains (64REF above NGR, 51N below NGR). |
| **`SYM_NGR`** | Neutral Grounding Resistor (`-R1`, `-R2A/-R2B`) | Crisp IEC 60617 rectangular NGR block (`1.8 × 4.0 mm`), top `(0,0)` to bottom `(0,-4.0)`. |
| **`SYM_TX_2W_YNyn0d`** | Enlarged 2-Winding Power Transformer (`-T1`) | IEC 60617 `YNyn0+d` (`r = 4.2 mm` HV & LV circles), HV/LV neutral horizontal lines extending all the way to the `Y`/`y` star apexes, OLTC arrow `↗`, and **tertiary `+d` circle (`r = 2.85 mm`) symmetrically overlapping both HV & LV windings** with centered `Δ`. |
| **`SYM_TX_3W_Dyn1yn1`** | Enlarged 3-Winding Power Transformer (`-T2`) | IEC 60617 `Dyn1yn1` (`r = 4.2 mm` HV Delta + OLTC `↗`, twin `r = 3.8 mm` LV1/LV2 wye circles), horizontal neutral taps extending all the way to both `y` star apexes, and **straight vertical twin LV outgoing leads** at `±3.45 mm` (zero jogs). |
| **Motor `(M)` Sizing Rule** | All Motor-Operated Equipment (`-Q01`, `-Q1/-Q2/-Q91`, `-Q1.1/-Q61.1/-Q81/-Q15`) | Enlarged upright Arial Regular `'M'` inside every motor circle (`h_mm = R * 1.45`, ~80% circle diameter fill, crisp margin inside perimeter — never overlapping the circle). |
| **`ATS`** | MV/LV Automatic Transfer Switch | Auto Change Over Switch c/w M&E Interlock (`85.3 × 50.0` native units). |
| **`SYM_GIS_CABLE_Z1`** | GIS Cable Sealing End (`-Z1`) | Exact reference twin horizontal cable-box flanges + **hollow inverted trapezoid** (wider flat top tapering down to narrower flat bottom) + exiting vertical cable conductor. |
| **`SYM_GIS_OHL_Z1`** | GIS SF6-to-Air OHL Bushing (`-Z1`) | Twin GIS interface flanges + multi-shed vertical porcelain/composite bushing. |
| **`SYM_ARRESTER_R`** | Horizontal Surge Arrester (`-F1`, Facing RIGHT) | Exact reference horizontal LA: tap dot + horizontal lead + hollow horizontal rectangle + **solid filled black triangle pointing toward earth** + 3-bar vertical earth symbol. |
| **`SYM_GAS_BARRIER_H` / `SYM_GAS_BARRIER_V`** | GIS Gas-Tight Bushing / Compartment Separation | Single crisp solid perpendicular bar (`0.28 × 4.2 mm` DXF SOLID) crossing directly across vertical or horizontal conductor. |
| **`SYM_PD_U` / `SYM_PD_D` / `SYM_PD_R`** | UHF Partial Discharge Sensor (`PD`) | Solid dot on conductor + capacitive coupling gap + perpendicular electrode plate + stem + outer solid dot + **`PD` label cleanly on top**. |

---

## 4. GIS Gas-Tight Sectionizing & UHF PD Monitoring Practice (150 kV Reference Standard)

Apply the following GIS gas-tight compartment sectionizing (IEC 62271-203) and UHF PD sensor placement (CIGRE TB 654 / IEC 62478) by default on double-busbar GIS SLDs:
1. **Busbar Longitudinal Zoning:** Place vertical gas-tight bushings (`SYM_GAS_BARRIER_V`) on BOTH `BUSBAR-1` and `BUSBAR-2` **between every adjacent bay AND isolating both end modules** (Busbar VT / Busbar ES).
2. **Feeder Bay Zoning:**
   - Horizontal gas-tight bushings (`SYM_GAS_BARRIER_H`) **above `-Q1`** and **above `-Q2`** (isolating busbar modules from disconnectors).
   - Vertical gas-tight bushing (`SYM_GAS_BARRIER_V`) in the **exact middle** of the `-Q1`/`-Q2` horizontal jumper (with the main bay node dot on the left-side `-Q1` shaft).
   - Horizontal gas-tight bushing **above CB `-Q01`** and **below `-Q61.1` (directly above `-CT1` `P1`)** isolating the CB + lower maintenance ES compartment.
   - Continuous `-CT1` + `-Q91` + `-Q81` compartment terminated by a horizontal gas-tight bushing **below `-Q81` (HSES)** isolating the Line DS/CT zone from the VT/LA/Cable termination box.
   - Dedicated vertical gas-tight bushings (`SYM_GAS_BARRIER_V`) isolating every **VT (`-T5`, `=BB1/2-T15`)** and every **Surge Arrester (`-F1`)**.
3. **Bus Coupler Bay Zoning:** Horizontal gas-tight bushings **above `-Q1`**, **above `-Q2`**, **above CB `-Q01`**, **below CB `-Q01`**, and **on the right U-return leg at CB upper-barrier height** (isolating `-Q2` upper zone from `-CT2` return loop).
4. **UHF PD Sensors (`PD` on top):** 1 `SYM_PD_U` per bay busbar module on `BUSBAR-1` and `BUSBAR-2` (directly above tap dots, offset cleanly only if needed to clear busbar rating text), 1 `SYM_PD_R` inside every CB compartment (on straight connected conductor clear of CB blade), 1 `SYM_PD_R` per feeder cable/OHL termination zone, and on **1.5-CB EHV GIS** additionally 1 `SYM_PD_U` on every Tee/Tie-DS busduct compartment and 1 `SYM_PD_R` on every feeder CT/DS compartment so all major GIS compartments across all bays are monitored.
5. **1.5-CB EHV GIS Scheme & Exact Gas Compartment Architecture (Rev 18 Mandatory Rules):**
   - **CB-Only Compartment Rule:** Inside every Circuit Breaker (`-Q0`) gas compartment, place **ONLY `-Q0`** — NO `PD`, NO CT (`-T1`/`-T2`), and NO ES (`-Q51`/`-Q52`)! Isolate `-Q0` with horizontal gas-tight barriers directly above and below `-Q0`.
   - **Bay A (`BUSBAR-I` → Upper Tee):** `BUSBAR-I` → barrier → `[ -Q1 + -Q51 + PD + -T1 ]` (same compartment) → barrier → **`[ -Q0 ONLY ]`** → barrier → `[ -T2 ONLY ]` → barrier → `[ -Q52 + PD + -Q6 ]` (same compartment) → barrier.
   - **Upper & Lower Tee Compartments:** Bounded by horizontal gas barriers directly above and below the Tee node, containing `[ Tee Node + PD ]` on the vertical trunk, plus ONE vertical gas barrier on the horizontal tee link separating the Tee compartment from the Feeder branch.
   - **Bay B (Center Tie CB, Upper Tee → Lower Tee):** `[ -Q62 + -Q52 + PD ]` → barrier → `[ -T1 ONLY ]` → barrier → **`[ -Q0 ONLY ]`** → barrier → `[ -T2 ONLY ]` → barrier → `[ -Q51 + PD + -Q61 ]` → barrier.
   - **Bay C (Lower Tee → `BUSBAR-II`, mirror of Bay A):** `[ -Q6 + -Q52 + PD ]` → barrier → `[ -T2 ONLY ]` → barrier → **`[ -Q0 ONLY ]`** → barrier → `[ -T1 + PD + -Q51 + -Q2 ]` → barrier → `BUSBAR-II`.
   - **Feeder Branches (Upper & Lower):** Tap `-Q53` (`3. ISOLATED EARTHING SWITCH (R)`) **directly off the vertical feeder shaft between the Tee node and `-Q9`** (below `-Q9` on Upper Feeder, above `-Q9` on Lower Feeder — never on an awkward hanging U-stub!). Keep `-Q53 + -Q9 + -T3 + -T4 + -Q8 + PD` in one continuous feeder compartment (NO unnecessary barriers between `-Q9`/`-T3` or `-T4`/`-Q8`). Place Feeder VT (`-T5`) on the **RIGHT side** (`6. CVT`) offset by a clean horizontal stub so the vertical gas barrier NEVER overlaps the internal VT plug isolator (`x = 1.4..2.4 mm`). Terminate past busbar with horizontal barrier → `-F1` (RIGHT) → `PD` → `-Z1`.
   - **Uniform Barrier-to-Symbol Spacing:** Every horizontal gas-tight barrier across the entire drawing MUST maintain identical symmetric visual clearance (`GAP_GB`) from the nearest true equipment symbol edge (including ES/HSES `(M)` top, CT `P1`/`P2` dots, DS & CB terminals).

---

## 5. Mandatory Quality & Visual QA Gate

Before delivering any SLD PDF:
1. Run `sld_review_tools.py audit-ct` (and `hv_calcs.py` / `secondary_calcs.py` as applicable) to machine-verify all printed ratings and CT loads.
2. Verify every embedded font in the output PDF is **Arial Regular ONLY** (`doc[0].get_fonts()` → `['Arial Regular']`, zero bold text) and lineweights contain exact `0.15 / 0.4252 / 0.7087 pt` (`0.00 / 0.15 / 0.25 mm`).
3. Render the full sheet AND high-DPI quadrant crops to PNG via PyMuPDF and inspect with `read_file` to verify zero text collisions, zero clipped borders, flat white tables, and 1-for-1 symbol fidelity against the reference.
