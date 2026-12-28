# MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines (Rev 21 — Locked Standard)

Companion reference to [Senoko Reference Template & Equipment Symbol Standard](./senoko_sld_template_and_symbols.md). All three machines reuse `scripts/sld_dxf_engine.py` (`DXFDocument` & `publish_dxf_to_pdf(..., no_bold=True)`) and enforce the exact same pure-Python **DXF-first (`AC1015`, ISO A3 Landscape `420 × 297 mm`) → Publish-PDF** standard:

- **Exact AutoCAD Lineweights (DXF Code `370` & Published PDF):**
  - `0.00 mm` (`lw = 0`, PDF `0.15 pt` hairline): All general lines, conductors, equipment symbols, NC auxiliary contacts (`21/22`), mechanical linkages, dashed enclosures, and table grids.
  - `0.15 mm` (`lw = 15`, PDF `0.4252 pt`): Main MV/LV AC/DC busbars & bus-coupler / bus-tie trunks.
  - **`0.18 mm` (`lw = 18` / `LW_CB_MAIN`, PDF exact `0.50 pt`):** **LV main CB symbol power-path strokes** (top stem, `X` contact mark, open moving blade, bottom stem) on `LV_MCB_AUX`, `LV_MCB_SIMPLE`, `DC_MCB_2P`, and `DC_MCB_2P_LEGEND` across **ALL LV system SLDs** (400/230V ACDB, 230V UPS, 110/125/48/24V DCDB). Auxiliary contacts (`21/22`) and horizontal signaling rails remain hairline (`0.15 pt`).
  - `0.25 mm` (`lw = 25`, PDF `0.7087 pt`): Outer sheet frame & outer title block border.
- **Open `LWPOLYLINE` Fidelity:** `publish_dxf_to_pdf()` passes `closePath=is_closed` to PyMuPDF `Shape.finish()` so open polylines (MCCB thermal trip U-notches, withdrawable draw-out chevrons, battery charger & UPS sine waves) never render erroneously closed.
- **Pure White Flat Tables** (`#FFFFFF`, zero colored shading), **tight column widths** matching actual text (zero dead whitespace), and **100% Arial Regular (ZERO bold text anywhere on the drawing)**.
- **Cross-Drawing Locked Symbol Standards (MAF Rev 21 — DO NOT alter unless explicitly requested):**
  - **Upright Wye (`Y`) Orientation:** Every star/wye winding symbol inside transformers and VTs (`MV_VT_BUSBAR`, `MV_VT_FEEDER`, `MV_AUX_TRAFO`, `LV_AUX_TRAFO`) MUST be drawn upright (`Y`: two upper angled branches, vertical stem downward).
  - **Surge Protection Device (`-SPD`):** Plain clean vertical/horizontal rectangle + backup disconnect + 3-bar IEC earth — **no diagonal varistor/edge shape** (`LV_SPD`, `LV_SPD_LEGEND`, `DC_SPD`, `DC_SPD_H`).
  - **Motorized MCCB Thermal-Magnetic Trip Unit:** Clean open U-notch thermal element above `I>` magnetic trip (`LV_MCCB_MOTORIZED`, `LV_MCCB_MOTORIZED_R`, `LV_MCCB_MANUAL`, `DC_MCCB_MOTORIZED_2P`, `DC_MCCB_MOTORIZED_2P_R`).
- **Symbol Fidelity:** Every equipment block in the 3 JSON libraries (**84 normalized DXF `BLOCK`s** total) is faithfully extracted from Siemens Energy Indonesia MV/LV reference SLDs (`DCI-SS-E-DR-602/603/604/605/606`, `H2-AIS-STS-C.124..128`, `JKT02-SS-E-600/603/604/605`, `K006-E08-0031`) and native AutoCAD `.dwg` blocks (`K006-E08-0067` 125V DC, `K006-E08-0083` UPS 230V AC, `K006-E08-0100` 24V DC), refined per MAF Rev 21 review.

---

## 1. MV Switchgear SLD Machine (`scripts/mv_sld_engine.py`)
- **Block Library (`20` blocks):** `resources/mv_sld_blocks.json`
  - `MV_VCB_WITHDRAWABLE`, `MV_DRAWOUT_CONTACT_TOP`, `MV_DRAWOUT_CONTACT_BOT`, `MV_BUS_SECTION_CB`, `MV_BUS_SECTION_CB_H`, `MV_BUS_RISER_LINK`, `MV_CT_2C`, `MV_CT_3C`, `MV_CBCT`, `MV_VT_BUSBAR`, `MV_BUS_EARTH_SWITCH`, `MV_VT_FEEDER`, `MV_ARRESTER`, `MV_EARTH_SWITCH`, `MV_CVI_VPIS`, `MV_CABLE_TERM`, `MV_AUX_TRAFO`, `MV_FUSE_SWITCH`, `MV_RELAY_BOX`, `MV_HRC_FUSE`.
- **Locked Drafting Rules (Rev 21):**
  - **Busbar Rating Format (includes `50Hz` last term):** `BUS SECTION 1 - 20kV, 2500A, 25kA/3s, 50Hz`, `BUS SECTION 2 - 20kV, 2500A, 25kA/3s, 50Hz` (or single-bus `MAIN BUSBAR - 20kV, 2500A, 25kA/3s, 50Hz`).
  - **Withdrawable VCB (`-Q0`):** `[##]` mechanism box linked via crisp 3-dash horizontal linkage to breaker blade and crisp 3-dash vertical linkage down to `(M)` motor drive directly below `[##]`. Right-side 3-line CB label stack: tag (`-Q0`), rated current (`630A`/`2500A`), and short-circuit rating (`cb_sc_rating`, e.g. `25kA/3s`).
  - **Current Transformers (`-T1`):** `P1`/`P2` polarity dots only (no `/ 3` phase-count slash below `P1`). Every CT core rating block (`C1`, `C2`, `C3`) is horizontally & vertically **center-aligned** with its corresponding CT core circle.
  - **IED Relay Box (`-F1`):** Connected via a **single straight horizontal line** from the CT core tap (zero vertical jog).
  - **Upright Wye (`Y`)**: Applied across `MV_VT_BUSBAR` (all 3 circles), `MV_VT_FEEDER` (all 3 circles), and `MV_AUX_TRAFO`.
  - **Compact Bottom Tables:** `MV SWITCHGEAR SYMBOL LEGEND` (`103.5 mm`, 3×`34.5 mm`), `MV SWITCHGEAR TECHNICAL DATA` (`62.0 mm`, `[25.5, 36.5]`), and `ANSI / IEEE C37.2 PROTECTION CODE KEY` (`62.0 mm`, `[10.0, 21.0, 10.0, 21.0]`).
- **Capabilities:** Single or sectionalized 20 kV / 33 kV metal-clad switchgear lineups (`outgoing`, `incoming`, `bus_vt`, `bus_section`, `bus_riser`, `aux_trafo`, `spare`), automatic Bus Section ↔ Bus Riser copper bus-tie bar, right-hand ISO A3 Title Block & 10 MV General Notes.
- **CLI Usage:**
  ```powershell
  python scripts/mv_sld_engine.py --demo --out-dir ./out
  python scripts/mv_sld_engine.py --spec project_mv_spec.json --out-dir ./out --name MV_20kV_SLD_Rev1
  ```

---

## 2. LV AC Distribution Board & UPS SLD Machine (`scripts/lv_ac_sld_engine.py`)
- **Block Library (`34` blocks):** `resources/lv_ac_sld_blocks.json`
  - **Switching & Breakers:** `LV_MCCB_MOTORIZED`, `LV_MCCB_MOTORIZED_R`, `LV_MCCB_MANUAL`, `LV_ACB_WITHDRAWABLE`, `LV_MCB_AUX` (`0.50 pt` main CB + hairline NC `21/22`), `LV_MCB_SIMPLE` (`0.50 pt` main CB), `LV_RCCB_RCBO`, `LV_ATS_SWITCH`.
  - **Protection & Surge:** `LV_FUSE`, `LV_FUSE_SWITCH`, `LV_SPD` (clean rect, no edge shape), `LV_SPD_LEGEND` (clean rect, no edge shape), `LV_SHUNT_TRIP`, `LV_OV_UV_RELAY`.
  - **Metering & Indication:** `LV_CT_1C`, `LV_AMMETER`, `LV_VOLTMETER`, `LV_FREQ_METER`, `LV_KWH_METER`, `LV_MULTIMETER`, `LV_SELECTOR_VSS`, `LV_SELECTOR_LOR`, `LV_IND_LAMP`, `LV_STATUS_LAMP`.
  - **Sources & Interlock:** `LV_AUX_TRAFO` (upright `Y` Wye), `LV_GENSET`, `LV_ELEC_INTERLOCK`, `LV_CABLE_ARROW_UP`, `LV_CABLE_RING`.
  - **UPS / Essential AC:** `LV_UPS_RECTIFIER`, `LV_UPS_INVERTER`, `LV_UPS_STATIC_SWITCH`, `LV_UPS_MANUAL_BYPASS`, `LV_BATTERY_BANK`.
- **Locked Outgoing DB Feeder & Layout Rules (Rev 21 — Applies to BOTH ACDB & UPS):**
  - Every outgoing DB feeder follows the exact Siemens Energy standard: busbar tap dot → upper cable tick + 3-line spec (`1Rx4(L1,L2,L3,N)` or `1Rx2(L1,N)` / `1Cx..mm2` / `PVC Insulation`) → continuous top & bottom horizontal auxiliary signaling rails → `LV_MCB_AUX` (**`0.50 pt` (`lw=18`) main CB power path** + hairline NC `21/22` aux contact) + left-aligned 4-line breaker spec (`Q1.x` / `In` / `AT-4P|AT-2P` / `15kA`) → lower cable tick + 3-line spec → outgoing terminal circle (`-X1.x O (L1,L2,L3,N)` or `(L1,N)`) → wrapped centered load description.
  - Compact bottom `LEGENDS` (`42.5 mm`, `[15.0, 27.5]`) & `UPS SLD LEGENDS` (`96.0 mm`, 2×`48.0 mm`), and tightened vertical spacing between Note 3, `SUPPLY VOLTAGE`, and `CABLE COLOR CODE`.
- **CLI Usage:**
  ```powershell
  python scripts/lv_ac_sld_engine.py --demo --out-dir ./out
  python scripts/lv_ac_sld_engine.py --ups-demo --out-dir ./out
  python scripts/lv_ac_sld_engine.py --spec project_acdb_spec.json --out-dir ./out
  ```

---

## 3. LV DC Distribution Board SLD Machine (`scripts/lv_dc_sld_engine.py`)
- **Block Library (`30` blocks):** `resources/lv_dc_sld_blocks.json`
  - **Charger, Battery & Fuse:** `DC_BATTERY_CHARGER`, `DC_BATTERY_BANK`, `DC_FUSE_BOX`, `DC_FUSE`.
  - **Breakers & Protection:** `DC_MCCB_MOTORIZED_2P`, `DC_MCCB_MOTORIZED_2P_R` (open thermal U-notch), `DC_MCB_2P` (`0.50 pt` main CB + hairline NC `21/22`), `DC_MCB_2P_LEGEND` (`0.50 pt` main CB + hairline NC `21/22`), `DC_SPD` (clean rect, no edge shape), `DC_SPD_H` (clean rect, no edge shape), `DC_OV_UV_RELAY`, `DC_EFM_IMD`, `DC_EFM_IMD_LEGEND`.
  - **Metering & Transducers:** `DC_SHUNT_RESISTOR`, `DC_VOLT_TRANSDUCER`, `DC_CURR_TRANSDUCER`, `DC_AMMETER`, `DC_VOLTMETER`, `DC_IND_LAMP`, `DC_STATUS_LED`, `DC_LOR_SELECTOR`.
  - **Interlock, Conditioning & Markers:** `DC_ELEC_INTERLOCK`, `DC_BLOCKING_DIODE`, `DC_VOLTAGE_DROPPER`, `DC_TEST_DISCHARGE_LINK`, `DC_FLOW_ARROW_DOWN`, `DC_FLOW_ARROW_UP`, `DC_CABLE_OVAL`, `DC_CABLE_OVAL_V`, `DC_FEEDER_ARROW_DOWN`.
- **Locked Outgoing DCDB Feeder & Layout Rules (Rev 21):**
  - Multi-voltage (`110V DC`, `125V DC`, `48V DC`, `24V DC`) Dual-System DCDBs (`BOARD#1` & `BOARD#2` inside dashed frames), AC Incomer → Battery Charger + Battery Bank + Fuse Box → Motorized 2P DC Incomer (`-Q01`/`-Q02`) with clean SPD, `59/27`, `V`+`VT`, Shunt+`A`+`AT`, busbar `EFM/IMD` (`64D/R<`), Interlocked Bus Coupler `-Q03`, and sidebar `LEGENDS` + `TABLE-1 BREAKER OPERATION`.
  - Every outgoing DC feeder follows the exact Siemens Energy standard (`1Rx2(L+,L-)` / `1Cx..mm2` / `PVC Insulation`, continuous top & bottom horizontal aux rails, `DC_MCB_2P` with **`0.50 pt` (`lw=18`) main CB power path** + hairline NC `21/22` aux contact, left-aligned `Q1.x / In / AT-2P / 15kA`, and `-X1.x O (L+,L-)` terminal circle + centered load description). Automatic 1-row (`<=24` feeders) or 2-row (`>24` feeders) mode.
- **CLI Usage:**
  ```powershell
  python scripts/lv_dc_sld_engine.py --demo --out-dir ./out
  python scripts/lv_dc_sld_engine.py --spec my_48v_dcdb_spec.json --out-dir ./out
  ```
