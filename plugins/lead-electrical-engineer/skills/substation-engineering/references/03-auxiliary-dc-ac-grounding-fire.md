# Module 03 — Station Auxiliaries, AC/DC Systems, Grounding, Lightning & Fire Protection

Reference for `/substation-lead` and `substation-engineering`. Covers everything that keeps an EHV/HV substation alive, safe, grounded, cooled, and protected against lightning and fire — including full **NFPA 850/851/15/72/2001**, **IEEE 80/485/979/980/998**, **IEC 61936-1/62305**, and **SPLN/PUIL** requirements.

---

## 1. Station Auxiliary AC Power System (IEC 60364 / PUIL / SPLN)

### 1.1 Station Service Transformers (SST / Aux Tx) (**DECISION GATE**)
- **Redundancy:** Mandatory **N-1 (2 × 100%)** independent sources for HV/EHV substations:
  - Source 1 & Source 2 from two separate Power Transformer tertiary windings (e.g., 20 kV or 33 kV → 400/230 V, `Dyn11`) OR one from tertiary + one from external local distribution feeder (PLN 20 kV) + **Emergency Diesel Generator (EDG)** for EHV / Power Plant switchyards.
  - **Indoor vs Outdoor:** Cast-resin dry-type (AN/AF, Class F/H, fire class F1 per IEC 60076-11) preferred indoors or close to GIS building; mineral/ester oil-filled outdoors with bunding & fire walls.
- **LV Main AC Distribution Board (400/230 V ACDB — IEC 61439-1/-2):**
  - Form 3b or **Form 4b** internal separation (**DECISION GATE**) for maintenance safety under live busbar conditions.
  - Dual-incomer + Bus-Coupler (`2-out-of-3` mechanical + electrical interlocking) with **ATS (Automatic Transfer Switch)** — break-before-make (open transition) unless explicit synchronization is engineered.
  - Separate **Essential Bus** (fed by EDG on total AC loss: battery chargers, GIS/control HVAC, fire jockey/alarm panels, emergency lighting, transformer cooling fans/pumps, SF6 extraction fans) vs **Non-Essential Bus** (general HVAC, yard lighting, welding sockets, workshop).
  - Verify short-circuit withstand `Icw` (1 s) and selective coordination (IEC 60947-2) down to every GIS LCC and marshalling kiosk MCB!

### 1.2 Emergency Diesel Generator (EDG) & AC UPS (**DECISION GATE**)
- **EDG (NFPA 110 / ISO 8528):** Sized for full Essential Load + largest motor starting voltage dip (≤ 15–20%, e.g., transformer ONAF/OFAF bank or fire pump/HVAC chiller). Day tank ≥ 8–24 hr full load + bulk tank per utility code, auto-start on dual AC loss (< 10–15 s).
- **AC UPS (IEC 62040):** Dual redundant online double-conversion (N+1 or 2×100%) with static bypass + manual maintenance bypass for HMI servers, SCADA gateways, CCTV, fire panels, and DFRs (or eliminate AC UPS where all critical electronics are natively DC-powered!).

---

## 2. Station DC Systems & Battery Sizing (IEEE 485 / IEC 60896 / SPLN)

### 2.1 DC Architecture & Voltage (**DECISION GATES**)
- **Protection & Control DC:** **110 VDC** (common IEC/PLN 150–500 kV) or **220 VDC** (large EHV yards / long cable runs / power plants to minimize voltage drop on CB close/trip coils & motor drives) or **125 VDC** (ANSI/IEEE).
- **Telecom & SCADA DC:** Dedicated **48 VDC** dual-redundant system (positive-earthed or floating per telecom OEM — confirm polarity!).
- **Dual-Bank Redundancy:** Two 100% independent systems (**DC System 1** and **DC System 2**):
  - Battery 1 + Charger 1 + DCDB 1 → Main 1 Protection, Trip Coil 1, BCU/LAN A, Busbar Prot 1.
  - Battery 2 + Charger 2 + DCDB 2 → Main 2 Protection, Trip Coil 2, BCU/LAN B, Busbar Prot 2.
  - Normally-open interlocked tie breaker (used ONLY during battery maintenance, with alarm to SCADA when closed!).
- **DC System Grounding:** **Unearthed (IT / Floating)** system with continuous **Insulation Monitoring Device (IMD) / DC Earth Fault Locator** (triggers alarm on first earth fault; allows locating faulted branch without tripping protection, preventing double earth-fault false trips!).

### 2.2 Battery Chemistry & IFC-Grade IEEE 485 / 1115 / 1184 / 946 Sizing (**DECISION GATES**)
- **Chemistry Selection (DECISION GATE):**
  - **Vented Nickel-Cadmium (Ni-Cd — IEC 60623 / IEEE 1115, Pocket/Sintered Plate L/M/H):** 20–25 yr life, immune to sudden death, high-rate CB tripping performance, tolerant of tropical heat (40°C). Choose **KPL (Low-rate)** for long autonomy, **KPM (Medium-rate)** for mixed HV/EHV substations, or **KPH (High-rate)** for heavy momentary/UPS bursts. Preferred by many EHV utilities (including PLN 500 kV / critical plants).
  - **Vented Flooded Lead-Acid (Planté / Tubular OPzS — IEC 60896-11 / IEEE 485):** 15–20 yr life, lower cost, requires dedicated acid-proof battery room, eyewash/shower, and H₂ exhaust ventilation (IEC 62485-2 / IEEE 1635).
  - **VRLA (AGM/Gel OPzV — IEC 60896-21/-22 / IEEE 485 / IEEE 1184):** 8–12 yr life, compact, lower gassing, sensitive to high ambient temperature (strict 20–25°C HVAC required; life halves per +8–10°C above 25°C!).
- **Mandatory Full Multi-Section Sizing Protocol (Execute `ee-mv-lv-oil-gas/scripts/ieee_battery_calc.py` — Never Sum Raw Ah!):**
  1. **Build Sequential DC Duty Cycle (`P = 1..N`) + Random Loads:**
     - Continuous load (relays, BCU, switches, alarms, lamps) for autonomy period (typically **8 hr or 10 hr** per IEC/SPLN — **DECISION GATE**).
     - Non-continuous / Emergency loads (emergency lighting, DC pumps, spring charging motors).
     - Momentary peak loads (`<= 1 min` sized as **1.0 min** per IEEE 485 Cl. 5.2): evaluate simultaneous **87B / 50BF Busbar Trip** BOTH at $t = 0$ AND at the **END of the autonomy period** (end-of-autonomy peaks routinely govern by 30–80%!), plus any **random load** (Cl. 6.2.2).
  2. **Execute Exact Standard Matrix (Do NOT Mix IEEE 485 & IEEE 1115!):**
     - **IEEE 485-2020 (Lead-Acid):** Evaluate all sections $S = 1 \dots N$ using OEM $R_T$ (A/pos plate), $K_T$ (Ah/A), or candidate cell curves with negative-step credit rules; add random load to $\max(F_S)$; multiply by exact **IEEE 485 Table 1 $T_f$** (no capacity credit above 25°C!) × **Design Margin** (`1.10–1.15`) × **Aging** (`1.25` for 80% EOL).
     - **IEEE 1115-2014 (Ni-Cd):** Apply per-period temperature derating divisor **$T_t(T_{\min}, T_{P,S})$** inside EVERY section step (confirm OEM reference temp: `20°C / C5` IEC 60623 vs `25°C` IEEE), then multiply by Design Margin × Aging.
     - **IEEE 1184 (UPS Constant-Power):** Convert AC kVA/kW through inverter efficiency ($\eta_{\text{inv}}$) → compute required **Watts per cell ($W_{\text{cell,req}}$)** and **maximum EOD DC current** ($I_{\text{EOD}} = P_{\text{DC}} / (N_{\text{cells}} V_{\text{EOD}})$) for cable/breaker sizing; keep parallel strings $\le 3\text{–}4$.
  3. **Verify Cell Window, Cable Drop & Dropper Diodes (IEEE 946 / IEC 62271-100):**
     - Include DC feeder voltage drop (`ee-secondary-pc/scripts/secondary_calcs.py dc-trip`) in minimum cell count (`V_bank_EOD - dV_cable >= 85% Un` bus / `>= 70% Un` trip coil). Flag silicon voltage-dropping diodes whenever `N_cells × V_boost > 110% Un`.
  4. **Size Charger (IEEE 946), H₂ Ventilation (IEC 62485-2 & IEEE 1635) & DC Fault / Arc Flash (IEEE 946 / NFPA 70E D.5):**
     - Charger: `I_ch = (I_cont + Keff × C_ah / t_recharge) × 1.10` (`Keff = 1.10` LA, `1.20` Ni-Cd; ripple `<= 1–2% rms`).
     - Ventilation: compute BOTH `IEC 62485-2` (`Q = 0.05 · n · I_gas · C_rt · 10^-3`, Float & Boost + natural louver area `>= 28 Q cm²`) and `IEEE 1635 / ASHRAE 21` (`0.000269 CFM/cell/A` to `<= 1% H₂`); size ceiling-level exhaust to the governing value.
     - DC Short-Circuit & Arc Flash: evaluate analytical `V_oc / (N·R_cell + R_ext)` (or IEEE 946 `10 × I_1min` screening) + charger contribution, plus NFPA 70E Annex D.5 open-air & 3× box incident energy screening (verify final DC fuse/MCCB TCCs in ETAP/SKM/EasyPower).
     - *Deep formulas, IEEE 485 Table 1, and OEM JSON spec workflow:* load `ee-mv-lv-oil-gas/references/ieee_battery_dc_sizing_reference.md` and export live-formula 5-tab Excel deliverables via `ieee_battery_calc.py --export-xlsx`.

---

## 3. Grounding / Earthing Grid (IEEE 80 / IEC 61936-1 / EN 50522 / SPLN)

- **Safety Criteria (Grid Resistance Alone Is NEVER Sufficient!):**
  - True compliance requires **Actual Mesh/Touch Voltage (`E_m`) ≤ Tolerable Touch Voltage (`E_touch50` or `E_touch70`)** AND **Actual Step Voltage (`E_s`) ≤ Tolerable Step Voltage (`E_step50` or `E_step70`)** for the actual fault clearing time `t_s` (typically 0.5 s backup clearing for EHV, or 0.1–0.2 s primary + check 0.5 s backup — **DECISION GATE**).
  - Verify **Earth Potential Rise (`EPR = I_G × R_g`)** and **Transferred Potential** hazards on incoming metallic pipes, fences, LV utility neutrals, rail spurs, and metallic telecom cables!
- **Required Field Input:** Multi-spacing **Wenner 4-pin soil resistivity survey** (IEEE 81) across the site + brownfield extension zone → derive two-layer (or multi-layer) soil model (`ρ1`, `ρ2`, `h`). Never assume uniform `100 Ω·m` without flagging `[HOLD]`!
- **Grid Material & Sizing (IEEE 80 Section 11 / IEC 61936-1):**
  - Bare annealed copper (or copper-clad steel where theft risk exists — **DECISION GATE**), exothermic welded (Cadweld) or certified irreversible compression joints below grade.
  - Size conductor cross-section via Onderdonk equation (`A_kcmil` / `A_mm²`) for maximum symmetrical fault current + decrement factor `Df` (X/R asymmetry) for `t_c` (typically 1 s or 3 s) with `Tm = 1083°C` (exothermic) or lower for bolted/brazed joints + corrosion/mechanical minimum (typically **≥ 120–150 mm²** main grid for EHV 150–500 kV, **≥ 70–95 mm²** risers).
  - Surface crushed rock layer (`100–150 mm` thick, `ρ_s ≈ 2,500–3,000 Ω·m` wet) inside AIS switchyard to boost tolerable touch/step voltages.
  - **Fence Earthing (DECISION GATE):** Bond perimeter fence to main grid (with external gradient-control loop 1 m outside fence) vs electrically isolated fence ≥ 2 m outside grid footprint.
  - **Brownfield Tie-In Rule:** Excavate and expose existing grid perimeter at **minimum 4–6 distributed tie points**, test continuity/resistance before backfilling, and re-run IEEE 80 / CDEGS model for the combined footprint and new total fault split factor `S_f` (accounting for OPGW & cable sheath return currents!).

---

## 4. Lightning Protection (IEC 62305-1/-2/-3/-4 / IEEE 998 / SPLN)

- **Switchyard Direct-Stroke Shielding (IEEE 998 — DECISION GATE):**
  - **Electrogeometric Model (EGM / Rolling Sphere Method):** Preferred for EHV/HV AIS switchyards; calculates striking distance `S = 8 × I^0.65` (or `10 × I^0.65`) based on critical flashover current `I_c = 2.2 × BIL / Z_s`.
  - **Shield Wires (Overhead Earth Wires on Gantries)** + **Lightning Masts/Finials**: Verify zero unprotected live busbar/equipment points across 3D geometry.
- **Control & GIS Buildings (IEC 62305-3):**
  - Lightning Protection Level (**LPL I or II** for EHV/HV substations) using rolling sphere (`R = 20 m` for LPL I, `30 m` for LPL II), mesh roof conductors (`5×5 m` or `10×10 m`), down-conductors bonded to earth ring every 10–15 m, and **SPD (Surge Protection Devices — Type 1+2)** on incoming LV AC/DC/Telecom lines (IEC 62305-4 LEMP zones LPZ 0 → 1 → 2).

---

## 5. Fire Protection, Oil Containment & Building Safety (NFPA 850 / 851 / 15 / 72 / 2001 / IEEE 979 / 980 / SPLN)

### 5.1 Power Transformer Fire Separation & Containment (NFPA 850 / IEEE 979 / IEEE 980)
- **Spatial Separation vs Fire Barrier Wall (**DECISION GATE**):**
  - Per NFPA 850 & IEEE 979: Maintain minimum separation distances based on oil volume (e.g., ≥ 15.2 m / 50 ft for > 18,925 L / 5,000 gal mineral oil transformers without fire wall) OR erect a **2-hour to 4-hour fire-rated blast/barrier wall** extending ≥ 0.3–0.6 m above top of conservator/bushings and ≥ 0.6 m horizontally beyond transformer/radiator projections.
  - Consider **Natural/Synthetic Ester fluid** (high fire point > 300°C, K-class per IEC 61099 / FM Global) to reduce separation distances and fire risk in tight brownfield footprints (**DECISION GATE**).
- **Oil Containment & Drainage (IEEE 980 / NFPA 850):**
  - Under every oil-filled transformer/reactor: Oil pit sized for **100% of largest transformer oil volume + fire deluge water discharge (min 20–30 min)** (or drained via flame-trap/gravel-filled stone bed ≥ 300 mm depth of 20–40 mm washed crushed stone to a remote **Oil-Water Separator / Holding Tank**).
- **Active Suppression Systems (**DECISION GATE**):**
  - **High-Velocity Water Spray / Deluge (NFPA 15):** Standard for large outdoor EHV oil transformers (≥ 100 MVA or tight spacing); requires fire water tank, electric + diesel fire pumps (NFPA 20), jockey pump, deluge valves, and dual-trigger detection (quartzoid bulb/linear heat + electrical/Buchholz interlock to trip transformer BEFORE deluge!).
  - **Nitrogen Injection Fire Prevention & Extinguishing System (NIFPES / SERGI Transformer Protector):** Rapid depressurization + oil drain + N₂ injection — increasingly used on indoor/tight brownfield transformers.
  - **Clean Agent Suppression (NFPA 2001 — FM-200/HFC-227ea, Novec 1230/FK-5-1-12, IG-541/Inergen):** Used in relay/control/telecom/battery rooms (verify room integrity fan test, HVAC damper auto-shutoff, 30 s pre-discharge audible/visual alarm, manual abort switch, and human occupancy NOAEL safety limits!).
  - **Fire Detection & Alarm (NFPA 72):** Addressable FACP with cross-zoned smoke (photoelectric + VESDA aspirating smoke detection in critical EHV relay/SCADA rooms) + heat detection + manual call points + SCADA alarm integration.

### 5.2 GIS Hall & Battery Room Life Safety
- **SF6 Safety (GIS Hall):** SF6 is 5× heavier than air and displaces oxygen in cable basements/trenches! Specify low-level **O₂ depletion (< 19.5%) + SF6 gas monitors** (especially in cable cellar below GIS), dedicated **floor-level emergency mechanical exhaust fans** discharging outdoors away from fresh-air intakes, warning beacons outside all doors, and emergency egress doors opening outwards with panic bars.
- **HVAC & Pressurization:** Slight **positive pressure** in GIS hall and relay rooms to exclude dust/salt; dedicated redundant `(N+1)` precision cooling for relay/server rooms; dedicated explosion-proof (Ex-rated) high-level exhaust ventilation for vented battery rooms (keep H₂ < 1% LEL per IEC 62485-2).
- **Lighting & Emergency Lighting:** Lux levels per IEC/SNI/IESNA (e.g., 300–500 lux control/relay rooms, 200–300 lux GIS hall, 20–50 lux AIS yard with floodlights on gantries/masts positioned for safe maintenance without entering HV clearances); ≥ 90–180 min battery-backed emergency lighting & illuminated exit signage.
