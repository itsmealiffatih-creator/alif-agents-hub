# Module 05 — Standards Cross-Reference Matrix (IEC, IEEE/ANSI, NFPA, SPLN/SNI/PUIL & CIGRE)

Reference for `/substation-lead` and `substation-engineering`. Provides the governing framework across international and Indonesian utility/power-plant codes.

> **ZERO-FABRICATION RULE:** Standards are periodically revised. Never invent an unverified edition year or sub-clause number. At Phase 0 (`DEC-001`), lock the **Project Governing Standards Hierarchy** and confirm exact contract editions — flag any unverified edition as `[HOLD — Confirm Edition from Contract Spec]`.

---

## 1. Governing Hierarchy & Conflict-Resolution Protocol (**DECISION GATE**)

When a project spans multiple codes (common on Indonesian EPC / IPP / Data-Centre substations connected to PLN), standards can disagree (e.g., SPLN 3 s withstand vs IEC 1 s default; NFPA 850 transformer wall spacing vs IEC 61936-1; IEEE 80 vs IEC 61936-1 touch voltage curves; PUIL vs IEC 60364 color codes).

At Phase 0 (`DEC-001`), ask the user to lock the **Conflict-Resolution Rule**:
- **Option A — Indonesian Utility / PLN Dominant:** Indonesian Statutory Law & Grid Code (Permen ESDM / Aturan Jaringan) → **SPLN & Kepdir PLN** → **SNI / PUIL** → **IEC** → **IEEE / NFPA / CIGRE** (where SPLN/IEC is silent).
- **Option B — International EPC / Most-Stringent Rule:** Statutory Local Law → Project Contract Technical Specification → **Most Stringent Requirement** among IEC, IEEE, NFPA, and SPLN/SNI.
- **Option C — International IEC/IEEE/NFPA Dominant:** IEC primary + IEEE/NFPA for grounding, arc flash, battery sizing, and fire protection; SPLN/SNI applied strictly at the utility interconnection boundary.

Whenever two standards conflict during design, **STOP and raise a Decision Gate** showing both requirements side-by-side!

---

## 2. Master Multi-Standard Cross-Reference Matrix

| Engineering Domain | IEC Standards | IEEE / ANSI Standards | NFPA Standards | SPLN / SNI / PUIL / Indonesia Grid Code | CIGRE / Other |
|---|---|---|---|---|---|
| **Substation Design & Clearances (> 1 kV)** | IEC 61936-1 (AC installations > 1 kV), IEC 60865-1 (SC mechanical effects) | IEEE 605 (Bus design), IEEE 1427 (Clearances), NESC C2 | NFPA 70 (NEC Art. 490/110), NFPA 70E (Safety) | **SPLN T5.004 / SPLN T5.003** (GI/GIS design guidelines — confirm latest Kepdir PLN), **Aturan Jaringan Tenaga Listrik** (Permen ESDM 20/2020 — JAMALI, Sumatera, Sulawesi, Kalimantan) | CIGRE TB 481, TB 587 (GIS/AIS) |
| **HV/EHV Switchgear & GIS (66–725 kV)** | IEC 62271-1 (Common), -100 (CB), -102 (DS/ES), -203 (GIS > 52 kV), -209 (Cable conn), -4 (SF6 handling), -37-013 (GCB) | IEEE C37.04 / .06 / .09 / .010 (AC CB), C37.122 / C37.122.1 (GIS), C37.23 (IPB) | NFPA 850 (GIS fire/smoke egress) | **SPLN T3.001 / SPLN T3.003 / SPLN T3.004** (HV Switchgear, CB, DS, GIS specs — confirm exact number/year in contract) | CIGRE TB 513 (VFTO), TB 802 (SF6-free), TB 602 (GIS extension) |
| **Power Transformers & Reactors** | IEC 60076-1 to -22 (Power Tx, Temp Rise, Insulation, SC, Loading Guide -7, Dry -11, Sound -10), IEC 60214 (OLTC), IEC 60296 (Oil), IEC 61099 (Ester) | IEEE C57.12.00 / .90 / .91 (Loading), C57.104 (DGA), C57.131 (OLTC) | NFPA 850 / 851 (Fire separation & protection), NFPA 15 (Water deluge) | **SPLN D3.002 / SPLN T3.007 / Kepdir PLN** (IBT & Power Transformer specs, losses, tropical temp rise) | CIGRE TB 642 (Reliability), TB 771 (DGA) |
| **Instrument Transformers (CT / VT / CVT / NCIT)** | IEC 61869-1 (General), -2 (CT), -3 (IVT), -5 (CVT), -6/-8/-9 (LPIT/Digital) | IEEE C57.13 (Instrument Tx), C37.110 (CT application for relaying) | — | **SPLN T3.005 / T3.006** (CT & VT/CVT specs — confirm edition) | CIGRE TB 413 (Transient CT) |
| **Surge Arresters & Insulation Coordination** | IEC 60071-1/-2/-4 (Insulation Coord), IEC 60099-4 (ZnO Arresters), IEC 60815-1/-2/-3 (Pollution/Creepage) | IEEE C62.11 (Arresters), C62.22 (Application), IEEE 1313.1/.2 | — | **SPLN T5.001** / Grid Code Insulation & Arrester specs | CIGRE TB 544 (Arrester), TB 839 |
| **Short-Circuit & Power Studies** | IEC 60909-0 to -4 (SC), IEC 61000-3-6/-7 (Harmonics/Flicker) | IEEE 399 (Brown Book), IEEE 551 (Violet Book), IEEE 519 (Harmonics), C37.010 | NFPA 70E (Arc flash safety) | **Aturan Jaringan (Grid Code)** — Fault level, voltage/freq limits, LVRT/HVRT, reactive capability | CIGRE TB 766 |
| **Protection, Control & Relaying (PAC)** | IEC 60255 series (Measuring relays & protection), IEC 60834-1 (Teleprotection) | IEEE 242 (Buff Book), C37.2 (Device numbers), C37.90 (EMC/Surge), C37.91 (Tx), C37.97 (Bus), C37.113 (Line), C37.102 (Gen) | — | **SPLN T5.002 / Kepdir PLN Proteksi Sistem Transmisi** (Main 1/2 philosophy, fault clearing times, auto-reclose, 50BF) | CIGRE TB 660, TB 463 |
| **SAS, IEC 61850, SCADA & Cybersecurity** | IEC 61850-1 to -10 (Ed 2.0/2.1), IEC 62439-3 (PRP/HSR), IEC 60870-5-101/-104, IEC 62351 / 62443 (Cyber) | IEEE 1588v2 / C37.238 (PTP), IEEE 1815 (DNP3), IEEE C37.118 (PMU), IEEE 1613 (Env) | — | **SPLN S3.001 / S3.002 / S5.001** (SCADA, SAS, IEC 61850, Teleinformasi PLN P2B/UP2B) | CIGRE TB 760 (Process Bus) |
| **Telecom, OPGW & Fiber Optics** | IEC 60794 (FO cables), IEC 61753 / 61754 (FO connectors), IEC 61300-3-35 (End-face inspection), ITU-T G.652.D / G.655 / G.657 | IEEE 1138 (OPGW), IEEE C37.94 (Optical teleprotection), TIA-568 / TIA-598 | NFPA 70 Art. 770 (Optical fiber cables & raceways) | **SPLN S3.003 / SPLN T3.0xx** (OPGW, FO, Teleprotection specs) | CIGRE TB 424 |
| **HV/EHV & LV Power/Control Cables** | IEC 60840 (30–150 kV), IEC 62067 (> 150–500 kV), IEC 60287 (Ampacity), IEC 60949 (SC thermal), IEC 60502 (LV/MV), IEC 60332-3 (Flame retardancy) | IEEE 575 (Sheath bonding), IEEE 400 (Field testing), ICEA S-108-720 | NFPA 70 (NEC), NFPA 850 (Cable fire stops/barriers) | **SPLN K5.001 / SPLN D3.010 / PUIL 2020 (SNI 0225:2020)** | CIGRE TB 490, TB 797 |
| **Aux AC, LV Switchgear, DC, Batteries & EDG** | IEC 60364 (LV Inst), IEC 61439-1/-2 (LV Assemblies), IEC 60896 (Lead-acid), IEC 60623 (Ni-Cd), IEC 62485-2 (Battery room safety & H₂ vent), IEC 62040 (UPS) | IEEE 485-2020 (Lead-acid sizing), IEEE 1115-2014 (Ni-Cd sizing), IEEE 946 (DC aux systems & DC SC), IEEE 1184 (UPS constant-power sizing), IEEE 1635 / ASHRAE 21 (Battery room ventilation) | NFPA 110 (Emergency standby power/EDG), NFPA 70, NFPA 70E Annex D.5 (DC Arc Flash) | **PUIL 2020 (SNI 0225:2020)**, **SPLN D3.xxx / T3.xxx** (DC 110V/48V, Battery & Charger specs) | — |
| **Grounding & Lightning Protection** | IEC 61936-1 / EN 50522 (Earthing > 1 kV), IEC 62305-1 to -4 (Lightning & SPD) | IEEE 80 (AC Substation Grounding), IEEE 81 (Soil & Earth testing), IEEE 998 (Direct lightning shielding) | NFPA 780 (Lightning protection) | **PUIL 2020**, **SNI 03-7015** (Lightning), **SPLN T5.003 / T5.004** | CIGRE TB 749 |
| **Fire Protection, Oil Containment & Arc Flash** | IEC 61936-1 Clause 8 (Fire & Oil Containment) | IEEE 979 (Substation Fire Protection), IEEE 980 (Oil Containment), IEEE 1584-2018 (Arc Flash) | **NFPA 850** (Electric Generating Plants & HV Converter/Substations), **NFPA 851** (Hydro), **NFPA 15** (Water Spray), **NFPA 20** (Fire Pumps), **NFPA 72** (Fire Alarm), **NFPA 2001** (Clean Agent), **NFPA 70E** | **SNI 03-3985 / SNI 03-1745** (Fire Alarm/Hydrant), Permen PUPR / Permenaker K3 Listrik | FM Global DS 5-4 (Transformers) |
| **Seismic & Civil-Electrical Interface** | IEC 62271-207 / IEC TS 62271-210 (Seismic HV switchgear) | IEEE 693 (Seismic Design of Substations) | NFPA 13/15 seismic bracing | **SNI 1726:2019** (Indonesian Seismic Code — High Seismic Zones!) | — |

---

## 3. Indonesian Utility / PLN Specific Practical Notes (When SPLN / Grid Code Applies)

Always verify the **latest active Kepdir PLN / SPLN edition** on the project transmittal (flag `[HOLD]` if not supplied):
- **Standard PLN Transmission Voltages:** `70 kV` (Um 72.5), `150 kV` (Um 170, Ik typically 31.5–40–50 kA / 3 s), `275 kV` (Um 300, Ik 40–50 kA / 3 s), `500 kV` (Um 525/550, Ik 50–63 kA / 3 s).
- **Fault Clearing Times (Grid Code JAMALI / Sumatera):** Typical maximum total fault clearing time (relay + CB) is `80–100 ms` at 500 kV, `100–120 ms` at 275 kV, `120–150 ms` at 150 kV (confirm exact regional Grid Code table!).
- **Typical PLN Protection Segregation:** 500 kV & 275 kV require full Main 1 + Main 2 independent relays, Dual DC (110 VDC), Dual Trip Coils, independent 87B, 50BF, and redundant teleprotection (OPGW diverse paths); 150 kV lines typically require Main (87L or 21) + Backup (21/67N/51N) or Dual Main for backbone/GIS/data-centre interconnections.
- **Tropical Site Conditions:** Ambient max `40°C` (24-hr avg `35°C`), relative humidity up to `95–100%` (mandatory anti-condensation space heaters with hygrostats/thermostats in ALL outdoor kiosks, GIS LCCs, and marshalling boxes!), heavy coastal salt pollution (`31 mm/kV` USCD), and high seismic zone (`SNI 1726` / `IEEE 693 High`).
- **Grid Connection Approval Gates:** **SLO (Sertifikat Laik Operasi)** statutory commissioning certification + **Uji Laik Operasi (ULO)** + **P2B/UP2B SCADA point-to-point witness** + **Re-setting & Proteksi approval** before energization!
