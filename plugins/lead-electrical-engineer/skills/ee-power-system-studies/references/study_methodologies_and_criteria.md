# Power System Study Methodologies & Acceptance Criteria Reference

> Always confirm project-specific limits in L1/L2 against the governing Grid Code (**PLN Jamali / Sumatera**, **TNB Malaysia**, **EMA Singapore**) or O&G Client Specification (**Shell DEP / Petronas PTS / Aramco SAES**).

---

## 1. Load Flow & N-1 Contingency Analysis
- **Operating Scenarios to Model**:
  1. **Max Load / Min Generation (Peak Demand, N-0)**: tests lowest voltages & peak thermal loading.
  2. **Min Load / Max Generation (Light Load, N-0)**: tests Ferranti voltage rise on lightly loaded HV cables/lines & generator leading-PF absorption capability!
  3. **N-1 Contingencies**: loss of largest transformer, busiest feeder/cable, bus section, or largest generator (confirm N-1-1 / maintenance outage if required for EHV hubs or Tier III/IV data centers!).
  4. **Islanded / Emergency / Black-Start Mode** (power plants & O&G offshore/CPF).
- **Typical Acceptance Criteria**:
  - Steady-state bus voltages: **`±5%` (0.95–1.05 pu)** normal N-0 (`±5%` HV/EHV per PLN/TNB/EMA; verify EHV 500 kV upper cap e.g., `525 kV = 1.05 pu` or `550 kV` emergency); **`±10%` (0.90–1.10 pu)** post-contingency N-1 before OLTC action.
  - Equipment loading: **`<= 100%`** continuous rating (`<= 80–85%` target design utilization for growth; verify transformer IEC 60076-7 emergency cyclic overload allowance e.g., `120%` short-time if specified!).
  - Power factor at utility PCC: typically **`>= 0.85` to `>= 0.90` lagging** (never leading export into utility grid without permission!).

---

## 2. Short-Circuit Study (IEC 60909-0 / IEEE C37.010)
- **Mandatory Cases**:
  - **Maximum Short-Circuit (`c_max`, all sources/parallel transformers/motors online)**: sizes circuit breakers ($I_k''$, $i_p$, $I_b$, $I_{th}$, DC $\tau$), busbars, cables ($k^2 S^2$), CTs (knee-point $V_k$), and earthing grid!
  - **Minimum Short-Circuit (`c_min`, minimum grid infeed, single transformer, no motors)**: checks protection relay sensitivity (`>= 1.5–2.0×` pickup for remote-end faults!), arc-flash worst-case slow clearing time, and LV earth-loop disconnection time!
- **Fault Types**: 3-phase symmetrical ($I_{k3}''$), single-phase-to-earth ($I_{k1}''$ — can EXCEED $I_{k3}''$ near solidly earthed autotransformers or generators where $Z_0 < Z_1$!), phase-to-phase ($I_{k2}'' = \frac{\sqrt{3}}{2} I_{k3}''$ for minimum pickup checks), and two-phase-to-earth ($I_{k2E}''$).
- **Equipment Rating Safety Margin**: Good practice requires calculated fault duty `<= 85–90%` of switchgear rating in Greenfield design to accommodate future utility grid strengthening!

---

## 3. Harmonic Analysis (IEEE 519-2022 & IEC 61000-3-6)
- **Sources**: 6-pulse/12-pulse/AFE VSDs, data center UPS rectifiers, solar PV / BESS inverters, EAFs, transformer saturation.
- **Key Checks**:
  - Frequency scan (`1st` to `50th` harmonic) under **both Min and Max grid fault levels** AND **all capacitor bank switching steps** (`0, 1, 2, ... N` stages) — resonance shifts dramatically as grid strength or capacitor MVAR changes!
  - Verify **IEEE 519-2022** Table 1 ($THD_V$, individual $V_h$) and Tables 2–4 ($TDD$, individual $I_h/I_L$) at the **PCC** (Point of Common Coupling with utility).
  - Verify **IEC 61000-3-6** planning levels (frequently mandated by TNB Malaysia & EMA Singapore for HV data center connections!) and **cable / transformer K-factor thermal derating** (IEEE C57.110).
- **Mitigation Hierarchy**: 12/18/24-pulse or Active Front End (AFE) drives → **Detuned Capacitor Banks** (`7%` reactor tuned to `189 Hz @ 50 Hz` below 5th harmonic; or `5.67%` / `210 Hz` where 3rd harmonic is absent; `14%` / `134 Hz` if strong 3rd harmonic!) → Passive Tuned Filters → Active Harmonic Filters (AHF).

---

## 4. Arc Flash Study (IEEE 1584-2018 & NFPA 70E)
- Must evaluate **BOTH 100% AND 85% minimum arcing current** (IEEE 1584-2018 Cl. 4.9) across minimum & maximum utility fault configurations, normal & tie-closed switchboard alignments, and main/backup clearing times (capped at `2.0 s` only when justified by IEEE 1584 Cl. 6.7!).
- **Electrode Configurations**: `VCB` (vertical in box), `VCBB` (vertical terminating in insulating barrier — highest energy in many LV/MV cubicles!), `HCB` (horizontal in box — highest energy for draw-out stabs!), `VOA`, `HOA`.
- **Target Design Threshold**: Strive for **`<= 8 cal/cm²` (PPE Cat 2)** on normal maintenance gear and NEVER accept **`> 40 cal/cm²`** without engineered mitigation (optical arc-flash relay, maintenance-mode switch, ZSI, remote racking, or IAC-rated switchgear).

---

## 5. Dynamic Stability, Grid Code Compliance & EMT Studies
- **Transient Stability (Angle Stability)**: Apply 3-phase fault (`100–150 ms` primary clearing; check stuck-breaker `50BF` `250–350 ms`!) on most critical outgoing line/bus. Verify synchronous machines remain in synchronism, rotor swings damp cleanly (`damping ratio > 5%`), and **Critical Clearing Time (CCT)** exceeds actual clearing time with margin (`>= 20–50 ms`).
- **ASEAN Grid Code Compliance (PLN / TNB / EMA — Verify Latest Code!)**:
  - **FRT / LVRT & HVRT**: Generators, PV, and BESS must stay connected during voltage dips down to `0–15% Vn` for `140–150 ms` (typical) recovering along the grid code voltage-time profile, injecting fast reactive fault current!
  - **Reactive Power Capability**: Typically `0.85 lag` to `0.95 lead` at PCC across rated active power (check PQ diagram after GSU reactive losses & OLTC range!).
  - **Frequency Response**: Continuous operation `49.5–50.5 Hz` (wider transient bands `47.5–52.0 Hz`), governor droop `3–5%`, deadband `±0.02–0.05 Hz`.
- **EMT / Switching Transients & SSR (PSCAD / EMTP-RV)**:
  - Required for: Transformer energization inrush & sympathetic inrush, capacitor bank back-to-back switching & TRV, GIS VFTO (Very Fast Transients), shunt reactor current chopping, long EHV cable energization / temporary overvoltages, and **Sub-Synchronous Resonance (SSR / SSTI)** near series-compensated transmission lines or HVDC links!
