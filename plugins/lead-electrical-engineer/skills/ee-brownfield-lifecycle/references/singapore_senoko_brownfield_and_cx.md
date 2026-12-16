# Singapore 230 kV GIS Brownfield Tie-In, Feeder Swing-Over, Statutory Permitting & FAT/SAT Reference (Senoko CCP8/CCP9)

> Distilled from **Senoko Energy Pte Ltd** brownfield 230 kV GIS tie-in & swing-over packages (`Addendum #6`, `230kV Feeder Transfer work.pdf`, `Addendum #9`, `Attachment E23`, and `SNKCCP8-00-GE-REP-0003` Sections 4, 10, 11, 12 & Appendices C2–C3).
> Use alongside [lifecycle_greenfield_brownfield.md](./lifecycle_greenfield_brownfield.md) and [singapore_gis_epc_mdr_and_cx_checklist.md](../resources/singapore_gis_epc_mdr_and_cx_checklist.md).

---

## 1. Brownfield Pattern A — New Power Plant Connection to Legacy 230 kV GIS (`Addendum #6`: CCP8 → Year-2000 Hitachi SH-B Dia #5)

When evacuating a new generation unit through an **existing, aged 230 kV GIS diameter** (e.g., 25+ year old Hitachi Switch House B Diameter #5 with double cable-box):
1. **Mandatory GIS OEM Supervision & Healthiness Audit**:
   - Execute ALL GIS modifications/upgrades in consultation with and **under supervision of the original GIS OEM**; use **OEM-approved cable sealing ends, adaptors, and methods only** (if latest `IEC 62271-209` sealing end does not fit legacy flange, procure OEM-approved adaptor).
   - Never assume legacy switchgear suitability — perform full diagnostic healthiness tests (timing, contact resistance, SF₆ quality/leakage, CT/VT ratio/knee-point/burden) and replace/upgrade CTs, VTs, CBs, or bay modules as needed to meet latest **EMA Transmission & Metering Codes** (`Class 0.2S` CT / `Class 0.2` VT).
2. **Legacy GIS Lacking Point-on-Wave (POW) — Soft-Start Energization Workaround**:
   - Where legacy GIS CBs cannot perform POW controlled switching, design the generator/AVR/excitation system for **controlled zero-to-rated dead-bus soft-start energization** of the GSUT + 230 kV cables (`Addendum #6 Cl. 2f–h`), verifying stability of `87G / 87GT / 24 (V/Hz) / 40 / 32 / 51G` during the ramp, plus **dual synchronization testing** (GCB primary + 230 kV legacy SH-B CB secondary).
3. **Hybrid Legacy + New Control & Dedicated Auxiliaries**:
   - **Retain existing bay mimic panels** in the legacy control room while adding **GIS-side SCADA control** AND **new plant CCR DCS control** with unambiguous **control-location selector logic**.
   - Install **dedicated Interface / Marshalling Panels** on BOTH legacy GIS side and new plant side; include ALL modifications inside existing **Busbar Protection (`87B`)** and **Online PDM** panels.
   - Provide **dedicated new ACDB, DCDB, Battery, Battery Charger & UPS** for the upgraded legacy diameter — do NOT overload aged existing station batteries!
4. **Brownfield Civil, Cable Cellar & Underground Utility Constraints (`Addendum #6`, `Sec 10.5–10.6`)**:
   - Survey & verify whether existing cable cellar penetrations can be reused; seal & waterproof all new/reused penetrations; design maintenance-free lifetime cable termination structures.
   - **Mandatory Singapore Pre-Excavation Statutory Checks**: Engage **Licensed Electrical Worker (LEW)** AND **Licensed Cable Detection Worker (LCDW)** before earthworks (`Sec 10.5.3, 10.6.2`); treat any uncovered cable/pipe as live (`4.4.1`).
   - **Existing Underground Corridor Protection Example (2.65 m GRP CW Pipe, `Sec 10.5.1`)**: Max road crossing surcharge `33 kPa` / axle `100 kN`, non-road surcharge `<= 5 kPa`, lateral structure clearance `>= 5 m`, vertical overhang clearance `>= 6 m`; protect adjacent live switchhouse/control buildings from piling/demolition vibration (`10.3.6.2`); engage Owner's **existing FIDS contractor** for any perimeter Fence Intruder Detection System work (`10.5.1`).

---

## 2. Brownfield Pattern B — Live-Plant 230 kV Feeder Swing-Over (`230kV Feeder Transfer work.pdf`: SH-C → SH-D)

When transferring live 230 kV generator (`CCP5/6/7 GT & ST`), station transformer (`STF-4`), and SPPG outgoing feeders from an **existing operating switchhouse (SH-C)** to a **new 230 kV GIS switchhouse (SH-D)**:
1. **Minimize Outage via Pre-Shutdown Readiness**:
   - Supply, install, terminate (new end), test, and pre-commission ALL new 230 kV power cables, control/FO cables, earthing, cleats, fire barriers & trays **BEFORE existing feeder shutdown** so outage time is strictly limited to final cutover, end-to-end checks & energization.
2. **Mandatory Feeder-Wise Outage & Rollback Dossier**:
   - Prepare per-feeder **Outage Plan, Isolation/LOTO Plan, Switching Program, Swing-Over Sequence, Cold/Hot Commissioning Plan, Energization Plan, and Rollback Plan** fitted inside agreed outage windows; maintain a **Consolidated Interface Register** across Plant Ops, LEW, SPPG, GIS OEM, cable OEM & protection OEM.
3. **Zero-Compromise Safety & Functional Parity**:
   - **CRITICAL HAZARD — PREVENT UNSAFE PARALLELING BETWEEN SWITCH HOUSES C & D**: Verify hardwired & software fail-safe interlocks, CT/VT isolation/shorting, and protection zone boundaries across both switchhouses throughout every intermediate transfer state!
   - Preserve 100% of original plant operating concept: HVCB synchronizing, plant ↔ GIS trip/intertrip, interlocks, metering, DFR/HRR, GPS time-sync, SOE, and DCS/SCADA/RTU signals.
   - **Mandatory End-to-End Verification Before Energization**: Cable & GIS HV tests, CB timing, CT/VT injection, relay tests, end-to-end trip & intertrip tests, point-to-point SCADA checks, **phasing, voltage/frequency/phase-angle & synchrocheck verification**, and closure of all critical punch items.
   - **Singapore Statutory Gate**: Engage **LEW** for all authority submissions (**`CS1`** etc.) to **PSO & SPPG**, and lock SPPG feeder transfer outage windows into the master EPC schedule!
   - Safely remove, isolate, or make safe all redundant cables/equipment per approved design and close handover dossier.

---

## 3. Singapore LNTP, Permitting, Submittal & Grid-Code Timeline Gates (`Appendix C2–C3`, `Sec 4.7, 10.2`)

- **Indicative EPC Schedule**: Up to **9 months LNTP** (pre-engineering + statutory permitting) supporting **33–36 months NTP-to-PAC**.
- **Mandatory Statutory & Engineering Gate Timeline**:

| Gate / Deliverable | Governing Agency / Spec Clause | Required Timing |
|---|---|---|
| **LNTP Concept Design & DfS Guide 1** | MOM Design-for-Safety (`App C2`) | During LNTP Pre-Engineering |
| **SBD Consultations (`TVRA, BEA, SRS, SPP`)** | MHA/CPS + EMA (`App C2`, `4.7.3(6)`) | Initiate in LNTP; submit within **3 months** of EPC Award |
| **QRA & PCS / EIA Studies** | SCDF (QRA) / NEA (PCS, EIA) (`App C2`, `4.7.3(5)`) | Coarse at bid; detailed QRA within **3 months** of Award |
| **Transmission Grid Protection Spec Approval** | **EMA + SPPG + Company** (`4.7.3`) | **PRIOR to incorporation into plant design!** |
| **Building Permits / QP(PE) Civil Calcs** | BCA / URA / PUB / SCDF / CAAS (`4.7.4`, `10.2`) | Within **4 months** of closing; QP calcs **`>= 8 weeks`** before site work; all material consents **`>= 30 days`** before construction |
| **MATLAB / PSS®E Dynamic & Freq Response Models** | **PSO** (`4.7.3(9)`, `8.1.3`, `8.1.13`) | **`12 months` before start of Hot Commissioning!** |
| **Performance Test Procedures** | Company (`11.5.3` / `11.1`) | Within **12 months** of Commencement / **180 days** pre-test |
| **O&M Manuals** | Company (`4.8` vs `4.7.4(15)`) | **`>= 6 months`** prior to COD (`4.8`) *(note `4.7.4(15)` says 120 d)* |
| **PE-Endorsed Protection Setting Report** | Company / SPPG (`8.27.18`, `11.3.25`) | **`>= 3 months`** prior to T&C / commissioning |
| **Electrical Site ITPs** | Company (`11.3.18`) | **`>= 6 weeks`** prior to scheduled site tests |
| **FAT Inspection Notice** | Company (`12.5.2` / `12.7.3.1`) | **`>= 30 working days`** (or `>= 1 month`) prior |
| **Pre-Op / Functional Test Procedures** | Company (`11.1` / `4.7.4(14)`) | **`30–60 days`** prior to test *(reconcile `11.1` vs `4.7.4(14)`!)* |
| **EMA New Gen Capacity RFP Data** | EMA (`App C3`) | Tables `6a, 6b, 7a, 7b` (start-up times, FCO time/load, min gas trip pressure, simple-cycle 4 h flexibility, max MW @ 32°C, BBTUD, un-connected bus SC kA, efficiency) |

- **Document Control & Review Workflow (`Sec 4.7, 13.4.5`)**:
  - **Review Categories**: `Cat I` Reviewed (proceed to manufacture) | `Cat II` Reviewed as Noted (proceed w/ comments + resubmit) | `Cat III` Returned for Correction (HOLD) | `Cat IV` For Information. Review cycle: `15 calendar days` (`4.7.5`) / `3 weeks` (`13.4.3.3`).
  - **Format**: 3D CAD, ISO A0–A4, **no abbreviations in titles**, Company Drawing Info Box at bottom-right, native editable + searchable PDF + DMS; As-Built = `1 electronic (USB) + 3 hard copies`; O&M Manuals = `4 hard + 4 electronic (USB)` (no generic/scanned copies!); formal **IDC (Inter-Discipline Check)** required.

---

## 4. Quality Assurance, Factory Acceptance Tests (FAT) & Site Acceptance Tests (SAT) (`Sec 11 & 12`)

### 4.1 QA & Accredited Type Testing (`Sec 12.1–12.8`)
- **`ISO 9001`**, dedicated full-time **Quality Manager** (no other duties), Criticality `I–IV` ITPs, vendor shortlist capped at `2–3` in EPC (max `5` at bid) with **Singapore regional after-sales support**.
- **Type Test Laboratory Accreditation (`12.8.1.2`)**: Must be tested at an internationally recognized independent lab (**`KEMA, CESI, IPH, PEHLA, STL`**) OR at OEM lab **witnessed & certified by an independent lab like KEMA** — otherwise Company can mandate repeat type tests at Contractor's cost!

### 4.2 Mandatory Electrical FAT Highlights (`Sec 12.8.2`)
- **230 kV GIS Routine FAT (13 mandatory tests, `12.8.2.6`)**: Main PF withstand, **Partial Discharge**, aux dielectric, mechanical endurance, CB speed/timing, operating mechanism, main-circuit resistance, gas tightness, wiring check, visual/mechanical check, **integrated FAT with `>= 1` Local Control Cubicle (LCC)**, **no-load arc-contact chattering time measurement**, and **GIS enclosure overpressure test at `2.0 ×` normal pressure**!
- **GSUT / UT / ST Factory Tests (24 items, `8.9.1`, `12.8.2.4`)**: Full `IEC 60076` routine + witnessed Temperature Rise + LI/SI + zero-sequence impedance + **Special 3-hour excitation test at `130% V @ 60 Hz`** + FRA + tank vibration (`>= 6 points`) + oil analysis before & after every HV test + vacuum/positive pressure + OLTC at rated voltage + bushing/CT certificates.
- **Generator (`12.8.2.1`)**: `1.2 pu` hot overspeed (`2 min`), RSO, `IEC 60894`, `IEC 60034-4` OCC/SCC/SCR/$X_d$, stator HV w/ rotor in place, rotor HV at standstill & rated speed, rotor AC impedance, stator tan-delta/capacitance.
- **GCB (`12.8.2.3`)**: `IEEE C37.013` with generator-appropriate `X/R` ratio.
- **CTs & VTs (`12.8.2.7–8`)**: 6 routine tests each (polarity, PF withstand, CT inter-turn & magnetization curve, VT **partial discharge** & inter-section withstand).
- **Relays & P&C Panels (`12.8.2.9`)**: Relay `2 kV 50 Hz 1 min` (`IEC 60255-5 / EN 60255-27`), numerical disturbance (`IEC 60255-26 / EN 60255-22-1`), full 7-point panel FAT (secondary injection, scheme/logic, functional trips, comms, DFR/SOE, IR).

### 4.3 Mandatory Electrical Site T&C & Functional Acceptance Gates (`Sec 11.3–11.6`)
- **GIS SAT (`11.3.22`)**: CB/DS/ES timing, main resistance, interlocking, alarms, **AC HV withstand test**, per-bay gas leakage, **SF₆ dew point (atm & rated pressure), SF₆ % volume, and `SO₂` / `HF` decomposition gas test**.
- **Transformer SAT (`11.3.23`)**: **`IEC 60422` oil test suite** prior to energization (BDV, water, acidity, DDF & resistivity `@ 90°C`, corrosive sulphur, **DBDS**, IFT, PCB, particle count, **`O₂ < 2000 ppm`**) + DGA + turns ratio/LV charging current + winding R + IR + **SFRA baseline** + OLTC + winding/bushing `C & tan δ`.
- **Cables (`11.3.28`)**: HV/MV HV withstand; LV power & DC power **`1000 V` IR**; multicore **`500 V` IR**; insulated single-core sheath/armour-to-earth **`1000 V` IR**.
- **Pre-Sync & Protection SAT (`11.3.18.1, 11.3.25`)**: Primary injection **differential stability check**, inter-trip proving, phasing, secondary injection, on-load directional/metering checks (commissioning not complete until energized on load & signed off!).
- **Earthing, LPS & LV Installation (`11.3.33–34`)**: Equipment earth **`<= 1 Ω`**, LPS **`<= 10 Ω`**, **`BS 7671` Part 7** tests + **Appendix 6 Electrical Installation Certificate**.
- **Plant Grid-Code & Reliability Tests (`11.3.5–17, 11.5–11.6`)**: `>= 24 h` generator site heat run, full load rejection & island-mode transition, resynchronization to GIS, AVR/PSS/UEL/VAr sharing, `ASME PTC 46` & **Connection Agreement Performance Test** (corrected to **10-year Singapore min monthly dry-bulb & `PF = 1.0`** at GIS delivery point), and **30-day Reliability Test (`3 × 10-day` uninterrupted blocks; `> ±1%` output deviation or failover to redundant aux resets the 10-day block!)**.
- **Mandatory Handover Test Instruments (`Sec 8.1.1`)**: 3-ph secondary relay test kit, HV IR tester, oil BDV tester, milli-ohmmeter, scopemeter, power analyzer (to 53rd harmonic) & phase sequence meter, multimeter, AC/DC clamp meter (`1 mA–1000 A`), thermal imager, OEM relay/battery test SW/HW.

---

## 5. Senoko / Singapore ITT Specification Conflicts Checklist (Raise Early TQs!)

When reviewing Singapore CCPP + 230 kV GIS ITT documents, proactively check and raise Technical Queries (TQs) on these recurring internal spec contradictions:
1. **Ambient Design Temperature**: `40°C` on Switch House D Key SLD (`D049-00ACA10-E07-0001`) vs **`50°C`** in Part C `Sec 8.1.11` (and `42°C` site max in `Sec 2.4.4`).
2. **415 V LV Switchgear SC Duration**: `3 s` in `Sec 2.8.1` table vs **`1 s`** in `Sec 2.8.1` Item 3.
3. **230 kV GIS SC Duration**: `1 s` (`63 kA`) in MFS / Key SLD / `Sec 2.8.1` vs `3 s` often required by SPPG on transmission substations — verify SPPG GCA!
4. **GIS Battery Autonomy & Charger Count**: `24 h` (`2×100%` batteries + `3×100%` chargers) in `230 kV_GIS_MFS` & `Sec 8.32` vs `4 h` aux / `10 h` control (`2×100%` chargers) in `Sec 8.16–8.17`.
5. **UPS Segregation**: Separate UPS for 230 kV GIS (`Sec 8.1.8`) vs `"common UPS system for plant and GIS"` (`Sec 8.19`).
6. **GSUT Neutral Earthing & ST Vector Group**: `230 kV` solidly earthed (`2.8.1`) vs GSUT HV star suitable for NGR (`2.8.3.11, 8.9.2`); Station Tx listed as `Star/Star` (`8.9.4`) without specifying delta tertiary!
7. **MV Motor Cutoff & UAT/SAT `87T`/`64REF`**: `> 200 kW` (`8.7`) vs `>= 200 kW` (`8.20`); UAT `87T`/`64REF` `"up to and 2.5 MVA"` (`8.9.5`) vs SAT `"in excess of 2.5 MVA"` (`8.9.6`).
8. **Instrumentation Cable Min Size**: `0.75 mm²` (`Sec 8.22.4`) vs `1.5 mm²` (`Sec 9.17.10`).
9. **Document & Test Submittal Lead Times**: Review cycle `15 calendar days` (`4.7.5`) vs `3 weeks` (`13.4.3.3`); test procedures `30 / 60 / 180 days` (`11.1` vs `4.7.4(14)`); O&M manuals `120 days` (`4.7.4(15)`) vs `6 months` (`4.8`).
10. **Standard Reference Typos in ITT**: `IEEE 419` (`8.8`, meant `IEEE 519`), `IEEE 988` (`8.21`, meant `IEEE 998`), and CFCT wording in `2.8.3.12` (`CFCT` must *exceed* protection clearing time, not be less than it!).
