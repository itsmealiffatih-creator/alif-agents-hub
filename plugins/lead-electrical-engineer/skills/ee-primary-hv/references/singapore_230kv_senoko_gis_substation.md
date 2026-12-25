# Singapore Codes & Senoko Power Station (CCP8/CCP9) — 230 kV GIS & Power Plant Substation Primary Design Reference

> Distilled from **Senoko Energy Pte Ltd** 230 kV GIS & Combined Cycle Power Plant EPC tender/design documents (`SNKCCP8-00-GE-REP-0003` Part C Tech Spec, `230 kV_GIS_MFS.pdf`, `Addendum #6`, `Addendum #9`, `Attachment E23`, Switch House D Key SLD `D049-00ACA10-E07-0001`, Switch House B Key SLD `AEA051051-230-0001`, and Terminal Point Drawing `TPD-15` `D049-00ACA10-E29-0005`).
> Always verify contract-specific amendments and SPPG/EMA Supplemental Agreement clauses in the L1–L5 Clarification Funnel.

---

## 1. Singapore Governing Codes, Precedence & Statutory Framework

- **Code Precedence & Conflict Rule (`Sec 2.3.1, 4.1`)**:
  1. **Latest Singapore statutory laws, rules & regulations** (always prevail when more stringent than international codes)
  2. **ISO & IEC Standards** (latest edition in effect at EPC Contract effective date)
  3. **Named Project / Utility Standards** (EMA Transmission Code, Metering Code, PSO System Operation Manual, Market Rules, SP PowerGrid specs)
  - Where Minimum Functional Specifications (MFS) conflict with codes/standards, the **more stringent requirement applies**.
- **Core Singapore Statutory Agencies & Mandates**:
  - **EMA / PSO / SPPG**: Generation Facility Registration (GRF), Transmission Code (incl. **Appendix H** AGC & **Appendix K** Cybersecurity), Metering Code, Grid Connection Agreement (GCA), **PE/LEW endorsement** on fault/insulation calcs & `CS1` energization submissions.
  - **MHA / CPS (with EMA) — Security-by-Design (SBD)** under the **Infrastructure Protection Act**: Mandatory `TVRA` (Threats, Vulnerability & Risk Assessment), `BEA` (Blast Effects Analysis), `SRS` (Structural Resiliency Study), and `SPP` (Security Protection Plan) — impacts GIS building hardening, K4 crash-rated fencing, workplace shelter, one-way vent valves, CCTV/card access.
  - **CSA (Cyber Security Act 2018)**: **Cybersecurity Code of Practice Rev 2 (CCoP)** for Critical Information Infrastructure (CII) + COI mandates.
  - **SCDF**: **Quantitative Risk Assessment (QRA)**, Fire Code (AHJ), structural steel fire-resistance coating, FM Global Data Sheets (most stringent of FM / NFPA / IBC / IFC / SCDF governs).
  - **BCA**: Building Control Act (Cap. 29) & BCR (4th Schedule Wind `BS CP3 Ch V Pt 2`), **Qualified Person (QP / PE) endorsement**, **BCA Green Mark Gold** (minimum for CCR buildings), Permit-to-Commence Work (`PTCW`), `SS CP4` (Foundations), `SS CP11` (Demolition), `SS CP65` (RC), `SS CP73` (Liquid-retaining RC).
  - **MOM**: **Design-for-Safety (DfS)** Guide 1–3, Factories Act / BOWEC.
  - **NEA / PUB / LTA / URA / MPA / JTC / CAAS / NParks / PowerGas**: EIA, PCS (Pollution Control Study), CEMS, NEA Energy Conservation Act (motor EMS), LTA Civil Design Criteria, PowerGas fuel gas tie-in coordination, **Licensed Electrical Worker (LEW)** & **Licensed Cable Detection Worker (LCDW)** before any excavation.
- **Plant Identification & Design Life (`Sec 2.3.3, 2.9.2, 2.9.3`)**:
  - **KKS** numbering system across all drawings, equipment, nameplates, manuals.
  - **SI units** (`ISO 31` / `ISO 1000`); **25-year** plant productive service life & OEM spare-parts support; **50-year** concrete structural life; major electrical equipment proven `>= 3 years` commercial operation and not EOL within `15 years` of final takeover.

---

## 2. Singapore Coastal Site & Climatic Design Basis (`Sec 2.4, 8.1.11`)

| Parameter | Value / Requirement | Engineering Note |
|---|---|---|
| **Location / Environment** | Coastal industrial Singapore (Senoko) | **Corrosive coastal marine atmosphere** — marine-grade outdoor materials & coatings mandatory |
| **Ambient Air Temperature** | Daily avg `~27.5–32°C`; Site design `19°C–42°C`; **Electrical Equipment Design Ambient: `50°C`** (`Sec 8.1.11`) | ⚠️ Switch House D Key SLD (`D049-00ACA10-E07-0001`) states **`40°C`** while Part C `Sec 8.1.11` specifies **`50°C`** — verify & lock in L3! |
| **Reference Site Conditions (RSC)** | `32°C`, `85% RH`, `1,013 mbar`, CW `30°C` | Used for performance guarantees & net output |
| **Relative Humidity & Rainfall** | `60%–100% RH` (`85%` avg); `2,413 mm/yr` rainfall (`> 50 mm/day` occurs `> 9×/yr`) | Anti-condensation heaters mandatory; buildings elevated above road level against flooding |
| **Continuous Site Rating Rule (`Sec 2.8`)** | Full continuous rating at max site ambient **without assistance from forced ventilation or A/C** | Even though MV/LV/DC/Control rooms are air-conditioned, equipment must survive A/C failure (`24 h @ 55°C` for I&C) |
| **Seismic & EMF** | Seismic resistance mandatory (non-seismic building systems prohibited; FM `FMDS0111` bracing); EMF limits per **`ENV 50166-1 / -2`** | — |

---

## 3. 230 kV Indoor GIS Substation Ratings & Hardware Spec (`230 kV_GIS_MFS`, `Key SLD`, `Sec 8.27`)

### 3.1 Switch House D — Reference 230 kV System Parameters (`D049-00ACA10-E07-0001`)

| Parameter | Symbol | Specified Value (230 kV GIS) |
|---|---|---|
| Nominal / Highest System Voltage | $U_n$ / $U_r$ | **`230 kV`** / **`245 kV rms`** |
| Rated Frequency | $f_r$ | **`50 Hz`** |
| System Neutral Earthing | — | **Solidly Earthed** |
| Rated Current — Main Busbar & CB Diameters | $I_r$ | **`4000 A`** (Main Bus B1/B2/B3/B4 + Bus Sectionalizers 1 & 2) |
| Rated Current — Feeder / Line / Trafo Bays | $I_r$ | **`2000 A`** (outgoing 230 kV SPPG feeders rated `500 MVA` each) |
| Short-Time Withstand Current & Duration | $I_k$ / $t_k$ | **`>= 63 kA rms`** for **`1 s`** (`230 kV_GIS_MFS` & Key SLD; confirm if `3 s` requested by SPPG!) |
| Peak Withstand Current | $i_p$ | **`157.5 kAp`** (`2.5 × 63 kA`) |
| Power Frequency Withstand Voltage | $U_d$ | **`460 kV rms`** (1 min) |
| Switching Impulse Withstand Voltage | SIWL | **`850 kVp`** |
| Lightning Impulse Withstand Voltage | $U_p$ (BIL) | **`1050 kVp`** |
| GIS Surge Arresters (minimum tentative) | $U_r$ / $I_n$ | **`198 kV, 20 kA`** ZnO GIS-type (`IEC 60099-4`) — final rating & quantity per **EMTP / Insulation Coordination Study** |

### 3.2 Topology & Bay Allocation Pattern (8-Diameter 1½-CB Switch House D)
- **Scheme**: **One-and-a-Half Circuit Breaker (1½-CB)** across **8 Diameters (`DIA-1` to `DIA-8`)** with **4 Main Busbar Sections (`B1, B2, B3, B4`)** linked by **2 Bus Sectionalizers (`CB B100-52` & `CB B200-52`, `4000 A, 63 kA`)** between DIA-4 and DIA-5.
- **Double Cable-Box Generator Bays**: Used where paired GT + ST GSUTs connect to one 1½-CB feeder node (e.g., CCP5 GT+ST, CCP7 GTG+STG, future CCP9 `600 MW`), each leg fitted with dedicated `2000 A` DS (`B3-689`/`B3-1289`), HSES (`B3-657`/`B3-1257`), and separate CT sets.
- **Evacuation & Auxiliary Mix**: 5× `500 MVA` 230 kV SPPG feeders (4 swung over from SH-C + 1 new), Shunt Reactors (`SR5`, `SR6`), Station Transformers (`STF-4` 24 MVA swung over + `STF-9` 50 MVA optional), interlink to existing 230 kV switchhouse, and 1 spare diameter (`DIA-8`).

### 3.3 Mandatory GIS Design & Hardware Clauses (`Sec 8.27.1–8.27.18`)
- **Standard**: `IEC 62271-203` (GIS), `IEC 62271-100` (CB), `IEC 62271-102` (DS/ES), `IEC 62271-209` (Cable Box), `IEC 60376` (SF₆ gas), `IEC 60099-4` (ZnO SA).
- **Enclosures**: **Aluminum alloy**, factory-welded only, internal-arc resistant (no burn-through), automatic pressure relief directed **away from walkways/catwalks**, thermal expansion & foundation-unevenness accommodation.
- **SF₆ Compartments, Density & Leakage**:
  - Independent separately monitored compartments so dielectric strength is unaffected when an adjacent compartment is at vacuum; each busbar section forms one common compartment; maintenance/repair/extension of one busbar possible with the other live.
  - **Rated SF₆ density**: `>= 15%` above the insulation-withstand test density; no liquefaction at min ambient; **auxiliary gas heating prohibited**.
  - **Maximum SF₆ leakage**: **`<= 1.0%/year`** per individual compartment AND **`<= 0.5%/year`** total GIS system.
  - **Desiccant filters**: Static filters sized to absorb moisture ingress for **`>= 25 years`**.
  - **Monitoring**: Temperature-compensated density relay (Stage 1 alarm, Stage 2 withstand-limit lockout) + manometer + high-pressure alarm per compartment, **removable while compartment is in service**; gauges readable from permanent platforms / ground level.
  - **Gas Handling Tools Supplied**: Evacuation/filling cart (DILO-type) + temporary storage cylinders + **SF₆ analyser capable of measuring `SOx`** + SF₆ leak detector stored in designated GIS building area.
- **Circuit Breakers (`8.27.9`)**: Dead-tank, single-pressure self-blast SF₆, spring or hydraulic mechanism, out-of-phase switching capable, **redundant trip coils**, operation counter, factory-assembled/tested unit.
- **Disconnectors & Earth Switches (`8.27.11`)**: 3-pole simultaneous motor-driven; electrical/mechanical drive uncoupling during manual operation; anti-gravity blade retention; seal-in motor travel; electrically independent aux contacts; **spring-operated High-Speed Fault-Making Earth Switches (HSES)** on every isolatable bus section & feeder; permanent platforms for padlocking & SF₆ reading.
- **UHF Partial Discharge Monitoring (`8.27.7`)**: Continuous real-time online PDM with **internal UHF couplers mounted inside hatch cover plates during factory manufacturing** covering complete GIS.
- **Surge Arresters (`8.27.14`)**: ZnO (`IEC 60099-4`) in GIS for transformer & cable feeders (and at OHL terminal towers if applicable), with **operation (surge) counter** and pressure relief system; backed by Insulation Coordination calculation.
- **Local Control & Backup (`8.27.1.1, 8.27.15`)**: Per-bay LCC with mimic/semaphore & Local/Remote selector (**local CB closing allowed ONLY when CB is isolated for maintenance!**); **Mosaic mimic board** in control room in addition to DCS; **hardwired open/close backup** if SCADA unavailable; dead-bus / dead-line closing strictly requires **manual operator acknowledgement**.

---

## 4. GIS-to-EHV Cable Terminal Point Demarcation (`TPD-15`, IEC 62271-209:2019 Fig. 4)

Direct scope-split standard from Senoko `D049-00ACA10-E29-0005` (`TPD-15` — GIS to 230 kV XLPE Cable terminated inside GIS building via cable basement):

### Table 1 — Overall Equipment Supply Scope
| Item | Equipment | GIS Supplier | EHV Cable Supplier |
|---|---|---:|---:|
| 01 | Gas Insulated Bus Duct (GIB) | ✓ | — |
| 02 | Surge Arrester (GIS) | ✓ | — |
| 03 | SF₆ Gas Insulated Enclosure | ✓ | — |
| 04 | Cable Head / Sealing End | — | ✓ |
| 05 | Cable Support Structure (in Cable Basement) | — | ✓ |
| 06 | 230 kV EHV XLPE Cable | — | ✓ |

### Table 2 — Cable Connection Interface Supply Scope (`IEC 62271-209:2019 Figure 4`)
| Detail-A Part | Component | GIS Supplier | EHV Cable Supplier |
|---|---|---:|---:|
| 01 | Main Circuit End Terminal | ✓ | — |
| 02 | Connection Interface (Plug-in Cone / Contact) | — | ✓ |
| 03 | Insulator (Epoxy Cone / Bushing) | — | ✓ |
| 04 | Cable Connection Enclosure | ✓ | — |
| 05 | Stud Bolts, Washers, Nuts | ✓ | — |
| 06 | Enclosure Flange | ✓ | — |
| 07 | Seal (O-Ring) | ✓ | — |
| 08 | Cable-Side Mounting Flange | — | ✓ |

### Table 3 — Installation (`O`) & Supervision (`X`) Matrix
| Activity | GIS Supplier | EHV Cable Supplier |
|---|---|---|
| Cable bushing fabrication | — | `O` (Execute) |
| GIS chamber fabrication | `O` (Execute) | — |
| Fitting adaptor metal with GIS base plate | `X` (Supervise) | `O` (Execute) |
| Vacuum works and SF₆ gas filling works | `O` (Execute) | `X` (Supervise) |
| Cable withstand voltage test | — | `O` (Execute) |
| Connecting cable & GIB connection interface | `X` (Supervise) | `O` (Execute) |
| Test bushing supply for electrical test | — | `O` (Execute) |
| Test bushing installation for electrical test | `X` (Supervise) | `O` (Execute) |

- **Additional 230 kV Cable & Duct Rules (`Sec 8.27.17`, `Addendum #6`)**:
  - GIS cable pothead must include a **removable link** and **test bushing interface** permitting separate HV tests of cable vs GIS.
  - External 230 kV cable runs between GSUTs and GIS installed in **uPVC (Type-B) concrete duct banks** with adequate pull pits; waterproof & fire-rated building penetrations; SVLs, earthing link boxes, sheath bonding, PD terminal box, and routine/FAT/SAT tests per **`IEC 62067`**.
  - GSUT-to-GIS cables sized for **`2 × 100%` capacity** at `0.85 PF` across all 230 kV grid voltage variations (`Addendum #6`).

---

## 5. Power Plant – Substation Primary Interface (`Sec 8.2–8.9`, `Addendum #6`)

### 5.1 Capability Hierarchy & Main Evacuation Chain
- Mandatory combined capability curve deliverable (`Sec 8.1.1`): **`Generator > Turbine (+>10%)`**, **`IPBD & GCB >= 110% Generator`**, **`GSUT > Turbine`** across all ambient & CW temperatures (`0.85 lag – 0.95 lead` PF, `SCR >= 0.5`).
- **Generator (`Sec 8.2`)**: 2-pole H₂-cooled synchronous machine, Class F insulation / Class B temp rise (`IEC 60034-1`), `130%` armature current `>= 1 min`, `125%` field voltage `>= 1 min`, `100%` output with 1 H₂ cooler section out, dual line+neutral CTs, online rotor flux shorted-turn & stator PD monitoring, static 6-pulse thyristor excitation (`>= 200%` ceiling `>= 10 s`, dual AVR `±0.5%`, PSS, UEL/OEL/V/Hz limiters).
- **GCB (`Sec 8.5`)**: `IEC/IEEE 62271-37-013`, phase-isolated SF₆, DC spring drive, `>= 110%` rated current, line & generator earth switches, SF₆ capacitors, weatherproof cover. **Primary synchronization via GCB**; **secondary synchronization via 230 kV GIS CB** (both tested at commissioning).
- **IPBD (`Sec 8.6`)**: `IEEE C37.23`, all-welded continuous aluminum enclosure, `IP55` outdoor, self-cooled, warm dry low-pressure internal air w/ desiccant filters & automatic condensate drain, removable links, `>= 110%` rated current.

### 5.2 Power Transformers (`Sec 8.9`, `IEC 60076`)
| Transformer | Voltage / Vector / Earthing | Cooling & Tap Changer | Key Senoko / Singapore Requirements |
|---|---|---|---|
| **GSUT** (`8.9.2`) | `*kV / 230 kV`, HV Star (NGR or solid — verify SPPG!), LV Delta | ONAN/ONAF/ODAF (ONAN pref.), **HV Vacuum OLTC** (separate conservator) | Outdoor only, Cu windings, **no bell-type tank**, PCB `< 1 ppm`, `2 s` external SC withstand, `1.4× 5 s` load rejection (if no GCB), full output w/ 1 fan + 1 pump out, online **DGA + PD + bushing + temp**, permanent rails, oil sump = GSUT + conservator + firefighting water, **special `130% V @ 60 Hz for 3 h` test**, SFRA, `IEC 60422` oil (`O₂ < 2000 ppm`, DBDS, DDF @ 90°C) |
| **Unit Tx (UT)** (`8.9.3`) | `Gen V / 6.6 kV`, Delta/Star, 6.6 kV **NGR earthed** | ONAN/ONAF, HV OLTC | Outdoor; sized for unit start-up + running loads of other unit + common loads; IPB on HV side |
| **Station Tx (ST)** (`8.9.4`) | `230 kV / 6.6 kV`, Star/Star *(verify 3rd winding/vector!)*, 6.6 kV **NGR earthed** | ONAN/ONAF, HV OLTC | Outdoor; 230 kV cable from GIS; carries existing migrated plant loads (`Doc E.21`) + start-up + common |
| **UAT / SAT** (`8.9.5–6`) | `6.6 kV / 0.433 kV` (`415 V`), Delta/Star, **Solidly earthed** | **Dry Cast-Resin (AN)**, HV NLTC `±2×2.5%` | **Indoor only** inside AC switchroom, `>= IP31`, doors **key-interlocked with 6.6 kV SWGR**, cap `<= 2.5 MVA` (or existing plant max); `87T` & `64REF` threshold `> 2.5 MVA` *(flag 8.9.5 vs 8.9.6 wording conflict!)* |

### 5.3 GSUT Inrush Mitigation — Point-on-Wave (POW) vs Generator/AVR Soft-Start (`Sec 8.1.14.4, 8.27, MFS, Addendum #6`)
- **New 230 kV GIS (Switch House D)**: **Point-on-Wave (POW) controlled switching** mandatory on all transformer circuits (`GSUT`, `ST`), verified via **EMT simulation with nonlinear GSUT saturation curve** and tested per **CIGRE controlled switching recommendations** so 230 kV grid voltage dip complies with EMA Transmission Code (`<= 3%` non-step).
- **Brownfield Legacy GIS Lacking POW (e.g., Year-2000 Hitachi Switch House B — `Addendum #6`)**: When existing GIS CBs cannot support POW switching, implement **controlled zero-to-rated Generator/AVR Soft-Start Dead-Bus Energization**:
  - Generator runs in isolated mode; AVR executes an **automatic adjustable ramp from `0 V` to rated voltage** energizing the GSUT + dead 230 kV bus/cable without magnetizing inrush, then seamlessly transfers to normal voltage regulation and synchronizes via the **230 kV SH-B CB**!
  - **Critical Protection Coordination Check**: Prove zero maloperation during zero-to-rated voltage ramp across **`87G`, `87GT`, `24` (V/Hz / overexcitation), `40` (loss of excitation), `32` (reverse power), and earth-fault protections**.

### 5.4 Black Start & Emergency Diesel Generator (`Sec 2.6, 8.3`)
- **`n+1`** redundancy, `15%` margin over steady + largest motor start, `IEC 60034 / ISO 8528 / ISO 3046`, Class F/B, dedicated starting battery for **`3 consecutive starts`**, **elevated gravity-feed fuel tank above engine** (below-engine tank prohibited).
- Connected to **6.6 kV MV switchboards** AND **essential LV board**; includes **automatic transfer & switching scheme to black-start existing CCP7 up to FSNL** + dead-grid GIS HVCB re-energization procedure checking **maximum cable charging MVAR** of outgoing 230 kV first-leg feeders!

---

## 6. Earthing, Lightning & Cathodic Protection (`Sec 8.1.4, 8.21, 8.26, 11.3.33`)

- **Earthing Grid**: Comply with **`IEEE 80`**, **`SS 551`**, and **`IEC 60364`**; soil resistivity via **`IEEE 81` 4-point method**; bare Cu underground grid tied to EHV substation earth mat via dedicated interconnectors without relying on fortuitous structural steelwork; **3D step, touch & absolute voltage contours** required.
- **Acceptance Criteria**:
  - Potential difference between two simultaneously accessible earthed items: **`<= 55 V`**.
  - Equipment earthing continuity resistance: **`<= 1 Ω`**; Lightning Protection System (LPS) resistance to earth: **`<= 10 Ω`**; individual earth electrodes tested prior to grid connection; final **"step and touch" induced fault current test** required!
  - **Motors `> 1.5 kW`**: Mandatory **two earth connections** (circuit PE + supplementary frame-to-grid bond).
  - **Clean Earth (I&C)**: Dedicated system per **`IEEE 1050`**, connected to main earth grid via **two insulated cables** with a **labelled removable test link**; galvanic isolation between different plant areas.
- **Lightning Protection & Early Warning**:
  - Direct shielding of 230 kV yard per **`IEEE 998`** *(spec typo says "IEEE 988")* & building LPS per **`IEC 62305`** (active attraction/ESE or dissipation array permitted per spec — confirm IEC 62305 compliance with Client/Authority!).
  - **Automatic Lightning Risk Alert System**: Monitors cloud & cloud-to-ground strikes within customizable radius; drives site-wide **audio sirens/beacons** (guard house, CCR, turbine hall) integrated with **PA & DCS**.
- **Cathodic Protection (`Sec 8.26`)**: Per `BS EN 12473 / 12954 / 13636 / 14505`; mandatory site corrosion survey (soil resistivity, chemical pH/chlorides/sulphates/redox, anaerobic SRB bacteria, DC stray currents); galvanic Mg anodes for buried piping/tanks + ICCP option for seawater intake; **discharge gaps across isolating flanges**; earth conductors running parallel to CP-protected underground pipes shall be **green-yellow PVC insulated**.

---

## 7. 230 kV GIS Building, Civil, Fire & Building Services (`Sec 8.32, 10.2–10.11`)

- **GIS Hall & Room Environment**: Positive air pressure in GIS hall (dust exclusion); air-conditioned Control, Relay, Metering, MV/LV/DC Switchgear rooms; EOT crane for GIS erection/maintenance; permanent maintenance platforms & stairs (ladders unacceptable for routine O&M); buildings elevated **above road level** to prevent rainwater flooding; **BCA Green Mark Gold** minimum for CCR buildings.
- **Structural & Geotechnical Criteria (`Sec 10.3, 10.7`)**:
  - **Minimum Live Loads**: Control Room **`5 kPa`** | Switchgear Room **`5 kPa`** | Raised Operating Floor **`7.5 kPa`** | Ground Floor **`12 kPa`**.
  - **Allowable Piled Settlement**: GIS / Switchhouse / Control / Transformer foundations **`<= 15 mm` total / `<= 10 mm` differential** (GT/ST/HRSG: `8 mm / 5 mm`).
  - **Codes**: `SS CP4` (Foundations), `SS CP65` (RC), `SS CP73` (Water-retaining RC), `BS 5950` (Steelwork), `LTA` road loads; indoor equipment pads raised **`>= 150 mm`** above floor slab; underground cable pits/basements completely waterproofed (**waterstops + external continuous membrane**) with **permanent sump pumps** & rodent seals; **QP/PE calculations submitted `>= 8 weeks` before site work**.
- **Room Finishes & Personnel Safety (`Sec 10.8, 10.10`)**:
  - **Battery Rooms**: **Acid-resistant epoxy paint/tiles** on floor & walls up to **`2100 mm`**, suspended fibre-cement ceiling, forced fresh-air ventilation, **H₂ detection**, and potable-water **emergency eye-wash/shower** (`10.10.2`).
  - **Control / Electronic Rooms**: **Anti-static vinyl tiles on heavy-duty raised floor**, acoustic mineral fibre ceiling.
  - **Switchgear Rooms**: Epoxy or heavy-duty anti-static raised floor.
  - **Doors**: **Panic escape push-bars mandatory** on ALL building doors (**door handles/knobs prohibited**); electrically operated sectional vehicular/equipment doors.
  - **SBD Hardening**: **K4 crash-rated perimeter fence** with hoarding + existing **FIDS** integration, one-way mechanical vent valves in enclosed areas, SBD workplace shelter, safety lifelines on roofs `> 3 m`.
- **Fire Protection (`Sec 10.9, 10.11.5`)**:
  - Most stringent of **FM Global Data Sheets**, **NFPA 850**, **IBC/IFC**, and **SCDF Fire Code**; **all firefighting/detection equipment must be FM-approved**; overhead equipment seismically braced per **`FMDS0111`**.
  - **CRITICAL CABLE COATING RULE (`10.9.4`)**: All power & control cables (plus trays, ladders & supports) in floors, escape routes, vertical shafts, raised floors, suspended ceilings, or covered/accessible trenches **not protected by a fixed extinguishing system** MUST be coated with an **FM-approved fire-retardant coating**!
  - **Structural steel**: SCDF-compliant fire-resistance coating applied by specialist applicator.
  - **Oil Transformers**: Reinforced concrete blast/fire walls + automatic deluge/water spray + oil bund/sump sized for full oil + conservator + firewater.
