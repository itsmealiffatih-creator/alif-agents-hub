# MV/LV & Oil & Gas Facility Electrical Design Reference

---

## 1. Oil & Gas Power Distribution Architecture
- **Voltage Hierarchy (Typical Onshore/Offshore)**:
  - Main Generation / Primary Distribution: `33 kV`, `20 kV`, `13.8 kV`, `11 kV`, or `6.6 kV` (NER earthed `100–400 A / 10 s` typical for O&G MV to limit arc damage while retaining selective earth fault tripping; high-resistance earthed `5–10 A` sometimes used offshore on 6.6 kV/3.3 kV for service continuity!).
  - Large Motors (`> 160–200 kW` LV boundary): `6.6 kV` or `3.3 kV` (or `11 kV` for `> 2–3 MW`).
  - LV Distribution & MCC: `400/230 V` (50 Hz) or `480/277 V` (60 Hz), solidly earthed TN-S (or HRG / IT on offshore critical services!).
- **Switchboard Redundancy**:
  - **Double-ended (Secondary Selective)**: Two 100% (or 2×60% with load shedding) incomers + normally-open Bus Tie Breaker (2-out-of-3 mechanical/electrical interlock, or closed-transition sync-check). Essential for critical process trains.
  - **Essential & Emergency Switchboards**: Dedicated Emergency Diesel Generator (EDG, auto-start ≤ 15–45 s), black-start capability, and duplicated **AC UPS** (`2 × 100%` or `N+1` with static bypass + maintenance bypass) + **DC UPS** (110 V / 24 V DC for F&G, ESD, telecom, switchgear control).
- **PMS / ELMS (Power Management & Electrical Load Management System)**:
  - **Fast Load Shedding** (contingency-based, `< 100–200 ms` via IEC 61850 GOOSE or hardwired high-speed I/O) on loss of a generator or grid tie!
  - **Slow Load Shedding** (overload / under-frequency stepped shedding).
  - **Auto-Synchronizing**, load sharing (droop vs isochronous), and **Motor Re-Acceleration** (staggered restart groups after brief voltage dip `< 1–3 s` to prevent simultaneous LRC collapse!).

---

## 2. MV/LV Switchgear & MCC Selection Checkpoints

| Equipment | Governing Standards | Key Specifications to Confirm in L3/L4 |
|---|---|---|
| **MV Switchgear** (3.3–36 kV) | IEC 62271-200, IEC 62271-100 | Metal-clad, LSC2B, PM partition class, **Internal Arc Classification (IAC AFLR, `0.5 s` or `1.0 s`)**, withdrawable VCB (or SF₆/clean-air RMU), arc exhaust duct routing outside switchroom! |
| **LV Switchgear & MCC** | IEC 61439-1/-2, IEC 61641 (arc) | **Form of Separation**: Form `3b` or **`4b`** (mandatory in most O&G specs like Shell DEP / Petronas PTS so one motor starter bucket can be maintained safely with adjacent feeders live!), withdrawable drawers, Type 2 coordination (IEC 60947-4-1) for motor starters! |
| **Transformers** (MV/LV) | IEC 60076-11 (dry cast-resin), IEC 60076-1 (oil/KNAN ester) | Indoor E-house/offshore: **Dry-type cast resin (AN/AF)** or biodegradable ester fluid (K-class high fire point) for fire safety; outdoor onshore: ONAN mineral oil with blast wall & bund. |

---

## 3. Offshore & Marine Specifics (IEC 61892 / IEC 60092 / DNV / ABS / LR)
- **Weight & Footprint**: Extreme optimization — compact GIS/RMU, aluminum-sheathed or tinned-copper marine cables, prefabricated E-house modules.
- **Marine / Offshore Cables (IEC 61892-4 / NEK 606)**:
  - **Tinned stranded copper** conductors (salt-spray corrosion resistance), **EPR / XLPE** insulation, **braided armor** (GSWB / tinned copper braid — better vibration resistance than SWA!), **LSZH (Low Smoke Zero Halogen)**, **mud-resistant** (NEK 606) for drilling/wellhead zones.
  - **Flame Retardant**: IEC 60332-3-22 Category A (bunched vertical tray test).
  - **Fire Resistant (Circuit Integrity)**: IEC 60331 (typically `750°C / 90–180 min` + mechanical shock/water spray per EN 50200 / BS 6387 CWZ where specified) for **ESD, F&G, PAGA, emergency lighting, fire pumps, telecom, UPS critical feeders**!
- **Transit Sealing**: Multi-Cable Transits (MCT — e.g. Roxtec/Hawke) rated for **A-60 / H-60 / H-120** blast/fire/gas-tight bulkheads!

---

## 4. E-House / LER (Local Equipment Room) & Ancillaries
- **HVAC & Pressurization**: If located adjacent to or inside a Zone 2 area, maintain positive overpressure (`>= 25–50 Pa` per IEC 60079-13 / NFPA 496) with airlock doors, gas detectors at fresh air intakes (in safe area!), loss-of-pressurization alarm & delayed/immediate shutdown philosophy.
- **Heat Dissipation**: Coordinate total electrical heat losses (switchgear, VSDs — typically 2–3% of VSD kW!, transformers, UPS — 5–8% of kVA!, battery chargers, lighting) with Mechanical/HVAC!
- **Lighting (EN 12464-2 / EN 1838 / O&G Specs)**:
  - Typical lux targets (confirm client spec): Switchroom/Control room `300–500 lx`, Process decks/walkways `50–100 lx`, Outdoor yard/roads `10–30 lx`, Escape routes `>= 1 lx` (emergency battery pack `1.5–3 h` autonomy).
  - Verify Ex rating of all luminaires & junction boxes in classified areas!
- **Electric Heat Tracing (IEC 60079-30 / IEEE 515)**: Self-regulating vs constant-wattage vs MI cable, **30 mA earth-leakage (ELCB/RCD)** mandatory per circuit, T-class surface temperature check (`stabilized design` vs `controlled design` with certified limiter!).
- **Static Electricity & Lightning of Process Equipment**: API RP 545 (storage tanks — shunts & bypass conductors on floating roofs!), API RP 2003 / IEC 60079-32-1 (bonding & earthing of loading arms, hoses, vessels, flanges, conductive footwear/flooring).
- **Cathodic Protection (CP) Interface**: Coordinate impressed-current CP anode beds with substation earthing grid to prevent stray-current corrosion & interference (insulating flange joints + polarization cells / solid-state DC decouplers!).

---

## 5. Arc Flash & Personal Safety (IEEE 1584-2018 / NFPA 70E)
- Key variables driving incident energy ($E$, $\text{cal/cm}^2$): electrode configuration (`VCB`, `VCBB`, `HCB`, `VOA`, `HOA`), arcing fault current $I_{arc}$ (often 38–85% of bolted fault — **check BOTH 100% and 85% minimum arcing current**, because lower current can cause much longer relay/fuse clearing time and HIGHER incident energy!), working distance (`455 mm` LV, `910 mm` MV), and exact upstream clearing time!
- Practical mitigation hierarchy:
  1. Maintenance mode / ARMS switch or zone-selective interlocking (ZSI)
  2. Optical + overcurrent **Arc-Flash Protection Relay** (`< 10 ms` trip + fast CB)
  3. Current-limiting fuses / high-resistance earthing (LV/MV)
  4. Remote racking & remote switching (SCADA/pendant outside arc flash boundary)
  5. IAC-rated switchgear (`AFLR`) with arc ducts vented safely outside!
