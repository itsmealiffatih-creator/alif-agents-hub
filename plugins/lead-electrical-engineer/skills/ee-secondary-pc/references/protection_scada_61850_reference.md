# Protection, Automation, SCADA & IEC 61850 Reference

---

## 1. Key ANSI / IEEE C37.2 Protection Device Numbers & Application Map

| Bay / Asset | Primary Protection (Main-1 / Main-2) | Backup & Auxiliary Functions |
|---|---|---|
| **EHV / HV Transmission Line** (132–500 kV) | **87L** (Line Differential via dedicated FO) + **21 / 21N** (Distance w/ POTT, PUTT, DCB, or DUTT teleprotection per IEC 60834); duplicated diverse relays & comms for EHV! | **67 / 67N** (Directional O/C & E/F), **50BF** (Breaker Failure), **79** (Autoreclose — 1-ph/3-ph for EHV OHL; disabled for cables!), **25** (Synchrocheck), **SOTF** (Switch-on-to-Fault), **68/78** (Power Swing Block/Trip), **60** (VT Fuse Fail), **CTS** (CT Supervision), **59** (Overvoltage on long EHV lines) |
| **Busbar** (HV / EHV / Critical MV) | **87B** (Low-impedance numerical distributed/centralized OR High-impedance 87B with Class PX CTs + stabilizing resistor + Metrosil); Zone-selective via DS auxiliary contacts + Check Zone! | **50BF** (Breaker Failure initiation trips entire busbar zone + intertrips remote end!), **CTS** (blocks 87B on CT open-circuit alarm!), **86** (Master Lockout Relay — hand-reset!) |
| **Power Transformer** (HV/MV) | **87T** (Biased Differential w/ 2nd harmonic inrush block & 5th harmonic overexcitation block) + **64 / 87N** (Restricted Earth Fault — HV & LV separately!) + Mechanical (**63** Buchholz, **63P** PRD, **26/49** OTI/WTI, OLTC surge relay) | **50/51** (HV & LV O/C), **51N** (Standby Earth Fault on neutral CT — coordinated with NER thermal time!), **24** (Volts/Hz Overexcitation), **49** (Thermal), **50BF**, **86** Lockout (blocks auto-reclose & close!) |
| **Generator & GSU** | **87G** (Gen Diff), **87GT** (Overall Unit Diff), **64S** (95% + 100% Stator Earth Fault via 3rd harmonic / low-freq injection), **64R** (Rotor Earth Fault — 2-stage alarm/trip) | **40** (Loss of Excitation), **46** (Negative Sequence $I_2^2 t$), **32** (Reverse Power — anti-motoring), **24** (V/Hz), **78** (Out-of-Step), **81O/81U** (Over/Under Freq), **27/59** (Under/Over Voltage), **21 / 51V** (Voltage-restrained/controlled backup), **50/27** (Inadvertent Energization!), **50BF** |
| **Shunt Reactor / Cap Bank** | Reactor: **87R**, **64/87N**, **50/51**, Buchholz/OTI. Cap Bank: **60 / 59N / 51N** (Neutral unbalance — 2-stage alarm/trip!), **50/51**, **59**, **27** (re-close block until discharged ~5 min!) | **50BF**, **86** |
| **MV / LV Motor Feeder** | **49** (Thermal overload w/ hot/cold curve), **50/51** (S/C), **50N/51N** (Core-balance CBCT sensitive E/F!), **48/51LR** (Locked rotor / stall — check Ex e $t_E$ time!), **46** (Unbalance/Phase loss), **66** (Starts/hour), **87M** (motors ≥ 1–2 MW) | **37** (Undercurrent / dry-run pump), **27** (Undervoltage / re-acceleration), RTD temperature monitoring |
| **MV Feeder / Cable** | **50/51** (O/C), **50N/51N** (E/F), **67/67N** (Parallel/ring feeders), **87L** (short tie cables), **AFD** (Optical + I> Arc Flash Protection) | **50BF**, **79** (OHL only), **27/59/81** (load shedding) |

---

## 2. Protection Setting & Coordination Essentials
- **Distance (21) Reach**:
  - Zone 1: `80–85%` of line impedance $Z_1$ (instantaneous, never overreach remote busbar accounting for CT/VT/line-data errors!).
  - Zone 2: `120%` of protected line (minimum) up to `< 50%` of shortest adjacent line, delayed `0.3–0.4 s`.
  - Zone 3: `120%` of protected line + longest adjacent line (check load encroachment — use quadrilateral/lens blinder!), delayed `0.8–1.2 s`.
  - **Mutual Coupling ($Z_{0m}$) & Infeed**: On parallel double-circuit lines, zero-sequence mutual impedance causes under-reach (parallel line in service) or over-reach (parallel line earthed at both ends) — model explicitly in PowerFactory/CAPE/ASPEN!
- **CT Selection Summary (IEC 61869-2)**:
  - Metering (Tariff / Revenue): Class **`0.2S`** (or `0.2`), **Instrument Security Factor `FS ≤ 5`** (saturates early to protect sensitive revenue meter during faults!).
  - Indication / SCADA Metering: Class `0.5` or `1.0`, `FS ≤ 5` or `10`.
  - Overcurrent / Earth Fault (50/51): `5P20` or `10P20` (verify actual $ALF'$ with real lead burden!).
  - High-Impedance 87B / REF & Critical EHV Distance/Diff: **Class `PX`** (or **`TPY`** with anti-remanence air gaps for EHV high $X/R$ auto-reclose bays!).
- **VT / CVT Checks (IEC 61869-3/-5)**:
  - Metering winding: Class `0.2` (revenue) / `0.5` (indication). Protection winding: `3P` (plus open-delta `3P` residual voltage winding $3V_0$ where required!).
  - **Ferroresonance Mitigation**: Inductive VTs on isolated/high-impedance earthed systems or GIS busbars with grading capacitors require a **damping resistor across the open-delta (`da-dn`) winding** (verify thermal power rating during sustained 1-ph earth fault!).

---

## 3. IEC 61850 Substation Automation, SCADA & Cybersecurity
- **Engineering Workflow (SCL Files — IEC 61850-6)**:
  1. **SSD** (System Specification Description): Substation SLD topology + Logical Nodes (e.g., `XCBR`, `XSWI`, `CSWI`, `CILO`, `MMXU`, `PTOC`, `PDIS`, `PDIF`, `RBRF`, `RREC`, `PTRC`).
  2. **ICD** (IED Capability Description): Vendor template per IED model.
  3. **SCD** (Substation Configuration Description): Master system-level file integrating all IEDs, IP addresses, **MMS** client/server reports, **GOOSE** publisher/subscriber datasets & VLAN/AppID/MACs, and **Sampled Values (SV)** streams.
  4. **CID / IID**: Configured per-IED file downloaded to each relay/BCU.
- **Station Bus vs. Process Bus**:
  - **Station Bus (IEC 61850-8-1)**: MMS (vertical SCADA/HMI) + GOOSE (horizontal peer-to-peer interlocking, 50BF initiate, reverse blocking, fast load shedding — transfer time `< 3 ms` Class P2/P3!).
  - **Process Bus (IEC 61850-9-2LE / IEC 61869-9)**: Merging Units (SAMU) publish digitized CT/VT Sampled Values (`80 samples/cycle` for protection, `256` for PQ) + Switchgear Control Units (SCU) receive GOOSE trips! Requires **PTP IEEE 1588v2 Power Profile (`< 1 μs` accuracy)**!
- **Network Redundancy & Time Sync**:
  - **PRP (IEC 62439-3 Cl. 4)** — zero-millisecond recovery via dual independent LAN A & LAN B (preferred for EHV/HV SAS!).
  - **HSR (IEC 62439-3 Cl. 5)** — zero-millisecond ring recovery (common for process bus bays).
  - **RSTP** — legacy/non-critical only (recovery tens to hundreds of ms).
  - **Time Sync**: GPS/GLONASS + Rubidium/OCXO holdover master clocks → **PTP (IEEE 1588v2)** for process bus/PMU, **IRIG-B** for legacy relays/DFR, **SNTP/NTP** (`~1 ms`) for HMI/gateways.
- **Utility Telecontrol & Cybersecurity**:
  - Utility RCC protocols: **IEC 60870-5-104** (TCP/IP, dominant in ASEAN PLN/TNB/EMA), **IEC 60870-5-101** (serial), **DNP3** (IEEE 1815), **Modbus TCP/RTU** (industrial/O&G MCC/VSD/UPS/PMS).
  - **Cybersecurity (IEC 62351 & IEC 62443)**: Network segmentation (OT DMZ / firewalls between Station LAN and Corporate/Utility WAN), Role-Based Access Control (RBAC), disabled unused switch ports (MAC port security), encrypted remote access only via jump-host/MFA, signed firmware, centralized syslog/IDS.
