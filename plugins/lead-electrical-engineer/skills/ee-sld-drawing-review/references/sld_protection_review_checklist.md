# Protection SLD & Engineering Drawing Checker Review Checklist

Use this checklist alongside `scripts/sld_review_tools.py` for every EHV/HV/MV Single-Line Diagram (Key SLD, Protection & Metering SLD, GIS/AIS 1.5-CB Diameter, Double Busbar, Ring Bus, or Switchyard SLD) review.

---

## 1. Busbar Topology, Naming & Sectioning
- [ ] Every main busbar is uniquely and correctly labeled (`BUSBAR 1` vs `BUSBAR 2`; never copy-pasted `BUSBAR 1` on both bars).
- [ ] Where bus-section breakers split main busbars, section designations (`BUSBAR 1A / 1B`, `BUSBAR 2A / 2B`) are consistently labeled on every diameter/bay sheet and match the Bus Section sheet and 87B differential zones.
- [ ] Busbar continuous current ($I_r$), short-time withstand current & duration ($I_{th} / t_k$, e.g., `63 kA / 1 s` vs `3 s` per utility spec), peak withstand ($I_p$), and frequency match the Basis of Design / Contract Spec.
- [ ] Unassigned / future / spare bays are clearly marked `SPARE` or `FUTURE` (dashed lines for future/by-others scope) — never left as blank unlabeled solid-line circuits.

## 2. Bay-by-Bay Feeder Current & CT Primary Sizing
- [ ] Compute full-load current for **every** feeder, GSU, transformer, and reactor at `1.0 pu` AND minimum operating voltage (`0.90 pu`) with contract power factor (e.g., `PF = 0.85` lag for MW-rated generators/feeders):
  $$I_{1.0} = \frac{S}{\sqrt{3} \cdot V_n}, \quad I_{0.9,0.85} = \frac{P}{\sqrt{3} \cdot (0.90\,V_n) \cdot 0.85}$$
- [ ] Flag **copy-pasted CT primary ratings** (e.g., `1000/1A` left unchanged across high-MW GSU bays causing 126–210% continuous overload, or across small auxiliary transformers causing <10% loading that destroys metering accuracy and 87T/64R sensitivity).
- [ ] Confirm CT continuous thermal current factor (e.g., `120%` per IEC 61869-2) and coordination with `87B`, `87L`, `87C`, and `87T` ratio matching limits.

## 3. CT Core Allocation, Accuracy Class & Wiring Integrity (⚠️ SAFETY-CRITICAL)
- [ ] **Never wire protection relays (`50/51/51N/67/67N`, `87`, `21`, `50BF`) to a metering core (`Cl. 0.2S` / `Cl. 0.5`)!** Metering cores have low Instrument Security Factor (`FS <= 5`) and deliberately saturate during HV faults.
- [ ] **Never parallel CTs of unequal ratio** (e.g., hardwired junction dot paralleling `3000/1A` Tie-CB CT with `1000/1A` Bus-CB CT into a BCU or relay) — creates severe circulating/mismatch currents. In 1.5-CB diameters, verify software summation or matched ratios on dedicated numerical inputs.
- [ ] **Secondary rating consistency (`1A` vs `5A`):** Flag mixed `5A` and `1A` secondary cores; check `5A` cable loop burden (`R_max = VA / 25`, e.g., `30 VA / 25 = 1.2 Ω` total loop — easily exceeded on long GIS/switchyard runs!).
- [ ] **Fault Recorder (HRR/DFR) vs Load/Metering Device (LMD):** Verify `HRR/DFR` is on a protection core (`5P20` / `TPY`, `1A`) so fault waveforms do not clip, while `LMD`/metering sits on a metering core (`0.2S` / `0.5`).
- [ ] **Complete IEC 61869-2 data** shown on SLD or controlled CT Schedule: `Cl. PX` ($V_k, I_{mag}, R_{ct}$), `5P20` (`VA`), `Cl. 0.2S/0.5` (`VA`, `FS`), and transient class (`TPY`/`PXR`) where system DC time constant $\tau > 45\text{ ms}$ (e.g., adjacent to large CCGT/steam generators).
- [ ] Confirm CT polarity (`P1/P2` facing busbar vs line/feeder), single-point earthing, and CT shorting/test blocks noted.

## 4. Busbar Protection (`87B`) & Breaker Failure (`50BF`) Cross-Sheet Port Mapping
- [ ] Reconcile **every single bay's** `TO <Port> (CENTRAL UNIT-1 / -2)` label against the Central Unit bay-assignment table across ALL sheets (watch closely for copy-paste errors where Sheets 6–10 still say `TO 1 / 2 / 3`!).
- [ ] Reconcile **Bus Section / Bus Coupler CT ports** (e.g., BB1 vs BB2 CT2/CT3) between the Bus Section sheet and both Central Unit tables — a swapped port guarantees an immediate 87B false trip!
- [ ] Verify Central Unit-1 uses **CT Core 1** and Central Unit-2 uses **CT Core 2** consistently (no copy-pasted `CORE 1` on CU-2).

## 5. Bus Section / Bus Coupler Protection, Dead Zone & Earthing
- [ ] Overlapping CTs installed on **both sides** of the bus-section / coupler CB with back-to-back polarity (eliminating CB dead zone) — or explicit dead-zone protection logic documented.
- [ ] Bus-section / coupler CB includes **`50BF1/50BF2`**, **`BCU` with Synchrocheck (`25`)**, and backup **`50/51`**.
- [ ] Maintenance earthing switches provided on **both sides** of every section CB / disconnector.
- [ ] Unique equipment tags distinguishing Busbar 1 vs Busbar 2 sections (no duplicate `-Q01/-Q1/-Q2/-CT2/-CT3`).

## 6. Busbar VTs, Feeder VTs & Synchrocheck (`25`) Safety
- [ ] **One dedicated 3-phase Busbar VT & Busbar Earthing Switch per independent busbar section** (e.g., 4 VTs & 4 ES for Sections `1A, 1B, 2A, 2B`). Never cross-wire a single Busbar VT across an openable Bus Section — causes **catastrophic out-of-phase closing** when the bus section is open!
- [ ] Adjacent Busbar Section VTs routed into Bus Section BCUs for live-bus-to-live-bus synchrocheck (`25`).
- [ ] **Feeder/Transformer VT placement:** Verify whether VT sits on line/cable side vs tee side of line disconnector (needed for live-line/generator voltage sensing for `25`/`21`/`59` when disconnector is open).
- [ ] **Main-1 / Main-2 VT segregation:** Provide two independent `3P` protection VT windings (or segregated MCBs + `60` VTFF supervision per Main 1 & Main 2) — flag single shared `3P` winding feeding both `87L1` and `87L2+21` + HRR + BCUs without MCBs/`60` VTFF.
- [ ] Complete IEC 61869-3 VT ratings: ratio, VA, accuracy class, voltage factor (`1.2 cont / 1.5 or 1.9 for 30 s`), ferroresonance damping, and spare winding termination.

## 7. Primary Safety Earthing & Isolation (IEC 62271-203 / IEC 61936-1)
- [ ] Double-sided maintenance earthing switches present on **every** CB (`-Q01`, `-Q02`, `-Q03`, bus section CB) so any breaker can be earthed on both sides during maintenance/testing (watch for missing `-Q2.1` on the Busbar 2 side of `.C` bay CB `-Q03`!).
- [ ] High-speed make-proof earthing switches (HSES / FES) provided at cable/OHL terminations and busbar sections per utility spec.

## 8. Revenue Metering & Teleprotection Compliance
- [ ] Revenue / tariff metering meets governing utility Metering Code (e.g., Singapore EMA / SPPG, PLN, TNB): typically **CT `Cl. 0.2S` (`FS <= 5`)** and **VT `Cl. 0.2`** with independent Main & Check cores/windings (flag `Cl. 0.5` used for 230 kV revenue meters!).
- [ ] Dual redundant teleprotection channels (e.g., 2× NSD570 / FO direct transfer trip over diverse routes) for EHV/HV feeders — flag single-channel SPOF.
- [ ] Auto-reclose (`79`) disabled / N/A explicitly noted for 100% underground XLPE cable feeders; enabled with single/three-pole logic noted for OHL/mixed feeders.

## 9. Special Tee / Multi-Equipment Bays (Shunt Reactors & Dual GSUs)
- [ ] Shunt reactors teed onto feeders have MVAr rating, isolation switch/CB, dedicated reactor CT, reactor protection (`87R/64R/50/51`/Buchholz/winding temp), intertrip, and `87L` current compensation clarified.
- [ ] Dual generating units / dual GSUs teed onto a single diameter bay have per-unit CTs or multi-terminal overall differential protection & unit intertrip matrix clarified (a single common 230 kV CT cannot selectively protect two independent GSUs).

## 10. IEC 81346 Equipment Tagging & Cross-Sheet Consistency
- [ ] Zero duplicate equipment tags within any diameter/sheet (e.g., `-Q62/-Q62.1` duplicated across `.B` and `.C`, `-Q81` duplicated on BB1, Feeder, and BB2, `-Z1` duplicated on teed circuits).
- [ ] IEC 81346 letter-code compliance: `-Q` = switching devices (CB, DS, ES, VT isolator), `-T` = transformers (CT, VT, power transformer), `-F` = protection/relays/MCBs, `-K` = auxiliary relays/contactors, `-X` = terminals (flag inverted `-T` on isolator / `-Q` on VT!).
- [ ] Cross-sheet `FROM` / `TO` directions verified accurately (never `TO =D08` when voltage comes `FROM =D08`; check typos like `T0` zero vs `TO`, missing `=` prefix, or self-referencing bays).
- [ ] Bay identification boxes (`=D01.A`, `=D01.B`, `=D01.C`, etc.) present consistently on every sheet.

## 11. Auxiliary Voltages, Protection Details Table & Design Parameters
- [ ] Verify CB spring-charging motor voltage (`110 V DC` vs `230 V AC`) against Contract Spec.
- [ ] Audit `PROTECTION DETAILS` table for copy-paste remnants from other projects (e.g., `230/66 kV LV SIDE` left on a 230 kV Power Plant GSU SLD, broken `REFER NOTE 6` pointing to empty Notes).
- [ ] Audit `DESIGN PARAMETER` table for completeness: insulating gas (`SF6` / clean air / `g3`), $U_m$, $I_r$, $I_{th}/t_k$, $I_p$, $\tau$, LIWV/SIWV, ambient temperature, and system earthing.

## 12. EPC Pre-Issue Document Control QC
- [ ] Title block 100% populated: Drawing Number, Project ID, Job No., Drawing Status (IFR/IFA/IFC), Client, PMC, Lead Consultant, Originator.
- [ ] **3-way Revision synchronization:** PDF filename revision == CAD DWG filename revision == Title Block revision.
- [ ] Date sanity check (no impossible future/typo dates).
- [ ] **Segregation of Duties:** `Prepared` ≠ `Checked` ≠ `Approved` (flag when `Checked` and `Approved` are the same person!).
- [ ] `REFERENCE DRAWING` and `NOTES` blocks populated (never left blank when SLD cites `REFER NOTE X`).
- [ ] **No leaked local paths / plot stamps** (`C:\Users\...\OneDrive...\_TENDER\...`).
- [ ] `SYMBOL` Legend verified 1-for-1 against actual SLD symbols & tags + Line-Style Legend included.
- [ ] Spelling & CAD hygiene audit (typos like `SYNCHORNISATION`, `RECOREDER`, `D010.A`, overlapping border text).

---

## Severity Classification & Overall Disposition Codes

| Severity | Color | Criteria |
|---|---|---|
| **`HOLD`** | Red (`#FADBD8` / `#922B21`) | Life/equipment safety hazard, guaranteed protection maloperation, severe CT overload, out-of-phase closing risk, or statutory/grid-code breach |
| **`MAJOR`** | Orange (`#FDEBD0` / `#9C4221`) | Major technical defect, utility/metering non-compliance, incomplete IEC spec data, or EPC Document Control failure |
| **`MINOR`** | Yellow (`#FCF3CF` / `#7D6608`) | Drafting, Symbol Legend, bay label, or cross-sheet reference error |
| **`REC`** | Green (`#D4EFDF` / `#1E8449`) | Editorial cleanup, CAD hygiene, or best-practice engineering notes |

**Disposition Codes:**
- **Code 1 — `APPROVED`** (0 HOLD, 0 MAJOR)
- **Code 2 — `APPROVED WITH COMMENTS`** (0 HOLD, minor/rec items only — incorporate in As-Built/next rev)
- **Code 3 — `REJECTED — HOLD / REVISE & RESUBMIT`** (Any `HOLD` or multiple `MAJOR` findings — do NOT fabricate/issue to site)
- **Code 4 — `FOR INFORMATION ONLY`**
