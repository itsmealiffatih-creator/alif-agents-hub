# PT PLN (Persero) Standardisasi Spesifikasi Teknis Material Transmisi Utama (MTU) — SK DIR No. 216.K/DIR/2013

> **Source Authority:** Keputusan Direksi PT PLN (Persero) Nomor `216.K/DIR/2013` (dated 28 February 2013), *Standardisasi Spesifikasi Teknis Material Transmisi Utama (MTU) dan Penjelasannya* — Lampiran I (TPG Tables) & Lampiran II (Technical Explanations & Selection Criteria).
> **Cross-References:**
> - For **20 kV PHBTM (MV Switchgear Cubicles, Section 6 / Tables 6.1–6.8)**, see `ee-mv-lv-oil-gas/references/pln_mtu_skdir216_phbtm_20kv.md`.
> - For **Secondary / P&C CT, CVT, Protection & Metering focus**, see `ee-secondary-pc/references/pln_mtu_skdir216_ct_cvt_protection.md`.
> - **Mandatory Contract Check `[Standard requirement]`:** Always verify against the latest PLN SPLN / project Contract Technical Specification (e.g., newer IEC 61869 / IEC 62271 editions or project-specific amendments) before freezing procurement TPGs.

---

## 0. Scope, Regional Context & PLN TPG Specification Grammar

### 0.1 Scope of MTU (Diktum PERTAMA)
SK DIR 216.K/DIR/2013 governs **Air-Insulated Switchgear (AIS)** primary transmission equipment at **500 kV, 275 kV, 150 kV, and 70 kV** (plus 20 kV indoor PHBTM):
1. **PMT** — Pemutus Tenaga / Circuit Breaker (Live Tank, SF6)
2. **PMS** — Pemisah / Disconnecting Switch (DS)
3. **CT** — Trafo Arus / Current Transformer (Outdoor Post Type, Oil-Paper)
4. **PT / CVT** — Trafo Tegangan / Capacitive Voltage Transformer
5. **LA** — Pemotong Surja / Lightning Arrester (Post Type, Gapless ZnO)
6. **PHBTM** — Perangkat Hubung Bagi Tegangan Menengah (20 kV Indoor Metal-Clad Cubicles)

*(Note: GIS, MTS, and Bypass CB are outside SK DIR 216 scope and governed by separate PLN specs.)*

### 0.2 PLN TPG Procurement Syntax Rules (Critical for TBE & Datasheet Authoring)
Lampiran II explicitly defines how PLN procurement engineers and bidders must interpret operators in TPG tables:
- **`or`** (e.g., `25 or 31 mm/kV`, `31.5 or 40 or 50 kA`, `0.2 or 0.3 g`): **User/PLN selects ONE** value matching site/system study requirements during tender preparation.
- **`/`** (e.g., `Silicone Rubber / Porcelain`, `230 / 400 VAC`, `Aluminium / Stainless Steel`): **Manufacturer/Bidder may choose** either option (or both) per proven design/type test.
- **`≥` / `min`** (e.g., `≥ 2000 A`, `min 4`): **Minimum requirement**; bidder may offer a higher rating.
- **`up to` / `to`** (e.g., `4000 up to 10000 pF`, `350 up to 360 kV`): **Acceptable range**; bidder specifies exact design value within range.
- **`and`** (e.g., `motor drive and manual`): **Both required simultaneously**.
- **`to be mentioned`** (or `to be mentioned (refer to IEC)`): **Mandatory bidder declaration**, backed by valid type test report matching exact `Type` designation.

### 0.3 Site Environmental & System Baseline (All HV MTU)
- **Service Condition:** Outdoor, Tropical Area (UV, rain, wind, dust, high humidity — Indonesian climate).
- **Frequency ($f_r$):** `50 Hz`, 3-phase (R-S-T).
- **Creepage Distance (IEC 60815):**
  - `25 mm/kV` (Heavy) — standard inland substations.
  - `31 mm/kV` (Very Heavy) — coastal substations, near chemical plants, or near cement plants.
- **Seismic Acceleration (per seismic map):**
  - `0.2 g` — seismic zones up to 6 SR.
  - `0.3 g` — seismic zones 6 SR up to 9 SR.
- **System Neutral Earthing (General PLN Practice):**
  - **500 kV, 275 kV, 150 kV:** Solidly (effectively) earthed.
  - **70 kV (and 66 kV):** Non-effectively earthed (NGR / Petersen coil).
- **Grid Code Target Fault Clearing Time (Lampiran II §1.2.31):**
  - `500 kV`: **90 ms** | `275 kV`: **100 ms** | `150 kV`: **120 ms** | `66/70 kV`: **150 ms**.

---

## 1. Pemutus Tenaga / Circuit Breaker (PMT / CB) — Tables 1.1 to 1.10

**Standards:** `IEC 62271-100` (Ed. 2.0, 2008-04) & `IEC 62271-1` (Ed. 1.0, 2007-10).
**Common Construction (All 70–500 kV):** Outdoor Live Tank, SF6 arc quenching, 3-phase, motor-spring mechanism, control cubicle `min. IP54`, anti-pumping `Yes`, SF6 leakage rate `≤ 0.5% / annum`, insulator `Silicone Rubber / Porcelain`.
**Auxiliary Supply (All 70–500 kV):** Control `110 V DC`, Trip & Close coils `110 V DC` (`2` trip coils + `1` close coil per phase), Motor `230 / 400 V AC` (selected over DC to save substation battery; 275/500 kV GITET have backup diesel generator; 70/150 kV have manual charging), Heater `230 V AC`. Auxiliary voltage tolerance: **`85% to 110%`** (trip coil, close coil, motor).
**Temperature Rise Limits:** Contacts in SF6 `≤ 65 K`; bolted/equivalent connections in SF6 `≤ 75 K`; external terminals `≤ 65 K`.
**Operating Duty & Breaking Basis:**
- Nominal sequence: `O - 0.3s - CO - 180s - CO` (supports 800 ms SPAR dead time on line bays; same sequence specified on non-reclosing bays per TPG).
- Out-of-phase duty: `O - CO`; out-of-phase breaking current `≥ 25% × Ith`.
- Short-circuit duration: `≥ 1 s`; peak withstand & making current `Ip ≥ 2.5 × Ith`.
- DC component at contact separation: **`% dc > 20%`** (calculated per IEC 62271-100: `%dc = 100 · exp(-(Top + Tr)/τ)`, `Tr = 10 ms` at 50 Hz; special time constants `τ`: `120 ms` for `<52 kV`, `60 ms` for `70–420 kV`, `75 ms` for `>500 kV`).
- Classes: Electrical endurance **`E1`**, Mechanical endurance **`M2`** (10,000 ops), Restrike **`C2`** *(Note: Lampiran II §1.2.22 text mentions C1 for 66 kV resistance-earthed vs Tables 1.1/1.2 TPG specifying `C2` — clarify in bid spec for 66/70 kV!)*, TRV **`S2`** (70 kV) or per `IEC 62271-100 Table 26` (150–500 kV; Tables 1.4/1.5 cite Table 9).

### 1.1 Complete PMT Technical Particular Guarantee Matrix (Tables 1.1–1.10)

| Parameter | 1.1: 70 kV Line (SUTT) | 1.2: 70 kV Trafo/Kopel | 1.3: 150 kV Line (SUTT) | 1.4: 150 kV Cable (SKTT) | 1.5: 150 kV Trafo/Kopel | 1.6: 150 kV 1-Bay Cap | 1.7: 150 kV >1-Bay Cap (B2B) | 1.8: 275 kV (Line/Trafo/Dia) | 1.9: 500 kV Line | 1.10: 500 kV Diameter |
|---|---|---|---|---|---|---|---|---|---|---|
| **Rated Voltage $U_r$ (kV rms)** | 72.5 | 72.5 | 170 | 170 | 170 | 170 | 170 | 300 | 550 | 550 |
| **Rated Current $I_r$ (A rms)** | >1250 | >1250 or ≥2000 | >2000 or ≥3150 | >2000 | ≥1250 / 2000 / 2500 / 4000 | ≥1250 | ≥1250 | ≥3150 | ≥3150 | ≥3150 |
| **Short-Time $I_{th}$ / Break (kA)** | 25 or 31.5 | 25 or 31.5 | 31.5 / 40 / 50 | 31.5 / 40 / 50 | 31.5 / 40 / 50 | 31.5 / 40 / 50 | ≥31.5 / 40 / 50 | 50 | 50 | 50 |
| **PF Withstand 1 min (kV rms)** | ≥140 | ≥140 | ≥325 | ≥325 | ≥325 | ≥325 | ≥325 | ≥395 | ≥620 | ≥620 |
| **BIL 1.2/50 µs (kV peak)** | ≥325 | ≥325 | ≥750 | ≥750 | ≥750 | ≥750 | ≥750 | ≥1050 | ≥1550 or 1800 | ≥1550 or 1800 |
| **SIWV Ph-E & Open Gap (kVp)** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | ≥850 | ≥1175 | ≥1175 |
| **SIWV Ph-Ph (kVp)** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | ≥1275 | ≥1760 | ≥1760 |
| **Capacitive Switching** | IEC Tbl 9 | N/A | IEC Tbl 9 | IEC Tbl 9 | N/A | IEC Tbl 9 | IEC Tbl 9 + **$I_{bi} \ge 20\text{ kAp}$ @ $4250\text{ Hz}$** | IEC Tbl 9 | IEC Tbl 9 (e.g. 500 A) | IEC Tbl 9 |
| **Interrupters / Phase** | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | **2** | **2** |
| **Voltage Grading (Multi-break)** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **Capacitor** | **Capacitor** |
| **Closing Control** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **Closing Resistor** | **N/A** |
| **Stored Energy Mechanisms** | **3 (1/ph)** | **1 (3-ph)** | **3 (1/ph)** | **1 (3-ph)** | **1 (3-ph)** | **3 (1/ph)** | **3 (1/ph)** | **3 (1/ph)** | **3 (1/ph)** | **3 (1/ph)** |
| **Discrepancy Device** | Yes | Yes | Yes | N/A | N/A | Yes | Yes | Yes | Yes | Yes |
| **Total Break Time (ms)** | ≤65 | ≤65 | ≤50 | ≤50 | ≤50 | ≤50 | ≤50 | ≤40 | ≤40 | ≤40 |
| **Opening Time No-Load (ms)** | ≤50 | ≤50 | ≤40 | ≤40 | ≤40 | ≤40 | ≤40 | ≤30 | ≤30 | ≤30 |
| **Open Spread 1st–Last Ph (ms)** | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 | ≤4 |
| **Open Spread Within 1 Ph (ms)** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **≤2.5** | **≤2.5** |
| **Closing Time No-Load (ms)** | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 | ≤110 |
| **Close Spread 1st–Last Pole (ms)** | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 | ≤10 |
| **Close Spread Within 1 Ph (ms)** | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **≤3** | **≤3** |
| **Arc Extinct to Make (AR, ms)** | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 | ≤300 |
| **Aux Contacts (NO/NC)/Pole** | ≥6 | ≥6 | >8 | >8 | >8 | >8 | >8 | >8 | >8 | >8 |
| **SF6 Pressure Indicator** | 1 / pole | 1 / set | 1 / pole | 1 / set | 1 / set | 1 / pole | 1 / pole | 1 / pole | 1 / pole | 1 / pole |
| **Operation Counter / Set** | 3 | 1 | 3 | 1 | 2 *(per TPG)* | 3 | 3 | 3 | 3 | 3 |
| **Main Contact Resistance (µΩ)** | <100 | <100 | <80 | <80 | <80 | <80 | <80 | <80 *(per int.)* | <80 *(per int.)* | <80 *(per int.)* |

### 1.2 Key PMT Selection Engineering Rules (Lampiran II §1.2–1.3)
- **Single-pole vs 3-pole mechanism:**
  - **Transformers (70/150 kV):** Always 3-phase gang-operated (`1` mechanism) — a single-phase trip would create severe negative-sequence current and transformer overheating.
  - **Underground Cables (150 kV SKTT):** `1` 3-phase mechanism (no rapid auto-reclosing on cables).
  - **Overhead Lines (SUTT/SUTET) & 275/500 kV & Capacitor Bays:** `3` independent mechanisms (1/phase) to support SPAR (`800 ms` dead time) and controlled switching / pole-discrepancy protection.
- **Standardized $I_r$ selection for spares standardization:** E.g., for 150/20 kV transformers from 10–100 MVA (even though 60 MVA is only 231 A), PLN standardizes on `2000 A` CBs for interchangeability and mass-market availability. Never undersize CB $I_r$ below line conductor ampacity (e.g., `2 × 435 mm²` = `2 × 780 A = 1560 A` → select `≥ 1600 A` / `2000 A`).
- **500 kV Line Bay Closing Resistor:** Required on 500 kV line bays to damp switching overvoltages from high line charging current; NOT required (`N/A`) on 500 kV middle/diameter CBs.

---

## 2. Pemisah / Disconnecting Switch (PMS / DS) — Tables 2.1 to 2.4

**Standards:** `IEC 62271-102` & `IEC 62271-1`.
**Common Requirements (All 70–500 kV):** Outdoor tropical, 3-pole, parallel pole arrangement, `50 Hz`, `tk ≥ 1 s` (accommodating Zone-2 distance clearing `800 ms`), `Ip ≥ 2.5 × Ik`, mechanical endurance `min M0` (1000 cycles), static terminal loading per `IEC 62271-102 Table 3` (example: 170 kV 2000 A → straight `≥ 800 N`, cross `≥ 250 N`), main blade `motor drive and manual`, earthing blade **`manual` only** (personnel safety), motor `230 / 400 V AC` (`85–110%`), mechanism box `min. IP54` in `Aluminium / Stainless Steel`, bird-nest prevention `Yes`, contact resistance **`≤ 100 µΩ`** *(Note: Lampiran II §2.2.24 has a typo printing "100 ohm" for SK Dir 114/2010 — TPG Tables 2.1–2.4 clearly specify `≤ 100 µΩ`)*.

### 2.1 Complete PMS Technical Particular Guarantee Matrix (Tables 2.1–2.4)

| Parameter | 2.1: PMS 70 kV | 2.2: PMS 150 kV | 2.3: PMS 275 kV | 2.4: PMS 500 kV |
|---|---|---|---|---|
| **Type of Designation** | Horizontal or Vertical Break | Horizontal or Vertical Break | Horizontal or Vertical Break | Horizontal / Vertical / Knee / Pantograph |
| **Rated Voltage $U_r$ (kV rms)** | 72.5 | 170 | 300 | 550 |
| **Rated Normal Current $I_r$ (A)** | ≥1250 or ≥2000 | ≥2000 or ≥3150 or ≥4000 | ≥3150 | ≥3150 |
| **Short-Time Withstand $I_k$ (kA)** | 25 or 31.5 | 31.5 or 40 or 50 | 50 | 50 |
| **Bus Transfer Current (A) @ 100 Vrms** | `0.8 × Ir` (max 1600 A) | `0.8 × Ir` (max 3200 A) | `0.8 × Ir` (max 2520 A) | `0.8 × Ir` (max 2520 A) |
| **BIL Ph-E & Ph-Ph (kVp)** | ≥325 | ≥750 | ≥1050 | ≥1550 or ≥1800 |
| **BIL Across Isolating Distance (kVp)** | ≥375 | ≥860 | ≥1050 (+170) | ≥1550 (+315) or ≥1800 |
| **SIWV Ph-E & Open Switch (kVp)** | N/A | N/A | ≥850 | ≥1175 |
| **SIWV Between Phases (kVp)** | N/A | N/A | ≥1275 | ≥1760 |
| **SIWV Across Isolating Dist. (kVp)** | N/A | N/A | ≥700 (+245) | ≥900 (+450) |
| **PF Withstand 1 min Ph-E / Ph-Ph (kVrms)** | ≥140 | ≥325 | ≥395 | ≥620 or ≥710 |
| **PF Withstand Across Isolating Dist. (kVrms)** | ≥160 | ≥375 | ≥435 | ≥800 or ≥890 |
| **Min. Air Clearance Ph-Ph / Ph-E (mm)** | **630 / 630** | **1500 / 1500** | **2100 / 1900** | **3100 / 2900** |
| **Contact Resistance (µΩ)** | ≤100 | ≤100 | <100 | ≤100 |
| **Earthing Switch + Mech. Interlock** | **YES** (line, gen) / **NO** (trafo, cap) | **YES** (line, IBT, gen) / **NO** (dia, trafo, cap) | **YES** (line, IBT, gen) / **NO** (diameter) | **YES** (line, IBT, gen) / **NO** (dia, reactor) |

### 2.2 Switchyard Layout & PMS Selection Rules (Lampiran II §2.2–2.3)
- **150 kV Bay Width Rule:** If bay width `≥ 14 m`, 3-phase 1-drive **Horizontal Break** may be used; if bay width `< 14 m`, select 3-phase 1-drive **Vertical Break**.
- **500 kV GITET:** Due to large phase spacing, use 1-phase 1-drive **Pantograph** (busbar isolator) or **Knee** type (commonly diameter toward 500 kV IBT).
- **Earthing Switch Safety Rule (`[Standard requirement]`):** Mandatory on overhead line bays (especially double-circuit SUTT/SUTET due to induced coupling voltage from the energized parallel circuit), IBT bays, and generator bays — always with **mechanical interlock** between main blade and earth blade!

---

## 3. Trafo Arus / Current Transformer (CT) — Tables 3.1 to 3.17

**Standards:** `IEC 61869-1` & `IEC 61869-2` (Lampiran II text also references IEC 60044-1 for $I_{dyn} = 2.5 \times I_{th}$ and $I_{cth} = 1.2 \times I_{pr}$).
**Common Construction (All 70–500 kV):** Outdoor tropical, Post Type, single phase, paper-oil insulated, `50 Hz`, `tk ≥ 1 s`, `Idyn ≥ 2.5 × Ith`, `Icth = 1.2 × Ipr`, Insulator `Silicone Rubber or Porcelain`, creepage `25 or 31 mm/kV`, head & base housing `Aluminium alloy / Die cast / Mild steel`, primary terminal `Flexible connection, suitable for flat plate`, secondary terminal box `corrosion-resistant die-cast aluminium, min IP54, removable, undrilled terminal flange with drainage`, 1 earth terminal, ratio changing on **`Secondary`**, **`Capacitance Tap for Voltage / Tan Delta` = Yes**, **`Static Withstand Load Class II`**, horizontal & vertical transport/storage = `Yes`, seismic `≥ 0.2 or 0.3 g`.
- **Core Location & Oil System:**
  - **70–150 kV:** Top core or bottom core allowed; `Indirect / Direct` oil level indicator; `Corrosion-proof metallic bellow / Gas Cushion` (top core → metallic bellow + indirect; bottom core → gas cushion + direct).
  - **275 kV:** **`Top Core`** mandatory (Tables 3.10–3.13); `Indirect / Direct`; `Metallic bellow / Gas Cushion`.
  - **500 kV:** **`Top Core`** mandatory (to prevent hot-spot failures seen on bottom-core EHV CTs); **`Indirect`** oil indicator ONLY; **`Corrosion-proof metallic bellow`** ONLY.
- **Secondary Current ($I_{sr}$):** `1 A` standard at 275/500 kV (and modern 70/150 kV). `5 A` permitted at 70/150 kV only for legacy GI (e.g., East Java Japan-loan substations with 5 A relays/meters).
- **Class PX Knee-Point Formula (Evaluated at LOWEST tap ratio, $R_{ct}$ at $75^\circ\text{C}$):**
  $$V_k \ge 2 \times \frac{I_{\text{fault}}}{\text{Ratio}} \times (R_{ct} + R_{\text{lead}})$$
  with standardized PLN lead resistance: **`R_lead = 1.85 Ω`** for `Isr = 1 A`, or **`R_lead = 1.16 Ω`** for `Isr = 5 A`.
- **Standard Core Allocation Logic (150 kV 3/4/5-core selection):**
  - `3 cores`: Main protection + Backup protection + Transaction/bidding meter (no busbar protection).
  - `4 cores`: Adds 1 core for Low-Impedance Busbar Protection.
  - `5 cores`: Adds 2nd busbar core for High-Impedance Checkzone or Centralized Low-Impedance Busbar Protection.

### 3.1 HV Insulation & Electrical Ratings by Voltage Level (CT)

| System Voltage | $U_m$ (kV) | $I_{th}$ (kA, $\ge 1\text{ s}$) | BIL (kVp) | SIWV (kVp) | PF 1 min (kVrms) | $I_{sr}$ (A) | Core Position & Oil |
|---|---|---|---|---|---|---|---|
| **70 kV** | 72.5 | ≥25 or 31.5 | 325 | N/A | 140 | 1 or 5 | Post (Top/Bottom), Bellow/Gas |
| **150 kV** | 170 | ≥31.5 or 40 or 50 | 750 | N/A | 325 | 1 or 5 | Post (Top/Bottom), Bellow/Gas |
| **275 kV** | 300 | ≥40 *(TPG)* / 50 *(Lamp. II §3.2.8)* | 1050 | 850 | 460 | **1** | **Top Core**, Bellow/Gas |
| **500 kV** | 550 | 50 | 1550 or 1800* | 1175 | 680 | **1** | **Top Core**, **Indirect + Metallic Bellow** |

*\*500 kV BIL standard is `1550 kVp`; `1800 kVp` is used only when replacing existing legacy 1800 kV equipment.*

### 3.2 Complete 17-Table CT Core, Ratio, Class & Burden Matrix (Tables 3.1–3.17)

*(Standard burdens: `5P20` → `≥20 VA` for 1 A / `≥40 VA` for 5 A; Metering `0.2S` or `0.5` → `≥15 VA` for 1 A / `≥35 VA` for 5 A, `FS ≤ 10`.)*

| Tbl | Voltage & Bay | $I_{pr}$ (A) | Cores | Core-by-Core Function, Ratio, Accuracy Class & $V_k$ / Burden Basis |
|---|---|---|---|---|
| **3.1** | **70 kV Trafo** | 300 or 1000 | 2 or 3 | C1 Main (`150-300` or `500-1000`/1 or 5, **PX**, $I_f = 1979.5\text{ A}$); C2 Backup (same, **5P20**); C5 Bidding Meter (same, **0.2S**). *(C3/C4 Buspro = N/A)* |
| **3.2** | **70 kV Line** | 1000 | 2 or 3 | C1 Main (`500-1000`/1 or 5, **5P20** Distance or **PX** Line Diff $I_f = I_{th}$); C2 Backup (**5P20**); C5 Bidding Meter (**0.2S**). *(C3/C4 = N/A)* |
| **3.3** | **70 kV Kopel** | 2000 | 2 | C1 OCR (`1000-2000`/1 or 5, **5P20**); C2 Buspro (`1000-2000`/1 or 5, **PX**, $I_f = I_{th}$). *(FS = N/A)* |
| **3.4** | **150 kV Trafo (150/20)** | 400 | 3, 4 or 5 | C1 Main (`50-100` or `150-300`/1 or 5, **PX**, $I_f = 1847.5\text{ A}$); C2 Backup (same, **5P20**); C3 Buspro (`2000-4000`/1 or 5, **PX**, $I_{th}$); C4 Checkzone/Cent. Buspro (`2000-4000`, **PX**, $I_{th}$); C5 Bidding Meter (same as C1, **0.2S**). |
| **3.5** | **150 kV IBT** *(150/70, 275/150, 500/150)* | 500 or 2000 | 3, 4 or 5 | C1 Main (`200-400` or `1000-2000`/1 or 5, **PX**, $I_f = 1847.5\text{ A}$); C2 Backup (same, **5P20**); C3 Buspro (`2000-4000`, **PX**, $I_{th}$); C4 Checkzone (`2000-4000`, **PX**, $I_{th}$); C5 Bidding Meter (same as C1, **0.2S**). |
| **3.6** | **150 kV Line** | 1600 / 2000 / 4000 | 3, 4 or 5 | C1 Main (`600-1200` / `1000-2000` / `2000-4000`/1 or 5, **5P20** Dist or **PX** Diff $I_{th}$); C2 Backup (same, **5P20**); C3 Buspro (`2000-4000`, **PX**, $I_{th}$); C4 Checkzone (`2000-4000`, **PX**, $I_{th}$); C5 Bidding Meter (same as C1, **0.2S**). |
| **3.7** | **150 kV Diameter** | 4000 | 3 or 4 | C1 Buspro (`2000-4000`/1 or 5, **PX**, $I_{th}$); C2 CBF (**5P20**); C3 CCP (**PX**, $I_{th}$); C4 Meter (**0.5**). |
| **3.8** | **150 kV Kopel** | 4000 | 2 | C1 OCR (`2000-4000`/1 or 5, **5P20**); C2 Buspro (`2000-4000`, **PX**, $I_{th}$). *(FS = N/A)* |
| **3.9** | **150 kV Kapasitor** | 300 | 3 | C1 OCR (`150-300`/1 or 5, **5P20**); C2 Buspro (`2000-4000`, **PX**, $I_{th}$); C3 Buspro (`2000-4000`, **PX**, $I_{th}$). |
| **3.10** | **275 kV Trafo (IBT)** | 1200 | 5 | C1 Diff 1 (`600-1200/1`, **PX**, $I_f = 4619\text{ A}$); C2 Diff 2 (`600-1200/1`, **PX**, $I_f = 4619\text{ A}$); C3 OCR (`600-1200/1`, **5P20**, ≥20 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). |
| **3.11** | **275 kV Line (Diff)** | 2000 | 5 | C1 Diff 1 (`1000-2000/1`, **PX**, $I_{th}$); C2 Diff 2 (`1000-2000/1`, **PX**, $I_{th}$); C3 Meter (`1000-2000/1`, **0.5**, ≥15 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). |
| **3.12** | **275 kV Line (Dist)** | 2000 | 5 | C1 Dist 1 (`1000-2000/1`, **TPY**); C2 Dist 2 (`1000-2000/1`, **TPY**); C3 Meter (`1000-2000/1`, **0.5**, ≥15 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). |
| **3.13** | **275 kV Diameter** | 4000 | 5 | C1 CCP 1A/Buspro (`2000-4000/1`, **PX**, $I_{th}$); C2 CCP 2A/Buspro (**PX**, $I_{th}$); C3 CBF (**5P20**, ≥20 VA); C4 CCP 1B (**PX**, $I_{th}$); C5 CCP 2B (**PX**, $I_{th}$). *(FS = N/A)* |
| **3.14** | **500 kV Trafo (IBT)** | 600 | 5 | C1 Diff 1 (`600/1`, **PX**, $I_f = 4619\text{ A}$); C2 Diff 2 (`600/1`, **PX**, $I_f = 4619\text{ A}$); C3 OCR (`600/1`, **5P20**, ≥20 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). *(FS = N/A)* |
| **3.15** | **500 kV Line (Diff)** | 4000 | 5 | C1 Diff 1 (`2000-4000/1`, **PX**, $I_{th}$); C2 Diff 2 (`2000-4000/1`, **PX**, $I_{th}$); C3 Meter (`2000-4000/1`, **0.5**, ≥15 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). |
| **3.16** | **500 kV Line (Dist)** | 4000 | 5 | C1 Dist 1 (`2000-4000/1`, **TPY**, $U_{al}$ TBM); C2 Dist 2 (`2000-4000/1`, **TPY**, $U_{al}$ TBM); C3 Meter (`2000-4000/1`, **0.5**, ≥15 VA); C4 CCP 1 (`2000-4000/1`, **PX**, $I_{th}$); C5 CCP 2 (`2000-4000/1`, **PX**, $I_{th}$). |
| **3.17** | **500 kV Diameter** | 4000 | 5 | C1 CCP 1A/Buspro (`2000-4000/1`, **PX**, $I_{th}$); C2 CCP 2A/Buspro (**PX**, $I_{th}$); C3 CBF (**5P20**, ≥20 VA); C4 CCP 1B (**PX**, $I_{th}$); C5 CCP 2B (**PX**, $I_{th}$). *(FS = N/A)* |

### 3.3 Standardized CT Primary Ratio Selection Tables (Lampiran II Tables 3.1–3.4)

| Transformer / Line Application | Rating / Conductor | Nominal Current $I_n$ (A) | PLN Selected CT Primary Ratio $I_{pr}$ (A) |
|---|---|---|---|
| **70/20 kV Trafo** | 10 / 15 / 30 MVA | 82.5 / 123.7 / 247.4 | `150 - 300` |
| **150/70 kV IBT (70 kV side)** | 60 / 100 MVA | 494.9 / 824.8 | `500 - 1000` |
| **150/20 kV Trafo** | 10 MVA | 38 | `50 - 100` |
| **150/20 kV Trafo** | 20 / 30 / 50 / 60 MVA | 77 / 115 / 192 / 231 | `150 - 300` |
| **IBT 150/70 kV (150 kV side)** | 30 / 60 / 100 MVA | 115 / 231 / 385 | `200 - 400` |
| **IBT 275/150 & 500/150 kV (150 kV side)** | 250 / 500 MVA | 962 / 1925 | `1000 - 2000` |
| **150 kV T/L Bay** | ACSR `1×240` / `2×240 mm²` | 600 / 1200 | `600 - 1200` |
| **150 kV T/L Bay** | ACSR `1×410` / `2×410 mm²` | 1300 / 1600 | `1000 - 2000` |
| **150 kV T/L Bay** | TACSR `2×410` / ACSR `4×410 mm²` | 2600 / 3200 | `2000 - 4000` |

---

## 4. Capacitive Voltage Transformer (CVT) — Tables 4.1 to 4.4

**Standard:** `IEC 61869-5`.
**Common Requirements (All 70–500 kV):** Outdoor tropical, `50 Hz`, creepage `25 or 31 mm/kV`, continuous voltage factor `1.2`, capacitor dissipation factor `tan δ ≤ 0.5%`, protection class **`3P`**, metering class **`0.2`** (bidding/transaction) or **`0.5`** (control panel), capacitance **`4000 to 10000 pF`** (`-5% to +10%`, suitable as PLC coupling capacitor for `50–500 kHz`), ferroresonance oscillation `≤ 0.5 s` with max instantaneous error `≤ 10%`, insulator `silicone rubber / porcelain` *(porcelain recommended if line trap is mounted on top!)*, direct oil level indicator, IP54 die-cast Al secondary terminal box (removable, undrilled flange with drainage), 1 earth terminal, seismic `≥ 0.2 or 0.3 g`.

| Parameter | 4.1: CVT 70 kV | 4.2: CVT 150 kV | 4.3: CVT 275 kV | 4.4: CVT 500 kV |
|---|---|---|---|---|
| **Nominal / Highest $U_m$ (kV)** | 66 or 70 / **72.5** | 150 / **170** | 275 / **300** | 500 / **550** |
| **Rated Primary $U_{pr}$ (kV)** | `66/√3` or `70/√3` | `150/√3` or `154/√3`* | `275/√3` | `500/√3` |
| **Rated Secondary $U_{sr}$ (V)** | `100/√3` or `110/√3`* | `100/√3` or `110/√3`* | `100/√3` | `100/√3` |
| **PF Withstand / BIL / SIWV** | 140 kVrms / 325 kVp / N/A | 325 kVrms / 750 kVp / N/A | 460 kVrms / 1050 kVp / 850 kVp | 680 kVrms / 1550 or 1800 kVp / 1175 kVp |
| **Voltage Factor (30 s)** | **1.9** *(non-effective earthing)* | **1.5** *(solid earthing)* | **1.5** *(solid earthing)* | **1.5** *(solid earthing)* |
| **Rated Burden (Prot / Meter / Total)** | **30 / 30 / 60 VA** | **15 / 15 / 30 VA** | **15 / 15 / 30 VA** | **15 / 15 / 30 VA** |
| **Oil Compensation** | Metallic bellow + PRD | Metallic bellow + PRD | Metallic bellow | Metallic bellow |
| **Line Trap Mounting Load** | TBM | **Min. 250 kg** | **Min. 250 kg** | TBM *(>250 kg → separate support)* |

*\*`154/√3 kV` and `110/√3 V` are reserved for brownfield additions/replacements at legacy Japan-loan 70/150 kV substations in East Java and Sulawesi.*

---

## 5. Pemotong Surja / Lightning Arrester (LA) — Tables 5.1 to 5.4

**Standards:** `IEC 60099-4` (Ed. 2.2, 2009-05) & `IEC 60099-5` (Ed. 1.1, 2000-03).
**Common Requirements (All 70–500 kV):** Outdoor tropical, Post type, Metal Oxide (ZnO), Gapless, `50 Hz`, housing `Silicone Rubber / Porcelain` *(silicone rubber preferred by PLN for non-shattering safety; porcelain permitted if higher mechanical strength needed)*, creepage `25 or 31 mm/kV` (IEC 60815), surge counter per phase with **count, time & surge current magnitude recording**, **analog** leakage current monitor per phase (primary MOV diagnostic metric under SK DIR 114.K/DIR/2010), **4 × Low Voltage insulator base supports per phase**, seismic `0.2 or 0.3 g`.

| Parameter | 5.1: LA 70 kV | 5.2: LA 150 kV | 5.3: LA 275 kV | 5.4: LA 500 kV |
|---|---|---|---|---|
| **Highest System Voltage $U_m$ (kV)** | 72.5 | 170 | 300 | 550 |
| **System Neutral Earthing** | **Non-effective** | **Solid (effective)** | **Solid (effective)** | **Solid (effective)** |
| **Rated Voltage $U_r$ (kV rms)** | **72** | **132 / 138** | **240** | **444** |
| **MCOV / $U_c$ (kV rms)** | **57 to 59** | **104 to 112** | **190 to 195** | **350 to 360** |
| **Line Discharge Class** | **2** | **3** | **min 3** | **min 4** |
| **Nominal Discharge Current $I_n$ (8/20 µs)** | 10 kA | 10 kA | min 10 kA | **20 kA** |
| **Housing Short-Circuit / Pressure Relief** | **≥40 kA rms** | **≥50 kA rms** | **≥50 kA rms** | **≥50 kA rms** |
| **Max Residual Voltage — Lightning (8/20 µs)** | `< 3.3 × Ur` | `< 3.3 × Ur` | `< 2.8 × Ur` | `< 2.8 × Ur` |
| **Max Residual Voltage — Steep (1 µs)** | `< 3.7 × Ur` | `< 3.7 × Ur` | `< 3.1 × Ur` | `< 3.1 × Ur` |
| **Max Residual Voltage — Switching (30/60 µs)** | `< 2.6 × Ur` | `< 2.6 × Ur` | `< 2.3 × Ur` | `< 2.3 × Ur` |
| **Housing Electric Strength (BIL / SIWV)** | 325 kVp / N/A | 750 kVp / N/A | 1050 kVp / 850 kVp | min 1550 kVp / 1175 kVp |
| **Corona Ring & Grading Ring** | TBM | TBM | **Yes / Yes** | **Yes / Yes** |

### 5.1 Arrester Selection Formulas & Benchmarks (Lampiran II §5.2)
- **MCOV Check:** $U_c \ge 1.05 \times U_s/\sqrt{3}$ (or $U_m/\sqrt{3}$); approximate rule $U_c \approx U_r / 1.25$ (e.g., $U_r = 132\text{ kV} \Rightarrow U_c \approx 106\text{ kV}$).
- **IEC 60099-4 Rated Voltage Steps ($U_r$):** `3–30 kV` (1 kV steps), `30–54 kV` (3 kV), `54–96 kV` (6 kV), `96–288 kV` (12 kV), `288–396 kV` (18 kV), `396–756 kV` (24 kV).
- **Shielding Failure Rationale for $I_n$:** On 150 kV lines with 2 shield wires, max direct shielding failure stroke ~15 kA splits two ways → `10 kA` arrester suffices; on 500 kV SUTET ($N_g \approx 16$ flashes/km²/yr) → `20 kA` Class 4 arrester required.
- **Housing Pressure Relief:** Always select **one standard step above** the substation short-circuit level (e.g., 40 kA bus fault → `≥ 50 kA` housing capability).

---

## 6. PLN MTU Glossary & Key Abbreviations (Daftar Istilah)

| Term | PLN Meaning |
|---|---|
| **GI / GITET** | Gardu Induk (70/150 kV) / Gardu Induk Tegangan Ekstra Tinggi (275/500 kV) |
| **TET / TT / TM** | Tegangan Ekstra Tinggi (500, 275 kV) / Tegangan Tinggi (150, 70 kV) / Tegangan Menengah (20 kV) |
| **Trafo Tenaga vs IBT** | Power Transformer (`150/20 kV`, `70/20 kV`) vs Interbus Transformer (`500/150 kV`, `275/150 kV`, `150/70 kV`) |
| **SUTT / SKTT / SUTET** | Saluran Udara TT (OHL) / Saluran Kabel TT (UG Cable) / Saluran Udara TET (EHV OHL) |
| **PMT / PMS / LA / PHBTM** | Circuit Breaker / Disconnecting Switch / Lightning Arrester / 20 kV MV Switchgear Cubicle |
| **SPAR** | Single Pole Auto Reclose (`800 ms` dead time basis for PMT `300 ms` AR duty) |
| **CCP / CBF** | Circulating Current Protection (Busbar/Zone Diff) / Circuit Breaker Failure (`50BF`) |
| **ACT** | Auxiliary Current Transformer (e.g., `5 A` to `1 A`, used in series with backup CT for panel indication meters) |
| **SK DIR 114.K/DIR/2010** | PLN Operation & Maintenance Guidelines (defines assessment criteria: PMS contact resistance, LA max leakage current, etc.) |
