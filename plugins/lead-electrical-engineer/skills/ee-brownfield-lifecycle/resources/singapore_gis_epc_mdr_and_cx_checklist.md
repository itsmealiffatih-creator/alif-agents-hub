# Singapore 230 kV 8DQ1 GIS EPC — Master Drawing Register (MDR), Workflow & Cx Checklist

> Built from real Siemens Energy Singapore **8DQ1 GIS** EPC projects (`230/66 kV` & `400 kV`). Use this checklist to set up a project MDR, audit submittal readiness, anticipate revision bottlenecks, and verify FAT/SAT/As-Built handover completeness.

---

## 1. Siemens Energy Substation EPC Document Numbering & Coding Reference

Standard pattern observed across Singapore 8DQ1 GIS EPC projects:
`{PROJ_CODE}-SSN-{DOC_TYPE}-{DISC}-{SEQ}-{REV}` *(confirm exact project EDMS numbering rule in L1!)*

| Code | Document Type | Typical Deliverables |
|---|---|---|
| `SH` | Schedule / Register | Document Submittal List (`SH-EP-0001`), LV Cable Connection & Schedule (per Diameter), Cable Drum Schedule |
| `DR` | Drawing | SLDs, Protection SLD, Gas Compartment SLD, Key Interlock, Room/GIS/Cable Layouts, Openings, Embedded Plates, Platforms, Panel GAs, LCP & P&C Schematics, Logic Diagrams, SAS Architecture |
| `SP` | Technical Specification | GIS, PDM, Transformer, DGA, AVR, NGR, HV/LV/Comm Cables, ECC, Earthing Material, P&C Panels, IEDs, SAS, Tariff Metering, HRR/DFR, RTU, ACDB, DCDB, Battery/Charger, UPS |
| `DS` | Equipment Datasheet | Transformer, Oil, AVR, PDM, P&C Panel, IED, Tariff Meter, LMD, HRR, RTU, DCDB, Battery, UPS |
| `CL` | Calculation / Study | CT & VT Calc, Insulation Coordination Study, HV Cable (SC/Ampacity/Induced Voltage ECC), Transformer Sizing, Substation Heat Load, Structural Calc, LV Cable Sizing, Battery Sizing, UPS Sizing, ACDB & DCDB Load Lists |
| `EL` | Equipment / Spares List | Master Equipment List, Special Tools List, Mandatory Spare Parts List (GIS, Relays, SAS, Transformer) |
| `BQ` | Bill of Materials | GIS, PDM, Transformer, NGR, Earthing, SAS (incl. List of Labels), Tariff Metering BOM |
| `RC` | Settings / Config / Lists | Relay Setting Files, AVR Setting & Mapping, SAS I/O List, SAS Soft Signal Mapping, SAS IP Assignment, Tariff Meter Settings, LMD Settings, HRR Config |
| `QC` | Quality & Inspection | Quality Assurance Plan (QAP), Inspection & Test Plans (ITPs), FAT Procedures, Equipment Storage/Handling/Preservation Procedure |
| `MS` | Method Statements & SAT | Base Plate Install, GIS Install Sequence, Transformer Positioning, HV/LV Cable Pulling & Termination, Cable Tray/Ladder, Fire Stopper, Canvas Shelter, Panel Install, Power-On ACDB/DCDB & LOTO, Work Permit, SAT Procedures |
| `RT` | Reports & Interfaces | Civil Work & Building Service Requirements, GIS Loading Data, Type Test Reports (GIS, Cable Box, HV Cable, NGR, Battery, UPS), FAT Reports, SAT Reports, Calibration Reports (Tariff Meter, HRR), Consolidated Punchlist |
| `OM` | O&M & Statutory | O&M Manuals, Training Material, Storage Guidelines, DILO Cart & SF₆ Leak Detector Manual, Distribution Board Letter of Appointment for Power-Up |
| `LC` | Software & Licenses | SAS Software & License List |

### Drawing Sequence Series (`DR-EP-xxxx` Convention)
- **`10xx`**: Switch Room, Relay Room Layouts & Sections, Rubber Mat Layout, Site Spare Utilization
- **`11xx`**: Misc LV Supports, GIS Tech Layout, Opening Plan, Embedded Plate Plan, Cable Ladder Plan
- **`12xx–13xx`**: 230 kV GIS Layout & Section, 230 kV LCP GA, PDM GA, 230 kV Tariff Metering GA
- **`17xx`**: Power Transformer GA, Area Layout, Transformer LCC, DGA Arrangement, AVR Panel, OLTC Diagram
- **`19xx` / `31xx`**: NGR GA, P&C Panel GA/Logic/SLD, ACDB/DCDB/Battery/UPS/LMD/HRR/RTU/SAS Panel GAs, RTU Signal List
- **`50xx–55xx`**: GIS Earthing Plan, GIS Installation/Platform/Steel Support, HV Cable Basement Routing, Sheath Bonding, Sealing End Interfaces, Cable Clamps
- **`58xx`**: LV Power & Control Cable Routing Layouts (by floor elevation: Cable Cellar / Basement levels)
- **`70xx–72xx`**: Overall SLD, 230 kV SLD, Protection SLD, Mechanical Key Interlock, Gas Compartment SLD, Metering SLD
- **`73xx`**: 230/400 kV GIS LCP Schematics (per bay), PDM Schematic, Busbar/Feeder/Stub/CBF/Tx P&C Schematics, Metering Schematic, Common Ring Loop, Nameplates
- **`78xx–79xx`**: ACDB/DCDB/UPS SLDs & Schematics, SAS Architecture/Server/Cybersecurity/GUI/Aux Monitoring, SPPG Protection & SCADA OFC Patching Panels, LMD Schematic

---

## 2. Submittal Tracking, Progress Weighting & Review Status Codes

- **Typical EPC Drawing Progress Weighting**: `Primary = 50%` | `Secondary = 40%` | `As-Built = 10%` (Quality & Commissioning/ITC tracked on a dedicated register).
- **Submittal Purpose**: `IFA` / `FA` (For Approval) | `IFI` / `FI` (For Information) | `As-Built` (`Rev X` / `R00`).
- **Status Codes**:
  - `WFC`: Waiting For Comment (typical contractual review cycle: **14–21 calendar days** via Newforma / EDMS `RFAxxxxx-Rxx` & Transmittal `T-xxx`).
  - `AP`: Approved (closed for design).
  - `AC`: Approved with Comments (incorporate & resubmit).
  - `RC`: Rejected / Returned for Corrections (urgent engineering follow-up & resubmit).

---

## 3. Empirical Revision Hotspots (Protect Your EPC Schedule!)

Real revision data across both 8DQ1 Singapore projects shows where review cycles concentrate — front-load Lead EE self-checks (`🔍 SELF-CHECK`) on these items:

1. **Civil / Building Interfaces (`7–13 revs`)**: Transformer Civil Requirements, GIS Civil & Building Service Requirements, Embedded Plates, Floor Openings, GIS & Relay Room Layouts. *Tip: Lock slab cutouts, embedded plates, crane hook height, and floor loads before civil pour!*
2. **Protection SLD & Bay LCP Schematics (`6–11 revs`)**: Verify SPPG feeder Main 1/2 split, 1½-CB Stub AB/BC logic, CT/VT core allocation (`CL-EP-1`), and key/electrical interlocks together in ONE coordinated review pass.
3. **SAS Architecture & Cybersecurity (`4–12 revs`)**: Freeze SPPG RTU/SCADA OFC demarcation, PRP/HSR topology, Cybersecurity Server, IP plan, and I/O list early.
4. **Auxiliary ACDB / DCDB & Battery Sizing (`6–9 revs`)**: Capture 100% of continuous & momentary loads across all rooms/panels (including PDM, HRR, LMD, SAS, DGA, LCC heaters/drives) on Rev A.
5. **230 kV Cable Ampacity/SC/ECC & LV Cable Routing (`5–7 revs`)**: Coordinate SPPG cable sealing end interface (`IEC 62271-209`), sheath bonding/ECC sizing, and multi-elevation basement cable ladder clashes with MEP/civil.

---

## 4. Construction, FAT, SAT & Handover Package Checklist (Singapore 230 kV GIS)

- [ ] **Pre-Manufacturing & FAT**: QAP, Type Test Reports (GIS, GIS Cable Box, HV Cable, Battery/Charger, UPS, NGR), ITPs & FAT Procedures approved before witness FAT; FAT Reports closed with zero Cat-A punch items.
- [ ] **Site Logistics & Installation Method Statements**: Equipment Handling/Storage/Preservation, GIS & Transformer Delivery/Positioning, Temporary Weatherproof Canvas Shelter, Base Plate Install, GIS Erection Sequence, HV & LV Cable Pulling/Termination, Cable Tray/Ladder, Panel Install, Fire Stopper Work, Work Permit Procedure.
- [ ] **Pre-Energization & Statutory Power-Up**: **`Procedure for Power ON ACDB/DCDB & LOTO`** + **`Distribution Board Letter of Appointment for Power-Up`** (Singapore EMA/LEW compliance).
- [ ] **Site Acceptance Tests (SAT)**: 230 kV GIS SAT (incl. HV AC withstand + UHF PD test), HV Cable SAT (per feeder), Transformer SAT (if in scope), Protection SAT (230 kV & downstream), SAS/RTU/Metering/HRR/LMD SAT, Calibration Reports (Tariff Meters & HRR), ACDB/DCDB/Battery/UPS SAT.
- [ ] **Closeout & As-Built Dossier**: Consolidated Punchlist closed, O&M Manuals, Training Materials, Special Tools & Mandatory Spares handed over, and full **As-Built (`Rev X`)** drawing set approved across General, GIS, Cables, Transformer, P&C, SAS, Metering & Aux packages.
