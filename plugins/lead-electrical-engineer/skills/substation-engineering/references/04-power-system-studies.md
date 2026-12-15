# Module 04 — Power System Studies & Engineering Calculations

Reference for `/substation-lead` and `substation-engineering`. Covers every analytical study required to justify equipment ratings, insulation levels, protection settings, grounding safety, cable sizing, and grid code compliance on 66–725 kV brownfield substations and power plant switchyards.

---

## 1. Study Execution Sequence & Tool Selection (**DECISION GATES**)

Never run studies in random order — downstream studies depend on upstream validated results:
1. **Grid Data & Model Validation** (utility short-circuit equivalent `Sk'' max/min`, `R/X`, `Z0/Z1`, network topology, future horizon e.g., COD + 5 yr / + 10 yr — tag missing grid data `[HOLD]`).
2. **Load Flow & Reactive Power / Voltage Profile** → sets equipment continuous current `Ir`, OLTC tap range, shunt compensation.
3. **Short-Circuit Analysis** → sets CB breaking/making duty, busbar/GIS withstand (`Ik`, `ip`, `Ith`), CT saturation limit, grounding fault current `3I0`.
4. **Insulation Coordination, VFTO & TRV** → sets LIWV/SIWV, surge arrester ratings & separation distance, GIS damping/bonding, PIR/POW requirements.
5. **Grounding Grid & EPR / Transfer Potential** → sets grid mesh, risers, fence treatment, telecom/pipe isolation.
6. **HV/MV/LV Cable Ampacity, Short-Circuit & Sheath Voltage** → sets conductor cross-section, trench spacing, cross-bonding & SVLs.
7. **Protection Coordination & CT Saturation** → sets relay curves, zones, grading margins, 50BF timers, CT knee-point verification.
8. **Arc Flash Hazard Analysis** → sets incident energy (`cal/cm²`), AFB, PPE categories, labels (primarily LV/MV aux switchgear & open-air/panel interfaces).
9. **Special EHV / Power Plant Studies (as applicable):** Harmonics & Filter Design (IEEE 519 / IEC 61000-3-6), Ferroresonance (VT + CB grading cap), Motor Starting (auxiliary MV/LV), Dynamic/Transient Stability & Fault Ride-Through (LVRT/HVRT per Grid Code), Sub-Synchronous Resonance (SSR) if series-compensated EHV lines exist.

**Software Selection (DECISION GATE):**
- Steady-state / SC / Protection / Arc Flash / Harmonics: **ETAP**, **DIgSILENT PowerFactory**, **SKM PTW**, **PSS/E** (transmission/utility grid code).
- Electromagnetic Transients (Lightning, Switching, VFTO, TRV, Ferroresonance, Cable Sheath Transients): **EMTP-RV**, **ATP-EMTP**, **PSCAD/EMTDC**.
- Grounding & Soil Modeling / AC Interference: **CDEGS (SES)**, **ETAP Ground Grid**, **CYMGRD**.
- Thermal Cable Ampacity & Underground Crossing Analysis: **CYMCAP**, **ETAP Cable Thermal**, or auditable **Python IEC 60287** script.

---

## 2. Core Study Requirements, Methods & Audit Traps

### 2.1 Load Flow & Contingency (`N-1` / `N-1-1`)
- **Cases to Run:** Peak load / Max generation, Light load / Min generation (checks Ferranti overvoltage on long EHV lines/cables!), `N-1` (loss of largest transformer, busiest EHV line, or bus section), Maintenance + `N-1` (critical for **brownfield outage staging**!).
- **Acceptance Criteria (confirm Grid Code / SPLN):** Normal steady-state bus voltage typically `±5%` (or `+5% / -10%` on 150 kV PLN — verify Grid Code!), `N-1` emergency limits `±10%`, branch loading `≤ 100%` normal / within IEC 60076-7 cyclic overload limit during `N-1`.

### 2.2 Short-Circuit Study (IEC 60909-0 vs ANSI/IEEE C37.010 — **DECISION GATE**)
- **IEC 60909-0 Mandatory Checks:**
  - Voltage factor `c`: `c_max = 1.10` (maximum fault for equipment rating, ≥ 1 kV) and `c_min = 1.00` (minimum fault for relay sensitivity / Zone 1–3 pickup!).
  - Calculate: `Ik''` (initial symmetrical rms), `ip` (peak fault current using Method C equivalent frequency `fc = 20 Hz` at 50 Hz — most accurate for meshed EHV grids!), `Ib` (symmetrical breaking current at min opening time `t_min`, e.g., 40–60 ms), `Idc` (DC component at `t_min` → asymmetric breaking %DC!), and `Ith` (thermal equivalent current for `tk = 1 s` or `3 s` with `m` and `n` factors).
  - Run BOTH **3-phase bolted (`Ik3''`)** AND **Single-Line-to-Ground (`Ik1''`)** — near solidly earthed EHV autotransformers/GSUs (`Z0 < Z1`), **`Ik1''` frequently EXCEEDS `Ik3''`**! Checking only 3-phase faults is a classic fatal error.
- **Brownfield Rating Margin Audit:** Compare calculated `Ik''`, `ip`, `Ib`, `%DC`, and `Ith` against **BOTH new bay ratings AND existing brownfield busbar/CB ratings**! If adding a new GSU or EHV feeder pushes an existing 150 kV bus above its existing `31.5 kA` or `40 kA` switchgear rating, escalate immediately as a **DECISION GATE** (options: bus split, series current-limiting reactor, Is-limiter, or switchgear uprating/replacement).

### 2.3 Insulation Coordination, Switching Transients & VFTO (IEC 60071-1/-2/-4)
- **Slow-Front (Switching) Overvoltages (≥ 275–725 kV Range II):** Energization & high-speed 3-phase reclosing of long EHV lines/cables with trapped charge; determines SIWV, arrester energy absorption (`Wth`), and need for **Pre-Insertion Resistors (PIR)** or **Controlled Switching (POW)**.
- **Fast-Front (Lightning) Overvoltages:** Shielding failure & back-flashover (BFO) at overhead line entry towers; check separation distance between surge arrester and transformer/GIS entrance (`U_eq = U_pl + 2·S·L / v`, where `v ≈ 300 m/µs` in air, `≈ 150–180 m/µs` in cable, `≈ 280 m/µs` in GIS).
- **Very Fast-Front Overvoltages (VFTO — GIS ≥ 245–725 kV):** Disconnector restrikes in GIS generate 1–50 MHz travelling waves. Model GIS bus geometry, transformer entrance capacitance, and bushing stray capacitance in EMTP/PSCAD; verify peak VFTO against transformer BIL/chopped-wave capability and verify enclosure TEV bonding!
- **TRV (Transient Recovery Voltage):** Mandatory check for breakers near **GSUs, series reactors, or short-line faults (SLF L90/L75)** — high initial Rate of Rise of Recovery Voltage (`RRRV` in kV/µs) may exceed standard IEC 62271-100 envelopes and require surge capacitors!

### 2.4 Grounding & Soil Resistivity Study (IEEE 80 / IEC 61936-1)
- **Inputs:** Two-layer soil model (`ρ1, ρ2, h`) from Wenner 4-pin test (IEEE 81), maximum SLG fault current `3I0` with **Split Factor (`Sf`)** (computed from OPGW, incoming cable sheaths, and remote earth return paths — never blindly assume `Sf = 1.0` or `0.5` without justification!), decrement factor `Df`, fault clearing time `tf` (thermal) & `ts` (shock), surface crushed rock resistivity `ρs` and thickness `hs`.
- **Outputs Required:** Grid resistance `Rg`, Grid current `IG = Sf × Df × 3I0`, Maximum `EPR = IG × Rg`, Maximum Mesh/Touch voltage `Em` vs `Etouch50/70`, Maximum Step voltage `Es` vs `Estep50/70`, Transfer Potential assessment on fences/pipes/telecom, and Conductor thermal cross-section check.

### 2.5 Cable Sizing, Thermal Ampacity & Sheath Bonding (IEC 60287 / IEC 60949 / IEEE 575)
- **Three Simultaneous Constraints (ALL must pass):**
  1. **Continuous Ampacity (IEC 60287):** Account for ambient air/ground temperature (Indonesia typical: `40°C` air / `30°C` ground — confirm site!), burial depth, soil thermal resistivity (`1.0–1.5 K·m/W` — confirm thermal dry-out!), trefoil vs flat formation, mutual heating from adjacent circuits/existing brownfield cables, and solar radiation (if outdoor).
  2. **Voltage Drop:** Steady-state (typically ≤ 3–5% for LV/MV aux; ≤ 2% for DC tripping/control) and motor starting drop.
  3. **Short-Circuit Thermal Withstand (IEC 60949):** Verify BOTH **phase conductor** (`I_ad = k × A / √t`) AND **metallic screen/sheath** against maximum earth fault current `Ik1''` for backup clearing time! (HV XLPE screens are often undersized if only checked for 0.1 s instead of 0.5–1.0 s backup clearing!)
- **Standing Sheath Voltage (IEEE 575):** Keep normal induced sheath voltage below safety/jacket limit (typically **≤ 65 V to 100 V** for accessible/utility installations — confirm SPLN/IEC!) via cross-bonding or single-point bonding + SVL sizing.

### 2.6 Protection Coordination & CT Transient Saturation (IEEE 242 / IEC 60255 / IEEE C37.110)
- **Grading Margins:** Typically `0.25–0.30 s` between numerical relays (`0.35–0.40 s` if interfacing with legacy electromechanical brownfield relays!).
- **Distance Protection (`21`) Zones:** Typical starting basis (confirm utility philosophy — **DECISION GATE**): Zone 1 = `80%` of protected line (instantaneous, never overreach remote bus!), Zone 2 = `120%` of line (covering shortest adjacent line ≤ 50%, timer `0.3–0.4 s`), Zone 3 = `120%` of longest adjacent line (timer `0.8–1.2 s`, check load encroachment blinder!). Account for **zero-sequence mutual coupling (`Z0m`)** on parallel double-circuit EHV lines!
- **CT Saturation Check:** Calculate time-to-saturation `tsat` under maximum offset fault (`X/R` from SC study + remanence `Kr = 0.8` unless `TPY` core!). Verify `tsat` exceeds relay measurement window (typically ≥ 10–20 ms for differential/distance) or verify relay's built-in saturation detector stability via COMTRADE/EMTP replay.

### 2.7 Arc Flash Study (IEEE 1584-2018 / NFPA 70E)
- Mandatory for LV ACDB (400 V), MV Switchgear (6.6–33 kV), DC panels (where applicable per NFPA 70E Annex D), and auxiliary control panels.
- Report EVERY bus with: Voltage, Bolted Fault Current, Arcing Fault Current (both 100% and 85% variation per IEEE 1584-2018!), Protective Device & Exact Clearing Time (cap at 2 s ONLY with documented justification), Electrode Configuration (`VCB`, `VCBB`, `HCB`, `VOA`, `HOA`), Working Distance, Incident Energy (`cal/cm²`), Arc Flash Boundary (AFB), and PPE Category.
- **Mitigation Options (DECISION GATE if IE > 8 or 40 cal/cm²):** Maintenance Mode Switch (ARMS), Zone Selective Interlocking (ZSI), Optical Arc-Flash Relays (`< 10 ms` clearing), Differential Bus Protection, or Remote Racking.

---

## 3. Study Report Structure (Mandatory Audit Trail)

Every study deliverable follows this exact order (aligned with `technical-copywriting`):
1. **Executive Summary** (`Decision → Result → Margin → Condition/Limit`)
2. **Purpose, Scope & Exclusions**
3. **Governing Standards & Software Versions** (exact editions/versions)
4. **Inputs, Grid Data & Assumptions** (dated source + `[HOLD]` table for unverified values)
5. **Operating & Contingency Cases Matrix**
6. **Results & Rating Comparison Tables** (same bus, same units, margin %)
7. **Sensitivity & Brownfield Impact Analysis** (future year, N-1, outage stages)
8. **Conclusions, Mitigations & Next Design Gate Recommendations**
