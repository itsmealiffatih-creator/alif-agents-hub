# Singapore Codes & Senoko 230 kV GIS / CCPP — Secondary P&C, CT/VT Benchmarks, Metering, HRR, AGC, CSA Cybersecurity & Aux Systems Reference

> Distilled from **Senoko Energy Pte Ltd** 230 kV GIS & CCP8/CCP9 EPC documents (`SNKCCP8-00-GE-REP-0003` Sec 2.3/2.8/3.5/3.6/8/9, `230 kV_GIS_MFS.pdf`, `Addendum #6`, `Attachment.01_SH-B Old GIS Key SLD.pdf`).
> Always verify relay firmware, exact SPPG protection schedule, and DC system nominal voltage (`220 V DC` vs `110 V DC`) in L2–L5.

---

## 1. 230 kV GIS Protection Architecture & EMA / SPPG Mandates (`Sec 2.8.3, 4.7.3, 8.25, 8.27.18`)

- **Mandatory Pre-Design Approval Gate (`Sec 4.7.3`)**: Descriptions and specifications of all protective devices protecting the Transmission Grid **MUST be approved by EMA, PowerGrid (SPPG), and Company BEFORE incorporation into design**.
- **EMA Transmission Code Clearing Time Limits (`Sec 2.8.3.6, 2.8.3.9`)**:
  - **230 kV Primary Fault Clearance Time (FCT)**: **`<= 100 ms`** (inception to CB arc extinction), plus **`<= 20 ms`** for remote breaker inter-trip.
  - **230 kV Circuit Breaker Fail (`50BF` / CBF)**: Trip all electrically adjacent CBs within **`<= 200 ms`**!
- **Protection Settings & Joint Commissioning (`Sec 8.27.18, 11.3.25`)**:
  - Protection Setting Study & Calculation Report submitted **`>= 3 months` prior to commissioning** and **endorsed by a qualified Professional Engineer (PE)**.
  - Settings coordinated in SPPG format; joint testing/commissioning with SPPG; **NO transformer energization allowed until protection settings are finalized**; relay OEM test engineers mandatory on site for all main/unit protections!
- **Mandatory 230 kV Protection Functions & Redundancy**:
  - **Main 1 & Main 2 physically segregated unit protections** (independent relay sets, independent DC1/DC2 supplies, separate cubicles, **separate Class PX CTs**):
    - Redundant Busbar Differential (`87BB`), Breaker Failure (`50BF`), 1½-CB Stub Protection, Feeder Cable Differential (`87L`) + Distance (`21/21N`) + Teleprotection (`NSD570` / optical fiber), Transformer Differential (`87T`), HV Restricted Earth Fault (`64REF`), Standby Earth Fault (`64SBEF`), Directional O/C & E/F (`67/51/67N/51N`), Under/Overvoltage (`27/59`), Lockout Trip Relays (`86`, manual reset only).
  - **Dual-Channel DC Energize-to-Trip & Fail-Safe Voting (`Sec 2.8.1, 8.25.1`)**:
    - Operation of **either** System A or System B initiates trip; failure of 1 system → unit stays running protected by the other; failure of **both** systems → **initiates plant trip**!
    - Continuous **Trip Circuit Supervision (TCS)** on BOTH trip coils of every 230 kV CB & GCB + **Close Coil Supervision** on MV motor breakers (`Sec 8.1.1, 8.7`).
    - Hardwired protection & electrical interlocks required down to `415/240 V` incomers; **key-reset emergency trip pushbutton** in CCR tripping generator + EHV CB / GCB.
    - All CT & VT circuits routed via **wired test terminal blocks** (with test plugs supplied) and CT shorting-link blocks; `IEC 60255` & `IEC 60255-25` EMC compliant.
- **Separate Synchrocheck (`25`) & Dual-Mode Redundant Synchronization (`Sec 8.30, 8.33, Addendum #6`)**:
  - **MANDATORY RULE (`Sec 8.33`)**: **Sync Check relay (`25`) MUST be installed separately and MUST NOT be integrated inside the Bay Control Unit (BCU)!**
  - **Synchronization Redundancy (`Sec 8.30`)**: **Two redundant automatic synchronizing channels** (seamless takeover if 1 fails) + **manual synchronizing fallback** if both fail — applicable to **BOTH GCB (primary sync) AND 230 kV HVCB (secondary/soft-start sync)**!
  - **Dead-Bus / Dead-Line Closing (`Sec 8.27.1.1`)**: Permitted ONLY following explicit manual operator acknowledgement.

---

## 2. Real Senoko 230 kV 1½-CB GIS CT Schedule Benchmark (`SH-B SLD AEA051051-230-0001` & `Sec 8.10, 8.11, 8.27.12–13`)

Verified real-project 230 kV 1½-CB GIS CT core sizing benchmarks (Hitachi / Japan AE Power Systems Switch House B — useful baseline for sizing & checker reviews; always run `secondary_calcs.py ct-check` / `high-z` for actual lead burdens!):

| Bay Type | CT Core | Ratio (A) | Accuracy Class | Knee Point $V_k$ (V) | $R_{ct}$ (Ω) | $I_m$ (mA) | Protection / Metering Function |
|---|---|---|---|---|---|---|---|
| **230 kV SPPG Feeder** (`AR1, AR2, AW1, CCK2, WA8`) | CT 1 | `2000/1200/1` | **Class X** | `2000 / 1200` | `4.0 / 2.4` | `50` | Main 1 Feeder Diff (`87L` e.g. P543) |
| | CT 2 | `2000/1200/1` | **Class X** | `2000 / 1200` | `4.0 / 2.4` | `50` | Main 2 Distance (`21` e.g. 7SA513 + NSD570D) |
| | CT 3 | `2000/1200/1` | `30 VA, 1/5P20` | — | — | — | Metering & Fault Recorder (FR) |
| | CT 4A, 4B | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Circulating Current / Stub (`MFAC34+MVTP31`) |
| **Power Tx / GSUT** (`PTF1, PTF3`) | CT 1 | `2000/500/1` | **Class X** | `2000 / 500` | `6.0 / 3.0` | `50` | Overall Diff (`87T` e.g. 7UT512) |
| | CT 2 | `2000/500/1` | **Class X** | `2000 / 500` | `6.0 / 3.0` | `50` | HV REF (`64REF` e.g. MFAC14) |
| | CT 3 | `2000/500/1` | `30 VA, 1/5P20` | — | — | — | OCEF (`50/51/51N` e.g. 7SJ511), Metering & FR |
| | CT 4 / 5A, 5B | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Circulating Current / Stub (`MFAC34+MVTP31`) |
| **Station Tx / Shunt Reactor** (`STF3, SR1`) | CT 1, 3 | `2000/300/1` | `30 VA, 1/5P20` | — | — | — | OCEF (`7SJ511`), Metering & FR |
| | CT 2, 4 | `2000/300/1` | **Class X** | `2000 / 600` | `4.0 / 1.5` | `30 / 200` | Overall Diff & REF (`MFAC14`) |
| | CT 4A/5A, 4B/5B | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Circulating Current (`MFAC34+MVTP31`) |
| **1½-CB Diameter** (`CB-152/252/352`) | CT 1A, 1B | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Circulating Current (`MFAC34+MVTP31`) |
| | CT 2A, 2B | `4000/2000/1` | `30 VA, 5P20` | — | — | — | Metering & FR |
| | CT 3A, 3B | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Busbar / Breaker Failure (`87BB/50BF` e.g. 7SS521) |
| **Interconnector** (`IC1` SH-B ↔ SH-C) | CT 1, 2 | `4000/2000/1` | **Class X** | `1600 / 800` | `12.0 / 6.0` | `50` | Busbar / BFP (`7SS521`) |
| | CT 4, 5 | `4000/2000/1` | **Class X** | `2600 / 1300` | `21.0 / 10.5` | `10 / 20` | Main 1 & Main 2 Interconnector Diff (`7UT513`) |

- **CT & VT Specification Rules (`Sec 8.10, 8.11, 8.27.12–13`)**:
  - **230 kV GIS CTs**: `IEC 61869-1/-2`, **`1 A` secondary**, testable **without removing SF₆ gas**, shielded against enclosure circulating current, anti-arcing insulation protection; **Tariff Metering = Class `0.2S`**, Differential = **Class `PX`**, General protection `>= 5P20`, Non-revenue metering `>= 0.5`.
  - **230 kV GIS VTs**: `IEC 61869-1/-3`, SF₆-insulated inductive VT, **Class `0.2 / 3P`**, fuses & links mounted as close as possible to VT secondary.
  - **Generator VTs (`8.11`)**: **Two groups of 3 VTs**, wye-wye solidly grounded, ferroresonance-proof, withdrawable with visible grounding & viewing window, primary + secondary fuses + maintenance MCBs (`Class 0.2` gross output/metering, `Class 0.5` plant metering/AVR).

---

## 3. Tariff Metering, FMS / HRR, GPS Master Clock, SAS & PSO AGC (`Sec 2.8.2, 8.25.2, 8.28–8.33, 9.10–9.13`)

- **EMA / SPPG Tariff Metering (`Sec 2.8.2, 8.30`)**:
  - Located on **230 kV HV side of GSUT** and each transmission circuit.
  - **Separate Main Meter and Check Meter** installed in **physically separate panels** (zero shared failure mode); `Class 0.2S` CT & `Class 0.2` VT (`IEC 60044` / `IEC 61869`).
  - **30-day local data storage**; half-hourly (`kWh` & `kVarh`) remote telemetry via approved isolated telecom link + **half-hourly DCS report generation**.
- **Fault Monitoring System (FMS) / DFR / High-Resolution Recorder (HRR) (`Sec 2.8.1, 8.25.2, 8.33`)**:
  - **Single synchronized recording architecture** covering Generator, GSUT, UT, and 230 kV GIS (separate physical recorders for plant & GIS synced to the same GPS clock) complying with **EMA Transmission Code**.
  - **Sampling & Export**: Waveform capture **`> 2 kHz`**, continuous trending **`5 ms`**, AND **HRR continuous every-minute output at `20 ms` resolution in Excel format** for Company, SPPG & EMA!
  - **Minimum Hardwired Channels** (wired **directly** to initiation devices — NO computer/repeat-relay delay!): `>= 8` analog + `>= 16` digital per generator (gen neutral I, GSUT neutral I, 2× Tx HV I, AC rotor I, 3-ph stator V; protection trips, excitation trips, EHV CB, GCB, field CB) + `3` analog channels for 230 kV voltage. Powered from station DC/UPS; FO link to DCS + secure remote access.
- **PSO AGC & SCADA RTU Interface (`Sec 9.10`, Transmission Code Appendix H)**:
  - Redundant comms + redundant gateways — **NO sharing of gateways between PSO, PSCC, and BCC**!
  - **Data rate**: Transmitted **every `1 s`** regardless of change; updates **`< 1.5 s`**; **`20%` spare AI & DI tags** pre-configured; dedicated leased lines; PSO RTU external network activity logged & monitored per **CCoP**.
- **SAS & Plant DCS Integration (`Sec 3.6, 8.28, 9.13`)**:
  - **NO local PLC permitted** for **230 kV GIS**, BSDG package, fuel gas compressor, seawater screens, GT enclosure vent, or seal oil — must integrate directly into Plant DCS (preferably **`IEC 61850`**).
  - Dedicated 230 kV GIS SAS on **redundant FO Ethernet ring**, per-feeder Bay Control Panel/BCU, duplicated Operator Workstations (**failover `< 25 ms`**), Engineering & Maintenance Workstations; all signal exchange between plant and GIS via **marshalling boards** (`Sec 8.32`).
  - **Redundant GPS Master Clock (`Sec 9.13`)**: Dedicated GPS antennas, **`<= 1 ms` resolution**, synchronizing DCS, all protection IEDs, FMS/HRR, tariff meters, excitation, and station clocks.

---

## 4. Singapore CSA CII Cybersecurity & Physical Security-by-Design (`Sec 8.1.1, 9.7.8, 9.16`)

Mandatory for all Singapore 230 kV GIS / Power Plant SAS, DCS, IEDs, RTUs, and engineering laptops:
- **Governing Frameworks**: **Cybersecurity Act 2018 (CSA)**, **Cybersecurity Code of Practice Rev 2 (CCoP)** for CII, **COI**, **EMA Transmission Code Appendix K**, **System Operation Manual (SOM)**, **MHA Security-by-Design (SBD)**, and Owner OT specs (e.g., Senoko `ISP-SNK-14-01-A25`).
- **Mandatory Technical Controls**:
  1. **One-way Hardware Data Diode** restricting all outbound telemetry to the Enterprise Zone / third parties.
  2. **Network Segmentation, Firewalls, System Hardening & Application Whitelisting** across OT/SAS zones.
  3. **IDS / IPS** (Intrusion Detection & Prevention) forwarding all security logs to central **SIEM** with **`>= 18-month` server log retention**.
  4. **Centralized Patch Management & Antivirus Updating** via existing enterprise/OT infrastructure.
  5. **Third-Party Accredited VAPT** (Vulnerability Assessment & Penetration Testing) prior to handover + full **SBD Cybersecurity Package** (VAPT Report, Network Security, Architecture Security, Host Compliance, CSA Cyber Risk Assessment).
  6. **Software Licensing & IP (`Sec 2.8`)**: All relay/SAS/DCS software licenses **perpetual or `>= 15 years` valid** from final takeover; software IP rights & escrow/backup copies transferred to Company.
  7. **Physical Security (`Sec 9.16`)**: **Card Access System + HD Day/Night PTZ CCTV** covering Control Room, **GIS Control Room**, Electrical/Electronic Rooms & plant; **facial detection/recognition** in Control Room; SBD-compliant video retention & CCoP compliance.

---

## 5. Auxiliary AC, DC, Battery, UPS, Switchgear, Cabling & Panel Engineering Standards (`Sec 2.3.4, 2.8.1, 8.7–8.24, 8.31, 9.17`)

### 5.1 DC Battery, Charger & UPS Architecture
| System | Senoko / Singapore Specification | Key Lead EE Checkpoints |
|---|---|---|
| **Substation DC System (`230 kV_GIS_MFS`, `8.16–8.18`, `8.31–8.32`)** | **`220 V DC`** (`-15% / +10%`, `<= 5% THD`, both poles floating w/ earth-fault monitoring) + **`48 V DC`** telecom; **Separate DC system for 230 kV GIS vs Power Plant** | **GIS Switch House D**: **`2 × 100%` Battery Banks + `3 × 100%` Chargers** (`24 h` GIS autonomy per MFS vs `4 h` aux / `10 h` control in Part C `8.17` — reconcile in L4!). **Plant**: `2 × 100%` batteries + `2 × 100%` chargers. |
| **Batteries (`8.17`, `2.3.4`)** | **Planté Lead-Acid** (`IEC 60896`), sized per **`IEEE 485`** (`>= 15 yr @ 25°C`, `15%` design margin + `1.25` aging + `20%` excess capacity in `2.3.4`), `10 h` recharge | **Max 2-tier rack**; **NO metal fittings above battery banks**; **make-before-break bus coupler** allowing full battery isolation for capacity testing; **NO component-to-component `+/-` looping** (home-run to common bus!). |
| **UPS System (`8.19`, `9.9`)** | Dual **`100%`** static inverters (`>= 25%` margin, `IEC 62040-3`) + **`100%` bypass transformer**, `230/240 V AC 1-ph <= 5% THD`, **`>= 2 h` autonomy** (`9.9`) | **STS no-break transfer `<= 4 ms`** + make-before-break manual bypass; **100% redundant DC/UPS outgoing feeders**; **local Singapore OEM service team mandatory**! |

### 5.2 MV/LV Switchgear, Motor Thresholds & Spare Capacities
- **Voltage & Short-Circuit Rating**:
  - **6.6 kV MV Switchgear (`8.7`)**: `7.2 kV` rated, withdrawable VCB (`Class E2`, `LSC2`), **`3 s`** SC withstand, **redundant diode-coupled DC control** (AC control prohibited), numerical relays w/ CBCT/zero-seq CT, **online MV PD monitoring** to DCS, **closed transfer (make-before-break) + synchrocheck** + tie to CCP7 standby bus; feeds motors **`>= 200 kW`**.
  - **415 V LV Switchgear (`8.12–8.13`)**: `IEC 61439` **Form 4b**, withdrawable ACBs w/ numerical relays, **`1 s`** SC withstand *(⚠️ Table in `2.8.1` says `3 s` — flag TQ!)*, closed transfer (`make-before-break` + synchrocheck); feeds motors **`60–200 kW`**. **Safe 400 V Board**: Mandatory **2-hour fire-resistant power cables** to UPS/DC, lube/jacking/seal oil pumps, ATEX vent.
  - **MCC (`8.14`)**: `IEC 61439` Form 4 withdrawable (`>= IP54`), feeds motors **`< 60 kW`**; `> 50 kW` CT overload; `> 100 kW` multifunctional power meter; `30 mA` RCCB/RCBO on `>= 230 V` final circuits; **230 V DB** feeds `< 750 W`.
  - **Motors (`8.20`)**: **`IE3`**, `SF 1.15`, Class F / Class B rise, `±10% V / ±5% f` (`|ΔV|+|Δf| <= 10%`), **`80% V` DOL start**, `2` hot starts + `3rd` within `1 h`, terminal box `0.25 s` fault withstand, heaters (no thermostat!) on outdoor / MV / indoor `> 20 kW`, stator RTD + spare on MV motors, stay-put common-key E-stop, dual frame earth.
- **Mandatory Spare Capacities (`Sec 2.3.4, 8.1.1, 8.12–8.15, 9.17`)**:
  - `20%` DCS I/O wired & terminal spares | `40%` DCS memory/historian/console spares (`>= 1 yr` active storage) | `<= 60%` max comm bus load | `20%` cable tray/conduit space | `20%` aux transformer spare | `15%` MV/LV bus capacity margin | `20%` (min 4 panels) MV SWGR floor space | `10%` equipped spare modules per rating on MV/LV/DC/MCC (+ 1 high-rating motor & 1 outgoing spare per board) | `20%` MCB ways on lighting/small power DBs | `20%` (`>= 2`) spare cores in control cables | `15–20%` spare terminals in cubicles (`10%` min in SWGR).

### 5.3 Cabling, Cubicles, EMC & Lighting Rules (`Sec 8.22–8.24, 8.34, 9.17`)
- **Cables (`8.22, 9.17.10`)**: Stranded Cu, LSHF flame-retardant (`IEC 60332-1, 60332-3 Cat A, 61034`), **termite-repulsive servings**, fire-resistant **`IEC 60331`** (`>= 2 h` for essential/emergency lighting).
  - **Minimum Sizes**: MV XLPE (`IEC 60502`, resistance-earthed rated) **`>= 120 mm²`** | LV Power `600/1000 V` **`>= 2.5 mm²`** | Control `600/1000 V` **`>= 1.5 mm²`** | Instrumentation twisted-pair shielded armoured (`BS EN 50288`) **`>= 0.75 mm²`** (`8.22.4`) / **`>= 1.5 mm²`** (`9.17.10` — confirm!) | **Internal P&C / CT / VT cubicle wiring: `>= 2.5 mm²`** (`9.17.21`; general I&C `>= 1.0 mm²`).
  - **Voltage Drop Limits (`8.22`)**: LV power **`<= 5%`** (SWGR to final equipment); I&C `> 60 V` **`<= 2%`**.
  - **Segregation & Earthing**: Strictly NO mixing power & I&C on same tray; **signal cables overhead (NOT underground)**; vital DC drive cables segregated from AC (no shared pits, metal conduit near DC oil pumps); **NO SWA in high magnetic fields**; screens earthed at **panel end ONLY** (armour earthed for safety, isolated from screen); trays covered & bonded with **parallel copper braids**; cable pits bonded by copper braids & sealed with fire-retardant foam; tray support safety factor `>= 2`.
- **Cubicles, Safety & EMC (`8.34, 9.17.3–9.17.21`)**:
  - Free-standing steel (`IEC 60297`), **max height `2300 mm`**, lowest terminal/module **`>= 400 mm` above floor**, bottom gland plate **`>= 200 mm` above base**, **NO welding cubicles to steelwork**, **NO forced ventilation** (natural + replaceable dust filters), `15%` spare insertion-type terminals, sleeved ferrules showing **source & destination**, **IP30 shrouding & test points `> 125 V`**, internal design temp `+15°C` above ambient, **A/C failure ride-through `24 h @ 55°C`**, `100 ms` supply interruption withstand, **`2 kV 50 Hz 1 min`** dielectric (`>= 20 MΩ @ 500 V DC`), EMC `BS EN 55011 Cl A Grp 1` & `IEC 61000-4-2 (L2) / -4-3 (L3) / -4-5 (L2)`, loop surge protectors at BOTH panel & field ends; instrument datasheets & loops delivered in **SmartPlant Instrumentation (`Intools`)**.
- **Enclosure IP Ratings (`2.8.1`)**: Motors `IP54/55` (submersible `IP68`), Switchboards/DBs `IP42/55` (+ canopy outdoor), Remote Control/JBs `IP54/55`, Transformers `IP31` (dry indoor) / `IP55` (outdoor).
- **Lighting & Small Power (`8.23–8.24`, `SS 531`, `ISO 8995`)**: LED with motion sensing in GIS/cable cellar/electrical rooms; **Illuminance (`@ 0.85 m`)**: CCR `500 lux`, Relay/Switch/Office/Workshop `300 lux`, Transformer Yard `100 lux`, Street/Perimeter `20 lux`; `13 A` socket every `20 m²`, `415 V 63 A / 100 mA` RCD welding ring main, `48 V 1-ph` CTE `16 A` (`IEC 60309`) for wet-area tools.
