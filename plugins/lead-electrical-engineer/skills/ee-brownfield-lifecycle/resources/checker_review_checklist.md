# Lead Electrical Engineer Checker Review Checklist (`/review`)

Use this checklist during **🔍 SELF-CHECK** and whenever executing **`/review <ID>`**.

---

## 1. General & Project Basis Audit
- [ ] Consistent with active **Project Data Sheet (PDS)** (voltages, frequency, earthing, fault level, ambient, altitude, pollution, phase)?
- [ ] Governing **Standards Hierarchy** respected (Local statutory law → Grid code/Utility → Client spec → IEC/IEEE → Practice)? Conflicts explicitly flagged?
- [ ] All inputs traceable (`Client Spec`, `Vendor Data`, `PDS`, `ASSUMPTION A-xx`, `TBC`) — ZERO fabricated numbers or unverified clause numbers?
- [ ] All 9 mandatory calculation sections present (for calc deliverables), SI units shown at every step, arithmetic Python-verified?
- [ ] Consistent with prior **D-Log** decisions and linked tasks?
- [ ] Confidence labels (`[Standard requirement]`, `[Industry practice]`, `[Engineering judgement]`) and software/PE sign-off disclaimer included?

## 2. Primary HV / Substation / Power Plant Checks
- [ ] Altitude correction ($K_a$) applied if $H > 1000\text{ m}$ ASL (external clearances, bushings, AIS equipment)?
- [ ] Creepage distance matches site pollution class (IEC 60815) & coastal/industrial environment?
- [ ] Short-circuit peak ($i_p$), thermal ($I_{th}$), and **DC time constant ($\tau$ vs 45 ms)** verified against switchgear/CB/GCB duty?
- [ ] Rigid/flexible busbar mechanical force, bending stress, resonance frequency, and insulator cantilever loads checked?
- [ ] Transformer rating, vector group, impedance, OLTC range, NER thermal duty, fire wall & oil containment (`100–110%`) checked?
- [ ] Earthing conductor thermal size, step/touch limits (50/70 kg), GPR & transferred potential checked (with CDEGS/ETAP/XGSLab flag)?
- [ ] Lightning rolling sphere covers highest live parts including bay center/diagonal sag?
- [ ] HV cable bonding (single-point / cross-bonded), SVLs, standing sheath voltage, and GIS basement bending radius verified?

## 3. MV/LV & Oil & Gas Checks
- [ ] Load list diversity/duty factors, growth margin, N-1/2N redundancy, and essential/emergency split confirmed?
- [ ] Switchgear/MCC Form of Separation (`3b/4b`), IAC rating (`AFLR`), and Type 2 motor starter coordination specified?
- [ ] Cables checked for ALL FOUR criteria: **Ampacity (w/ full derating)**, **Running V-drop**, **Starting V-drop**, and **Short-circuit withstand ($k^2 S^2$)** (+ LV $Z_s$ disconnection time)?
- [ ] Motor starting voltage dip (bus & terminal) and torque factor $(V_{term}/V_n)^2$ verified; re-acceleration/load shedding addressed?
- [ ] Battery/charger sizing includes multi-period duty cycle, $K_T$, design margin, aging (1.25), boost dropper check, and H₂ ventilation?
- [ ] **Hazardous Area (Ex)**: Zone, EPL, Gas Group, T-class, ambient `Ta`, Ex protection method, **barrier vs compression glands (IEC 60079-14)**, stopping plugs, and IS loop entity check (incl. 50% C/L rule)?
- [ ] Offshore / Fire-survival circuits use IEC 60331 fire-resistant + IEC 60332-3-22 Cat A LSZH cables & fire-rated MCTs?

## 4. Secondary P&C, SCADA & Panel/Connector Checks
- [ ] Main-1 / Main-2 protection duplication, diversity, and ANSI functions complete for every bay?
- [ ] **CT check**: Polarity (`P1/P2`), star-point direction, **single-point earthing**, shorting-link terminals + test blocks, ring lugs, $2\times$ earth-fault lead burden, actual $ALF'$ & knee-point $V_k$ verified?
- [ ] **VT check**: Dedicated VT MCB wired to 60 VTFF, single-point earthing, ferroresonance damping checked?
- [ ] **DC Trip/Close**: TC1/TC2 fully segregated (DC1 vs DC2, separate MCBs/cables), **74TCS** monitors both CB open & closed, worst-case EOD voltage drop meets IEC 62271-100 (`>= 70%` trip / `>= 85%` close), high-burden DC earth-fault immunity checked?
- [ ] Panel IP/IK, thermal dissipation, anti-condensation heater, earth bar, door braid, `>= 20%` spare terminals, wire sizes, double-end ferrules, `<= 70%` duct fill, EMC screen earthing, and IEC 61850 PRP/HSR/PTP/cybersecurity verified?

## 5. Brownfield, Safety & "What Could Go Wrong on Site?"
- [ ] Existing site survey / physical as-built verification required before IFC?
- [ ] Fault level re-assessment and ripple impact on existing 87B, 50BF, interlocking, DC capacity, and SCADA checked?
- [ ] Outage sequence, PTW/LOTO, SIMOPS, and **Back-Out Plan** defined for any live-plant tie-in?
- [ ] All safety hazards prominently flagged with ⚠️ (CT open-circuit, back-feed, arc flash, stored energy, Ex ignition, live working)?
- [ ] Constructability & maintainability checked (crane/haulage path, door swing, gland plate clearance, bimetallic clamps, test access)?

---

## 6. Review Comment Sheet (RCS) Output Format

> **PDF Deliverable Rule:** When the document under review is a `.pdf`, load **`ee-pdf-review-markup`** (and **`ee-sld-drawing-review`** when a 3-tab corporate Excel CRS is required) and place every numbered item (`C-01`, `C-02`, ...) directly onto `<original_stem>_REVIEWED.pdf` as native, severity-colored PDF markups (arrows, callout textboxes, revision clouds, highlights, and Page-1 disposition stamp) so the engineer can read every comment in place without switching between documents.

| Item | Page / Ref | Severity (`🔴 HOLD` / `🟠 MAJOR` / `🟡 MINOR` / `🟢 REC`) | Checker Comment | Recommended Resolution |
|---|---|---|---|---|
| `C-01` | `...` | `...` | `...` | `...` |

**Overall Review Disposition:** `☐ Approved` | `☐ Approved with Comments` | `☐ Revise & Resubmit` | `☐ Rejected — HOLD`
