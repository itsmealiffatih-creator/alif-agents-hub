# Hazardous Area Classification & Ex Equipment Reference

> **Standards:** IEC 60079 series (especially `-0`, `-10-1`, `-10-2`, `-14`, `-17`, `-25`), API RP 505 / 500, NEC 500 / 505, ATEX (2014/34/EU), IECEx, Shell DEP 33.64.10.10, Petronas PTS.
> ⚠️ **Safety Critical**: Electrical equipment in explosive atmospheres is a direct ignition hazard. Always verify certified Ex marking, certificate special conditions (`X` suffix!), and ambient temperature range (`Ta` — default `-20°C to +40°C`; tropical O&G sites often require **`+50°C` or `+55°C`**!).

---

## 1. Zone Classification, EPL & Gas/Dust Grouping

| Zone | Atmosphere Presence | Equivalent NEC 500 | Required Min EPL | Typical Ex Methods Permitted |
|---|---|---|---|---|
| **Zone 0** (Gas) | Continuously / long periods (`> 1000 h/yr`) | Class I Div 1 | **Ga** | `Ex ia`, `Ex ma`, `Ex da` (rare), special dual-independent |
| **Zone 1** (Gas) | Likely occasionally in normal operation (`10–1000 h/yr`) | Class I Div 1 | **Gb** (or Ga) | `Ex d`, `Ex db`, `Ex e`, `Ex eb`, `Ex ib`, `Ex px`/`py`, `Ex mb`, `Ex o`, `Ex q` |
| **Zone 2** (Gas) | Not likely in normal operation; short duration if it occurs (`< 10 h/yr`) | Class I Div 2 | **Gc** (or Ga/Gb) | All Zone 1 + `Ex ec`, `Ex nA` (migrated to `Ex ec`), `Ex nC`, `Ex nR`, `Ex ic`, `Ex pz` |
| **Zone 20/21/22** (Dust) | Continuous / Occasional / Abnormal combustible dust | Class II | **Da / Db / Dc** | `Ex ta / tb / tc`, `Ex iaD / ibD`, `Ex pD`, `Ex mD` |

### Gas Groups (Increasing Hazard & Stricter Flamepath/Energy)
- **Group IIA**: Propane, Methane, Gasoline, Diesel, Butane, Ammonia, Acetone (typical hydrocarbon process streams).
- **Group IIB**: Ethylene, Coke oven gas, Town gas.
- **Group IIB + H₂**: Ethylene + Hydrogen (common in refineries/hydrotreaters — avoids full IIC cost where acetylene is absent!).
- **Group IIC**: **Hydrogen ($H_2$)**, **Acetylene ($C_2H_2$)**, Carbon disulfide ($CS_2$) — strictest flamepath gap and lowest ignition energy (`~20 μJ`!). Note: **Battery rooms** evolve $H_2$ → Group IIC, T1!

### Temperature Classes (Max Surface Temp ≤ Auto-Ignition Temp of Gas!)
| T-Class | Max Surface Temp (°C) | Typical Gases |
|---|---|---|
| `T1` | `450°C` | Methane, Hydrogen, Ammonia, Propane |
| `T2` | `300°C` | Ethylene, Ethanol, Butane |
| `T3` | `200°C` | **Diesel, Gasoline, Jet Fuel, H₂S, Crude Oil** (most common O&G baseline!) |
| `T4` | `135°C` | Acetaldehyde, Diethyl ether |
| `T5` | `100°C` | — |
| `T6` | `85°C` | Carbon disulfide ($CS_2$) |

---

## 2. Ex Protection Concepts Quick Selection Guide

| Concept | Code | Operating Principle | Key Engineering & Maintenance Checkpoints |
|---|---|---|---|
| **Flameproof** | `Ex db` | Enclosure withstands internal explosion & cools escaping hot gas through precision flamepath | Check **obstacle clearance** around flanged flamepaths (`10 mm` IIA, `30 mm` IIB, `40 mm` IIC per IEC 60079-14!). Never paint flamepaths or drill extra holes! |
| **Increased Safety** | `Ex eb` / `Ex ec` | No arcs/sparks/hot surfaces in normal operation; enhanced clearances & terminals | **Ex e motors** require overload relay tripped within certified **$t_E$ time** at $I_A/I_N$! Junction boxes must stay within certified **max power dissipation / terminal count**! |
| **Intrinsic Safety** | `Ex ia / ib / ic` | Limits electrical & thermal energy below minimum ignition threshold even under faults | Mandatory **IS Loop Entity Calc** (`mvlv_calcs.py is-loop`), blue sheath/marking, `50 mm` segregation from non-IS terminals, dedicated IS earth (`<= 1 Ω` for Zener barriers; galvanic isolators preferred!). |
| **Pressurization** | `Ex px / py / pz` | Protective gas (clean air/N₂) prevents flammable gas ingress into enclosure/analyzer house/E-house | Pre-purge timer (typically 5× enclosure volume), differential pressure monitoring (`>= 50 Pa`), loss-of-pressure trip (px) or alarm (pz). |
| **Encapsulation** | `Ex ma / mb / mc` | Ignition-capable parts potted in compound | Requires external upstream fuse per certificate! |

---

## 3. Cable Glands & Barrier Glands (IEC 60079-14 Clause 10.6 — Frequent Site Defect!)

When selecting cable glands for **`Ex d` (Flameproof)** enclosures (IEC 60079-14 flowchart):
1. Check whether the cable is **effectively filled** (compact, circular, non-hygroscopic extruded bedding with no longitudinal air channels between cores) AND at least `>= 3 m` long (check edition specifics).
2. **Compound Barrier Gland (`Ex d` barrier gland) is MANDATORY** if ANY of the following apply:
   - The cable is **NOT** effectively filled (unfilled interstices can transmit an internal explosion down the cable core!).
   - **Gas Group IIC** AND internal enclosure contains an ignition source (or per strict client spec such as Shell DEP / Petronas PTS which frequently require barrier glands on ALL Zone 1 `Ex d` entries regardless of volume!).
   - Enclosure internal free volume **`> 2 liters`** with internal ignition source (e.g., contactor, breaker, relay) in Zone 1!
3. **Thread & IP Matching**: Match metric (`M20/M25/M32`) vs NPT thread strictly; maintain minimum **`5 full threads`** engaged (parallel) or wrench-tight (NPT); fit certified Ex d sealing washer & locknut for IP66/67; fit certified **Ex d stopping plugs** in ALL unused entries (plastic shipping caps are a severe safety violation!).
4. **Ex e Enclosures**: Require certified `Ex e` (or dual-certified `Ex d/e`) glands maintaining minimum **IP54** (IP66 typical O&G).

---

## 4. Inspection Grades (IEC 60079-17) & Documentation Dossier
- **Initial Inspection**: **Detailed** grade mandatory prior to energization of every Ex installation!
- **Periodic Inspection**: Visual / Close / Detailed (typically every 3 years max unless risk-based scheme justified).
- **Ex Verification Dossier (IEC 60079-14 Clause 4.2)**: Hazardous area classification drawings, equipment Ex register (Tag, Zone, Gas Group, T-class, Cert No., EPL, `X` conditions), IS loop calculations, gland schedule, earthing/bonding records, and initial detailed inspection sheets.
