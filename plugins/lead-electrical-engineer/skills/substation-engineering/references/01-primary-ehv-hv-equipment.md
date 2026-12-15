# Module 01 — Primary EHV/HV Equipment & Switchyard Engineering (66 kV–725 kV)

Reference for `/substation-lead` and `substation-engineering`. Covers primary electrical design from 66 kV up to 725 kV (800 kV class Um = 725–800 kV) across GIS, AIS, Hybrid/MTS substations and Power Plant GSU/IPB switchyards.

---

## 1. System Voltage Classes & Insulation Levels (IEC 60071-1 / IEC 62271-1 / SPLN)

Always confirm exact contract `Um`, `LIWV (BIL)`, `SIWV (BSL)`, `PFWV`, and altitude/pollution derating. Representative IEC 60071-1 ranges (confirm project grid code / SPLN requirement — **DECISION GATE**):

| Nominal Un (kV) | Highest Um (kV) | Typical LIWV / BIL (kVp) | Typical SIWV / BSL (kVp) | Typical Short-Time Withstand Ik (kA) | Typical Duration tk (s) | Common Grid Context |
|---|---|---|---|---|---|---|
| 66 / 70 | 72.5 | 325 | N/A (Range I) | 25 / 31.5 / 40 | 1 or 3 | Sub-transmission, industrial, PLN 70 kV |
| 110 / 132 | 123 / 145 | 550 / 650 | N/A (Range I) | 31.5 / 40 / 50 | 1 or 3 | Regional transmission, IPP switchyard |
| 150 | 170 | 750 | N/A (Range I) | 31.5 / 40 / 50 | 1 or 3 | PLN Indonesia HV Grid (150 kV) |
| 220 / 230 | 245 | 950 / 1050 | N/A (Range I) | 40 / 50 / 63 | 1 or 3 | International EHV transmission |
| 275 | 300 | 1050 | 850 | 40 / 50 / 63 | 1 or 3 | PLN Sumatera/Kalimantan EHV, Malaysia/UK |
| 380 / 400 | 420 | 1300 / 1425 | 1050 | 50 / 63 | 1 or 3 | European / GCC / Intertie EHV |
| 500 | 525 / 550 | 1425 / 1550 | 1050 / 1175 | 50 / 63 / 80 | 1 or 3 | PLN JAMALI EHV Backbone (500 kV) |
| 700 / 725 / 765 | 725 / 800 | 1800 / 1950 / 2100 | 1300 / 1425 / 1550 | 50 / 63 / 80 | 1 or 3 | Ultra-EHV Backbone (Range II) |

**Key Primary Rating Traps (Verify Every Time):**
- **Peak Withstand (`ip`):** Standard IEC 62271-1 factor is `2.5 × Ik` (50 Hz, τ = 45 ms) or `2.6 × Ik` (60 Hz). Near **power plant GSU / high X/R (> 17)**, DC time constant τ can reach **75–120 ms**, requiring `ip = 2.7 × Ik` and **delayed current zero** evaluation for Generator Circuit Breakers (IEC/IEEE 62271-37-013) or high-X/R switchyard breakers!
- **Altitude Correction:** Above 1,000 m ASL, external air insulation (AIS, GIS air bushings) requires IEC 60071-2 atmospheric correction (`Ka = exp(m × (H - 1000) / 8150)`). Internal GIS SF6 insulation is sealed and unaffected by altitude, **except** air-to-SF6 bushings and cooling dissipation.
- **Pollution & Creepage (IEC 60815-1/-2/-3):** Classify Site Pollution Severity (SPS: Light / Medium / Heavy / Very Heavy — e.g., coastal/industrial Indonesian sites frequently require 31 mm/kV USCD or silicone rubber composite sheds).

---

## 2. Switchgear Technology & Busbar Topology (**DECISION GATES**)

### 2.1 Technology Selection (GIS vs AIS vs Hybrid/MTS)
- **AIS (Air-Insulated Switchgear):** Lowest CapEx, visual air-gap isolation, easy multi-vendor brownfield expansion, highest land footprint, exposed to coastal salt/industrial pollution & wildlife.
- **GIS (Gas-Insulated Switchgear — IEC 62271-203):** 10–20% of AIS footprint, immune to external pollution, high reliability, mandatory for dense urban/data-centre/coastal EHV sites. **Brownfield critical constraint:** GIS bays are OEM-proprietary; extending an existing GIS requires either the original OEM or a bespoke **GIS-to-GIS adapter/transition module** (or cable/GIB transition) with matched gas barrier, thermal expansion bellows, and mechanical/seismic interface!
- **Hybrid / Pass / MTS (Mixed Technology Switchgear):** GIS CB+DS+ES+CT module with AIS air busbars — strong brownfield upgrade option when replacing aged AIS breakers inside tight bay widths.
- **Insulating Gas Choice (DECISION GATE):** Conventional SF6 (high GWP, strict IEC 62271-4 handling & leakage ≤ 0.5%/yr per compartment) vs **SF6-free alternatives** (C4-FN / g3 fluoronitrile mix, C5-FK, or Clean Air + Vacuum Interrupter up to 145–420 kV). Note footprint, cold-climate liquefaction limits, and utility maintenance fleet readiness.

### 2.2 Busbar Configuration Selection (**DECISION GATE**)
| Scheme | Typical Voltage | Reliability & Maintenance | Brownfield Expansion & Complexity |
|---|---|---|---|
| **Single Busbar (with Bus Section)** | 66–150 kV (non-critical / radial) | Bus fault drops half the station | Simple, minimal bays, lowest cost |
| **Double Busbar (Single CB + Bus Coupler)** | 70–275 kV (PLN 150 kV standard) | Bus maintenance without feeder outage; CB maintenance causes feeder outage unless bypass/transfer bus added | Standard utility balance; requires careful bus-zone CT overlap |
| **Double Busbar + Transfer Bus** | 150–275 kV | Allows CB maintenance without feeder outage via Transfer CB | Extra disconnector & protection transfer switching complexity |
| **One-and-a-Half Breaker (1.5 CB)** | 275–725 kV (PLN 500 kV standard, Power Plants) | Any bus or CB fault/maintenance leaves all circuits energized; no bus transfer switching | High CB count, diameter-based expansion, complex CB auto-reclose leader/follower & Tee-zone protection |
| **Double Busbar Double Breaker (DBDB)** | 400–725 kV / Nuclear / Tier-IV Critical | Highest reliability & simplest protection | Highest CapEx and footprint |
| **Ring Bus** | 132–345 kV (up to 6 circuits) | Good reliability for small stations; convertible to 1.5 CB | Awkward to expand beyond 6 terminals without opening ring |

---

## 3. GIS Detailed Engineering (66 kV–725 kV, IEC 62271-203)

- **Enclosure Type (DECISION GATE):** Three-phase enclosed (typical ≤ 170 kV, compact, lower eddy losses in steelwork) vs Single-phase isolated phase enclosed (mandatory ≥ 245–725 kV, eliminates internal phase-to-phase faults, simplifies single-pole autoreclose and large clearances).
- **Gas Compartment Partitioning (DECISION GATE):**
  - Separate gas-tight barrier insulators between: Main Busbars, Disconnector/Earthing Switch compartments, Circuit Breaker interrupter chamber (higher SF6 pressure, e.g., 6–7 bar abs vs 4.5–5.5 bar abs for busbar), CT/VT compartments, and Cable/SF6-Air termination chambers.
  - **Brownfield Rule:** Adding a future bay MUST NOT require de-energizing both main busbars! Specify **service-continuity / dismountable link / gas-buffered extension flanges** (IEC 62271-203 Annex / utility continuity categories) on busbar ends.
- **Density Monitoring & Relief:** Temperature-compensated SF6 density relays (2-stage: Stage 1 Alarm, Stage 2 Trip/Lockout — **DECISION GATE:** Trip vs Alarm-only on busbar compartments!), bursting/rupture discs oriented away from walkways/LCCs with deflector hoods, and accessible gas-filling ports (DILO DN20/DN8).
- **VFTO (Very Fast Transient Overvoltages) & Earthing:** Disconnector switching in ≥ 245–725 kV GIS generates nanosecond-rise VFTOs (up to 2.0–2.5 pu) causing Transient Enclosure Voltage (TEV). Require short, wide, low-inductance high-frequency bonding straps from GIS enclosures to the earthing mat at every support frame, coaxial/shielded secondary cables grounded at BOTH ends for EMC, and insulated flanges only where explicitly calculated for circulating current control (with surge voltage limiters across insulated joints).
- **Enclosure Induced Currents & Grounding:** Continuous multipoint bonding of single-phase GIS enclosures so return currents cancel external magnetic fields and keep touch voltage ≤ 50 V (normal) / IEEE 80 limits (fault).
- **GIB (Gas-Insulated Busduct) / GIL:** Thermal expansion bellows, sliding/fixed supports, fire-rated wall penetrations, and overhead crane / monorail access for CB interrupter withdrawal.

---

## 4. Major Primary Equipment Specifications

### 4.1 High-Voltage Circuit Breakers (IEC 62271-100)
- **Operating Mechanism:** Spring-spring, hydraulic-spring, or motor-drive; rated operating sequence `O - 0.3 s - CO - 3 min - CO` (for rapid auto-reclose).
- **Endurance & Switching Classes (DECISION GATE):** Mechanical class M1 (2,000 ops) vs **M2 (10,000 ops)**; Electrical class E1 vs E2; Capacitive switching class **C2** (very low restrike probability — mandatory for shunt capacitor banks, unloaded EHV cables/lines).
- **Pole Operation (DECISION GATE):** Three-pole ganged (≤ 150/170 kV typical) vs **Single-pole independent operating mechanism (IPO)** (mandatory ≥ 275–725 kV for single-phase auto-reclosing and Controlled Switching / Point-on-Wave (POW) synchronization for transformer inrush, shunt reactor chopping, and capacitor bank energization).
- **Pre-Insertion Resistors (PIR) / Controlled Switching:** Required at 500–725 kV on long EHV lines to limit switching overvoltages (SIWV coordination).
- **Trip Coils:** Dual independent trip coils (TC1 fed from DC System 1, TC2 fed from DC System 2) with continuous Trip Circuit Supervision (TCS, pre- and post-close).

### 4.2 Disconnectors & Earthing Switches (IEC 62271-102)
- **AIS Types:** Center-break, double-break, pantograph / semi-pantograph (space saving for double-busbar vertical crossovers), vertical-break.
- **Bus-Transfer Switching Capability:** Busbar disconnectors in double-busbar schemes MUST be rated for bus-transfer current switching (typically 80% of Ir at low recovery voltage per IEC 62271-102 Annex B).
- **Earthing Switches:**
  - **Maintenance ES (Class E0):** Zero fault-making capacity; used strictly on isolated busbars/CB sides.
  - **Fast-Acting / Make-Proof Earthing Switch (FES, Class E1/E2):** Rated for full short-circuit making current `ip`; mandatory at **line/cable exits** where accidental energization from remote end or induced coupling is possible!
  - **Induced Current Switching (Class A/B):** Required on EHV parallel transmission lines for electrostatic & electromagnetic induced currents.
- **Interlocking:** Hardwired electromechanical + key-exchange (Kirk/Castell) + SAS/BCU bay/station-wide interlocking (never rely on software interlocking alone!).

### 4.3 Power Transformers, Autotransformers & Power Plant GSU / IPB (IEC 60076 / IEEE C57.12)
- **GSU (Generator Step-Up) vs Transmission Autotransformer (IBT):**
  - GSU: Usually `YNd1` or `YNd11`, OFAF/ODAF/OFWF cooling, off-circuit tap changer (DETC ±2×2.5%) or OLTC depending on grid code reactive capability, direct connection to **Isolated Phase Busduct (IPB, IEEE C37.23)** with Generator Circuit Breaker (GCB, IEC/IEEE 62271-37-013) or unit scheme without GCB.
  - Transmission IBT (e.g., 500/150 kV or 500/275 kV): Autotransformer `YNa0d1` / `YNa0d11` with tertiary stabilizing delta winding (often loaded with shunt reactor / station auxiliary or left buried/earthed on one corner — verify short-circuit withstand of tertiary!).
- **Key Rating & Interface Checks:**
  - Cooling stages (ONAN/ONAF1/ONAF2 or ONAF/OFAF/ODAF), temperature rise (IEC 60076-2: 60 K top-oil / 65 K winding vs tropicalized 50 K / 55 K for 40–45°C Indonesian ambient — **DECISION GATE**).
  - OLTC (MR Reinhausen / ABB) with AVR parallel-operation logic (Master-Follower or Circulating Current), diverter oil surge relay, separate conservator compartment.
  - Bushings: OIP vs RIP (Resin-Impregnated Paper) vs RIS (Resin-Impregnated Synthetics) — oil-free RIP/RIS preferred for fire safety & GIS-to-transformer direct oil-to-SF6 connection.
  - Mechanical protections: Buchholz (alarm + trip), Oil Surge (OLTC), Pressure Relief Device (PRD), Winding & Oil Temperature Indicators (WTI/OTI alarm + trip), Oil Level, Sudden Pressure Relay (SPR), Online DGA + Bushing Capacitance/Tan-Delta monitoring.
  - Neutral Earthing: Solidly earthed (EHV ≥ 150 kV) vs NGR/NER (medium voltage 20/33 kV secondary side to limit earth fault current, e.g., 12 Ω / 40 Ω / 500 A / 1000 A per SPLN).

### 4.4 Instrument Transformers (IEC 61869 Series)
- **Current Transformers (CTs — IEC 61869-2):**
  - **Metering Cores:** Class `0.2S` (tariff/revenue) or `0.5` with low Instrument Security Factor (`FS ≤ 5` or `FS ≤ 10`) to protect meters during faults.
  - **Protection Cores:** `5P20` / `5P30` (overcurrent/general), `PX` / `PXR` (differential, distance — specified by knee-point voltage `Ek`, exciting current `Ie`, secondary resistance `Rct`), `TPY` / `TPZ` (EHV transient performance with high X/R and auto-reclose — anti-remanence air gaps).
  - **CT Location & Overlapping Zones:** Always place CTs on both sides of CBs (or dead-tank / GIS multi-core CTs spanning CB) so busbar protection (87B) and line/transformer protection (87L/87T/21) **overlap across the CB** — zero blind zones!
- **Voltage Transformers (VT / IVT / CVT — IEC 61869-3 & -5):**
  - GIS uses inductive SF6 VTs (watch for **ferroresonance** with CB grading capacitors — specify damping resistor on open-delta core!).
  - AIS EHV lines typically use **CVTs** (Capacitor Voltage Transformers) doubling as PLC (Power Line Carrier) coupling capacitors; check transient subsidence impact on high-speed distance relays (Zone 1).
- **NCIT / LPIT (IEC 61869-6/-8/-9):** Optical/Rogowski CTs and capacitive/optical VTs interfacing directly to IEC 61850-9-2LE / 61869-9 Merging Units — **DECISION GATE** for digital substations.

### 4.5 Surge Arresters (IEC 60099-4 / IEEE C62.11)
- Gapless Metal-Oxide (ZnO) arresters: Station-class (IEC 60099-4 SM/SH, thermal energy rating `Wth` in kJ/kV of Ur, pressure relief class).
- Select Continuous Operating Voltage (`Uc` ≥ `Um / √3 × k_e`), Rated Voltage (`Ur` ≥ TOV capability for earth-fault factor & duration), residual voltage at `10 kA / 20 kA` lightning impulse (`Upl`) and switching impulse (`Ups`) to guarantee IEC 60071 protective margins (≥ 20% lightning, ≥ 15% switching).
- Placement: As close as physically possible to **transformer bushings** and **GIS-to-AIS / cable transitions** (minimize separation distance `L` to limit travelling-wave doubling). Include surge counter + leakage current monitor + insulating base.

### 4.6 HV/EHV Power Cables (66–500 kV, IEC 60840 / IEC 62067)
- Conductor: Copper (Milliken segmented ≥ 1000–1200 mm² to control skin/proximity effect) vs Aluminum; XLPE insulation with longitudinal + radial water blocking (corrugated Al / Pb / Cu laminated sheath) and HDPE/MDPE outer jacket with conductive graphite layer for sheath testing.
- **Sheath Bonding (IEEE 575 — DECISION GATE):** Single-point bonding (short runs + parallel ECC), Solid bonding (short/low-current), or **Cross-bonding** (long EHV runs ≥ 500–1000 m, transposed in 3 minor sections via Link Boxes + Sheath Voltage Limiters SVLs to eliminate circulating sheath currents).
- **Terminations:** Dry-type plug-in GIS terminations (IEC 62271-209), outdoor composite/porcelain terminations, oil-immersed transformer plug-in terminations. Verify **minimum bending radius** (typically 15–20× OD) and pulling tension/sidewall bearing pressure.

---

## 5. AIS Clearances, Conductor Sizing & Mechanical Loading (IEC 61936-1 / IEEE 605)

- **Minimum Phase-to-Earth (`d_pe`) and Phase-to-Phase (`d_pp`) Air Clearances:** Governed by LIWV/SIWV per IEC 61936-1 Table 1/2 (plus altitude factor & conductor swing under wind/short-circuit electromagnetic forces).
- **Safety Clearances (IEC 61936-1 / SPLN / OSHA / NFPA 70E):**
  - Basic value + 2.25 m (minimum height of lowest live unscreened part above walkway/road = `clearance + 2.25 m`, or road vehicle envelope + clearance).
  - Horizontal work clearance to adjacent energized bays during **brownfield maintenance/expansion** (`D_L` live limit + `D_V` ergonomic/working zone per EN 50110 / IEC 61936-1).
- **Busbar Conductors:** Rigid Aluminum Tube (6063-T6 / 6101) — verify **aeolian vibration** (install damping cable inside tube), thermal expansion joints, and **short-circuit cantilever/beam force** (IEC 60865-1 / IEEE 605); vs Stranded Twin/Quad AAC/ACSR/TACSR conductors — verify sag-tension, bundle pinch force, and phase-to-phase clashing under fault.
- **Gantries & Equipment Supports:** Coordinate peak tension, conductor wind/ice (if applicable), seismic ground acceleration (SNI 1726 / IEEE 693 High Seismic), and circuit breaker dynamic tripping reaction loads with Civil/Structural (see Module 07).
