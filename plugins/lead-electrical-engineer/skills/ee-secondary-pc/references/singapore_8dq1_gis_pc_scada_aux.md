# Singapore 230 kV / 400 kV 8DQ1 GIS — Secondary P&C, SAS, Metering & Auxiliary Systems Reference

> Distilled from real Siemens Energy EPC drawing registers for Singapore **8DQ1 GIS** substations (`230/66 kV` & `400 kV`) interfacing with **SP PowerGrid (SPPG) / EMA Singapore**.
> Always confirm exact relay OEM/models, CT/VT core allocations, DC voltage (`110 V` vs `220 V DC`), and SPPG interface specs in L2–L5 Clarification Funnel.

---

## 1. GIS Local Control Cubicles (LCC / LCP) & Interlocking

- **One Schematic Drawing per Bay / Circuit Breaker**:
  - For **1½-CB (Diameter)** 8DQ1 GIS: dedicated LCP schematic for each bay unit (`D01A`, `D01B`, `D01C`, `D02A`, `D02B`, `D02C` or `C01-1`..`C03-3`), plus `LCP Arrangement Layout`.
  - **High-Revision Alert (up to 11 revisions!)**: Align LCP schematics tightly with `Protection SLD`, `Mechanical Key Interlock Diagram`, `230 kV Logic Diagram`, and `Protection & Control Logic & Interlocking` before freezing factory wiring!
- **Key LCC/LCP Review Checks**:
  - Local/Remote/Maintenance selector switch logic & interlocking override restrictions (strictly key-controlled / blocked unless authorized).
  - Dual trip coil (`TC1` / `TC2`) routing from segregated DC1 / DC2 supplies + SF₆ density monitor Stage-1 alarm and Stage-2 trip/block lockout contacts (hardwired to both LCC & P&C panels!).
  - Bay-level mimic diagram, semaphore indicators, emergency trip pushbutton, CT shorting-link terminals + test blocks, heater/thermostat + illumination on AC supply, and door earthing braid.

---

## 2. Protection & Control Panel Lineup (Singapore SPPG 230/400 kV Standard)

Singapore 230 kV / 400 kV GIS substations enforce **strict Main 1 / Main 2 protection duplication and physical panel segregation**:

| Panel Category | Typical Schematics & Deliverables | Key Engineering Checks |
|---|---|---|
| **Busbar Protection (`87B`)** | `230kV Busbar Protection Main 1 Panel Schematic`, `Main 2 Panel Schematic` (per Busbar 1 & Busbar 2) | Dedicated CT cores per zone (verify `CT & VT Calculation` Class PX/TPY `Vk`!), disconnector auxiliary replica contacts (`89a/89b`), bus-zone trip routing to all connected CBs, check-zone + discriminative zones. |
| **SPPG Feeder P&C** | `230kV SPPG Feeder 1/2/3 Main 1 Panel`, `Main 2 Panel`, `Control Panel` | **Main 1 & Main 2 physically separate panels**, diverse protection principles (`87L` optical diff + `21` distance / teleprotection), dual fiber routes via **SPPG Protection OFC Patching Panel**, synchrocheck (`25`), auto-reclose (`79` if enabled by SPPG). |
| **Stub Protection (`1½-CB`)** | `D01 Stub AB`, `D01 Stub BC`, `D02 Stub AB`, `D02 Stub BC` Control & Protection Panels | **CRITICAL in 1½-CB GIS**: protects T-node between two CBs when line/transformer disconnector is open! Verify DS auxiliary contact activation logic & dedicated CT summation/inputs. |
| **Breaker Failure (`50BF` / `CBF`)** | Dedicated `Dia 1/2/3 CBF Protection Panel` (or integrated in bay Main 1/2 per spec) | Stage-1 retrip local CB (both coils!) → Stage-2 trip adjacent diameter CB / busbar zone / remote intertrip via SPPG teleprotection! |
| **Transformer / GSUT / UAT / BESS Bays** | `230kV Transformer A/B Main 1 & Main 2`, `GSUT`, `UAT`, `BESS Trafo & Discharge` Panels | `87T`, `64REF` (HV & LV), `50/51`, `50N/51N` (incl. NGR CT if 66 kV NGR!), Buchholz/PRD/OTI/WTI trip matrix (mechanical trips to separate lockout/DC!), intertrip between HV & LV CBs. |
| **Common & Reference Drawings** | `P&C Panel Spec & Datasheet`, `P&C Panel GA`, `Protection SLD`, `Logic & Interlocking`, `Common Drawing (Ring Loop)`, `Nameplate Drawing`, `Relay (IED) Spec & Datasheet`, `Relay Setting File` | Verify `CT & VT Calculation` (`CL-EP-1`) matches every relay input & metering core; verify ring-loop DC/VT/alarm bus wiring and panel nameplate consistency! |

---

## 3. Singapore SPPG / EMA Mandatory Telecontrol, Metering & Disturbance Panels

Do **not** overlook these specialized secondary packages — every Singapore 230/400 kV EPC GIS substation requires them:

1. **SPPG Optical Fiber Demarcation Panels**:
   - **`230kV SPPG Protection OFC Patching Panel`** (`DR-EP-7916`) — dedicated fiber patch panel separating EPC protection relays (`87L` / teleprotection) from SPPG dark-fiber cables.
   - **`230kV SPPG SCADA OFC Patching Panel`** (`DR-EP-7917`) — dedicated fiber patch panel for SPPG RTU/EMS communications.
2. **Online Tariff Energy Metering Panel (EMA / SPPG Settlement)**:
   - Deliverables: `Spec`, `Datasheet`, `Metering Scheme SLD`, `Panel GA`, `Schematic`, `BOM`, `Calibration Report for Tariff Meters`, `Tariff Meter Settings`, **`Online Tariff Metering Certificate`**, `ITP`, `FAT Report`, `SAT Report`, `O&M Manual`.
   - Engineering checks: Dedicated Class `0.2S` CT cores & Class `0.2` VT windings, sealable test terminal blocks, Main + Check meters, no unauthorized burden sharing!
3. **High Resolution Recorder (HRR) / Digital Fault Recorder (DFR) Panel**:
   - Deliverables: `Spec`, `Datasheet`, `Panel GA`, `DFR Signal Exchange List`, `Configuration File`, `Calibration Report`, `ITP`, `FAT Report`, `SAT Report`, `O&M Manual`.
   - Engineering checks: Analog CT/VT channels for all 230 kV bays/busbars, binary triggers (Main 1/2 trips, 87B, 50BF, CB aux), GPS/PTP/IRIG-B time sync (`1 ms` resolution).
4. **Load Monitoring Device (LMD) Panel**:
   - Deliverables: `Datasheet`, `Panel GA`, `Schematic`, `Setting File`, `ITP`, `FAT Report`, `SAT Report`, `O&M Manual`.
5. **RTU / AGC Panel (SPPG Grid Dispatch Interface)**:
   - Deliverables: `RTU Panel Spec`, `Datasheet`, `GA`, `RTU AGC Schematic`, **`RTU Signal List`**, `ITP`, `FAT Procedure & Report`, `SAT Procedure & Report`, `O&M Manual`.
6. **Substation Automation System (SAS) & Cybersecurity**:
   - Deliverables: `SAS Design Spec`, **`SAS System Architecture & Topology`** *(up to 12 revisions — lock network redundancy PRP/HSR, switches, GPS/PTP clocks, firewalls & SPPG demarcation early!)*, `SAS Panel GA`, `Server Panel 1 & 2 Schematics`, **`Cybersecurity Server Schematic`**, `Station Auxiliary Monitoring Panel`, `IED Common Panel`, `SAS I/O List`, `SAS Soft Signal Mapping`, `SAS System IP Assignment`, `SAS Configuration File`, `SAS GUI / HMI Views`, `Functional Description`, `Software & License List`, `Spare Part List`, `ITP/FAT/SAT/O&M`.

---

## 4. Auxiliary AC, DC, UPS & LV Cable Architecture

- **CRITICAL L4 Check — Confirm Substation DC Voltage (`110 V DC` vs `220 V DC`)!**
  - Real Singapore 8DQ1 projects use **110 V DC** (e.g., 230/66 kV IWMF) OR **220 V DC** (e.g., 400 kV PLM). Confirm exact nominal DC voltage, battery autonomy (typically 8–10 h + momentary loads), chemistry (Ni-Cd vs VRLA), and dual redundancy (`2 × 100%` Battery Banks + Chargers + `DC DB-1` & `DC DB-2` per voltage level) before sizing!
- **DC Distribution & Battery Package**:
  - `Battery Sizing Calculation` *(historically 7+ revisions — ensure ALL steady-state IEDs, SAS/RTU/OFC/PDM/HRR/LMD loads, emergency lighting, and momentary CB spring-charging/trip/close coils are captured!)*, `DC Load Lists` (separate per `DC DB-1` & `DC DB-2`), `Battery & Charger Spec/Datasheet/Type Test`, `GA`, `Battery Bank Connection Diagram`, `Charger 1 & 2 Schematic`, `DC DB-1 & DC DB-2 GA/SLD/Schematic`, `ITP/FAT/SAT/O&M`.
- **400 V AC Distribution Board Package (Zone-Segregated)**:
  - Typical zone DBs: `400V Substation Main DB` (with dual incomer ATS / interim genset interface if required), `400V DB for 230kV GIS & Power Transformer`, `400V DB for GIS Switch Room`, `400V DB for HV Cable Chamber`, `400V DB for Relay Room & Battery Room`, `400V DB for Upper Floors/Rooftop`.
  - Each DB requires: `Load List Calculation` *(up to 9 revisions!)*, `GA`, `SLD`, `Schematic`, `ITP/FAT/SAT/O&M`.
- **230 V AC Dual UPS / Inverter System**:
  - `UPS Sizing Calculation`, `UPS Spec/Datasheet/Type Test`, `UPS SLD`, `UPS 1 & UPS 2 GA & Schematic`, `UPS DB GA`, `ITP/FAT/SAT/O&M` (feeds SAS servers, HMI, cybersecurity server, PDM, HRR, SCADA/OFC comms).
- **LV Power, Control & Communication Cables**:
  - `LV Power & Control Cable Spec`, `Protection & SAS Communication Cable Spec`, **`Cable Sizing Calculation`**, **Multi-Elevation Routing Layouts** (Cable Cellar + Basement levels e.g. `EL+4.25`, `EL+8.25`, `EL+20.25` — historically 6–7 revisions due to tray congestion & MEP clashes!), **`LV Cable List Connection & Schedule`** (split cleanly by Diameter 1/2/3), `Cable Drum Schedule`, `Miscellaneous Supports`, `Cable Tray/Ladder Installation MS`, `LV Cable Laying & Termination MS`, `FAT/SAT Reports`.
