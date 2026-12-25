# Document Catalogue - EHV/HV Substations (AIS / GIS, 500/275/150/70/20 kV)

All lists and skeletons are [P] typical practice for the *form and completeness* of documents. Technical values and acceptance criteria always come from the user, the project specification or the responsible engineer - never from this file. Use the attached document's structure first; use these skeletons only when the user confirms there is no better rule source.

## Contents
1. Document set by phase
2. Skeletons of key documents
3. Interface and consistency checks across the set
4. Substation-specific records for handover

---

## 1. Document set by phase

### Engineering - basic and detailed design
| Group | Typical documents |
|---|---|
| Basis | Design basis / basis of design, project specification, design criteria, single line diagram (main and auxiliary), operating philosophy, protection philosophy, SCADA/automation philosophy, earthing and lightning philosophy |
| Studies and calculations | Short-circuit, load flow, insulation coordination, busbar sizing, earthing grid, lightning shielding, CT/VT sizing, battery and charger sizing, AC/DC auxiliary load, cable sizing and voltage drop, relay setting basis, arc flash (where required), noise, foundation/structural calculations |
| Drawings (primary) | Plot plan, general arrangement/layout (plan and sections), equipment layout, foundation and cable trench layouts, earthing layout, lightning protection layout, lighting layout, fencing and roads, oil pit/containment, fire protection |
| Drawings (secondary) | Protection and control single lines, three-line, schematic/wiring diagrams, interlocking diagrams, DC/AC distribution, panel GA and layout, cable schedules, termination/interconnection lists, cable routing |
| Telecom/SCADA | Network architecture (IEC 61850 station/process bus), IED list, signal list/IO list, communication path, teleprotection, metering architecture |
| Datasheets/specs | Transformers, reactors, GIS/AIS circuit breakers, disconnectors, CT/VT, surge arresters, insulators, conductors/clamps, cables, protection relays, control and protection panels, batteries/chargers, DC and AC boards, LV switchgear, MV switchgear |
| Lists | Equipment list, bay list, cable list, instrument/IED list, load list, spare parts list, special tools list, drawing/document list (MDR) |
| Civil/building | Geotechnical report, site grading, drainage, foundation drawings, building architectural and structural drawings, HVAC, firefighting, building services |

### Procurement
RFQ package, technical bid evaluation (TBE), clarifications/deviation list, purchase requisition, purchase order technical attachments, VDRL, vendor document review records, expediting reports, inspection call, shipping documents.

### Fabrication / factory testing
Manufacturing quality plan / ITP, welding and material records (where relevant), type test reports and certificates, routine test reports, FAT procedure, FAT report, inspection release note, packing list, shipping/transport and storage instructions, MRB/quality dossier.

### Construction
Construction execution plan, method statements, ITP and test forms, material receiving inspection report, installation checklists, survey and as-staked records, civil test records, earthing resistance test records, cable pulling and termination records, SF6/oil handling records, torque records, red-lined drawings, RFI/TQ/NCR/SI/DCN logs, daily/weekly/monthly reports, HSE records (toolbox, JSA, permit to work, incident reports), punch lists.

### Pre-commissioning / commissioning / energization
Commissioning plan, system/sub-system definition and completion matrices, pre-commissioning procedures and records, protection and control test records, SCADA/telecontrol point-to-point test records, interlock tests, primary injection/secondary injection, GIS site test records, transformer/reactor commissioning tests, energization procedure and switching program, trial operation and reliability run records, SLO/regulatory certification file, performance/guarantee test reports, handover certificates (provisional/final acceptance as per contract).

### Handover / close-out
As-built drawings and documents, final data book, O&M manuals, spare parts and special tools handover lists, training records, warranty documents, certificates, final dossier index, lessons learned, archive transfer.

## 2. Skeletons of key documents (headings only)

Use the source's headings when you have a source. These are fall-back outlines.

### 2.1 Technical specification / design basis
1 Introduction (purpose, scope) - 2 Definitions and abbreviations - 3 Reference documents (codes, standards, project documents with number and revision) - 4 Design conditions (site, climate, system data) - 5 Technical requirements (by area) - 6 Testing and inspection - 7 Documentation and deliverables - 8 Quality and HSE requirements - 9 Interfaces - Annexes (datasheets, forms).

### 2.2 Calculation note
Document control and revision history - 1 Purpose - 2 Scope - 3 References - 4 Input data and assumptions (with source references) - 5 Method - 6 Calculation - 7 Results - 8 Acceptance criteria check - 9 Conclusion - Annexes (software output, supporting data) - Hold list.

### 2.3 Equipment datasheet
Header block (project, document number, revision, tag/item number) - general data - service/process/electrical data - design and construction data - materials - accessories - testing - documentation - notes - revision and approval block. Keep "Purchaser requirement" and "Vendor guaranteed" columns separate if the source has them.

### 2.4 Inspection and Test Plan (ITP)
Header with ITP number, revision, project, activity/equipment, standards and acceptance reference - activity table: Item | Activity/characteristic | Verifying document/standard | Acceptance criteria | Contractor | Subcontractor/vendor | Client/third party | Records/form number | Intervention symbols (H hold, W witness, R review, S surveillance, etc. - use the source's legend) - approval block with client acceptance.

### 2.5 Method statement
1 Purpose - 2 Scope - 3 References - 4 Definitions - 5 Responsibilities - 6 Resources (manpower, equipment, tools, materials) - 7 Prerequisites - 8 Sequence of work (numbered steps) - 9 Quality control and records - 10 HSE (risk assessment reference, permits, PPE, emergency) - 11 Interfaces - Attachments (JSA, drawings, ITP, forms).

### 2.6 FAT / SAT / commissioning procedure
1 Purpose - 2 Scope and equipment - 3 References - 4 Responsibilities and witness requirements - 5 Test prerequisites and safety - 6 Test equipment and calibration - 7 Test sequence (step, procedure, acceptance, record column) - 8 Records and forms - 9 Punch list handling - Annexes (test sheets). Acceptance values come from the specification/standards cited by the responsible engineer - leave `[TBC: criterion]` when not given.

### 2.7 Energization procedure / switching program
Purpose and scope - references - prerequisites checklist (certificates, permits, protection verified, interlocks verified, SLO status) - roles and communication - step-by-step switching sequence with hold points - contingency/abort criteria - records. Do not invent switching steps; the responsible commissioning/operations engineer supplies them.

### 2.8 Test record / checklist form
Header (project, system, tag/equipment, location, drawing refs, procedure ref) - test conditions and instrument details (including calibration due dates) - test steps with expected and measured values - pass/fail - remarks - signatures (contractor, client, third party) - punch item references.

### 2.9 Transmittal, CRS, MoM, RFI, TQ, NCR
See `templates.md`.

### 2.10 Handover dossier index (final data book)
Volume structure per system/area: general/system description, design documents, as-built drawings, equipment data and datasheets, vendor manuals, test and inspection records (factory and site), certificates, commissioning records, punch list close-out, spares, warranty, correspondence/handover certificates. Follow the contract's dossier specification and the client's numbering; completeness matrix lists every required deliverable against status.

## 3. Interface and consistency checks across the set

You do not change technical content - you flag mismatches as **Observations** to the responsible engineer. Typical checks:

- Equipment tags/bay names match across SLD, layout, cable schedule, equipment list, datasheets, panel drawings and test forms.
- Ratings on datasheets match the SLD and calculations (kV, kA, MVA, CT ratios, battery capacity).
- Cable numbers in cable schedule match termination lists and drawings.
- Signal list matches the IED list and SCADA IO list.
- Revision cited in a "References" table matches the revision currently in the register.
- Specification/datasheet revisions cited in the PO match the latest approved ones.
- Document list in the ITP/FAT procedure matches the approved vendor drawings.
- As-built reflects every closed DCN/FCR and red-line.

## 4. Substation-specific records for handover

- Type test certificates (from accredited labs) for transformers, GIS/CB, arresters, instrument transformers, protection relays.
- Routine/factory test reports; FAT reports with signed witness sheets.
- Site test records (insulation resistance, ratio, winding resistance, CB timing, partial discharge for GIS where required, SF6 quality, earthing resistance/step-touch measurement).
- Protection setting records and relay configuration files (with revision control for setting files and IEC 61850 configuration files [R] such as SCD/CID).
- SCADA point-to-point test records and communication tests.
- Fire protection test certificate, lifting equipment certificates, pressure vessel certificates where applicable.
- Regulatory operation-readiness certificates (e.g. SLO in Indonesia - see `locale-indonesia.md`).
- Training records and O&M manual receipt records.
