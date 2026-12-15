# Module 06 — Brownfield Lifecycle, Live Tie-In, Cutover & Commissioning Engineering

Reference for `/substation-lead` and `substation-engineering`. Brownfield EHV/HV work is 3× harder than greenfield because the plant is **LIVE**, drawings are rarely accurate, and every outage window is measured in hours. This module governs forensic audit, tie-in hardware, hot-panel safety, outage staging, FAT/SAT, and energization.

---

## 1. Phase 0 — Brownfield Forensic Site Survey (Never Trust Existing "As-Builts")

Before freezing ANY brownfield design, conduct (or specify) a **Forensic Field Audit**:
1. **Primary Asset & Nameplate Audit:** Photograph every existing CB, DS, CT, VT, Transformer, GIS compartment nameplate, gas diagram, and SF6 pressure gauge. Verify **existing busbar rating (`Ir`, `Ik`, `tk`)** and **OEM vintage** (many 1980s–2000s GIS/AIS platforms are obsolete!).
2. **Existing GIS Extension Feasibility Check:**
   - Measure exact busbar centerline height, phase spacing, flange bolt-circle diameter (BCD), O-ring groove geometry, conductor plug-in tulip/pin dimensions, SF6 operating pressure, and floor flatness/elevation.
   - **DECISION GATE (GIS Extension Method):**
     - *Option A:* Same-OEM direct busbar extension (requires existing gas-buffered extension flange or planned bus outage).
     - *Option B:* Multi-vendor **GIS-to-GIS Transition/Adapter Module** (custom machined flange + gas barrier insulator separating OEM gas zones + bellows — requires mechanical/thermal/HV dielectric type-test justification).
     - *Option C:* **HV XLPE Cable or GIB Interconnection** (new GIS bay installed in separate room/annex connected via HV cables to an existing spare cable-feeder bay — zero mechanical GIS flange risk, minimal outage!).
3. **Secondary & Panel Forensic Audit:**
   - Open existing Busbar Protection (`87B`), Breaker Failure (`50BF`), Synchrocheck (`25`), DCDB, ACDB, ODF, and SCADA Gateway panels (with PTW & arc-flash PPE!).
   - Verify spare CT cores (visually trace terminal strips — NEVER assume a "spare" core on a drawing is truly unused!), existing 87B bay-unit capacity/firmware license, spare DC/AC MCB positions, actual battery load (clamp-meter measurement!), cable trench physical fill, and ODF free fiber ports + connector type/polish (`FC/SC/LC`, `APC/UPC`!).
4. **Underground Utilities Scan:** GPR (Ground Penetrating Radar) + cable locator + hand-dug trial pits before any excavation or piling (avoid cutting live HV cables, control ductbanks, or existing copper grounding grid!).

---

## 2. Live-Plant Tie-In & Outage Staging Engineering (**DECISION GATES**)

### 2.1 Primary Tie-In & Electrical Safety Clearances
- Map **Live Boundary Zones** on layout drawings (`Red = Live Energized`, `Amber = Outage Required`, `Green = Safe Construction Zone`).
- Enforce physical rigid barriers (fencing, insulated scaffolding guards, height-limit goalposts for cranes/excavators) maintaining IEC 61936-1 / OSHA / NFPA 70E **Minimum Approach Distances (MAD)** plus crane swing radius.
- **GIS Busbar Outage Strategy (DECISION GATE):**
  - On Double Busbar / 1.5 CB stations: Stage outages **Busbar 1 first** (load carried on Busbar 2), install extension module & gas-tight barrier, HV test new bay, re-energize Busbar 1 → then repeat for **Busbar 2**.
  - Check **adjacent gas compartment pressure reduction rule**: Many OEMs require lowering SF6 pressure in the adjacent live compartment (e.g., to minimum functional pressure or de-energizing adjacent zone) while bolting onto a barrier insulator — NEVER assume a barrier insulator is rated for full live working on one side without written OEM confirmation!

### 2.2 Hot-Panel Secondary Modifications (Preventing Nuisance Trips & Fatal CT Open-Circuits!)
Touching live `87B` busbar differential, `50BF`, or shared DC panels is the #1 cause of brownfield blackouts. Enforce these **Mandatory Controls**:
1. **CT Circuit Isolation:** Identify exact CT shorting links on field-verified drawings → physically verify zero current or install temporary verified shorting jumpers BEFORE lifting any wire → never lift a CT earthing link while energized!
2. **Trip Isolation:** Open dedicated **Trip Isolation Links / Test Switches** (`Link Open` verified with meter) for the bay under modification; apply physical red/yellow warning tags on adjacent live trip links and adjacent relay panels.
3. **Busbar Protection (`87B`) Cutover (DECISION GATE):**
   - *Option A:* Keep existing 87B in service in **Maintenance/Test Mode** (only if numerical distributed 87B supports bay-by-bay isolation without blocking other bays) + temporary backup overcurrent/Zone 2 acceleration.
   - *Option B:* Brief authorized 87B outage during low-load window with Grid Operator PTW and temporary high-speed backup protection enabled.
   - *Option C:* Parallel commissioning of new dual 87B before cutting over one bay per outage window.
4. **DC & Fiber Cutover:** Install new MCB on live DCDB ONLY if busbar is finger-safe (Form 3b/4b) with insulated tools and arc-flash PPE — otherwise stage via DC bus tie to alternate battery bank! On live ODFs, verify exact fiber ID with **Live Fiber Identifier (LFI)** before unplugging or splicing!

### 2.3 Staged Outage Sequence & Switching Sheet Architecture
Every brownfield cutover requires a **Step-by-Step Outage & Cutover Execution Plan**:
- **Pre-Outage Works (Cold/Green Zone):** Civil foundations, GIS/panel erection, trenching, new cable pulling, offline wiring, offline secondary injection, and standalone pre-commissioning — maximize work completed BEFORE outage clock starts!
- **Outage Window Breakdown (Hour-by-Hour):** Switching & Isolation (PTW, LOTO, Prove Dead, Apply Portable Earths) → Physical Primary & Secondary Tie-In → Pressure/HV/Loop Testing → Remove Earths → Protection In-Service Check → Energization & Phasing/Load-Direction Check.
- **Point-of-No-Return (PONR) & Rollback Plan:** Define the exact clock time inside every outage window where, if work falls behind schedule, the crew aborts and restores the existing system safely before the utility outage deadline!

---

## 3. Testing & Commissioning Framework (FAT → SAT → Pre-Comm → Energization)

### 3.1 Factory Acceptance Test (FAT — Witness & Hold Points)
- **Primary Equipment (GIS / CB / Tx / CT / VT / Cables):** Routine + Type Test certificate verification (IEC 62271 / 60076 / 61869 / 62067): HV Power Frequency Withstand, Partial Discharge (PD ≤ 2–5 pC for GIS/bushings/cables), Contact Resistance (`µΩ`), CB Timing/Travel (`O`, `C`, `O-C`, `C-O`, pole discrepancy), SF6 leakage rate, Transformer Turns Ratio (TTR), Winding Resistance, Vector Group, Induced Voltage + PD, DGA before & after HV test, Heat Run (if type test required).
- **Secondary / PAC / SAS Panels:** Complete **Integrated SAS + Protection FAT** with real IEDs, switches, HMI, Gateway, Merging Units, and simulated CB/DS test boxes; verify `SCD` file, GOOSE latency (`< 3 ms`), PRP failover (`0 ms` packet loss), PTP lock, tripping matrix, and SCADA point-to-point simulation.

### 3.2 Site Acceptance Test (SAT) & Pre-Commissioning
1. **GIS Site HV Test (IEC 62271-203 Clause 10 — DECISION GATE):**
   - Mandatory **AC High-Voltage Withstand Test (80% of factory PFWV for 1 min)** using Variable-Frequency Resonant Test Set (VFRTS) + **UHF Partial Discharge (PD) monitoring** on every newly assembled GIS bay & tie-in busbar section! (Never skip site HV AC test on ≥ 150–725 kV GIS — assembly dust/metal particles only show up under AC conditioning + UHF PD!)
   - **SF6 Gas Quality Checks:** Purity (`≥ 97–99%`), Dew Point / Moisture (`≤ -35°C to -40°C` at atm, or per IEC 60480), SO₂ decomposition products (`< 1 ppmv`), and sniff-test every bolted flange.
2. **Primary Equipment SAT:**
   - **Transformers:** Insulation Resistance (IR/PI), Winding Resistance (all taps), TTR (all taps), Capacitance & Tan-Delta (windings + bushings), SFRA (Sweep Frequency Response Analysis — mandatory baseline after transport!), Oil BDV/Moisture/DGA, Buchholz/PRD/WTI/OTI functional trip test, OLTC motor/AVR check.
   - **CBs / DS / ES:** Contact resistance (`µΩ`), CB opening/closing/pole-discrepancy timing (`ms`), minimum pickup coil voltage (`≤ 70%` trip / `≤ 85%` close), SF6 density alarm/lockout simulation, interlocking verification (hardwired + SAS).
   - **CTs & VTs:** Ratio, Polarity (flick test!), Magnetization/Knee-Point curve (`Ek`), Winding Resistance (`Rct`), Secondary Loop Burden, Insulation Resistance (`1000 V` Megger with earth link lifted → restore earth link afterward!).
   - **HV/EHV Cables:** Jacket DC withstand test (`10 kV DC` 1 min), AC Resonant HV test (`U0` soak or `1.7–2.0 U0` per IEC 60840/62067) + PD measurement, Cross-bonding phase-sequence & SVL check.
3. **Secondary, Fiber & Aux SAT:**
   - **Secondary Injection (Omicron CMC / Doble):** Verify every protection element (`87L/87T/87B/21/67/50BF/79/25`) against approved setting sheets + **End-to-End GPS-synchronized test** for `87L` and teleprotection (`POTT`/`DTT`)!
   - **Trip & Alarm Matrix Wet Loop Check:** Inject fault at relay → physically confirm CB Trip Coil 1 & 2 actuate CB, `86` lockout operates, `50BF` initiates, SOE timestamps in HMI and Remote SCADA (`P2B/UP2B`).
   - **Fiber Optic SAT:** 100% bi-directional **OTDR** traces + **LSPM** insertion loss measurements + optical receiver power check (confirm neither under-budget nor saturated!).
   - **Grounding & Aux SAT:** Fall-of-Potential earth resistance test (IEEE 81), continuity of all risers/GIS bonds, Battery Discharge Capacity Test (IEEE 450/1106), ATS/EDG blackout failover test, Fire deluge/clean-agent room integrity & trip interlock test.

### 3.3 Energization, On-Load Stability & Handover
- **Pre-Energization Safety Readiness Review (PSSR):** All Category-A punchlist items closed, all test jumpers/shorting links removed (verified against **Temporary Jumper Log**!), protection settings locked & checksummed, utility SLO/ULO permit signed.
- **First Energization & Phasing:** Energize bay at no-load (check VT phase sequence & voltage magnitudes), perform **Live Phasing Check** across open tie breaker / synchrocheck (`25`) before paralleling, then apply load!
- **On-Load Protection Stability Check (CRITICAL!):** Measure actual load current magnitude & **phase angles (vector diagram)** on every numerical relay (`87L`, `87T`, `87B`, `21`, `67`, `0.2S` tariff meters) under real load to prove **zero CT polarity inversion, zero phase swap, and near-zero differential spill current**!
- **Soak Test (24–72 hr typical)** → Final **As-Built Drawing Redline Markups** → Verified As-Built Dossier, Final `SCD/CID` + Relay Setting Files, SFRA/OTDR/Test Reports, Spare Parts & Special Tools Handover.
