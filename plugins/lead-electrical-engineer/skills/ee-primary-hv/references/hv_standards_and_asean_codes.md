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

### 2.3 Singapore — EMA Transmission Code & SP PowerGrid
- **Nominal / Highest Voltages ($U_n / U_m$)**:
  - EHV: `400 kV / 420 kV` (BIL `1425 kV`, SIWV `1050 kV`, `63 kA / 3 s` — GIS indoor urban substations!).
  - HV: `230 kV / 245 kV` (BIL `1050 kV`, `63 kA / 3 s`), `66 kV / 72.5 kV` (BIL `325 kV`, `40 kA / 3 s`).
  - MV: `22 kV / 24 kV` (BIL `125 kV`, `25 kA / 3 s` — solid or low-resistance earthed via NER), `6.6 kV`.
- **Frequency**: `50 Hz`.
- **Key EMA / SP PowerGrid Checkpoints**:
  - Predominantly **compact indoor GIS** and underground XLPE HV/EHV cable networks (cross-bonded, sheath voltage limiters, DTS/PD online monitoring).
  - Very high fault levels (`63 kA` at 400/230 kV) — verify DC time constant (`>= 60–120 ms` near major CCPP units!) and busbar/CT saturation!
  - Strict **EMA Transmission Code** requirements for generator interconnection: reactive capability (`0.85 lag` to `0.95 lead`), primary/secondary frequency response, fault ride-through (FRT/LVRT), PSS (Power System Stabilizer), and compliance witness testing.
