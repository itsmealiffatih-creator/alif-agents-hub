# Panels, Terminal Blocks, Wiring, Ferrules & Connectors Reference

> *"System-level architecture wins the contract; connector-level discipline keeps the grid alive."*

---

## 1. Protection, Control, Marshalling & Auxiliary Panels
- **Enclosure Construction**:
  - Indoor relay/control room: typically **`IP41` or `IP42`** (ventilated/louvered with dust filters) or **`IP54`** (dusty industrial / switchroom). Outdoor marshalling kiosks (MK / LCC): minimum **`IP55` or `IP65`**, stainless steel `SS316L` (coastal/offshore) or marine-grade powder-coated steel, sun-shield canopy, sloped roof, breather/drain plug!
  - Mechanical impact: `IK08`–`IK10`.
  - **19" Swing-Frame vs. Fixed Front**: Swing-frame gives front access to rear IED terminals (critical when panels sit back-to-back or against a wall — check swing clearance & flexible hinge-loop wire routing!).
  - **Mandatory Cubicle Auxiliaries**:
    - Anti-condensation **space heater** (`50–150 W`) + thermostat/hygrostat + protective shroud (prevent burning adjacent wires!).
    - Internal **LED cabinet light** (door-switch operated) + **maintenance socket** (protected by 30 mA RCBO, segregated from essential DC!).
    - Continuous **copper earth busbar** (min `25 × 5 mm` or `30 × 5 mm`) along bottom of cubicle with M6/M8 studs + braided copper **door earthing strap** (`>= 6–10 mm²`) bonding every hinged door/swing-frame!
    - **Bottom vs. Top Cable Entry**: Verify raised floor / cable trench vs overhead tray! Removable split **gland plate** (aluminum/brass/non-magnetic for AC power entries, steel for control) with minimum `200–300 mm` clearance below bottom terminal rail for cable bending & glanding!
    - **Nameplates & Labeling**: Engraved traffolyte/lamacoid (white-black-white normal, red-white warning) on front AND rear doors; internal device labels next to (not on!) removable components (relays, MCBs, relays, terminal strips).

---

## 2. Terminal Blocks — Selection & Engineering Rules
- **Technology**:
  - **Screw-clamp** (Phoenix Contact UT / Weidmüller WDU / ABB SNA): highest pull-out strength, mandatory on CT/VT/power circuits in most utility specs.
  - **Spring-cage / Push-in** (PT / WPU): vibration-proof (great for offshore/power plants/rail), faster wiring; requires insulated pin/bootlace ferrules for stranded class 5 wires!
- **Mandatory Specialized Terminal Types**:
  - **CT Circuits**: Dedicated **disconnect & shorting-link CT terminals** (e.g., Phoenix URTK/S, Weidmüller WTL 6/1 EN) + **Test Block / Test Switch** (ABB RTXP / GE FT-1 / Siemens 7XP20 / MMLG) enabling safe secondary injection & CT shorting from front of panel!
  - **VT Circuits**: **Knife-disconnect** or **fused** terminal blocks (isolated test sockets for phase-angle & voltage injection).
  - **Trip / Intertrip / Marshalling**: Knife-disconnect isolating terminals (allows safe isolation of external trip wires during testing without lifting wires!).
  - **DC Distribution / Aux**: Feed-through with insulated plug-in bridges/jumpers (NEVER daisy-chain loose wire loops across 10 terminals without proper comb jumpers!).
  - **Earth / Screen Terminals**: Green-yellow PE terminal blocks clamped directly to DIN rail bonded to panel earth bar.
- **Strict Layout & Wiring Rules**:
  - **One wire per terminal clamp side** (maximum two ONLY if twin-ferruled or terminal datasheet explicitly certified for 2 identical wires — never 3!).
  - **Segregation & Partition Plates**: Physically separate terminal groups (`X1: CT`, `X2: VT`, `X3: DC1 Trip/Control`, `X4: DC2 Trip/Control`, `X5: AC Aux`, `X6: SCADA/Alarms`, `X7: Interlocking`) using **end plates, partition barriers, and end clamps**.
  - **Spare Capacity**: Provide minimum **`20%` wired/unwired spare terminals** on every terminal strip (verify client spec: PLN/TNB/Shell typically require 15–20%!).

---

## 3. Wiring, Color Codes, Ferrules, Crimp Lugs & Fiber Optics

### 3.1 Minimum Wire Sizes (Typical IEC / Utility Baseline — Confirm Client Spec!)
| Circuit Function | Min Conductor Size (Cu, Class 5 Stranded) | Typical Insulation |
|---|---|---|
| **CT Secondary** (1 A or 5 A) | **`2.5 mm²`** (1 A internal) / **`4.0 mm²`** (5 A & marshalling runs!) | 450/750 V or 600/1000 V LSZH |
| **VT Secondary** | **`2.5 mm²`** (min `1.5 mm²` internal only if burden verified) | 450/750 V LSZH |
| **DC Trip & Close Circuits** | **`2.5 mm²`** (verify V-drop via `secondary_calcs.py dc-trip`!) | 450/750 V LSZH |
| **DC Supply Main Bus / Feeders** | **`4.0 – 10.0 mm²`** (sized for simultaneous trips & MCB selectivity) | 600/1000 V LSZH |
| **Control / Indications / Alarms / DI-DO** | **`1.5 mm²`** (min `1.0 mm²` for low-current SCADA marshalling only if client allows) | 450/750 V LSZH |
| **LVAC Aux / Heater / Socket** | **`2.5 mm²`** (lighting `1.5 mm²`, main AC feed `4–6 mm²`) | 600/1000 V LSZH |
| **Analog Signals (4–20 mA / RTD)** | `0.75 – 1.5 mm²` twisted pair, individually & overall screened | Screened LSZH |
| **Earth / Door Bonding** | `2.5 mm²` (device PE), `6–10 mm²` (door braid), `16 mm²+` (panel main PE) | Green/Yellow |

### 3.2 Wire Color Codes (ALWAYS Verify Client/Utility Spec — Conflicts Are Common!)
- **IEC 60445 General**: AC Phases = Brown / Black / Grey (or legacy R-Y-B / R-S-T per local utility!), Neutral = Light Blue, PE = Green/Yellow.
- **Typical Utility Panel Internal Wiring** (confirm PLN/TNB/EMA/Shell spec!):
  - CT/VT phases: Red / Yellow / Blue (or Brown / Black / Grey) + Black/Blue Neutral.
  - DC Control/Protection: **Grey** (most common IEC/Siemens standard!) or Red (+)/Black (-) or Blue (verify client spec!).
  - Live AC inside DC panel (e.g., heater/socket): Black/Brown or Orange (warning label for foreign voltage!).
  - External/Foreign voltage remaining live when main isolator is OFF: **Orange** or **Yellow** (IEC 60204-1!).

### 3.3 Ferrules, Crimp Lugs & Routing Quality
- **Wire Markers / Ferrules**: Closed-sleeve heat-shrink or captive non-slip PVC/LSZH sleeves (never clip-on loose markers that fall off!). Preferred industrial convention: **Double-end "Own-and-Remote" (Source/Destination) marking** (e.g., `=F01-X3:12 / -K11:A1`) OR schematic wire-number marking per client standard. Readable consistently left-to-right / bottom-to-top!
- **Crimp Lugs**:
  - **Pre-insulated Ring Lugs** (tinned copper): **MANDATORY** on all CT circuits, stud terminals, earth bars, and power terminals (cannot slip out if screw loosens slightly!).
  - **Insulated Pin / Bootlace Ferrules**: Mandatory for spring-cage / push-in / box-clamp terminals on stranded class 5 wires (match exact AWG/mm² color & calibrated ratchet crimp die — pull-test sample!).
  - **Fork / Spade Lugs**: Avoid on CT and safety-critical trip circuits!
- **Wire Duct Fill & Segregation**: Keep slotted trunking fill **`<= 70%`** (target `50–60%` for future modifications). Run AC/power, CT/VT, DC trip/control, and low-level analog/comms in **segregated cable ducts** (cross at 90° only).
- **Shield / Screen Earthing**:
  - Low-frequency analog / RTD / RS-485: earth screen at **ONE end only** (panel end — insulate & heat-shrink field end!) to eliminate 50/60 Hz ground loops.
  - High-frequency / EMC substation secondary cables (CT/VT/control in HV switchyard per IEC 61000-5-2): earth copper tape/braid screen at **BOTH ends** via 360° EMC glands to attenuate GIS VFTO and switching transients!
- **Fiber Optics**: Specify **OM3/OM4 Multimode** (short intra-station `<= 300–500 m`) vs **OS2 Singlemode** (`9/125 μm`, long inter-substation / 87L / utility telecom), connector type (**LC** standard for modern SFP transceivers; **ST/SC/FC** for legacy relays), patch panel splice tray, minimum bending radius (`>= 30 mm` patch cord / `>= 20× OD` armored FO cable), and spare dark fibers (`>= 25–50%`).

---

## 4. Complete Secondary Drawing Package Checklist
1. Protection Key Diagram / Protection & Metering SLD (showing every CT core ratio/class/VA, VT winding, ANSI functions, Main-1/Main-2 allocation)
2. AC Schematic Diagrams (CT circuits, VT circuits, AC auxiliary distribution)
3. DC Schematic Diagrams (DC1/DC2 supply, Trip & Close circuits, Trip Circuit Supervision 74TCS, Lockout 86, Breaker Failure 50BF, Intertripping, Alarms)
4. Interlocking Logic & Function Diagrams (bay-level & station-level, hardwired + GOOSE matrix)
5. Panel General Arrangement (GA), Front/Rear Views & Nameplate Schedule
6. Internal Wiring Diagrams & Terminal Block Diagrams
7. **Interconnection / Cable Block Diagrams** (every field-to-panel & panel-to-panel cable)
8. Cable Schedule & Core Allocation Schedule (with spare cores — typically 20%!)
9. AC / DC Distribution & MCB Selectivity Schedule
10. Signal List (Hardwired DI/DO/AI/AO + IEC 61850 / SCADA Point Mapping) & Bill of Materials (BOM)

---

## 5. Ten Mandatory Secondary Schematic Self-Checks (Before Issuing!)
1. **CT Polarity & Star-Point**: P1 facing busbar or protected object consistently per relay manual; star point directed correctly (`S2` shorted & earthed at **ONE point only**!).
2. **CT Shorting & Test Blocks**: Every CT secondary passes through shorting-link terminals and/or test block before reaching any relay/meter.
3. **VT Protection & Earthing**: Dedicated VT MCB (with auxiliary contact wired to relay **VT Fuse Fail 60**!) and single-point neutral (`N` or `B`-phase per spec) earthing.
4. **TC1 / TC2 Total Segregation**: Main-1 trips TC1 via DC1; Main-2 trips TC2 via DC2 — zero shared MCBs, terminal bridges, or multi-core cables.
5. **Trip Circuit Supervision (74TCS)**: Monitors continuity of trip coil, wiring, CB aux contacts (`52a`/`52b`), and DC supply in **BOTH CB Closed AND CB Open** states (use 2-input TCS or series resistor bridge across `52a`!).
6. **DC Earth-Fault Capacitance Immunity**: High-speed trip relays (86/94) & binary inputs on long switchyard cables must have **high pick-up burden / high voltage threshold (`>= 60–70% Vn` + min `10–20 ms` debounce or high-burden relay per IEC 60255)** so an accidental DC-to-earth fault does NOT discharge cable capacitance and mal-trip the breaker!
7. **DC Loop Integrity & Selectivity**: No sneak paths (use blocking diodes where needed), no parallel tie left closed between DC1 & DC2, verified DC-rated MCBs (Check DC breaking capacity & polarity markings on DC MCBs!).
8. **Auxiliary Relay Contact Rating**: Verify DC inductive breaking capacity (`L/R = 40 ms` per IEC 60255!) of every trip contact — CB trip coils are broken by CB `52a` contact, NOT relay contact, unless relay contact is rated to break DC coil current!
9. **50BF & Intertrip Logic**: Verify Breaker Failure re-trip (stage 1) → busbar/adjacent CB trip + remote intertrip (stage 2), initiated by ALL protection trips (including mechanical Buchholz/PRD via 86!).
10. **Lockout (86) Reset**: Hand-reset mechanical lockout relay for permanent faults (87T, 87B, Buchholz, PRD, 50BF) blocks both local and SCADA closing until physically inspected and reset!
