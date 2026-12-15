# Module 02 — Secondary, PAC, IEC 61850, Telecom & Fiber Optic Engineering

Reference for `/substation-lead` and `substation-engineering`. Covers the complete secondary chain: protection philosophy, CT/VT secondary circuits, DC control & tripping schematics, IEC 61850 SAS, SCADA/RTU, telecom/teleprotection, down to every **fiber optic connector, splice, patch cord, terminal block, wire gauge, and ferrule**.

---

## 1. Protection Philosophy & Redundancy (IEEE C37 / IEC 60255 / SPLN T5.002)

### 1.1 Main 1 / Main 2 Independence (**DECISION GATE**)
For EHV/HV (≥ 150 kV, mandatory for 275–725 kV & critical power plant GSU):
- **Full Dual-Main Segregation:** Main 1 and Main 2 protection systems MUST be physically and electrically independent:
  - Different relay manufacturers / hardware platforms / operating algorithms (e.g., Main 1 = Line Diff 87L + Distance 21; Main 2 = Distance 21 + DEF 67N, or Dual 87L over diverse telecom paths).
  - Dedicated independent CT cores (never share a CT core between Main 1 and Main 2).
  - Dedicated independent VT secondary windings / MCBs.
  - Dedicated DC supplies (DC System 1 → Main 1 → Trip Coil 1; DC System 2 → Main 2 → Trip Coil 2).
  - Physically separated cable routes/trays where practicable, separate protection panels or segregated compartments, and independent teleprotection channels (e.g., OPGW Route A vs OPGW Route B / MPLS-TP / PLC).

### 1.2 Standard Protection Function Allocation (ANSI Device Numbers)
| Protected Zone | Main 1 | Main 2 | Backup / Auxiliary Functions |
|---|---|---|---|
| **EHV/HV Transmission Line** | `87L` (Line Current Diff over dedicated FO/C37.94) + `21/21N` | `21/21N` (Distance, POTT/PUTT/Blocking) + `67/67N` (DEF) | `50/51/51N`, `50BF` (Breaker Failure), `79` (Auto-Reclose: 1P/3P), `25` (Synchrocheck), `59/27` (OV/UV), `SOTF`, `68` (Power Swing), `FL` (Fault Locator), `DFR` |
| **Power / Auto Transformer / GSU** | `87T` (Biased Differential + High-Set 87H) + `64REF` (HV & LV Restricted Earth Fault) | `87T` (2nd independent IED) or `50/51/51N/51G` + Mechanical Trip Relay (`63`/`49`/`71` Buchholz, PRD, WTI/OTI, OLTC surge) | `24` (Overexcitation V/Hz — critical on GSU!), `50BF`, `49` (Thermal), `59N` (Tertiary residual OV), `87G/87GT` (Unit Overall Diff for GSU) |
| **Busbar (150–725 kV)** | `87B` Low-Impedance Numerical Busbar Diff (distributed or centralized, with check zone & dynamic bus replica) | Dedicated 2nd `87B` (mandatory at 500–725 kV & critical 275 kV) or `50BF` + Remote Zone 2 | `87CZ` (Check Zone), `50BF` (Retrip local CB in ~60–80 ms, Backtrip bus zone + Direct Transfer Trip DTT to remote end in ~150–200 ms), `CTS` (CT Supervision) |
| **Shunt Reactor / Cap Bank** | `87R` (Reactor Diff) + `64REF` / `60` (Unbalance for Caps) | `50/51/51N` + Mechanical (`63`/`49`) | `59/27`, `50BF`, Controlled Switching (POW) |
| **Generator–GSU Interface** | `87G` + `87GT` + `64G` (100% Stator EF) + `40` (Loss of Excitation) + `32` (Reverse Power) | Independent Main 2 Generator Protection IED | `46` (Neg Seq), `24` (V/Hz), `78` (Out-of-Step), `81O/U` (Freq), `50/27` (Inadvertent Energization), `64F` (Rotor EF) |

### 1.3 CT & VT Secondary Circuit Engineering (**DECISION GATES**)
- **Secondary Current Rating (DECISION GATE):** **1 A** (preferred for EHV/HV substations with long cable runs because `I²R` burden is 25× lower than 5 A!) vs **5 A** (common in legacy brownfield panels or ANSI/compact GIS bays). *Brownfield Trap:* Never mix 1 A and 5 A relays on the same busbar differential CT circuit without verified ratio matching or numeric scaling!
- **CT Core Sizing Rules:**
  - Calculate total connected burden: `Rb = R_lead (2 × ρ × L / A for 1-ph, or 1× for 3-ph) + R_relay + R_contacts`.
  - Verify **Knee-Point Voltage `Ek`** against worst-case asymmetric fault current (IEC 61869-2 / IEEE C37.110): account for transient factor `Ktd = 1 + ω·Tp` (for high-X/R EHV/GSU bays, `Ktd` can exceed 20–30, driving `TPY` cores!).
  - **CT Earthing:** Earth each CT secondary circuit at **EXACTLY ONE POINT** (typically at the first marshalling/protection panel, NEVER at both field MK and relay panel — double earthing diverts fault current and causes maloperation!).
  - **CT Test/Shorting Terminal Blocks:** Mandatory sliding-link shorting/disconnect terminals (e.g., Phoenix Contact URTK/S, Weidmüller WTL 6/1 EN) + front-panel test switch (ABB RTXP / ESSAILEC / FT-1) with **make-before-break CT shorting** so a technician can NEVER open-circuit a live CT!
- **VT Secondary Circuits:**
  - Standard secondary: `110 V / √3` (63.5 V L-N) or `100 V / √3` (IEC/SPLN) or `120 V / √3` (ANSI).
  - Protect each VT core immediately at the outdoor marshalling kiosk with dedicated **VT MCBs** (fitted with auxiliary contacts wired to relay **VTS / Fuse Fail** binary input to block Distance `21` from false tripping on VT MCB trip!).
  - Earth VT neutral at **one point only** (usually at the VT terminal box or relay room star point, consistent with site standard).

---

## 2. Control, Tripping & DC Schematics Engineering

- **Tripping Matrix & Lockout (`86`):**
  - Separate **Electrical Fault Lockout (`86E`)** vs **Mechanical/Transformer Lockout (`86M`)** vs **Busbar/Breaker Failure Lockout (`86B`)** (**DECISION GATE:** Self-reset vs Hand-reset electrical lockout on lines vs mandatory Hand-reset on Transformer/Busbar/GIS internal arc faults!).
  - **Trip Circuit Supervision (TCS — 74TCS):** Monitor full loop continuity (DC+ → Trip Relay contacts → CB Aux 52a/52b → Trip Coil → DC-) in BOTH CB-open and CB-closed states.
- **Anti-Pumping (`94` / `52Y`):** Verify exactly ONE anti-pumping relay is active in the CB closing circuit (avoid conflicting dual anti-pumping between GIS LCC and BCU/relay).
- **Local / Remote / Supervisory Control Hierarchy:**
  - 3-position / 4-position selector switches: `Local (GIS LCC)` → `Bay Control Unit (BCU)` → `Station HMI` → `Remote SCADA (RCC/P2B/UP2B)`. Hardwired interlocks ensure only ONE control level has authority at any instant.
- **Wiring, Cables, Terminals & Ferrules (Field-Level Precision):**
  - **Control Cable Cross-Sections (Minimums — confirm SPLN/IEC):**
    - CT circuits: **4.0 mm²** (or 2.5 mm² short 1 A runs; 4.0–6.0 mm² for 5 A or long AIS runs to keep loop resistance low).
    - VT circuits: **2.5 mm²** (verify voltage drop ≤ 0.25% for 0.2S metering, ≤ 1% for protection).
    - DC power / Trip / Close / Motor circuits: **2.5 mm²** minimum (size CB motor & heater feeders by voltage drop ≤ 3–5%).
    - Binary I/O / Alarms / Indications: **1.5 mm²** (shielded twisted pairs `0.75–1.5 mm²` for analog 4–20 mA / RTDs).
  - **Cable Construction:** XLPE/PVC or LSZH (Low Smoke Zero Halogen — mandatory in indoor GIS/control buildings per NFPA 70 / IEC 60332-3-24), copper tape or braided **EMC screen earthed at BOTH ends** in EHV GIS/AIS yards (with parallel 16–25 mm² copper earthing continuity conductor in cable trenches to prevent screen burn-out during earth faults).
  - **Internal Panel Wiring:** Flexible stranded copper (Class 5, IEC 60228), H07V-K / UL MTW / LSZH; color coding per project standard (e.g., Red/Yellow/Blue or Brown/Black/Grey for CT/VT phases, Grey/Blue for DC, Yellow/Green for PE — **DECISION GATE**).
  - **Terminations & Ferrules:** Insulated tin-plated copper **bootlace ferrules** (DIN 46228-4) for spring/screw terminals; **ring/fork insulated lugs** (closed ring lugs mandatory for CT/VT & power terminals so a loosened screw cannot drop the wire!). Max **2 wires per terminal point** (1 wire preferred on CT/trip circuits). Cross-ferruling (`Origin / Destination` or `Wire No.` scheme — **DECISION GATE**) with heat-shrink/engraved sleeve markers.
  - **Spare Capacity:** Minimum **20% spare cores** per multi-core cable (earthed at one end or parked on spare terminals), **20% spare terminals** per terminal strip, **20–30% spare panel space & tray fill** (max 40–50% fill ratio).

---

## 3. Substation Automation System (SAS) & IEC 61850 Architecture (**DECISION GATES**)

- **Architecture Level (DECISION GATE):**
  - **Conventional Hardwired + Station Bus (IEC 61850-8-1):** Hardwired CT/VT/trips to IEDs; MMS to HMI/Gateway; GOOSE for station-wide interlocking, 50BF, reverse blocking. (Lowest brownfield disruption, widest utility acceptance.)
  - **Full Digital / Process Bus (IEC 61850-9-2LE / IEC 61869-9):** Merging Units (SAMU/MU) + Switchgear Control Units (SCU) in GIS LCC / yard kiosks sending Sampled Values (SV) and GOOSE trips over optical fiber to relay room. Cuts copper by 70–80%, eliminates CT open-circuit hazard across yard, demands strict PTP time-sync & cyber/testing tooling.
  - **Hybrid Brownfield Digital:** New bays on Process Bus or Station Bus integrated with legacy hardwired existing bays via gateway / interposing marshalling relays.
- **Network Redundancy (IEC 62439-3 — DECISION GATE):**
  - **PRP (Parallel Redundancy Protocol):** Zero-ms recovery (`0 ms`), two completely independent LANs (LAN A & LAN B) with separate switches & DC feeds — preferred for Station Bus & Process Bus.
  - **HSR (High-availability Seamless Redundancy):** Zero-ms ring topology — common inside bay-level Process Bus loops, watch bandwidth limits with multiple SV streams.
  - **RSTP (Rapid Spanning Tree):** Non-zero recovery (tens of ms) — acceptable only for non-trip MMS/engineering traffic, NOT for Process Bus SV or critical GOOSE trips.
- **Time Synchronization (DECISION GATE):**
  - **PTP (IEEE 1588v2 / IEC 61850-9-3 Power Utility Profile):** Sub-microsecond accuracy (`< 1 µs`) — mandatory for Process Bus SV & synchrophasors (PMU IEEE C37.118). Requires dual GNSS (GPS/GLONASS/Galileo) grandmaster clocks + PTP-aware Boundary/Transparent Ethernet switches!
  - **IRIG-B (optical/coax) / PPS + SNTP/NTP:** Sufficient for conventional Station Bus SOE (`1 ms` timestamp accuracy) and DFR/protection event correlation.
- **SCADA / Grid Dispatch Interface:**
  - Dual-redundant Gateways / RTUs communicating to Regional Control Center (e.g., PLN P2B / UP2B / NCC) via **IEC 60870-5-104** (TCP/IP) and/or **IEC 60870-5-101** (serial) or **DNP3**.
  - Cybersecurity (IEC 62351 / IEC 62443 / NERC CIP): Firewall/DMZ between station LAN and corporate/WAN, disabled unused switch ports (MAC binding/VLAN segregation), role-based access control (RBAC), syslog/IDS, no direct remote internet access to protection IEDs.
- **Engineering Files (IEC 61850-6 SCL):** Maintain strict revision control of `ICD → SSD → SCD → CID/IID` files; treat the `SCD` file as a primary engineering deliverable equal in criticality to the SLD!

---

## 4. Telecom, Teleprotection & Fiber Optic Engineering (Down to Every Connector)

### 4.1 Wide-Area & Station Telecom Backbone
- **OPGW (Optical Ground Wire — IEEE 1138 / IEC 60794-4-10):** Dual-purpose earth wire + fiber optic cable (typically 24 / 48 / 96 cores, ITU-T **G.652.D** standard SM or **G.655** NZ-DSF for long EHV spans > 80–120 km). Terminate at the gantry **Optical Joint Box (OJB)** mounted at ~2–3 m height (or elevated for security) and transition to **underground armoured dielectric FO cable (UGFO / ADSS)** into the Control Building **ODF (Optical Distribution Frame)** — NEVER run metallic-armoured cable directly across HV earth-potential-rise (EPR) boundaries without dielectric isolation!
- **Multiplexer & Teleprotection (DECISION GATE):**
  - **Direct Dark Fiber (`IEEE C37.94` or dedicated FO interface):** Lowest latency (`< 1–3 ms` + `5 µs/km` propagation), zero asymmetric delay — gold standard for `87L` Line Differential.
  - **MPLS-TP / SDH (STM-1/4/16):** Deterministic path-switched telecom multiplexer with dedicated teleprotection cards (IEC 60834-1) for permissive/direct transfer trip (`POTT`, `DTT`), SCADA, VoIP hotline, and engineering access. Verify **asymmetric path delay ≤ 0.5–1 ms** for `87L` (or enable GPS-synchronized 87L if SDH/MPLS-TP rerouting can create asymmetry!).
  - **PLC (Power Line Carrier):** Legacy/backup teleprotection over HV phase conductors via Line Trap (Wave Trap), CVT, and LMU — frequently encountered in brownfield PLN 150/500 kV upgrades.

### 4.2 Fiber Optic Core, Cable, Connector, Polish & ODF Engineering (**DECISION GATES**)
Every single optical link in a substation MUST be engineered down to connector and dB-loss level:

| Parameter | Single-Mode (OS2 — ITU-T G.652.D / G.657.A1/A2) | Multi-Mode (OM3 / OM4 — 50/125 µm; legacy OM1 62.5/125 µm) |
|---|---|---|
| **Typical Substation Use** | OPGW, WAN/SDH/MPLS-TP, `87L` Line Diff (> 2 km), long outdoor yard Process Bus runs | Intra-building Station Bus / Process Bus (IEC 61850 switches/IEDs ≤ 300–550 m), C37.94 short patch to MUX |
| **Jacket Color (TIA-598)** | Yellow | Aqua (OM3/OM4), Orange (legacy OM1/OM2) |
| **Wavelengths** | 1310 nm (≤ 0.35 dB/km) / 1550 nm (≤ 0.22 dB/km) | 850 nm (≤ 3.0–3.5 dB/km) / 1300 nm (≤ 1.0–1.5 dB/km) |
| **Fiber Bend Class** | Use **G.657.A1/A2** bend-insensitive patch cords inside crowded relay panels! | OM3/OM4 bend-insensitive for dense switches |

- **Connector Type Selection (DECISION GATE):**
  - **LC (Lucent Connector, 1.25 mm ferrule, Duplex):** Standard for modern SFP/SFP+ transceivers in IEC 61850 switches, IEDs, Merging Units, and high-density ODFs.
  - **SC (Subscriber Connector, 2.5 mm push-pull ferrule):** Common on utility ODFs, SDH/MPLS-TP MUXs, and some relays.
  - **ST (Straight Tip, 2.5 mm bayonet):** Legacy relays, `IEEE C37.94` multi-mode ports, older RTUs/DFRs (very common in **brownfield** tie-ins!).
  - **FC (Ferrule Connector, 2.5 mm threaded screw-on):** High-vibration environments (power plant turbine halls, older OPGW ODFs, optical test instruments).
- **Polish Type — CRITICAL FAILURE MODE (NEVER MIX!):**
  - **UPC (Ultra Physical Contact — Blue housing):** Flat/domed 0° polish, Return Loss ≥ 50 dB. Standard for digital Ethernet/IEC 61850 SFP transceivers and MM (Beige/Aqua PC/UPC).
  - **APC (Angled Physical Contact — Green housing):** 8° angled end-face, Return Loss ≥ 60–65 dB. Standard on long-haul SM OPGW/WAN ODF ports and high-power optical links.
  - **HARD RULE:** **NEVER mate an APC (Green) connector to a UPC (Blue) adapter/connector!** The 8° angle mismatch causes massive insertion loss (> 3–6 dB), severe back-reflection, and permanently crushes/chips the ceramic ferrule end-faces. If transitioning from an ODF APC port to an IED/MUX UPC SFP, specify a dedicated **hybrid patch cord (e.g., SC/APC to LC/UPC)**!
- **Splicing vs Mechanical Termination & ODF Design:**
  - Always use **arc fusion splicing** (target splice loss ≤ **0.05–0.10 dB** SM, ≤ **0.10 dB** MM) with heat-shrink splice protectors inside dedicated ODF splice cassettes/trays; avoid field-polish or mechanical splices on protection/teleprotection circuits.
  - Maintain minimum bend radius (≥ 30 mm for bare fiber/patch cords; ≥ 20× OD dynamic / 10× OD static for outdoor cables) with slack storage mandrels inside ODF and relay racks.
  - **Polarity & Labeling:** Enforce TIA-568 A-to-B duplex polarity (`Tx → Rx`), label every patch cord at BOTH ends (`Panel-Rack-Unit-Port ↔ ODF-Tray-Port`), and cap every unused optical port/connector with dust caps (inspect & clean with one-click cleaner per **IEC 61300-3-35** before every mating!).

### 4.3 Optical Power Budget Verification Formula (Always Compute & Audit)
For every critical fiber link (`87L`, teleprotection, Process Bus, WAN):

```text
Total Link Loss (dB) = (L_km × α_fiber) + (N_conn × α_conn) + (N_splice × α_splice) + M_aging_repair
```
Typical engineering design values (confirm OEM/SPLN specs):
- `α_fiber`: `0.35–0.40 dB/km` @ 1310 nm SM; `0.22–0.25 dB/km` @ 1550 nm SM; `3.5 dB/km` @ 850 nm MM.
- `α_conn`: `0.30–0.50 dB` per mated connector pair (IEC 61753 Grade B/C).
- `α_splice`: `0.10 dB` per fusion splice (worst-case design allowance).
- `M_aging_repair`: **3.0 dB minimum safety margin** (aging + future emergency repair splices + temperature drift).
- **Check BOTH Limits:**
  1. **Sensitivity Margin:** `P_Tx_min − Total_Link_Loss ≥ P_Rx_sensitivity + Margin (≥ 3 dB)`.
  2. **Overload Check (Brownfield Short-Link Trap!):** `P_Tx_max − Min_Link_Loss ≤ P_Rx_overload`! Long-haul `87L` or `40–80 km` SFP optics connected across a short 50 m bay/test loop **WILL SATURATE OR DAMAGE the receiver** unless fixed **inline optical attenuators** (e.g., 5/10/15 dB, matched APC/UPC polish!) are installed!
- **SAT Verification:** Mandatory bi-directional **OTDR** trace (1310 & 1550 nm for SM) + Optical Power Meter & Light Source (**LSPM**) end-to-end attenuation test recorded in the Fiber Handover Dossier.
