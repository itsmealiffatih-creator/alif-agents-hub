# FAT, Pre-Commissioning, SAT & Energization Guide

---

## 1. Factory Acceptance Test (FAT) Essentials
- **Pre-FAT Readiness**: Approved IFC drawings, approved FAT Procedure & ITP, valid calibration certificates for all test gear, routine test reports complete.
- **Key Witness Checks**:
  - **HV Equipment (GIS / CB / Transformers)**: Routine dielectric withstand (power freq + PD `< 5–10 pC` for GIS!), contact resistance (μΩ), CB open/close/O-CO timing & coil currents, SF₆ leak & dew-point, transformer ratio/vector group/losses/impedance/oil DGA pre- & post-HV test.
  - **P&C / SAS Panels**: Visual & mechanical GA check, IP/gland/earth bar/door braid, ferrule/lug pull test, point-to-point continuity, `2 kV / 1 min` dielectric or `500/1000 V DC` IR test (with electronic cards/IEDs properly disconnected or per OEM limits!), secondary injection functional test of ALL protection functions, full interlocking & trip matrix simulation, IEC 61850 GOOSE & SCADA point-to-point against approved SCD & Signal List!
- **Punch List Classification**:
  - **Category A (Hold Shipment)**: Safety defect, missing certified test, functional failure, major non-compliance — MUST close before dispatch!
  - **Category B**: Minor deficiency allowed to ship with agreed site rectification plan before SAT.

---

## 2. Pre-Commissioning & SAT — Primary Equipment
1. **Visual, Torque & Earthing Verification**: Structural bolts torqued & witness-marked, clearances verified, safety signs, earthing bonds continuous to grid (`<= 0.1 Ω` local continuity check).
2. **Insulation Resistance (IR) & Polarization Index (PI)**: Transformers, motors, switchgear busbars, cables (typical PI `>= 2.0` for Class B/F/H insulation; temperature-corrected to 20°C/40°C!).
3. **HV Site Dielectric / Hi-Pot Tests**:
   - GIS on-site HV AC withstand test + UHF/acoustic PD measurement (IEC 62271-203 Annex C).
   - HV/EHV XLPE cables: **AC Resonant Withstand Test** (IEC 60840 / IEC 62067 — **NEVER DC Hi-Pot aged/new XLPE cables!**) + outer sheath DC 10 kV test + cross-bonding link box verification.
4. **Power Transformer SAT**: Winding resistance (all OLTC taps), TTR (turns ratio & vector group), magnetizing current, insulation power factor / tan δ (windings & bushings), SFRA fingerprint (compare vs FAT fingerprint!), Buchholz/PRD/OTI/WTI alarm & trip contacts, oil breakdown & DGA baseline prior to energization!
5. **Circuit Breaker SAT**: Contact resistance (μΩ), timing (open/close/pole discrepancy `<= 2–5 ms` per OEM), trip/close coil current signature & minimum pickup voltage (`70%` trip / `85%` close), spring charging time, SF₆ pressure alarm/lockout switches.
6. **Earthing Grid SAT**: Fall-of-potential / clamp-less earth resistance measurement (IEEE 81), continuity of all risers, step & touch voltage verification if specified.

---

## 3. Pre-Commissioning & SAT — Secondary Equipment (Detailed)
1. **Wiring & Insulation Check**: 100% point-to-point continuity against IFC wiring & interconnection diagrams; IR test (`500 V DC`, `>= 10–100 MΩ`) of external multi-core cables with IEDs isolated!
2. **CT Commissioning Tests (ALL Cores!)**:
   - Insulation resistance (primary-earth, secondary-earth, inter-winding).
   - Winding resistance ($R_{ct}$ at ambient, corrected to 75°C).
   - **Polarity (flick test or Omicron CT Analyzer)** — verify `P1-S1` direction!
   - **Ratio test** (all taps!) & **Magnetization / Knee-Point Curve ($V_k$ / $I_e$)** — compare against FAT & CT calc!
   - **Loop burden test** (measure actual secondary circuit impedance from CT marshalling terminal back through panel!).
   - Verify **single-point earthing** (lift earth link → confirm `> MΩ` to ground; reconnect link → confirm `< 0.1 Ω`!).
3. **VT / CVT Tests**: Ratio, polarity, IR, VT MCB auxiliary contact → Relay 60 VTFF alarm, open-delta damping resistor & $3V_0$ phasing, single-point earthing.
4. **Secondary Injection (Omicron CMC / Doble)**: Verify EVERY enabled protection element (`87L, 21, 87T, 87B, 50/51, 50N/51N, 64, 50BF, 27/59, 81, 25, 79, 67`) against approved Relay Setting Sheet — pickup, drop-off, timing accuracy, characteristic boundary, and directional angle!
5. **Primary Injection & Stability Tests (MANDATORY for Differential Zones!)**:
   - Inject primary current across **87B** and **87T / REF** zones to confirm:
     - **Through-fault (out-of-zone) STABILITY**: Differential current $I_{diff} \approx 0$ (confirms correct CT polarities, ratios, and vector group compensation!).
     - **In-zone SENSITIVITY**: Correct trip operation!
6. **Trip, Close, 74TCS & Interlock Functional Matrix**:
   - Physically trip CB via EVERY protection relay, lockout relay (86), Buchholz/PRD, and emergency trip push-button — verify TC1 & TC2 independently!
   - Test **74TCS** alarm with CB closed AND CB open (simulate open trip link / MCB off).
   - Verify **100% of bay & station interlocks** (attempt illegal DS/ES operations locally & via SCADA — confirm blocked!).
7. **GOOSE & SCADA End-to-End**: Test GOOSE publish/subscribe (incl. LAN A fail / LAN B fail PRP failover!), verify every DI, DO, AI, SOE timestamp (`1 ms`), and alarm priority on Local HMI AND Utility RCC!
8. **DC System SAT**: Battery capacity discharge test (IEEE 450/1106 — 100% or witness load bank), charger float/boost/current-limit/ripple test, DC earth fault monitor sensitivity, and failover between DC1/DC2.

---

## 4. Energization, Phasing, On-Load Checks & Soak Test
1. **Pre-Energization Readiness Audit**: Zero Cat-A punch items, all temporary test earths & CT shorting links REMOVED (verify CT shorting links open & normal, test blocks inserted!), protection settings locked & checksum recorded, LOTO cleared, written **Switching Program** approved by Utility/Grid Dispatcher.
2. **First Energization (No-Load)**: Energize busbars/transformers/cables step-by-step with instantaneous/sensitive commissioning trip enabled if required; check acoustic noise, oil/gas pressures, secondary VT voltages (phase-phase, phase-earth, open-delta $V_0 \approx 0$), and **live phasing check** across open tie/sync points BEFORE closing any parallel ring!
3. **On-Load Protection Stability & Directional Checks (CRITICAL!)**:
   - As soon as load flows (`>= 5–10%` rated load), read **live phasors (magnitudes & angles)** inside EVERY numerical relay (`87L, 21, 67/67N, 87T, 87B, 87G, meters`):
     - Confirm $I_a, I_b, I_c$ magnitudes & 120° phase sequence match actual power flow direction (`MW/MVAR` sign)!
     - Confirm differential current $I_{diff} \approx 0$ (ratio & vector group compensation verified under real load!).
     - Confirm **directional relay (67/21) forward/reverse indication** matches real load flow!
     - Confirm **synchrocheck (25)** voltage magnitude, frequency, and phase angle difference (`~0°`) before parallel closing!
4. **Soak Test (24–72 h)**: Monitor temperatures, IR thermography of clamps/bushings/terminations, transformer DGA post-energization (`24 h / 7 d`), alarms, and SCADA stability.
