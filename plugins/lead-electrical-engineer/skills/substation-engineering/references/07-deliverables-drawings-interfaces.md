# Module 07 — Engineering Deliverables, Drawings, Schedules & Cross-Discipline Interfaces

Reference for `/substation-lead` and `substation-engineering`. Defines the Master Document List (MDL), drawing standards, schedule structures, cross-discipline Interface Control Documents (ICDs), BoQ/MTO, and Technical Bid Evaluation (TBE) for brownfield EHV/HV substations and power plant switchyards.

---

## 1. Master Engineering Deliverable Register (MDL)

Always confirm the project's exact contractual MDL & numbering system at intake (**DECISION GATE**). Standard EPC discipline package:

### 1.1 General & Basis Documents
- Design Basis Memorandum / Basis of Design (BoD) — locks `Um`, `Ik/tk`, BIL/SIL, standards hierarchy, ambient/seismic, redundancy.
- Brownfield Site Forensic Survey & As-Built Verification Report.
- Master Document List (MDL) & Engineering Interface Register.
- Equipment List / Asset Register (with utility KKS / PLN Bay-Equipment Tagging — **DECISION GATE**).

### 1.2 Power System Studies Package (see Module 04)
- Load Flow & Contingency Study; Short-Circuit Study; Insulation Coordination, VFTO & TRV Study; Grounding & Soil Resistivity Study; Cable Sizing & Sheath Bonding Study; Protection Coordination, CT/VT Sizing & Relay Setting Calculation Report; Arc Flash Study; AC/DC Auxiliary Load List & IEEE 485 Battery/Charger Sizing Calculation; Lighting (DIALux) & Lightning Shielding (IEEE 998 / IEC 62305) Calculation.

### 1.3 Primary Electrical Drawings
- **Key Single Line Diagram (Key SLD)** — busbar topology, main ratings, brownfield tie-in boundary clearly clouded/color-coded.
- **Overall Protection & Metering SLD (AC SLD)** — every CT core (ratio, class, burden, VA/Vk, assignment) and VT winding (ratio, class, VA, MCB) mapped to every relay & meter!
- **GIS Single Line & Gas Compartment Diagram** — every gas zone, barrier insulator, density monitor, bursting disc, and extension flange.
- **General Arrangement (GA) Plan & Elevations / Sections** — switchyard & GIS hall layout, phase/safety clearances, crane hook coverage, transformer fire walls, egress paths, brownfield live-work boundaries.
- **Grounding Grid Layout & Details** — main mesh, earth rods, GIS high-frequency bonding straps, fence earthing, brownfield tie-in points.
- **Lightning Protection Plan & Elevations** — rolling sphere / shield wire / mast coverage.
- **Cable Trench, Ductbank, Tray & Conduit Routing Layouts** — segregated HV Power, MV/LV Power, Control/Secondary, and Fiber Optic routes.

### 1.4 Secondary, PAC, SAS, Telecom & Fiber Drawings & Schedules
- **Protection & Control Philosophy Narrative** + **Tripping & Alarm Matrix** (Excel/Table mapping every initiating contact/GOOSE to Trip Coil 1/2, 86E/86M/86B, 50BF, AR block, SCADA).
- **SAS / IEC 61850 Network Architecture Diagram** — LAN A/B (PRP/HSR), switches, PTP grandmasters, HMIs, Gateways, Firewalls, IP/VLAN plan, `SCD` file.
- **Telecom & Fiber Optic Block Diagram** — OPGW → OJB → UGFO → ODF → MUX/SDH/MPLS-TP → `87L`/Teleprotection/SCADA + Optical Link Loss Budget sheet.
- **AC & DC Auxiliary Distribution SLDs** (400/230 V ACDB, 110/220 VDC DCDB 1 & 2, 48 VDC Telecom, UPS, EDG).
- **Elementary / Schematic Diagrams** — Bay Control, CT/VT Circuits, Protection Tripping, TCS, CB Close/Interlocking, Auto-Reclose, Busbar Protection Interface, Brownfield Panel Tie-In Markups (Red = New, Green = Delete, Black = Existing!).
- **Panel General Arrangement (Front/Rear Views), Heat Dissipation & Weight Sheets**.
- **Master Schedules (Spreadsheet Deliverables — apply `excel-workbooks` standards!):**
  1. **Cable Schedule:** Cable Tag, Voltage/Service, Type/Spec (e.g., `N2XSY`, `NYCY`, `LIYCY-LSZH`), Cores × mm², From (Equipment/Panel/Terminal), To (Equipment/Panel/Terminal), Route/Trench ID, Length (m), Gland Type/Size, Screen Earthing Rule, Status (New/Existing/Modified).
  2. **Interconnection / Wiring Schedule:** Wire/Core No., Color, Ferrule Text, Source Panel-Strip-Terminal, Destination Panel-Strip-Terminal, Cable Tag, Signal Description.
  3. **Fiber Optic Patch & Splicing Schedule:** Link ID, Function (`87L M1`, `PRP LAN A`, `PTP`, `SCADA`), Fiber Mode (`OS2 G.657.A1` / `OM4`), Core/Tube Color, Origin (Rack-Unit-Port + Connector/Polish e.g. `LC/UPC`), ODF Port/Tray/Splice ID (`SC/APC`), Destination (Rack-Unit-Port + Connector/Polish), Attenuator (dB, if required), Calculated Loss vs Measured OTDR/LSPM Loss.
  4. **SCADA / IEC 61850 I/O & Signal List:** Signal Tag, Bay, Description, Type (`DI`, `DO`, `AI`, `Meas`, `GOOSE`, `104 IOA`), Normal State, Priority/Alarm Class, SOE (`Y/N`), Control Authority.

### 1.5 Brownfield Cutover & Commissioning Deliverables
- Outage & Cutover Execution Plan + Phased Switching Sequence + Hot-Panel Modification Method Statements.
- Inspection & Test Plans (ITPs) for FAT & SAT + Pre-Commissioning Test Forms + Energization & On-Load Phasing Procedure.
- Technical Specifications, Datasheets, BoQ/MTO, Vendor Technical Bid Evaluation (TBE) Matrix, and As-Built O&M Manual.

---

## 2. Cross-Discipline Interface Control Documents (ICDs)

Never design electrical in a vacuum. Lock these interfaces early to prevent costly site rework:

| Interfacing Discipline | Mandatory Electrical Inputs / Data Exchange | Classic Brownfield Clash to Prevent |
|---|---|---|
| **Civil & Structural** | GIS floor loads, **floor flatness tolerance** (often `≤ 2–3 mm/m` for 275–725 kV GIS!), embedded steel channels, CB dynamic tripping reaction forces, Transformer static/seismic loads + oil pit/separator + fire walls, Gantry peak conductor tensions, Cable basement waterproofing & firestops, Substation access road turning radius & axle load for 200–400 tonne transformer transport! | GIS base frame bolts don't align with embedded channels; transformer haulage trailer hits overhead AIS line or weak culvert! |
| **Geotechnical** | Wenner soil resistivity profile (IEEE 81), soil thermal resistivity (`K·m/W` for IEC 60287), bearing capacity & differential settlement limits (critical for long GIS bus runs!), groundwater table (cable trench buoyancy & oil-pit uplift). | Differential settlement cracks GIS barrier insulators or misaligns busbar expansion bellows! |
| **HVAC & Mechanical** | Equipment heat dissipation (kW) per room (GIS busbar ohmic losses, relay/server rack heat, charger heat, transformer room), positive pressurization, **SF6 low-level emergency exhaust** in GIS hall & cable cellar, **Ex-rated H₂ high-level exhaust** in battery room, GIS overhead EOT crane capacity & hook height. | Relay room overheats (`> 35°C`) shortening VRLA/IED life; crane hook too low to lift CB interrupter or GIS bushing! |
| **Fire & Plumbing** | NFPA 850/15 transformer deluge water demand (`L/min`, pressure, duration), deluge-to-transformer electrical trip interlock, NFPA 2001 clean-agent damper & HVAC trip interlocks, FACP-to-SCADA alarms, fire-rated cable penetration seals (UL 1479 / EN 1366-3, 2–3 hr). | Deluge sprays live transformer before CB trips; unsealed cable openings defeat clean-agent hold time! |
| **Grid Operator / Telecom** | SCADA `104/101` IOA address map, Protection setting coordination approval, OPGW dark-fiber core allocation, Metering (`0.2S` AMR/revenue meter sealing), Outage window slots, SLO/ULO witness dates. | Energization delayed months waiting for utility SCADA IOA map or protection setting sign-off! |

---

## 3. Technical Bid Evaluation (TBE) & Procurement Rigor

When evaluating vendor proposals (GIS, Transformers, IEDs/SAS, Cables, Batteries):
- Build a **Clause-by-Clause Technical Deviation & Compliance Matrix** (`Compliant`, `Compliant with Clarification`, `Deviation — Acceptable`, `Deviation — Reject / Commercial Impact`).
- **Mandatory Verification Checklist:**
  1. Valid independent **Type Test Reports** (KEMA / CESI / PEHLA / STL member laboratories) matching exact rated `Um`, `Ir`, `Ik`, `ip`, `tk`, `LIWV/SIWV` — check test date and validity!
  2. Brownfield compatibility proof (GIS adapter flange drawings, CT/VT matching, IEC 61850 Edition & ICD conformance certificate).
  3. Complete **Loss Capitalization** on transformers (`No-Load Loss P0` + `Load Loss Pk` capitalized over 25–30 yr life — cheapest CapEx transformer is often most expensive TCO!).
  4. **Mandatory Spare Parts** (SF6 gas cylinders/handling cart, spare bushings, CB trip/close coils, density monitors, IED spare modules, optical SFPs, splice kits, fuses) + **Special Tools** + **OEM Site Supervision & Training** clearly priced in scope.
- Always present TBE recommendation and any technical deviation acceptance as a **Decision Gate** for user sign-off.
