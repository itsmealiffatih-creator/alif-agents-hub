# MV Switchgear, LV ACDB/UPS & LV DCDB SLD Generator Machines

Companion reference to [Senoko Reference Template & Equipment Symbol Standard](./senoko_sld_template_and_symbols.md). All three machines reuse `scripts/sld_dxf_engine.py` (`DXFDocument` & `publish_dxf_to_pdf(..., no_bold=True)`) and enforce the exact same pure-Python **DXF-first (`AC1015`, ISO A3 Landscape `420 × 297 mm`) → Publish-PDF** standard:
- **Exact AutoCAD Lineweights:** `0.00 mm` (`lw=0`) general/symbols/tables, `0.15 mm` (`lw=15`) main busbars, `0.25 mm` (`lw=25`) outer sheet frame & title block.
- **Pure White Flat Tables** (`#FFFFFF`, zero colored shading) and **100% Arial Regular (ZERO bold text anywhere on the drawing)**.
- **Symbol Fidelity:** Every equipment block in the 3 JSON libraries (**84 normalized DXF `BLOCK`s** total) is faithfully extracted from Siemens Energy Indonesia MV/LV reference SLDs (`DCI-SS-E-DR-602/603/604/605/606`, `H2-AIS-STS-C.124..128`, `JKT02-SS-E-600/603/604/605`, `K006-E08-0031`) and native AutoCAD `.dwg` blocks (`K006-E08-0067` 125V DC, `K006-E08-0083` UPS 230V AC, `K006-E08-0100` 24V DC).

---

## 1. MV Switchgear SLD Machine (`scripts/mv_sld_engine.py`)
- **Block Library (`20` blocks):** `resources/mv_sld_blocks.json`
  - `MV_VCB_WITHDRAWABLE`, `MV_DRAWOUT_CONTACT_TOP`, `MV_DRAWOUT_CONTACT_BOT`, `MV_BUS_SECTION_CB`, `MV_BUS_SECTION_CB_H`, `MV_BUS_RISER_LINK`, `MV_CT_2C`, `MV_CT_3C`, `MV_CBCT`, `MV_VT_BUSBAR`, `MV_BUS_EARTH_SWITCH`, `MV_VT_FEEDER`, `MV_ARRESTER`, `MV_EARTH_SWITCH`, `MV_CVI_VPIS`, `MV_CABLE_TERM`, `MV_AUX_TRAFO`, `MV_FUSE_SWITCH`, `MV_RELAY_BOX`, `MV_HRC_FUSE`.
- **Capabilities:** Single or sectionalized 20 kV / 33 kV metal-clad switchgear lineups (`outgoing`, `incoming`, `bus_vt`, `bus_section`, `bus_riser`, `aux_trafo`, `spare`), automatic Bus Section ↔ Bus Riser copper bus-tie bar, bottom live-block Symbol Legend + Technical Data + ANSI Protection Code Key, right-hand ISO A3 Title Block & 10 MV General Notes.
- **CLI Usage:**
  ```powershell
  python scripts/mv_sld_engine.py --demo --out-dir ./out
  python scripts/mv_sld_engine.py --spec project_mv_spec.json --out-dir ./out --name MV_20kV_SLD_Rev0
  ```

---

## 2. LV AC Distribution Board & UPS SLD Machine (`scripts/lv_ac_sld_engine.py`)
- **Block Library (`34` blocks):** `resources/lv_ac_sld_blocks.json`
  - **Switching & Breakers:** `LV_MCCB_MOTORIZED`, `LV_MCCB_MOTORIZED_R`, `LV_MCCB_MANUAL`, `LV_ACB_WITHDRAWABLE`, `LV_MCB_AUX`, `LV_MCB_SIMPLE`, `LV_RCCB_RCBO`, `LV_ATS_SWITCH`.
  - **Protection & Surge:** `LV_FUSE`, `LV_FUSE_SWITCH`, `LV_SPD`, `LV_SPD_LEGEND`, `LV_SHUNT_TRIP`, `LV_OV_UV_RELAY`.
  - **Metering & Indication:** `LV_CT_1C`, `LV_AMMETER`, `LV_VOLTMETER`, `LV_FREQ_METER`, `LV_KWH_METER`, `LV_MULTIMETER`, `LV_SELECTOR_VSS`, `LV_SELECTOR_LOR`, `LV_IND_LAMP`, `LV_STATUS_LAMP`.
  - **Sources & Interlock:** `LV_AUX_TRAFO`, `LV_GENSET`, `LV_ELEC_INTERLOCK`, `LV_CABLE_ARROW_UP`, `LV_CABLE_RING`.
  - **UPS / Essential AC:** `LV_UPS_RECTIFIER`, `LV_UPS_INVERTER`, `LV_UPS_STATIC_SWITCH`, `LV_UPS_MANUAL_BYPASS`, `LV_BATTERY_BANK`.
- **Capabilities:** Dual-Busbar 400/230V AC Distribution Board (`BOARD#1` & `BOARD#2` inside dashed enclosures, SST-1 + Standby Diesel Generator + SST-2 incomers with complete SPD/Fuse/Lamp/VSS/V/CT/A/Wh packs, motorized Bus Coupler `-Q03` with perimeter dashed Electrical Interlocking, auto-wrapping outgoing MCB/MCCB rows, bottom `LEGENDS`, `TABLE-1` & `TABLE-2` breaker logic, `SUPPLY VOLTAGE`, `CABLE COLOR CODE`), PLUS redundant 230V AC UPS & Essential Distribution Board mode (`--ups-demo`).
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
  - **Breakers & Protection:** `DC_MCCB_MOTORIZED_2P`, `DC_MCCB_MOTORIZED_2P_R`, `DC_MCB_2P`, `DC_MCB_2P_LEGEND`, `DC_SPD`, `DC_SPD_H`, `DC_OV_UV_RELAY`, `DC_EFM_IMD`, `DC_EFM_IMD_LEGEND`.
  - **Metering & Transducers:** `DC_SHUNT_RESISTOR`, `DC_VOLT_TRANSDUCER`, `DC_CURR_TRANSDUCER`, `DC_AMMETER`, `DC_VOLTMETER`, `DC_IND_LAMP`, `DC_STATUS_LED`, `DC_LOR_SELECTOR`.
  - **Interlock, Conditioning & Markers:** `DC_ELEC_INTERLOCK`, `DC_BLOCKING_DIODE`, `DC_VOLTAGE_DROPPER`, `DC_TEST_DISCHARGE_LINK`, `DC_FLOW_ARROW_DOWN`, `DC_FLOW_ARROW_UP`, `DC_CABLE_OVAL`, `DC_CABLE_OVAL_V`, `DC_FEEDER_ARROW_DOWN`.
- **Capabilities:** Multi-voltage (`110V DC`, `125V DC`, `48V DC`, `24V DC`) Dual-System DC Distribution Boards (`BOARD#1` & `BOARD#2` inside dashed frames), AC Incomer → Battery Charger + Battery Bank + Fuse Box → Motorized 2P DC Incomer (`-Q01`/`-Q02`) with SPD, `59/27`, `V`+`VT`, Shunt+`A`+`AT`, busbar `EFM/IMD` (`64D/R<`), Interlocked Bus Coupler `-Q03`, automatic 1-row (`<=24` feeders) or 2-row (`>24` feeders) 2P MCB outgoing distribution, optional silicon voltage dropper / blocking diode / test link, and sidebar `LEGENDS` + `TABLE-1 BREAKER OPERATION`.
- **CLI Usage:**
  ```powershell
  python scripts/lv_dc_sld_engine.py --demo --out-dir ./out
  python scripts/lv_dc_sld_engine.py --spec project_dcdb_spec.json --out-dir ./out
  ```
