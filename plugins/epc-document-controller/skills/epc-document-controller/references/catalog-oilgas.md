# Document Catalogue - Oil and Gas Facilities

Facilities covered: wellhead/gathering, process/central processing facilities, gas compression, pipeline and metering/receiving stations, storage terminals, utilities, offshore topsides interfaces, and the electrical/instrument/telecom packages inside them.

All lists and skeletons are [P] typical practice for form and completeness. Technical content, design values and acceptance criteria come from the user, the project specification or the responsible engineer. The attached source and client DCP override this file.

## Contents
1. Document set by phase
2. Skeletons of key documents
3. Construction quality and completion records
4. Completions management and systemization
5. Interface and consistency checks
6. Handover and information deliverables

---

## 1. Document set by phase

### Engineering (FEED / detailed design)
| Group | Typical documents |
|---|---|
| Process | Process design basis, heat and material balance, PFD, P&ID, process datasheets, line list, equipment list, relief and blowdown study, hydraulic studies, operating/control philosophy, cause and effect diagrams (C&E) |
| Safety | HAZID, HAZOP reports, SIL assessment/verification, LOPA, QRA, fire and gas detection layout and C&E, escape and evacuation plans, hazardous area classification and drawings, firewater design, safety philosophy, ESD/F&G philosophy |
| Piping | Piping design basis, plot plan, equipment layout, piping GA, isometrics, MTO, piping material specification, stress analysis reports, support drawings, tie-in list |
| Mechanical | Equipment datasheets, mechanical data sheets, GA and nozzle orientation drawings, vendor documents, rotating equipment datasheets |
| Electrical | Single line diagrams, load list, cable schedule, cable routing, area classification layouts, earthing/lightning, lighting, motor control, switchgear, UPS/DC, power system studies, protection coordination |
| Instrumentation / Control | Instrument index, instrument datasheets, hook-ups, loop diagrams, JB/cabinet drawings, cable schedules, DCS/SIS/ESD/F&G specifications and FDS, control narratives |
| Telecom | Network architecture, telecom building and tower layouts, CCTV/PA-GA, access control |
| Civil/structural | Geotechnical, site preparation, foundations, steel structures, pipe racks, buildings, drainage |
| Pipeline | Route survey, alignment sheets, crossing drawings, hydraulic analysis, wall thickness calculation, coating specification, cathodic protection design |
| Project controls | Schedule, progress reports, cost reports, risk register, deliverables register (MDR) |

### Procurement
RFQ, TBE, PO attachments, vendor document requirements (VDR/VDRL), vendor documents (GA, datasheets, performance curves, P&IDs, wiring diagrams, manuals), inspection and test plans, expediting reports, certificates (material test certificates, PMI, hydro).

### Fabrication
Manufacturing record book (MRB), welding procedure specifications/qualification records (WPS/PQR), welder qualifications, NDT reports, PWHT records, dimensional reports, hydrotest records, painting/coating records, mechanical completion pre-delivery records, FAT reports, packing/shipping documents.

### Construction
Construction execution plan, method statements, civil and structural records, piping spool/isometric tracking, weld maps and welding logs, NDT reports and film/digital records, hydrostatic/pneumatic test packs, flushing and cleaning records, tie-in records, equipment installation/alignment records, electrical and instrument installation checklists, cable pulling/termination records, loop folders, red-lined P&IDs and isometrics, NCR/TQ/RFI logs, daily/weekly/monthly reports, HSE records.

### Pre-commissioning / commissioning / start-up
Commissioning plan, system boundaries and completion matrices, test packs, pre-commissioning procedures, loop checks, SIS/ESD/F&G function tests, motor run-in, pump/compressor run tests, energization, nitrogen purge/leak test, cold/hot commissioning, performance test procedures and reports, ready-for-start-up (RFSU) certificate, punch lists, handover certificates.

### Handover
As-built P&IDs, isometrics and drawings, final data book (equipment, instrument, electrical, piping), O&M manuals, spare parts lists, certificates, relief valve and pressure vessel registers, IPF/SIS proof test data, training records, CFIHOS-type information handover where specified [R].

## 2. Skeletons of key documents (headings only)

### 2.1 Test pack (hydrotest/pneumatic)
Cover (system, line numbers, test number, P&IDs, isometrics) - test boundary/marked-up P&ID - list of isometrics and line list extract - test procedure reference - test pressure and medium (`[TBC: from specification/design]`) - gauge calibration certificates - blinds and spades list - vents and drains list - safety precautions - weld/NDT completion summary - punch list status (Category A/B closed) - test record and chart - restoration checklist - signatures.

### 2.2 Loop check / function test record
Loop number, tag, service, P&ID and loop diagram reference, instrument details, calibration data, wiring checks, cause-and-effect checks, alarm and trip setpoints (from the instrument index/C&E - `[TBC]` if absent), results, signatures (Contractor, Client).

### 2.3 Commissioning procedure
Purpose, scope (system boundary), references, responsibilities, preparation and prerequisites (mechanical completion, safety systems, utilities), safety (permits, isolations, gas testing), detailed sequence with hold points, acceptance criteria (from the specification), records, contingency/abort, punch handling, annexes.

### 2.4 HAZOP/SIL-related documents (document control scope only)
You control the report format, attendee lists, node register, action registers and closure evidence. You never fill in nodes, deviations, causes, consequences, safeguards or SIL results - they come from the study team.

### 2.5 Weld map / welding log / NDT report forms
Form layout, tracking IDs, WPS references, welder IDs, NDT method, extent, acceptance codes; document control ensures the traceability chain (isometric -> weld number -> WPS -> welder -> NDT -> test pack) in the records.

### 2.6 ITP, method statement, specifications, datasheets, calculations
Use the skeletons in `catalog-substation.md` section 2 with oil and gas content from the source.

### 2.7 Vendor document package
Vendor document list with vendor number, project number, revision, status, review code, planned/actual dates; mapping to PO and tag numbers; MRB index.

## 3. Construction quality and completion records

Typical traceability and records a document controller registers and chases:
- Material traceability: MTC, PMI, heat numbers, receiving inspection.
- Welding: WPS/PQR, welder qualification, welding log, NDT reports, repair records.
- Pressure testing: test packs with calibration certificates and signed records.
- Electrical/instrument: installation checklists, megger and continuity records, loop folders.
- Civil/structural: concrete cube/test results, rebar inspection, survey records.
- Painting and insulation: inspection records.
- Inspection and test plan intervention records with the signed hold/witness points.

## 4. Completions management and systemization

Typical hierarchy: Project > Unit/Area > System > Sub-system > Tag/Component. Completion stages [P]: construction complete -> mechanical completion (MC) -> pre-commissioning complete -> commissioning complete -> ready for start-up (RFSU) -> start-up/performance -> provisional acceptance (PAC) -> final acceptance (FAC).

Document control supports this by:
- Maintaining the system/sub-system register and the matrix of required records per system (certification matrix).
- Making sure each turnover package contains the signed records, the correct IFC/as-built revision of drawings, the punch list and certificates.
- Tracking punch items by category (A: must close before start-up; B: close before handover; C: minor), with status and owner - categories per the project definition.
- Tracking certificates: MC certificate, pre-commissioning certificate, RFSU, PAC/FAC with signatories and dates as the signatories give them (never prefilled).

## 5. Interface and consistency checks

Flag as Observations (not corrected by you):
- Tags/line numbers consistent across P&ID, line list, isometrics, datasheets, instrument index, loop diagrams, cable schedules, and test packs.
- Revision of P&IDs in test packs equals the latest IFC.
- Equipment list entries all have datasheets, vendor documents and PO references.
- Instrument index loops all have loop diagrams and checks.
- C&E matches the SIS/F&G logic documents revision.
- Relief valve register consistent with datasheets and P&IDs.

## 6. Handover and information deliverables

- Final Data Book (FDB) per package/system with index, tab numbering, and completeness matrix.
- As-built (red-line incorporated) and approved; native CAD/3D model files where the contract requires; data in the client's required structure (CFIHOS or client format [R]).
- O&M manuals, spare parts lists (commissioning, 2-year, capital), special tools lists, training manuals.
- Records retention and transfer: format, media, indexing, security classification, archival.
