# Singapore 230 kV / 400 kV Siemens Energy 8DQ1 GIS Substation — Primary & EPC Interface Reference

> Distilled from real Siemens Energy Transmission Solutions EPC drawing registers for Singapore **8DQ1 GIS** projects (230/66 kV ESS & 400 kV GIS substations interfacing with **SP PowerGrid / EMA Singapore**).
> Always confirm exact project ratings (`Ur`, `BIL`, `Ik''`, `In`, busbar scheme, SF₆ vs clean-air, transformer scope) against the project Contract Specification and factory 8DQ1 Technical Data Sheet — never assume catalogue figures.

---

## 1. Siemens Energy 8DQ1 GIS — Primary Engineering Profile

- **Series**: Siemens Energy **8DQ1** single-phase encapsulated GIS (HV/EHV family covering 230 kV / `Um = 245 kV` up to 550 kV; confirm exact project `Um`, `Ir`, `Ik`, `ip`, `BIL`, `PF` withstand, and `tk = 1 s / 3 s` against contract spec & 8DQ1 Type Test Reports).
- **Typical Singapore Busbar Topologies**:
  - **1½ Circuit Breaker (Breaker-and-a-Half)** in **Diameters** (`D01`, `D02`, `D03` or `C01`, `C02`, `C03`) with 3 bays/CBs per diameter (`D01A`, `D01B`, `D01C` or `C01-1`, `C01-2`, `C01-3`), connecting **SPPG Feeders**, **Power Transformers / GSUTs / UATs**, or **BESS** bays.
  - **Double Busbar** (where specified by utility/industrial client) with Bus Coupler / Bus Sectionalizer.
- **Core Primary GIS Deliverables (Mandatory Package)**:
  1. **Overall & Voltage-Level SLDs**: `Overall SLD`, `230 kV SLD`, `Protection SLD`, `Gas Compartment SLD`, `Metering Scheme SLD`.
  2. **230 kV GIS Technical Specification, BOM & Type Test Reports**: Include **230 kV GIS Type Test Report** AND **230 kV GIS Cable Box Type Test Report** (IEC 62271-203 & IEC 62271-209).
  3. **GIS Gas Compartment SLD**: Maps every gas-tight barrier insulator, SF₆ compartment volume/pressure, density monitor (`Alarm Stage 1` / `Lockout Stage 2`), rupture disc / pressure relief vent direction (away from operator walkways!), and future bay extension gas-zone isolation boundary.
  4. **Mechanical Key Interlock Diagram**: Captures Castell/mechanical key interlocks between circuit breakers, disconnectors, maintenance earth switches, high-speed earth switches, and HV cable test access/transformer compartments.
  5. **GIS Earthing Plan & SLD + Earthing BOM + Earthing Material Spec**: High-frequency VFTO bonding across GIS enclosure flanges, dedicated GIS enclosure earthing risers to station earth mesh, aluminum-to-copper bimetallic transitions, and short-circuit return path continuity (preventing circulating enclosure currents across single-phase encapsulations where applicable per OEM design).
  6. **Special Tools List, Mandatory Spare Parts List, Storage/Handling/Preservation Guidelines, Erection Manual & O&M Manual** — including **DILO SF₆ gas handling cart & SF₆ leak detector** specifications.

---

## 2. Civil, Structural & Building Services Interfaces (HIGHEST EPC Revision Risk!)

In Singapore multi-storey indoor GIS substations (e.g., Cable Basement / Cable Cellar at `EL+4.25` / `EL+8.25`, GIS Switch Room above, Relay & Battery Rooms adjacent/above), civil–electrical interface drawings drive **7–13 revision cycles** if not locked early. Always prioritize:

| Deliverable | Key Technical Checks for Lead EE |
|---|---|
| **GIS Room Layout & Section** *(6–10 revs)* | Verify bay pitch, **overhead EOT crane hook height & lifting capacity**, crane rail end-approach over end bays & unloading bay, minimum front/rear operator walkways, SF₆ rupture disc vent clearance, and future bay expansion space. |
| **GIS Requirement for Civil Work & Building Services / Loading Data** *(7+ revs)* | Static & dynamic (short-circuit / CB switching impact) point loads on floor slab, flatness/levelness tolerance of GIS floor (`mm/m`), ventilation & **SF₆ low-level exhaust extraction** (SF₆ is heavier than air!), dehumidification/ACMV, crane loads, and fire-rated compartmentation. |
| **GIS Embedded Plate / Base Plate Plan & Section** | Exact anchor channel/embedded steel plate coordinates, tolerances, weld/grout details, and base-plate installation method statement (`MS`) — MUST freeze before civil slab pour! |
| **GIS Opening Plan & Section** | Floor slab cutouts for **230 kV HV cable sealing ends**, LV control/secondary cable trenches, and busduct/GIS penetration sleeves — coordinate fire-stopping (`MS Fire Stopper Work`) on every slab penetration! |
| **GIS Maintenance Platform & Steel Support** | Safe operator/maintenance access to top-mounted gas gauges, motor drives, UHF PD sensors, VT/SA modules, and cable boxes; check handrail clearance & structural calc (`CL Structural Calculation`). |
| **Electrical Substation Heat Load Calculation** | Total sensible/latent heat dissipation (GIS bays + LCCs + Protection/SAS panels + Chargers/Batteries/UPS + Transformers if indoor) issued to ACMV/MEP discipline early! |
| **Switch Room & Relay Room Layout + Rubber Mat Layout** | Verify front/rear panel door swing, withdrawal space, battery room acid/H₂ ventilation, and **dielectric insulating rubber mat** placement in front of GIS LCCs, ACDB/DCDB, and switchgear per Singapore SS 638 / workplace safety rules. |

---

## 3. 230 kV HV Cable, Sealing End & ECC Interface (SPPG & Transformer Feeders)

Singapore 230 kV GIS substations connect to the **SP PowerGrid (SPPG)** transmission grid and step-down power transformers via underground XLPE HV cables entering the GIS cable basement:

- **Critical Deliverables**:
  - `230 kV Cable & Accessories Specification` + `Type Test Reports` (IEC 62067).
  - **`230 kV Cable Sealing End Interface Drawing for GIS & Transformer`** AND **`230 kV SPPG Cable Sealing End Arrangement`** — verify IEC 62271-209 dry/fluid-filled plug-in cone dimensions, flange bolt circle, conductor ferrule/contact pin, and demarcation between EPC GIS contractor and SPPG cable contractor!
  - **`Short-Circuit, Ampacity & Induced Voltage (ECC) Calculation`** *(historically 5–6 revisions!)* — must verify continuous & N-1 emergency rating, soil/air thermal derating in cable basement, metallic screen short-circuit withstand, standing sheath voltage limits (IEEE 575 / IEC / SPPG limits), and **Earth Continuity Conductor (ECC)** sizing (`Specification for Earth Continuity Cable` + `ECC Cutsheet/Drawings/Calculations`).
  - **`230 kV Cable Sheath Bonding Diagram`** — single-point bonding / cross-bonding link box arrangement, SVL ratings, and insulated gland/flange isolation at GIS cable box.
  - **`HV Cable Routing Layout in Cable Basement`** (separate drawings for Transformer Feeders & SPPG Feeders), **`230 kV Cable Clamp Drawings`** (short-circuit trefoil/cleat mechanical withstand!), and **Cable Pulling / Anchor Bolt Method Statements**.

---

## 4. Partial Discharge Monitoring (PDM — Standard on 230/400 kV 8DQ1 GIS)

Online **UHF Partial Discharge Monitoring** is a core deliverable package on Singapore 230/400 kV 8DQ1 GIS:
- Deliverables: `PDM Specification`, `PDM Datasheet`, `PDM General Arrangement`, `PDM Schematic`, `PDM BOM`, `PDM ITP`, `PDM FAT Procedure & Report`, `PDM SAT Procedure & Report` (coordinated with on-site HV AC withstand test!), and `PDM O&M Manual`.
- Lead EE checks: Sensor placement across all busbars/bays/cable boxes, coaxial/FO cabling routing & EMC shielding, time-sync/alarm integration into SAS/SCADA, and sensitivity verification (CIGRE TB 654 / IEC 62478) prior to HV SAT!

---

## 5. Power Transformer, DGA, AVR & NGR Interface (230/66 kV Substations)

When the 230 kV GIS feeds step-down power transformers (e.g., `250 MVA 230/66 kV` with `66 kV GIS` downstream):
- **Transformer Package**: `Specification`, `Datasheet`, `Oil Datasheet`, `Transformer Sizing Calc`, `Insulation Coordination Study`, `GA Drawing`, `Area Layout & Section`, `BOM`, **`Civil Work Requirement for Transformer Installation`** *(up to 13 revisions — oil containment pit/bund, blast/fire wall, deluge/water-spray clearance, rail/jacking pad, noise barrier, haulage/positioning route!)*, `Transformer LCC Arrangement & Schematic` (separate drawing per unit Tx A / Tx B), `OLTC & AVR Panel Arrangement/Schematic` + `AVR Setting & Mapping`, `Online DGA Spec & Arrangement`.
- **Neutral Grounding Resistor (NGR — e.g. 38 kV class for 66 kV system neutral)**: `NGR Spec`, `Type Test Reports`, `GA Drawing`, `BOM`, `HV Cable Installation Requirement`, `NGR Installation Method Statement`, `ITP`, `FAT Procedure & Report`, `SAT Report`, `O&M Manual`.

---

## 6. Singapore Regulatory & Utility Highlights (EMA / SPPG / LEW / SBD / CCoP)

- Confirm governing compliance with **EMA Transmission Code**, **SP PowerGrid Handbook / Technical Specifications**, **SS 638 (Code of Practice for Electrical Installations)**, **SS 551 (Earthing)**, **SS 531 (Lighting)**, **CSA CII / CCoP Rev 2**, **MHA/CPS Security-by-Design (SBD)**, **SCDF QRA & Fire Code** (+ FM Global fire-retardant cable coating rules), **MOM Design-for-Safety (DfS)**, **BCA Green Mark Gold**, and **Licensed Electrical Worker (LEW) / LCDW** statutory oversight.
- **Energization & Power-Up Statutory Gate**: Before livening even 400 V ACDB / 110–220 V DCDB at site, Singapore projects require formal **`Procedure for Power ON ACDB/DCDB & LOTO`** and **`Distribution Board Letter of Appointment for Power-Up`** (LEW / Responsible Person sign-off), plus LEW **`CS1`** submissions to PSO/SPPG for 230 kV GIS energization and feeder swing-overs.
- **Site Construction Constraints**: Account for Singapore urban/industrial site logistics (delivery method statements for GIS/transformers/cable drums, temporary weatherproof canvas shelter during GIS/transformer erection in tropical rain, hoarding/gate reinstatement, fire-stopping, and strict PTW / Safety Officer comments!).
- **Detailed Senoko 230 kV GIS & CCPP Benchmark**: See [singapore_230kv_senoko_gis_substation.md](./singapore_230kv_senoko_gis_substation.md) for exact Senoko Switch House D 230 kV GIS ratings (`4000 A / 63 kA`, `1050 kVp` BIL), **IEC 62271-209:2019 Fig. 4 (`TPD-15`) GIS-to-EHV cable scope/installation matrix**, Point-on-Wave vs Generator/AVR soft-start GSUT energization, civil live loads/settlements/room finishes, and earthing/CP/LPS rules.
