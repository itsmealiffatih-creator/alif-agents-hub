---
name: substation-engineering
disable-model-invocation: true
description: Comprehensive EHV/HV substation (66–725 kV GIS/AIS/Hybrid) and power plant switchyard engineering reference library spanning fiber connectors to 725 kV GIS under IEC, IEEE/ANSI, NFPA, SPLN/SNI/PUIL, and CIGRE.
---

# EHV/HV Substation & Power Plant Switchyard Engineering Knowledge Base

Master engineering reference paired with `/substation-lead`. Load **only the module(s)** matching the active engineering branch to preserve context sharpness while retaining full 25-year Lead Electrical Engineer technical depth.

## Reference Modules (Disclosed on Demand)

| # | Module File | Load When Working On |
|---|---|---|
| 01 | [`references/01-primary-ehv-hv-equipment.md`](references/01-primary-ehv-hv-equipment.md) | 66–725 kV GIS/AIS/Hybrid busbar schemes, GSU/IPB/Transformers, CB/DS/ES/FES, CT/VT/CVT/NCIT, Surge Arresters, SF6/SF6-free gas zoning, GIB/Busducts, HV/EHV XLPE/OF cables, clearances, BIL/SIL, creepage |
| 02 | [`references/02-secondary-pac-iec61850-fiber.md`](references/02-secondary-pac-iec61850-fiber.md) | Protection philosophy (87L/87T/87B/87G/21/67/50BF/79/25/81), Main 1/2 segregation, CT/VT core sizing (5P/PX/TPY), tripping/lockout (86), DC schematics, IEC 61850 (GOOSE/SV/MMS/PRP/HSR/PTP), SCADA/RTU, OPGW/SDH/MPLS-TP, **fiber optic cables, LC/SC/ST/FC-APC vs UPC connectors, fusion splicing, ODF, attenuation budget, terminals & ferrules** |
| 03 | [`references/03-auxiliary-dc-ac-grounding-fire.md`](references/03-auxiliary-dc-ac-grounding-fire.md) | Station Service Transformers (SST), LV ACDB (400/230V), Dual 110/220/125V DC & 48V Telecom DC (IFC IEEE 485/1115 multi-section matrix, IEEE 1184 UPS W/cell, IEEE 946 charger & DC SC, IEC 62485-2/IEEE 1635 H₂ vent, NFPA 70E D.5 DC arc flash), UPS/EDG/Black-start, Grounding Grid (IEEE 80 / IEC 61936-1), Lightning Protection (IEC 62305 / IEEE 998), Fire Protection & Oil Containment (NFPA 850/851/15/72/2001, IEEE 979/980), HVAC/SF6 monitoring |
| 04 | [`references/04-power-system-studies.md`](references/04-power-system-studies.md) | Load Flow, Short-Circuit (IEC 60909 / ANSI C37), Insulation Coordination & VFTO/TRV (IEC 60071), Protection Coordination & CT Saturation, Arc Flash (IEEE 1584 / NFPA 70E), Grounding & EPR/Transfer Potential, Cable Ampacity & Sheath Bonding (IEC 60287 / IEEE 575), Ferroresonance, Harmonics, Dynamic Stability |
| 05 | [`references/05-standards-matrix-iec-ieee-nfpa-spln.md`](references/05-standards-matrix-iec-ieee-nfpa-spln.md) | Governing standards hierarchy, clause-area map across **IEC, IEEE/ANSI, NFPA, SPLN/SNI/PUIL/PLN Grid Code, and CIGRE**, plus conflict-resolution protocol |
| 06 | [`references/06-brownfield-lifecycle-cutover-commissioning.md`](references/06-brownfield-lifecycle-cutover-commissioning.md) | Brownfield site forensic audit, GIS tie-in adapter flanges, live-bus safety clearances, gas compartment isolation, hot-panel CT/trip isolation, outage sequencing, switching sheets, FAT/SAT/Pre-commissioning, Energization, Soak Test & As-Built Handover |
| 07 | [`references/07-deliverables-drawings-interfaces.md`](references/07-deliverables-drawings-interfaces.md) | Master Deliverable List (MDL), SLDs, GA/Sections/Earthing/Trench Layouts, AC/DC Schematics, Cable/Wiring/Fiber Patch Schedules, Civil/Structural/Geotech/HVAC/Fire ICDs, BoQ/MTO & Technical Bid Evaluation (TBE) |

## Cross-Discipline Physical Traceability Chain (Never Break This Chain)

Every change at either extreme propagates across the entire substation. Always verify upstream and downstream impacts before locking a decision:

```text
725 kV GIS / AIS Primary Fault & Load Envelope (Module 01 & 04)
  ├──► Primary Switchgear Rating (Um, Ir, Ik/tk, ip, LIWV/SIWV, SF6 Zones)
  │     └──► Civil/Structural Loads (Static, Dynamic CB Reaction, Seismic, GIS Floor Flatness) (Module 07)
  ├──► Instrument Transformers (CT Cores: 5P/PX/TPY/0.2S; VT/CVT Cores: 3P/0.2) (Module 01 & 02)
  │     └──► Marshalling Kiosk (MK) / LCC Terminals, Shorting Links, Shielded Control Cables (Module 02)
  │           └──► Main 1 & Main 2 Protection Relays, Trip Coils 1 & 2, 86 Lockout, 50BF (Module 02)
  │                 └──► IEC 61850 Station/Process Bus & Teleprotection Fiber Link
  │                       └──► Fiber Patch Cord (OS2/OM4) → LC/SC-APC/UPC Connector → ODF Splice Tray → OPGW (Module 02)
  ├──► Station Auxiliaries: Dual DC Banks (IEEE 485) + Dual ACDB + UPS + EDG (Module 03)
  ├──► Grounding Grid (IEEE 80 Touch/Step/EPR) + Lightning Shielding + Fire/Oil Barriers (Module 03)
  └──► Brownfield Tie-In, Outage Sequencing, Live-Work Controls & FAT/SAT/Energization (Module 06)
```

## Universal Non-Negotiables Across All Modules

1. **Decision-Gate Discipline:** Every option marked `DECISION GATE` inside any reference module MUST be presented to the user with standards basis, trade-offs, brownfield impact, and Lead EE recommendation — then held until the user decides.
2. **Zero-Fabrication Rule:** Never fabricate a standard edition, clause number, OEM rating, fault level, soil resistivity, or site measurement. Tag unverified parameters `[HOLD — Verify from Contract / Site Survey / OEM Datasheet]`.
3. **Unit & Case Precision:** Never compare rms vs peak, 1 s vs 3 s, nominal Un vs highest Um, or normal vs emergency ratings without explicit conversion and case labeling.
4. **Brownfield First:** Assume existing drawings are outdated until field-traced; check existing busbar ratings, gas zones, DC capacity, CT saturation margins, and outage windows before finalizing any addition.
