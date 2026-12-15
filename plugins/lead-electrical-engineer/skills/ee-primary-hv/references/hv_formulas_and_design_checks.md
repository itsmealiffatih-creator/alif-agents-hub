# Primary HV Engineering Formulas, Clearances & Design Checks

---

## 1. Standard Rated Insulation Levels & Minimum Air Clearances (IEC 60071-1 & IEC 61936-1)

> **Values below are IEC standard baselines at ≤ 1000 m ASL.** Always verify against governing utility/project spec (e.g., PLN/TNB/EMA) and apply altitude correction $K_a$ for $H > 1000\text{ m}$.

| $U_m$ (kV) | Standard BIL / LIWV (kVp) | Standard SIWV (kVp) | Min Phase-Earth Clearance $N$ (mm) | Min Phase-Phase Clearance (mm) | Typical Section Clearance (mm) |
|---|---|---|---|---|---|
| `24` | `125` | — | `220` | `220` | `2520` |
| `36` | `170` | — | `320` | `320` | `2620` |
| `72.5` | `325` | — | `630` | `630` | `2930` |
| `145` | `650` | — | `1300` | `1300` | `3600` |
| `170` | `750` | — | `1500` | `1500` | `3800` |
| `245` | `1050` | — | `2100` | `2100` | `4400` |
| `300` | `1050` | `850` | `2100` (LI) / `1900` (SI) | `2900` | `4400` |
| `420` | `1425` | `1050` | `2900` (LI) / `2600` (SI) | `3900` | `5200` |
| `550` | `1550` | `1175` | `3200` (LI) / `3100` (SI) | `4900` | `5500` |

*Notes:*
- Basic working / safety distance: **Section clearance** = $N + 2.30\text{ m}$ (minimum 3.0 m vertical, or utility-specific safety envelope per IEC 61936-1 Clause 7.2).
- **Phase-to-phase bay centerline pitch** in AIS is usually much larger than minimum electrical clearance due to conductor swing (wind + short-circuit), maintenance vehicle access, and disconnector blade travel (e.g., 150 kV AIS bay width typically `10–12 m`, phase spacing `2.5–3.0 m`; 500 kV AIS bay width `24–30 m`, phase spacing `6.5–8.0 m`).

---

## 2. Busbar Configuration Trade-Off Matrix

| Scheme | Reliability / N-1 | Maintenance Flexibility | Protection Complexity | Footprint & CAPEX | Typical Use |
|---|---|---|---|---|---|
| **Single Busbar** | Low (bus fault loses all) | Poor (outage needed) | Simple | Lowest | Small distribution / radial MV-HV |
| **Single Busbar w/ Sectionalizer** | Medium (50% lost on bus fault) | Moderate | Low–Medium | Low–Medium | 20–150 kV industrial / data center MV |
| **Double Busbar (1 CB/bay + Coupler)** | High (transfer on-load via coupler) | Good (bus maintenance live; CB maintenance needs bypass or outage) | Medium (87B zone selection via DS aux contacts!) | Medium | Standard 132–275 kV utility GI/GIS |
| **Double Busbar w/ Transfer Bus** | High | Very Good (transfer CB covers bay CB maintenance) | Medium–High (protection trip transfer!) | High (AIS) | Legacy AIS substations |
| **1½ Breaker (One-and-a-Half CB)** | Very High (no supply loss on single bus or CB fault) | Excellent (any CB or bus out without tripping feeders) | High (diameter tee-zone, 2× CT sets, 50BF intertrips, synch logic) | High | 400–500 kV EHV hubs, major power plants |
| **Ring Bus** | High (for ≤ 4–6 circuits) | Good (breaks ring during CB maintenance) | Medium–High (2 CTs per feeder) | Compact | 4–6 bay HV switching stations (expandable to 1½ CB) |

---

## 3. AIS vs. GIS vs. Hybrid (MTS) Selection Checkpoints
- **Choose GIS (IEC 62271-203)** when: land is severely constrained (urban/data center/offshore/mountain), pollution is extreme (coastal salt fog / chemical / desert), seismic or noise constraints exist, or lifecycle maintenance minimization outweighs higher upfront CAPEX.
  - *GIS Critical Checks*: SF₆ gas compartment zoning (segregate busbars, CB, cable box, VT so one compartment gas loss doesn't black out the station!), rupture disc exhaust direction (away from walkways!), VFTO (Very Fast Transient Overvoltages) & transient enclosure voltage (TEV) earthing (short wide copper straps to grid mesh!), SF₆ leak detection & O₂ depletion alarms, indoor ventilation (low-level exhaust since SF₆ is 5× heavier than air!), crane hook height & maintenance clearance for CB withdrawal, **SF₆-free / clean-air (`Blue GIS` / vacuum + clean air)** evaluation for ESG/client mandates!
- **Choose AIS** when: land is available & inexpensive, fast visual isolation is preferred, future bay extensions are uncertain, or lowest CAPEX is required.
- **Choose Hybrid / Compact Modules** when: brownfield bay extension inside tight existing AIS footprint.

---

## 4. Power Plant Switchyard & Generator Interface Checkpoints
- **Generator Step-Up (GSU) Transformer**: Typically `YNd1` or `YNd11` (HV star solidly earthed, LV delta blocks zero-sequence & traps 3rd harmonics). Verify vector group vs auxiliary transformer (`Dyn11` / `YNyn0`) for synchronizing phase angle!
- **Generator Circuit Breaker (GCB — IEC/IEEE 62271-37-013)**:
  - Check **system-source** vs **generator-source** fault currents! Generator-source fault can exhibit **delayed current zeros** (DC component > 100% due to very high $X/R$ and subtransient decay) — standard IEC 62271-100 breakers CANNOT clear this!
  - Verify out-of-phase switching duty, load-current switching, and IPB (Isolated Phase Busduct) cooling & continuous enclosure earthing.
- **Generator Neutral Earthing**: Almost universally **High-Resistance Earthing (HRE)** via a single-phase distribution transformer + secondary loading resistor, limiting stator earth fault current to **`5–15 A`** (must satisfy $I_R \ge I_C$ capacitive charging current to prevent transient overvoltages during intermittent restriking faults!).
- **Unit Auxiliary Transformer (UAT) & Station Auxiliary Transformer (SAT)**: Fast bus transfer (FBT) sync/residual-voltage check, black-start diesel/gas turbine tie-in, startup power back-feed through GSU (if GCB present!).

---

## 5. HV / EHV Underground Cables (IEC 60840 / IEC 62067 / IEC 60287)
- **Sheath Bonding Selection**:
  - **Single-point bonding** (short routes ≤ ~300–500 m): eliminates circulating sheath current losses; install **SVL (Sheath Voltage Limiter)** at open end and parallel ECC (Earth Continuity Conductor) transposed at midpoint. Check standing voltage ≤ client limit (typically `65–100 V` normal, `<= 150–300 V` or per IEEE 575 / IEC 60287).
  - **Solid both-ends bonding**: simplest, safest for touch voltage, but causes high circulating currents (significant ampacity derating for large single-core cables in flat formation!).
  - **Cross-bonding** (long HV/EHV routes divided into 3-section major sections with link boxes & SVLs): minimizes both circulating currents AND standing sheath voltages! Verify balanced minor section lengths and link-box access/floodproofing.
- **Thermal Backfill & Ampacity (IEC 60287)**: Native tropical clay/sand thermal resistivity can range `0.8–2.5 K·m/W` (dry season drying-out risk!). Specify stabilized thermal backfill (`<= 1.0–1.2 K·m/W`) where required, verify burial depth, duct bank mutual heating, crossing steam/hot pipes, and minimum bending radius (`15–20 × OD`) at GIS cable basement!

---

## 6. Lead Engineer "What Could Go Wrong on Site?" (HV Primary)
1. **GIS cable basement too shallow**: HV XLPE cable minimum bending radius + termination length exceeds basement height → unconstructible! Always draw true-scale elevation section.
2. **Transformer fire wall & oil containment omitted**: IEC 61936-1 Clause 8.7 requires fire separation/blast walls between adjacent oil-filled transformers (> 1000 L) and `100–110%` oil containment pit + gravel flame-arrestor bed + oil-water separator!
3. **Transformer haulage & jacking path blocked**: Verify road turning radius, bridge load limits, transformer rail orientation, and bushing removal crane clearance.
4. **CT/VT/Surge Arrester earthing lead too long or coiled**: Surge arrester earth lead must be as short and straight as possible to minimize inductive $L \frac{di}{dt}$ voltage rise (adds directly to $U_{pl}$!).
5. **Bimetallic corrosion**: Direct copper-to-aluminum connection outdoors without bimetallic transition clamp (Al-Cu friction-welded palm) fails rapidly in humid tropical climates!
6. **GIS phase sequence mismatch**: Crossing phases inside GIS is very costly — verify phase sequence (R-Y-B / L1-L2-L3) from OHL/cable gantry all the way to transformer bushings & generator terminals before freeze!
