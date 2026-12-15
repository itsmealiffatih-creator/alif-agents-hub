# PT PLN (Persero) CT, CVT, Protection & Metering Reference — SK DIR No. 216.K/DIR/2013

> **Source Authority:** Keputusan Direksi PT PLN (Persero) Nomor `216.K/DIR/2013` (28 February 2013), Lampiran I & II.
> **Scope:** Secondary / P&C quick-reference extracted from PLN MTU standards — covering HV CT (70–500 kV, Tables 3.1–3.17), HV CVT (70–500 kV, Tables 4.1–4.4), CB secondary/timing/aux interfaces (Tables 1.1–1.10), and 20 kV PHBTM P&C/metering/IEC 61850 interfaces (Tables 6.1–6.8).
> **Companion Full Primary Specs:** See `ee-primary-hv/references/pln_mtu_skdir216_hv_equipment.md` and `ee-mv-lv-oil-gas/references/pln_mtu_skdir216_phbtm_20kv.md`.

---

## 1. PLN HV CT Protection & Metering Core Rules (IEC 61869-1/-2)

### 1.1 Secondary Current ($I_{sr}$), Lead Resistance & Burden Rules
- **Standard Secondary Current:** **`1 A`** for all 275 kV & 500 kV bays and modern 70/150 kV GI. **`5 A`** allowed at 70/150 kV only for legacy GI extensions (e.g., East Java Japan-loan substations with existing 5 A relays/meters). On 20 kV PHBTM, secondary current is **`5 A`**.
- **Standardized PLN Loop/Lead Resistance ($R_{\text{lead}}$) for $V_k$ Verification:**
  - `Isr = 1 A` → **`R_lead = 1.85 Ω`** (example Lampiran II Table 3.5: `3.08 Ω/km × 0.3 km` one-way = `0.924 Ω`, round-trip ~`1.85 Ω` for `6 mm²` Cu at `300 m`).
  - `Isr = 5 A` → **`R_lead = 1.16 Ω`**.
- **Class PX Knee-Point Criterion (Mandatory on LOWEST ratio tap, $R_{ct}$ at $75^\circ\text{C}$):**
  $$V_k \ge 2 \times \frac{I_{\text{fault}}}{\text{Ratio}} \times (R_{ct} + R_{\text{lead}})$$
  - **Standard $I_{\text{fault}}$ values in PLN TPGs:**
    - Transformer Differential (70 kV side): **`1979.5 A`**
    - Transformer / IBT Differential (150 kV side): **`1847.5 A`**
    - IBT Differential (275 kV & 500 kV side): **`4619 A`**
    - Busbar Protection / CCP / Line Current Differential: **`I_fault = I_th`** (rated short-time thermal current, e.g., 31.5 / 40 / 50 kA).
- **Standard Burden Minimums (70–500 kV HV CTs):**
  - Protection `5P20`: **`≥ 20 VA`** (`1 A`) or **`≥ 40 VA`** (`5 A`).
  - Metering `0.2S` / `0.5`: **`≥ 15 VA`** (`1 A`) or **`≥ 35 VA`** (`5 A`), with **`FS ≤ 10`**.
- **Ratio Changing:** Always on **Secondary** winding. **Capacitance / Tan-Delta tap:** Mandatory (`Yes`). **Secondary Terminal Box:** Die-cast Al, `min IP54`, removable undrilled flange with drainage.

### 1.2 PLN Protection Class Selection Policy (Lampiran II §3.2.20 & §3.3)
- **Main Protection — Differential (87L / 87T / 87B / CCP):** **`Class PX`** (all voltages 20–500 kV).
- **Main Protection — Distance (21):**
  - **70 kV & 150 kV SUTT:** **`Class 5P20`** (unless line diff is used → Class PX).
  - **275 kV & 500 kV SUTET:** **`Class TPY`** (gapped core prevents transient DC saturation on long EHV lines; vendor declares $U_{al}$).
- **Backup Protection (OCR/GFR `50/51/50N/51N` & CBF `50BF`):** **`Class 5P20`**.
  - *Important PLN Philosophy:* **275 kV & 500 kV transmission lines do NOT use a separate "backup" CT class** — they use **redundant Main-1 + Main-2** protection (`2 × PX` for line diff or `2 × TPY` for distance).
- **Metering:**
  - **Bidding / Transaction Energy Metering:** **`Class 0.2S`** (`FS ≤ 10`).
  - **Control Panel Indication Metering:** **`Class 0.5`** (or connected in series with backup protection core via an **ACT — Auxiliary CT**, e.g., `5 A / 1 A`).
- **Core Count Rule (150 kV GI):** `3 cores` (Main + Backup + Meter), `4 cores` (+ Low-Z Buspro), `5 cores` (+ High-Z Checkzone / Centralized Low-Z Buspro). **275 kV & 500 kV:** Always **`5 cores`** (Main 1, Main 2, OCR/Meter/CBF, CCP 1, CCP 2).

### 1.3 Quick Core Allocation Matrix (70–500 kV)

| Voltage | Bay Type | Cores | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|---|---|
| **70 kV** | Trafo | 2–3 | Main (PX, `150-300`/`500-1000`) | Backup (5P20) | — | — | Meter (`0.2S`) |
| **70 kV** | Line | 2–3 | Main (5P20 Dist / PX Diff, `500-1000`) | Backup (5P20) | — | — | Meter (`0.2S`) |
| **70 kV** | Kopel | 2 | OCR (5P20, `1000-2000`) | Buspro (PX, `1000-2000`) | — | — | — |
| **150 kV** | Trafo 150/20 | 3–5 | Main (PX, `50-100`/`150-300`) | Backup (5P20) | Buspro (PX, `2000-4000`) | Checkzone (PX, `2000-4000`) | Meter (`0.2S`) |
| **150 kV** | IBT | 3–5 | Main (PX, `200-400`/`1000-2000`) | Backup (5P20) | Buspro (PX, `2000-4000`) | Checkzone (PX, `2000-4000`) | Meter (`0.2S`) |
| **150 kV** | Line | 3–5 | Main (5P20/PX, `600-1200`/`1000-2000`/`2000-4000`) | Backup (5P20) | Buspro (PX, `2000-4000`) | Checkzone (PX, `2000-4000`) | Meter (`0.2S`) |
| **150 kV** | Diameter | 3–4 | Buspro (PX, `2000-4000`) | CBF (5P20) | CCP (PX) | Meter (`0.5`) | — |
| **150 kV** | Kopel | 2 | OCR (5P20, `2000-4000`) | Buspro (PX, `2000-4000`) | — | — | — |
| **150 kV** | Capacitor | 3 | OCR (5P20, `150-300`) | Buspro (PX, `2000-4000`) | Buspro (PX, `2000-4000`) | — | — |
| **275 kV** | Trafo (IBT) | 5 | Diff 1 (PX, `600-1200/1`) | Diff 2 (PX) | OCR (5P20) | CCP 1 (PX, `2000-4000/1`) | CCP 2 (PX) |
| **275 kV** | Line | 5 | Main 1 (PX or TPY, `1000-2000/1`) | Main 2 (PX or TPY) | Meter (`0.5`) | CCP 1 (PX, `2000-4000/1`) | CCP 2 (PX) |
| **275 kV** | Diameter | 5 | CCP 1A/Buspro (PX, `2000-4000/1`) | CCP 2A/Buspro (PX) | CBF (5P20) | CCP 1B (PX) | CCP 2B (PX) |
| **500 kV** | Trafo (IBT) | 5 | Diff 1 (PX, `600/1`) | Diff 2 (PX) | OCR (5P20) | CCP 1 (PX, `2000-4000/1`) | CCP 2 (PX) |
| **500 kV** | Line | 5 | Main 1 (PX or TPY, `2000-4000/1`) | Main 2 (PX or TPY) | Meter (`0.5`) | CCP 1 (PX, `2000-4000/1`) | CCP 2 (PX) |
| **500 kV** | Diameter | 5 | CCP 1A/Buspro (PX, `2000-4000/1`) | CCP 2A/Buspro (PX) | CBF (5P20) | CCP 1B (PX) | CCP 2B (PX) |

---

## 2. PLN CVT Secondary Protection & Metering Rules (IEC 61869-5)

- **Secondary Voltage ($U_{sr}$):** **`100/√3 V`** standard across all voltages. (`110/√3 V` allowed only for legacy East Java / Sulawesi 70 & 150 kV extensions.)
- **Accuracy Classes:** **`3P`** (Distance `21`, UVR `27`, UFR `81U`); **`0.2`** (transaction/bidding kWh meter) or **`0.5`** (control panel meter).
- **Rated Burdens:**
  - **70 kV:** `30 VA` (prot) + `30 VA` (meter) = `60 VA` simultaneous.
  - **150 / 275 / 500 kV:** `15 VA` (prot) + `15 VA` (meter) = `30 VA` simultaneous.
- **Voltage Factor (30 s):** **`1.9`** at 70 kV (non-effective earthing) and 20 kV VT; **`1.5`** at 150/275/500 kV (solidly earthed). Continuous factor = `1.2` everywhere.
- **Ferroresonance Damping:** Oscillation `≤ 0.5 s`, max instantaneous error `≤ 10%`.
- **PLC Interface:** Capacitance `4000–10000 pF` (`-5% to +10%`), suitable as PLC coupling capacitor (`50–500 kHz`).
- **Cable Burden Verification Basis (Lampiran II §4.2.17):** Example uses `6 mm²` Cu ($\rho = 0.019\ \Omega\cdot\text{mm}^2/\text{m}$), `142 m` run, loop factor `k = 2` → $R_w = 0.90\ \Omega$; verify $VA_{\text{CVT}} \ge VA_{\text{devices}} + I_{\text{load}}^2 R_w$.

---

## 3. CB & DS Secondary Control / Trip / Timing Interfaces (70–500 kV)

- **DC Control & Trip/Close Voltage:** **`110 V DC`** (tolerance **`85% to 110%`** — verify DC cable voltage drop in `secondary_calcs.py dc-trip` against `85%` = `93.5 V` for PLN TPG, stricter than IEC 62271-100 `70%` trip limit!).
- **Trip / Close Coils per Phase:** **`2` Trip Coils** (Main-1 + Main-2) + **`1` Close Coil**.
- **Auxiliary Contacts (NO/NC) per Pole:** `≥ 6` (70 kV); **`> 8`** (150, 275, 500 kV).
- **Pole Discrepancy & Anti-Pumping:** Anti-pumping `Yes` on all CBs; Discrepancy device `Yes` on all 3-mechanism (1/phase) CBs (N/A on 1-mechanism 150 kV SKTT/Trafo CBs).
- **Grid Code Clearing Time & CB Break Time Budget:**
  - `500 kV`: System `90 ms` | CB total break `≤ 40 ms` (open `≤ 30 ms`, arc `~10 ms`)
  - `275 kV`: System `100 ms` | CB total break `≤ 40 ms` (open `≤ 30 ms`)
  - `150 kV`: System `120 ms` | CB total break `≤ 50 ms` (open `≤ 40 ms`)
  - `66/70 kV`: System `150 ms` | CB total break `≤ 65 ms` (open `≤ 50 ms`)
- **SPAR Dead Time Basis:** `800 ms` system dead time → CB AR rating `≤ 300 ms` arc-extinction to contact-make (`O-0.3s-CO-180s-CO`).
- **HV CB & DS Motor Supply:** `230 / 400 V AC` (`85–110%`), Heater `230 V AC`. *(Exception: 20 kV PHBTM CB spring motor is **`110 V DC`**.)*

---

## 4. 20 kV PHBTM Protection, Metering & IEC 61850 Summary (Tables 6.1–6.8)

- **Relays Required:**
  - **Incoming:** `50/50N/51/51N` (mandatory); `81U`, `27` (optional).
  - **Outgoing:** `50/50N/51/51N` (mandatory); `67/67N` (directional EF for high-R NER / sympathetic trips), `79` (AR), `27` (optional).
  - **Bus Tie:** **`25` Synchro-check** + `50/50N/51/51N` (mandatory).
  - **Bus Section:** `50/50N/51/51N` (mandatory).
  - **Bus VT/LA:** `81U` (load shedding to Outgoing), `27` (optional).
- **Test Plug:** **Banana plug** type for all protection & metering circuits.
- **Metering Accuracy:** Incoming transaction kWh/kVARh **`Class 0.2S`** (CT `0.2S`, VT `0.2`); Outgoing/Bus Section energy meter **`Class 0.5`** (CT `0.5`); Digital Watt/Var/A/V meter **`Class 0.5`**. Aux supply `110 V DC ± 10%`.
- **IEC 61850 Communication:** Required on protection relays and energy meters via modem with optical port, RS485, or RJ45.
- **CT Metering Error Limits (Table 6-1, IEC 60044-1 / 61869-2):**
  - `0.2S`: Ratio error `±0.75%` @ 1% $I_n$, `±0.35%` @ 5%, `±0.2%` @ 20–120% (phase `±30/15/10 min`).
  - `0.5`: Ratio error `±1.5%` @ 5% $I_n$, `±0.75%` @ 20%, `±0.5%` @ 100–120% (phase `±90/45/30 min`).
