# IEEE Stationary Battery, UPS, Charger, Ventilation & DC Fault Engineering Reference

Authoritative reference for `/substation-lead` and `ee-mv-lv-oil-gas` governing IFC-grade DC & UPS battery calculations under **IEEE Std 485-2020**, **IEEE Std 1115-2014**, **IEEE Std 1184**, **IEEE Std 946**, **IEC 62485-2**, **IEEE Std 1635 / ASHRAE 21**, and **NFPA 70E Annex D.5**.

> **Mandatory Machine-Verification Engine:** Always execute `scripts/ieee_battery_calc.py` (or `scripts/mvlv_calcs.py battery` / `ups-battery`) to compute the full multi-section matrix, temperature interpolation, cell window, charger, ventilation, DC short-circuit/arc-flash, and live-formula `.xlsx` calculation workbook. Never use a flat total-Ah sum for final battery sizing.

---

## 1. IEEE Std 485-2020 — Lead-Acid Stationary Battery Sizing (VLA & VRLA)

### 1.1 Duty Cycle Classification & Rules (Cl. 5)
Classify every DC load into one of four categories before building the sequential duty-cycle diagram ($P = 1 \dots N$, duration $M_P$ in minutes, current $A_P$ in Amperes, $A_0 = 0$):
1. **Continuous Loads:** Relays, BCUs, SCADA/RTU, Ethernet switches, annunciators, steady pilot lamps — energised throughout autonomy (typically `8 h` or `10 h` per utility/SPLN/IEC spec; **DECISION GATE**).
2. **Non-Continuous Loads:** Emergency lighting, DC lube-oil/seal-oil pumps, HVAC dampers, breaker spring-charging motors — active for discrete subsets of autonomy.
3. **Momentary Loads ($\le 1\text{ min}$):** Simultaneous **87B Busbar / 50BF Breaker Failure tripping**, switchgear closing coils, inrush currents.
   - **IEEE 485 1-Minute Rule:** Any momentary load with duration `< 1 min` MUST be sized as a **1.0-minute** load because internal cell voltage drop within the first minute governs battery terminal voltage.
   - Multiple momentary loads occurring within the same 1-minute window whose discrete sequence cannot be guaranteed MUST be summed.
   - **Critical Substation Check:** Always evaluate a worst-case 1-minute simultaneous trip/close **at the END of the autonomy period** (Section $N$), not only at $t = 0$! An end-of-autonomy peak on an already-depleted cell frequently governs battery size by 30–80% over naive Ah sums.
4. **Random Loads (Cl. 6.2.2):** Loads that may occur unpredictably at any instant (e.g., manual CB reclosing, emergency valve actuation). Size separately using its duration $M_{\text{rand}} \ge 1\text{ min}$ and add directly to the maximum section subtotal.

### 1.2 Multi-Section Sizing Matrix (Cl. 6.2 — Positive-Plate $R_T$ & Capacity Factor $K_T$)
Evaluate **every section** $S = 1, 2, \dots, N$, where cumulative duration from start of period $P$ to end of section $S$ is $T_{P,S} = \sum_{j=P}^{S} M_j$:

- **Positive-Plate Method ($R_T$, Amperes per positive plate to EODV):**
  $$F_S = \sum_{P=1}^{S} \frac{A_P - A_{P-1}}{R_T(T_{P,S})} \quad [\text{positive plates}]$$
- **Capacity Rating Factor Method ($K_T = C_{\text{rated}} / I_{\text{cell}}(T)$, units Ah/A):**
  $$F_S = \sum_{P=1}^{S} (A_P - A_{P-1}) \cdot K_T(T_{P,S}) \quad [\text{Ah rated}]$$
- **Direct OEM Cell Curve Method ($I_{\text{cell}}(T)$ for candidate cell model):**
  $$F_S = \sum_{P=1}^{S} \frac{A_P - A_{P-1}}{I_{\text{cell}}(T_{P,S})} \quad [\text{fraction of candidate cell / strings required}]$$

**Negative-Step Credit Rule:** When $A_P < A_{P-1}$, $\Delta A_P = A_P - A_{P-1}$ is **negative** and reduces the section subtotal for the remaining duration $T_{P,S}$ — giving accurate credit for load shedding after an initial peak.

**Uncorrected & Corrected Size:**
$$F_{\text{uncorr}} = \max_{S=1 \dots N}(F_S) + F_{\text{rand}}$$
$$F_{\text{corrected}} = F_{\text{uncorr}} \times T_f \times K_d \times K_a$$
Where:
- $T_f$ = **Temperature Correction Factor** from exact **IEEE Std 485 Table 1** (below)
- $K_d$ = **Design Margin** (typically `1.10–1.15` for future bay/load growth — **DECISION GATE**)
- $K_a$ = **Aging Factor** = `1.25` (standard 80% end-of-life capacity criterion per IEEE 485 Cl. 6.3.3; `1.00` only if plant replaces at 100% or OEM specifies otherwise)

### 1.3 Exact IEEE Std 485 Table 1 — Temperature Correction Factors ($25^\circ\text{C}$ Baseline)
Linearly interpolate between table entries (`ieee_battery_calc.py` implements this table exactly):

| Electrolyte Temp (°C) | Temp (°F) | $T_f$ | Electrolyte Temp (°C) | Temp (°F) | $T_f$ |
|---:|---:|---:|---:|---:|---:|
| `-6.7` | `20` | `1.64` | `12.8` | `55` | `1.15` |
| `-3.9` | `25` | `1.52` | `15.6` | `60` | `1.11` |
| `-1.1` | `30` | `1.43` | `18.3` | `65` | `1.08` |
| `1.7` | `35` | `1.35` | `21.1` | `70` | `1.04` |
| `4.4` | `40` | `1.30` | `23.9` | `75` | `1.01` |
| `7.2` | `45` | `1.25` | **`25.0`** | **`77`** | **`1.00`** |
| `10.0` | `50` | `1.19` | `> 25.0` | `> 77` | **`1.00`** *(no credit)* |

> **High-Temperature Rule (Cl. 6.3.1):** Never take capacity credit ($T_f < 1.0$) above `25 °C`. Sustained operation above `25 °C` accelerates Lead-Acid positive-grid corrosion (VRLA service life halves roughly every `+8 to +10 °C` above `25 °C`!).

---

## 2. IEEE Std 1115-2014 — Nickel-Cadmium (Ni-Cd) Stationary Battery Sizing

### 2.1 Critical Differences from IEEE 485 (Never Mix Methods!)
1. **Per-Period Temperature Derating ($T_t$):** Unlike IEEE 485 (which multiplies $T_f$ once at the end), **IEEE 1115 applies the temperature derating divisor $T_t(T_{\min}, T_{P,S}) \le 1.0$ inside EVERY period step** because Ni-Cd internal resistance rises steeply at low temperatures on short high-rate discharges compared to 5–8 h discharges:
   $$F_S = \sum_{P=1}^{S} \frac{(A_P - A_{P-1}) \cdot K_t(T_{P,S})}{T_t(T_{\min}, T_{P,S})}$$
   $$F_{\text{corrected}} = \left(\max_{S=1 \dots N}(F_S) + F_{\text{rand}}\right) \times K_d \times K_a$$
2. **Reference Temperature & Rated Basis:** Verify OEM datasheet basis! **IEC 60623** rates Ni-Cd at **$C_5$ @ `20 °C`**, whereas North American **IEEE 1115** catalogs often rate at **`25 °C`**. Pass `--ref-temp-c 20` or `25` accordingly.
3. **Plate Rate-Class Selection (IEC 60623 — DECISION GATE):**
   - **L-Type (`nicd_low`, KPL / SBL):** Thick pocket plates — optimal for long autonomy (`>= 3–10 h`) with low momentary spikes.
   - **M-Type (`nicd_med`, KPM / SBM):** Medium plates — standard choice for **HV/EHV substations** (mixed 8–10 h control + 1-min CB tripping).
   - **H-Type (`nicd_high`, KPH / SBH):** Thin high-surface-area plates — optimal for high-rate UPS, engine starting, and heavy short-duration CB/inrush bursts.

---

## 3. IEEE Std 1184 — UPS Constant-Power (Watts/Cell) Sizing

UPS inverters regulate constant AC output power regardless of falling DC bus voltage; therefore DC current **rises continuously** as the battery discharges toward EODV. Never size a UPS battery solely on constant nominal-voltage Amps!

1. **True Uncorrected DC Power:**
   $$P_{\text{DC}} = \frac{P_{\text{AC,kW}} \times 1000}{\eta_{\text{inv}}} \times K_{\text{DC\_loss}} \quad [\text{W}]$$
2. **Corrected Design Watts per Cell:**
   $$W_{\text{cell,req}} = \frac{P_{\text{DC}} \times T_f \times K_d \times K_a}{N_{\text{cells}} \times N_{\text{strings}}} \quad [\text{W/cell}]$$
3. **OEM Selection:** Match $W_{\text{cell,req}}$ directly against the OEM **Constant-Power Discharge Table (W/cell)** at the specified autonomy duration and EODV (typically `1.67–1.75 Vpc` for short high-rate UPS discharges).
4. **Worst-Case EOD DC Current (Governs DC Cable & Breaker Sizing):**
   $$I_{\text{EOD,max}} = \frac{P_{\text{DC}}}{N_{\text{cells}} \times V_{\text{EOD}}} \quad [\text{A}]$$
5. **Parallel Strings:** Keep $N_{\text{strings}} \le 3\text{–}4$ max per IEEE 1184 to prevent imbalance, circulating currents, and maintenance risk.

---

## 4. IEEE Std 946 — Cell Window, Charger Sizing & DC Short-Circuit

### 4.1 Cell Count, Voltage Window & Silicon Dropper Diodes
Always include **DC distribution cable voltage drop ($\Delta V_{\text{cable}}$)** to the furthest protection panel / CB trip coil (`secondary_calcs.py dc-trip`):
- $N_{\min} = \lceil (V_{\min,\text{bus}} + \Delta V_{\text{cable}}) / V_{\text{EOD}} \rceil$
- $N_{\max,\text{float}} = \lfloor V_{\max,\text{bus}} / V_{\text{float}} \rfloor$
- Check $V_{\text{boost,bank}} = N_{\text{cells}} \times V_{\text{boost}}$ against $V_{\max,\text{bus}}$ (typically `110% Vn` for protection relays/coils). If exceeded (very common with Ni-Cd at `1.55 Vpc` boost on `110 V DC`!), specify **automatic silicon voltage-dropping diodes** (bypassed on AC failure) or float-only commissioning.

### 4.2 Battery Charger Sizing (IEEE 946)
$$I_{\text{chg}} = \left(I_{\text{cont}} + \frac{K_{\text{eff}} \cdot C_{\text{recharge}}}{t_{\text{recharge}}}\right) \times 1.10$$
- $K_{\text{eff}}$: `1.10` (Lead-Acid VLA/VRLA), `1.20` (Ni-Cd standard; check `1.40` if specified for rapid commissioning recharge).
- Evaluate BOTH conservative **full-bank capacity** ($C_{\text{selected}}$) and **duty-cycle discharged Ah** ($C_{\text{discharged}}$) bases; utilities typically mandate the full-bank basis.
- Verify output voltage ripple $\le 1\text{–}2\%$ rms (battery disconnected) and `2 × 100%` or `N+1` charger redundancy.

### 4.3 DC Short-Circuit Current (IEEE 946) & DC Arc Flash (NFPA 70E Annex D.5)
- **Analytical Bolted Fault (Preferred — requires OEM $R_{\text{cell}}$):**
  $$I_{\text{sc,batt}} = \frac{N_{\text{cells}} \cdot V_{\text{oc}}}{(N_{\text{cells}} \cdot R_{\text{cell}} / N_{\text{strings}}) + R_{\text{ext}}}, \qquad I_{\text{bf,total}} = I_{\text{sc,batt}} + 1.20 \cdot I_{\text{chg}}$$
- **IEEE 946 Conservative Screening (when OEM $R_{\text{cell}}$ is not yet supplied):**
  $$I_{\text{sc,batt}} \approx 10 \times I_{1\text{min}} \times N_{\text{strings}}$$
  *(1-minute rate to `1.75 Vpc` Lead-Acid or `1.00 Vpc` Ni-Cd — tag `[ASSUMPTION — Confirm OEM R_int]`!)*
- **NFPA 70E Annex D.5 (Doan Maximum Power Method, applicable $\le 1000\text{ V DC}$):**
  - $I_{\text{arc}} = 0.5 \times I_{\text{bf,total}}$
  - Open air ($D$ in **cm**, $V$ in V, $I_{\text{arc}}$ in A, $t$ in s): $\text{IE}_{\text{open}} = \frac{0.01 \cdot V_{\text{oc}} \cdot I_{\text{arc}} \cdot t_{\text{clear}}}{D_{\text{cm}}^2}\ [\text{cal/cm}^2]$
  - Enclosed / Box (conservative 3× factor): $\text{IE}_{\text{box}} = 3 \times \text{IE}_{\text{open}}$
  - **Software Gate:** Final PPE labels require verified DC fuse / MCCB clearing times at $I_{\text{arc}}$ (and $0.85 \cdot I_{\text{arc}}$) in ETAP / SKM / EasyPower!

---

## 5. Battery Room Hydrogen Ventilation (IEC 62485-2 & IEEE Std 1635 / ASHRAE 21)

Calculate **both** standards and size HVAC exhaust to the **more stringent** requirement:

1. **IEC 62485-2 (limits H₂ to `0.8%` = 20% of 4% LEL; safety factor $s = 5$):**
   $$Q_{\text{IEC}} = 0.05 \times n_{\text{total}} \times I_{\text{gas}} \times C_{\text{rt}} \times 10^{-3} \quad [\text{m}^3/\text{h}]$$
   - Standard $I_{\text{gas}}$ ($\text{mA/Ah}$):
     - **VLA Flooded Lead-Acid:** Float = `5`, Boost/Equalize = `20`
     - **VRLA (AGM/Gel):** Float = `1`, Boost/Equalize = `8`
     - **Vented Ni-Cd:** Float = `2`, Boost/Equalize = `5` *(commissioning charge up to `100` — separate interlock!)*
   - Minimum free inlet/outlet opening area for natural ventilation ($v = 0.1\text{ m/s}$): $A_{\min} \ge 28 \times Q_{\text{IEC}}\ [\text{cm}^2]$.
2. **IEEE Std 1635 / ASHRAE 21 (25 °C worst-case electrolysis):**
   $$H_2\text{ Rate} = 0.000269 \times n_{\text{total}} \times I_{\text{gassing,max}} \quad [\text{CFM}]$$
   $$Q_{\text{IEEE}} = \frac{H_2\text{ Rate}}{C_{\max}} \quad [\text{CFM}] \qquad (\text{typically } C_{\max} = 0.01 = 1\%\text{ H}_2 = 25\%\text{ LEL}; \times 1.69901 \to \text{m}^3/\text{h})$$
3. **Physical Safety Rules:** Extract at the **highest point of the ceiling** (H₂ is 14× lighter than air), avoid ceiling pockets/beams that trap gas, interlock boost/equalize mode with exhaust fan flow switch, specify Ex-rated exhaust fan/lighting where classified, and include eyewash/safety shower & acid/alkali spill bund.

---

## 6. IFC Execution Protocol (When OEM Datasheets Are Provided)

1. Run L1–L5 Clarification Funnel & lock `DEC-XXX` gates: chemistry, dual-bank redundancy (`2×100%`), autonomy duration, EODV, design margin, aging, ambient temp range, and DC cable drop budget.
2. If the user provides an **OEM datasheet (PDF/image/table)**, transcribe the exact discharge table (`rt_amps_per_plate`, `kt_factor`, `cell_amps`, or `cell_watts`) and cell $R_{\text{int}}$ ($\text{m}\Omega$) into a project JSON spec (modeled on `resources/sample_ieee485_battery_spec.json` or `resources/sample_ieee1184_ups_spec.json`). Never fabricate OEM values!
3. Run `ieee_battery_calc.py` with `--spec <project_spec.json> --export-xlsx <Deliverable.xlsx>`.
4. Cross-check worst-case furthest trip/close circuit cable voltage drop via `ee-secondary-pc/scripts/secondary_calcs.py dc-trip` using the exact `v_eod_bank` output!
5. Deliver the 9-section calculation sheet (`ee-primary-hv/resources/calculation_sheet_template.md`) + live-formula 5-tab `.xlsx` workbook (and `.docx` report via `docx-engineering-report` if requested).
