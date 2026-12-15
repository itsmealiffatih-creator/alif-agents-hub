# Greenfield & Brownfield Electrical Engineering Lifecycle Guide

---

## 1. Greenfield Project Lifecycle — Cradle to Live Operation (9 Gates)

| Stage | Core Electrical Engineering Deliverables | Gate Exit Checks |
|---|---|---|
| **1. Pre-Feasibility / Feasibility** | Load forecast, preliminary grid connection study, site selection, nominal voltage selection, Concept SLD, CAPEX Class 5/4 estimate | Utility grid point feasibility & land footprint confirmed |
| **2. Basic Design / FEED** | Key SLD, **Electrical Design Basis (EDB)**, Protection Philosophy, Earthing & Lightning Philosophy, SCADA/61850 Architecture, Operating Philosophy, preliminary layout/GA, preliminary load list & equipment sizing, preliminary power system studies, long-lead item specs (Transformers, GIS, Generators), Class 3 estimate | Client/Utility approval of EDB & Key SLD; long-lead RFQ ready |
| **3. Tender / Procurement** | Technical Specifications, Equipment Datasheets, Material Requisitions (MR), Vendor Technical Queries (TQ), **Technical Bid Evaluation (TBE)** & Compliance Matrices, technical deviation/exception register | Technically acceptable vendors approved; zero unpriced deviations |
| **4. Detailed Engineering** | Detailed SLD, Layouts & Sections (clearances verified), Earthing & Lightning calcs/drawings, Cable sizing/schedules/routing, Secondary P&C schematics, wiring/terminal/interconnection diagrams, Relay Setting Study, IEC 61850 SSD/SCD/CID, Final Power System Studies (ETAP/PowerFactory/CDEGS/PSCAD), BOQ, **Vendor Document Review (VDR)** (`IFR → IFA → IFC`) | All HOLDS cleared; VDR Code 1/2 approved; IFC stamped |
| **5. Manufacturing & FAT** | Inspection & Test Plan (ITP), FAT Procedures, witness testing (routine + type test certs verified), FAT Punch List (Cat A before shipment / Cat B before SAT!) | All Cat A punch items closed; Release Note issued |
| **6. Construction Support** | Site Technical Queries (SQ/TQ), Field Change Notices (FCN), cable pulling/bending/glanding/Ex QA checks, installation supervision, earthing grid witness before backfill! | Mechanical Completion (MC) dossier signed |
| **7. Pre-Commissioning & Commissioning** | Individual equipment tests, wiring point-to-point & IR, CT/VT tests, secondary & primary injection, 87B/87T stability, interlock/functional, GOOSE & SCADA end-to-end, SAT witness | Ready-for-Energization (RFE) Certificate signed; zero safety punch items |
| **8. Energization & Handover** | Written Switching Program, Utility/TSO witness, energization & phasing/on-load directional checks, 24–72 h soak test, Grid Code compliance tests, **As-Built Drawings**, O&M Manuals, spare parts & special tools, operator training, Final Documentation Dossier | Provisional Acceptance Certificate (PAC) / Taking-Over Certificate (TOC) |
| **9. O&M Support** | RCM / CBM maintenance strategy (DGA, IR thermography, PD, battery load bank), periodic protection setting audits (every 3–5 yrs or after grid changes), root-cause failure investigation (RCA), life-extension & retrofit planning | Ongoing safe, reliable asset operation |

---

## 2. Brownfield Engineering — Lead Engineer Mandatory Competencies

### 2.1 Site Survey & As-Built Verification (Rule #1: Verify Everything Physically!)
- Never design solely from old "As-Built" PDFs — decades of undocumented maintenance jumpers, relay swaps, and terminal relocations are routine!
- **Mandatory Survey Checklist**:
  1. Nameplate photos of existing transformers, switchgear, CBs, CTs (all cores & tap ratios connected!), VTs, batteries, chargers, UPS, and protection relays.
  2. Physical inspection of existing panel front/rear, spare rack height (`U`), **spare terminal strips**, existing terminal numbering & ferrule convention, wire colors, and wire duct congestion!
  3. Existing cable trench / basement / MCT spare fill check (can new cables physically fit and bend?).
  4. Existing AC/DC distribution board spare MCB ways + actual measured DC load current (`clamp meter`) vs battery/charger remaining capacity!
  5. Existing GIS SF₆ compartment boundaries & extension flange drawings (OEM compatibility & gas-zone outage scope!).
  6. Produce a **Site Survey Report & As-Built Discrepancy Register** signed by plant operations before starting Detail Engineering!

### 2.2 Existing Equipment Condition Assessment & Remaining Life
- **Power Transformers**: Dissolved Gas Analysis (DGA — IEC 60599 Duval Triangle/Pentagon), furan / moisture-in-oil (paper DP degradation), SFRA, winding resistance, tan δ / capacitance of bushings, OLTC contact wear & oil breakdown voltage.
- **Switchgear & CBs**: Partial Discharge (TEV / ultrasonic / UHF for GIS), insulation resistance & Polarization Index (IR / PI), contact resistance (DLRO μΩ), CB open/close timing & travel curves, SF₆ moisture/SO₂ purity, operating counter & spare-part obsolescence check.
- **Cables**: Tan δ / VLF testing (aged XLPE water-treeing), sheath integrity test, thermal hotspot thermography at terminations/joints.

### 2.3 Fault Level Re-Assessment (CRITICAL!)
- Adding a new grid infeed, larger transformer, parallel transformer, generator, BESS, or large synchronous/induction motor **INCREASES** both symmetrical ($I_k''$), peak ($i_p$), and $X/R$ (DC time constant) fault duties across ALL existing switchboards!
- Always re-run short-circuit duty check on EVERY existing breaker, busbar, cable ($k^2 S^2$), CT saturation ($V_k$), and earthing grid!
- If existing switchgear is exceeded, evaluate mitigations: split bus operation (N/O bus coupler), current-limiting reactors, higher-$u_k$ transformer, Is-limiter, or staged switchgear replacement.

### 2.4 Existing Protection, Control & Compatibility Checks
- Legacy electromechanical/static relays interfacing with new numerical IEDs: verify auxiliary contact wetting voltage/burden, timing differences (electromechanical overshoot vs numerical reset!), CT 5 A vs 1 A secondary mismatch (NEVER connect 1 A and 5 A CTs in parallel — interposing CT or replacement required!), protocol conversion (IEC 61850 ↔ IEC 103/104/Modbus/hardwired).
- **87B Busbar Protection Extension**: Check whether existing 87B has spare bay units/CT inputs, matching CT ratios/Vk (especially High-Z 87B!), and outage plan for 87B modification without leaving the live busbar unprotected!
- **Cross-Reference ALL Affected Circuits** before issuing redlines:
  - `87B` Busbar Protection | `50BF` Breaker Failure | `Interlocking` (bay + station) | `Intertripping / Teleprotection` | `DC1/DC2` supplies & alarms | `SCADA/HMI/SCD` | `Disturbance Recorder (DFR)` | `Synchronizing bus`.

### 2.5 Tie-In, Cut-Over, LOTO, SIMOPS & Back-Out Planning
- Minimize live-plant outage duration via **pre-commissioning off-line**: pre-pull cables, pre-terminate new panels, pre-test new IEDs via secondary injection, and pre-stage temporary jumpers where safe.
- **Method Statement & Switching Program**: Step-by-step sequence with exact breaker/disconnector/earth-switch tags, PTW (Permit to Work), **LOTO** (Lockout-Tagout + Test-Before-Touch voltage check + portable safety earths), **SIMOPS** (Simultaneous Operations hazard matrix with mechanical/civil/process teams), and hold points.
- **Mandatory Back-Out / Rollback Plan**: Define explicit **Point-of-No-Return (PONR)** time and exact steps to restore original plant operation safely if a critical fault or delay occurs during the outage window!
- **Redline → As-Built Discipline**: Mark up existing master drawings clearly (`Red = Add`, `Green/Blue = Delete`, `Yellow = Verified unchanged` — confirm client color code!), execute live cut-over, verify point-to-point, and issue clean As-Built revision promptly.
