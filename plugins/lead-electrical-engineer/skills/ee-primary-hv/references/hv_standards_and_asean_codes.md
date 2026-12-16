# EHV/HV Standards Library & ASEAN Regional Grid Codes Reference

> **Hierarchy on Conflict:** `1. Local statutory law → 2. Grid code / Utility standard → 3. Project / Client specification → 4. International standards (IEC / IEEE) → 5. Good engineering practice`
> Always verify current edition/revision against the project's Contract Technical Specification!

---

## 1. Core International HV Standards Matrix

| Domain | IEC Standard(s) | IEEE / ANSI Counterpart |
|---|---|---|
| Standard Voltages | IEC 60038 | ANSI C84.1 |
| Insulation Coordination | IEC 60071-1, 60071-2 | IEEE C62.82.1 |
| Surge Arresters (ZnO) | IEC 60099-4, 60099-5 | IEEE C62.11, C62.22 |
| Insulator Pollution / Creepage | IEC TS 60815-1/-2/-3 | — |
| Short-Circuit Calculation | IEC 60909-0, -1, -2, -4 | IEEE C37.010, IEEE 551 |
| Short-Circuit Busbar Effects | IEC 60865-1, -2 | IEEE 605 |
| Substation Design & Clearances | IEC 61936-1 | IEEE 1427, IEEE 1119 |
| Power Transformers & Reactors | IEC 60076-1 to -22 (60076-7 loading) | IEEE C57.12.00, C57.91, C57.32 (NER) |
| HV Switchgear & Circuit Breakers | IEC 62271-100 (CB), -102 (DS/ES), -203 (GIS) | IEEE C37.04, C37.06, C37.09 |
| Generator Circuit Breakers | IEC/IEEE 62271-37-013 | IEEE C37.013 |
| Instrument Transformers (CT/VT) | IEC 61869-1, -2 (CT), -3 (VT), -5 (CVT) | IEEE C57.13 |
| Earthing / Grounding | IEC 61936-1, EN 50522, BS 7430 | IEEE 80-2013, IEEE 81 |
| Direct Lightning Protection | IEC 62305-1 to -4 | IEEE 998 |
| HV & EHV Power Cables | IEC 60840 (30–150 kV), IEC 62067 (>150–500 kV), IEC 60287, IEC 60853 | IEEE 575 (sheath bonding) |
| Conductors & Ampacity | IEC 61597, IEC 60228 | IEEE 738 |
| Power Quality & Harmonics | IEC 61000-3-6, -3-7, -4-30 | IEEE 519-2022 |
| Drawing & Designation | IEC 61082, IEC 61346 / IEC 81346, IEC 60617 | ANSI/IEEE C37.2 |

---

## 2. ASEAN / SEA Regional Utility Reference Baseline (Verify Project Contract Spec!)

### 2.1 Indonesia — PLN (SPLN & Permen ESDM Grid Code)
- **Nominal / Highest Voltages ($U_n / U_m$)**:
  - EHV: `500 kV / 550 kV` (GITET, Jamali / Sumatera backbone) — BIL typ. `1550 kV` (SIWV `1175 kV`), `50 kA` / `63 kA` (`1 s` or `3 s` TBC per PLN spec).
  - HV: `275 kV / 300 kV` (Sumatera) — BIL `1050 kV`, `40–50 kA`.
  - HV: `150 kV / 170 kV` (GI / GIS, most common Java/Bali/Kalimantan/Sulawesi) — BIL `750 kV` (sometimes `650 kV` internal transformer winding — verify SPLN!), typ. `40 kA` (`1 s` or `3 s`).
  - Sub-transmission: `70 kV / 72.5 kV` — BIL `325 kV`, typ. `25 / 31.5 kA`, **non-effectively earthed** (NGR/Petersen → CVT `1.9 / 30 s`, LA `Ur = 72 kV`).
  - MV distribution: `20 kV / 24 kV` — BIL `125 kV`, typ. `25 kA` (`1–3 s`, IAC AFLR 25 kA-1s, LSC2B); earthing varies by region: **low-resistance NER** (`12 Ω / 1000 A` or `40 Ω / 300 A`), **high-resistance NER** (`500 Ω`), or **solidly earthed** (multi-grounded neutral in parts of Central/East Java — ALWAYS confirm in L2!).
- **PLN MTU Equipment Standardization (`SK DIR No. 216.K/DIR/2013`)**: Mandatory baseline Technical Particular Guarantees (TPG) for PLN AIS **PMT (CB), PMS (DS), CT, CVT, LA (70–500 kV)** and **20 kV PHBTM cubicles** — see [pln_mtu_skdir216_hv_equipment.md](./pln_mtu_skdir216_hv_equipment.md) and `ee-mv-lv-oil-gas/references/pln_mtu_skdir216_phbtm_20kv.md`.
- **Frequency**: `50 Hz` (±0.5 Hz normal operating range; check Grid Code Jamali / Permen ESDM No. 20/2020 for exact under/over-frequency & LVRT/FRT curves).
- **Typical PLN Substation Philosophy**:
  - 500 kV: **1½ Breaker (One-and-a-Half Breaker)** scheme (AIS or GIS).
  - 150 kV: **Double Busbar** (1 CB per bay + Bus Coupler) for standard GI/GIS, or **1½ Breaker** for strategic hubs/power plants.
  - Protection: Duplicated **Main-1 & Main-2** (different principles/manufacturers for 500 kV & critical 150 kV lines), duplicated **110 V DC** battery + charger systems (`2 × 100%`) plus `48 V DC` telecom.
  - Pollution: Coastal/industrial Java/Sumatera commonly specified at **Heavy (25 mm/kV ph-ph)** or **Very Heavy (31 mm/kV ph-ph)** — confirm site coastal proximity!
  - Ambient: Typically `40°C` max outdoor (often `45°C` design basis for enclosed switchrooms/GIS halls/coastal industrial sites), tropical RH up to `95–100%`.

### 2.2 Malaysia — TNB (Tenaga Nasional Berhad) & Suruhanjaya Tenaga (ST)
- **Nominal / Highest Voltages ($U_n / U_m$)**:
  - EHV: `500 kV / 550 kV` (BIL `1550 kV`, SIWV `1175 kV`, `50 kA / 1–3 s`).
  - HV: `275 kV / 300 kV` (BIL `1050 kV`, SIWV `850 kV`, `40–50 kA / 3 s`) — very common for large Johor / Klang Valley data-center & CCPP infeeds!
  - HV: `132 kV / 145 kV` (BIL `650 kV`, `31.5–40 kA / 3 s`).
  - MV: `33 kV / 36 kV` (BIL `170 kV`, `25–31.5 kA / 3 s`), `11 kV / 12 kV` (BIL `75 kV`, `20–25 kA / 3 s`).
- **Frequency**: `50 Hz`.
- **Key TNB Checkpoints**:
  - Short-circuit duration frequently specified at **`3 seconds`** for HV/MV switchgear & earthing conductors (verify TNB Technical Specification!).
  - Strict TNB **P&C Standard Schemes** (dedicated Main-1/Main-2, busbar protection, breaker fail, IEC 61850 Ed2 SAS, TNB RTU/RCC telecontrol gateway, revenue metering class `0.2S`).
  - Data center large-load interconnections (Johor/Klang Valley): strict harmonic limits (TNB Grid Code / IEC 61000-3-6), voltage flicker, power factor (`>= 0.85` or `>= 0.90` lagging per supply agreement), and N-1 firm capacity.

### 2.3 Singapore — EMA Transmission Code, SP PowerGrid (SPPG) & Statutory Framework
- **Nominal / Highest Voltages ($U_n / U_m$)**:
  - EHV: `400 kV / 420 kV` (BIL `1425 kV`, SIWV `1050 kV`, `63 kA / 3 s` — GIS indoor urban substations!).
  - HV: `230 kV / 245 kV` (BIL `1050 kV`, SIWV `850 kV`, PF `460 kV`, `63 kA` `1 s` or `3 s` — verify SPPG GCA!, `ip = 157.5 kAp`, solidly earthed, `4000 A` busbar / `2000 A` feeder), `66 kV / 72.5 kV` (BIL `325 kV`, `40 kA / 3 s`).
  - MV: `22 kV / 24 kV` (BIL `125 kV`, `25 kA / 3 s` — solid or low-resistance NER), `6.6 kV / 7.2 kV` (power plant aux, NGR earthed, `3 s` SC withstand).
- **EMA Transmission Code 230 kV Grid Envelope (Verified from Senoko CCP8/CCP9 Spec)**:
  - **Frequency (`50 Hz`)**: Setpoint `49.95–50.05 Hz`; normal `49.50–50.50 Hz`; disturbed steady-state `47.0–52.0 Hz`; under-frequency ride-through **`47.5–47.0 Hz >= 20 s`**; governor deadband `±0.05 Hz`.
  - **Voltage (`230 kV`)**: Normal **`94%–106%`** (`216.2–243.8 kV`); min/max **`90%–110%`** (`207–253 kV`); `> 105%` max duration **`15 min`**; earth fault factor up to **`140%`**; repetitive voltage step **`<= 1%`**, non-step excursion **`<= 3%`** (mandates POW switching or AVR soft-start for GSUT energization!).
  - **Waveform Quality (`230 kV`)**: **`THD <= 1.5%`**, individual odd **`<= 1.0%`**, individual even **`<= 0.5%`**, Negative Phase Sequence (**NPS**) **`< 1.0%`**.
  - **Fault Clearing Times (`230 kV`)**: Primary protection FCT **`<= 100 ms`** (+ `<= 20 ms` remote intertrip); Circuit Breaker Fail (**CBF / `50BF`**) **`<= 200 ms`**!
  - **Generator / Reserve Requirements**: PF **`0.85 lag – 0.95 lead`**, **`SCR >= 0.5`**, PSS mandatory, **Primary Reserve** achieved within **`9 s`** & sustained **`9 min 51 s`** (`9%` MSL–75% / `5%` at 90%), **Contingency Reserve** within **`10 min`** for **`>= 30 min`**, PSO AGC `1 s` data / `< 1.5 s` update (`Transmission Code App. H`), **MATLAB/PSS®E models submitted `12 months` before hot commissioning**.
- **Singapore Statutory & Local Standards Precedence**:
  - Local statutory codes prevail when stricter than IEC/IEEE: **`SS 638`** (electrical installations), **`SS 551`** (earthing), **`SS 531`** (lighting), **`SS CP4 / CP11 / CP65 / CP73`** (foundations/demolition/RC), **EMA Metering Code** (`0.2S` CT / `0.2` VT, separate Main & Check panels), **CSA Cybersecurity Act 2018 & CCoP Rev 2** (`Transmission Code App. K`, data diode, IDS/IPS, 18-mo SIEM logs, accredited VAPT), **MHA/CPS Security-by-Design (SBD)** (`TVRA, BEA, SRS, SPP`), **SCDF QRA & Fire Code** (+ FM Global), **BCA Green Mark Gold & QP/PE**, **MOM Design-for-Safety (DfS)**, and **LEW / LCDW** (`CS1` energization & pre-excavation cable detection).
  - See detailed Senoko 230 kV GIS & Power Plant reference: [singapore_230kv_senoko_gis_substation.md](./singapore_230kv_senoko_gis_substation.md) and [singapore_230kv_8dq1_gis_epc.md](./singapore_230kv_8dq1_gis_epc.md).
