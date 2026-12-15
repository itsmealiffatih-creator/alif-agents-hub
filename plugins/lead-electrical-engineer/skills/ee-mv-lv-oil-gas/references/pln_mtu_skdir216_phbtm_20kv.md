# PT PLN (Persero) 20 kV MV Switchgear Cubicle (PHBTM) Specification — SK DIR No. 216.K/DIR/2013

> **Source Authority:** Keputusan Direksi PT PLN (Persero) Nomor `216.K/DIR/2013` (28 February 2013), Lampiran I Section 6 (Tables 6.1–6.8) & Lampiran II Bab 6 — *Perangkat Hubung Bagi Tegangan Menengah (PHBTM) 20 kV* for Primary Substations (Gardu Induk).
> **Standards Note `[Standard requirement]`:** SK DIR 216 (2013) cites `IEC 62271-200`, `IEC 62271-100` *(printed with typo "IEC 602271-100" in TPG tables)*, and legacy editions `IEC 60044-1/-2` (now `IEC 61869-2/-3`) and `IEC 60265` (now `IEC 62271-103`). Always confirm current IEC edition equivalence in project Contract Specs and TBEs.

---

## 1. Common PHBTM 20 kV Switchgear & Service Baseline (All 8 Cubicle Types)

| Parameter | PLN SK DIR 216 Requirement | Engineering Basis / Notes |
|---|---|---|
| **Service Conditions** | Indoor, Tropical, Altitude `≤ 1000 m ASL`, RH `60–95%`, Ambient `16–40°C` (annual avg `30°C`) | Apply IEC derating if altitude >1000 m or ambient >40°C |
| **Design & Busbar Config** | Indoor **metal-clad**, **single busbar**, 3-phase | Standard PLN 20 kV GI arrangement |
| **Switchgear Standard** | `IEC 62271-200` | — |
| **Nominal / Rated Voltage ($U_n / U_r$)** | `20 kV` / **`24 kV`** (`50 Hz`) | — |
| **Insulation Level ($U_p / U_d$)** | BIL **`125 kVp`** / PF 1 min **`50 kVrms`** | — |
| **Main Busbar Current** | **`≥ 2000 A`** | Sized for 150/20 kV **60 MVA** transformer ($I_n = 1732\text{ A}$) |
| **Busbar Material & Insulation** | **Copper with heatshrink** (e.g., `10 × 100 mm²` rectangular Cu) | Upper main busbar, lower cable terminal, earthing busbar |
| **Insulation Medium** | **Air (AIS)** | Standard PLN indoor MV switchgear |
| **Short-Time Withstand ($I_k$)** | **`25 kA`** (`Ip = 2.5 × Ik = 62.5 kA`) | Based on 20 kV GI fault level + future growth |
| **Short-Circuit Duration ($t_k$)** | **`≥ 1 s`** (Incoming, Outgoing, Bus Tie, Bus Section panel, Bus Risers); **`3 s`** explicitly specified on **Bus VT/LA, Bus PS, and Bus Section CT** | Confirm if project mandates `3 s` across all cubicles |
| **Ingress Protection (IP)** | Minimum **`IP4X`** | Prevents solid ingress `> 1 mm` (indoor) |
| **Loss of Service Continuity** | **`LSC2B`** | 3 segregated compartments (busbar, CB, cable); busbar & cable remain live during CB maintenance |
| **Internal Arc Classification (IAC)** | **`AFLR 25 kA – 1 s`** | Authorized personnel protection on Front, Lateral & Rear; certified type test mandatory *(2-year local vendor transition ended Dec 2014)* |
| **Partitions & Shutters** | **Galvanized steel & earthed** (metallic PM) | Auto-closing metallic shutters when CB withdrawn |
| **Steel Sheet Thickness** | `refer to IAC complied` (`2.5 mm` front panel specified on Bus VT/LA & Bus PS) | Must match IAC type-tested construction |
| **Auxiliary Supply** | Closing/Opening & Control/Relays & CB Motor: **`110 V DC`**; Space Heater: **`230 V AC`** (with thermostat) | Note: Unlike HV outdoor PMT (230/400 VAC motor), 20 kV PHBTM CB spring motor is **`110 V DC`**! |
| **Test Plug (Protection & Meter)** | **Banana plug** type | Standardized across relay & metering cubicles |
| **Communication Protocol** | **IEC 61850** compliant (`optical wire port or RS485 or RJ45`) | Specified on relays and energy meters |

---

## 2. Complete 8-Cubicle PHBTM Comparison Matrix (Tables 6.1–6.8)

| Cubicle Type | Tbl | Primary Function (Lampiran II §6.2.23) | Branch Bus / Switch Rating | Switching Device | CT Specification (5 A sec, Class E resin) | VT Specification (`20kV/√3 : 100V/√3`) | Protection Relays & Metering |
|---|---|---|---|---|---|---|---|
| **Incoming** | 6.1 | Receives 20 kV power from Power Trafo secondary to main busbar | `2000 A` (CB `≥2000 A`) | Withdrawable CB (SF6/Vac, M2 10k, `≤60/≤110 ms`) | 3-core (`25 kA ≥1 s`): **PX** Diff/REF (`300-600/5` or `1000-2000/5`), **5P20** OC/EF (`≥15 VA`), **0.2S** Trans. Meter (`15 VA`, `FS≤10`) | **Mandatory** (`0.2 ≥30 VA` meter; `3P 25 VA` prot; `1.2 cont / 1.9-30 s`) | `50/50N/51/51N` (Yes), opt `81U`, `27`; **0.2S** kWh/kVARh meter; **0.5** Watt/Var/A/V meter |
| **Outgoing** | 6.2 | Feeds 20 kV SUTM (OHL) / SKTM (cable) distribution feeders | `≥630 A` (CB `≥630 A`) | Withdrawable CB (SF6/Vac, M2 10k, `≤60/110 ms`) | 2-core (`20 or 25 kA ≥1 s`): **5P20** OC/EF (`100-200`, `300-600`, or `400-800/5`, `≥15 VA`), **0.5** Meter (`10–15 VA`, `FS≤10`) | **Optional** (may share Bus VT/LA) | `50/50N/51/51N` (Yes), opt **`67/67N`** (high-R NER/sympathetic), **`79`** (AR), `27`; **0.5** kWh/kVARh meter; **0.5** Watt meter |
| **Bus Tie** | 6.3 | Connects main busbar to another PHBTM busbar **with Incoming** directly (no MV cable), **WITH synchronization** | `≥2000 A` main / `≥630 A` tie CB *(TPG)* | Withdrawable CB (SF6/Vac, M2 10k, `≤60/≤110 ms`) | 2-core (`25 kA ≥1 s`): **5P20** OC/EF (`1000-2000/5`, `≥15 VA`), **0.5** Meter (`10–15 VA`, `FS≤10`) | **Optional** | **`25` Synchro-check** (Yes) + `50/50N/51/51N` (Yes); **0.5** Watt meter *(no kWh meter)* |
| **Bus Section** | 6.4 | Connects main busbar to another PHBTM busbar **without Incoming** via MV cable, **WITHOUT sync** | `≥2000 A` (CB `≥2000 A`) | Withdrawable CB (SF6/Vac, M2 10k, `≤60/≤100 ms`) | 2-core (`25 kA`, **`3 s`**): **5P20** OC/EF (`1000-2000/5`, `≥15 VA`), **0.5** Meter (`10–15 VA`, `FS≤10`) | **Optional** | `50/50N/51/51N` (Yes); **0.5** kWh/kVARh meter; **0.5** Watt meter |
| **Bus Riser with DS** | 6.5 | Paired with Bus Section when interconnecting via MV cable | `≥2000 A` riser / `≥630 A` LBS | Manual **LBS** (`IEC 60265`, SF6/Vac, `25 kA`, M2 `5000` ops) | None | None | None |
| **Bus Riser Busbar** | 6.6 | Interface cubicle connecting busbars directly without MV cable (may operate without Bus Section) | `≥2000 A` riser | Direct busbar riser | None | None | None |
| **Bus VT / LA** | 6.7 | Connects main busbar to busbar Voltage Transformer & Surge Arrester | `≥630 A` (`tk = 3 s`) | Manual **LBS** (`≥630 A`, M2 `5000` ops) + HRC Fuse **`6 A`** (base `≥100 A`, `24 kV`) | None | **Mandatory** (`0.2 ≥30 VA` meter; `3P 25 VA` prot; `1.2 cont / 1.9-30 s`) | Opt **`81U`** (UFR load-shedding), `27` (UVR); IEC 61850 comm |
| **Bus PS (Aux Trafo)** | 6.8 | Feeds GI Local Distribution Transformer (*Pemakaian Sendiri* / station service) | `≥630 A` (`tk = 3 s`) | Manual **LBS** (`≥630 A`, M2 `5000` ops) + HRC current-limiting Fuse **`40, 50, or 63 A`** (base `≥100 A`, `24 kV`) | None | None | None |

---

## 3. Detailed Component Specifications (PHBTM 20 kV)

### 3.1 20 kV Indoor Circuit Breaker (Tables 6.1–6.4)
- **Type:** Withdrawable or truck-mounted; SF6 or Vacuum interrupting medium.
- **Operating Duty:** `O - 0.3s - CO - 180s - CO`; Mechanical endurance **`M2` (10,000 operations)**; Motor-spring mechanism (`110 V DC`).
- **Ratings:** `24 kV`, `125 kVp` BIL, `25 kA` breaking, `62.5 kA` making (`2.5 × Ik`), `50 Hz`.
- **Operating Speed:** Opening time **`≤ 60 ms`**; Closing time **`≤ 110 ms`** (`≤ 100 ms` on Bus Section Table 6.4).

### 3.2 20 kV Indoor CT & VT Rules (Lampiran II §6.2.24–6.2.29)
- **CT Construction:** Post type, single-phase, indoor cast resin (min. insulation temperature **Class E**), `5 A` secondary.
- **CT Incoming Sizing Example:** 60 MVA 150/20 kV trafo → $I = 60\text{ MVA} / (20\text{ kV} \times \sqrt{3}) = 1732\text{ A} \Rightarrow$ select `1000-2000/5 A`.
- **CT Class PX Knee-Point (Incoming Diff/REF):** $V_k \ge 2 \times (I_{\text{fault}}/\text{Ratio}) \times (R_{ct} + R_{\text{lead}})$.
- **CT Metering Burden Accuracy Rule:** Maintained from `25–100%` rated burden (or `1 VA–100%` for `0.2 / 0.2S` with rated burden `≤ 15 VA`).
- **VT Voltage Factor:** `1.2 continuous` and **`1.9 for 30 s`** (mandatory on PLN 20 kV systems due to resistance-earthed / NGR neutral).
- **VT Burden Accuracy Rule:** Maintained at `25–100%` rated burden and `80–120%` rated voltage.

### 3.3 Energy Meter & Digital Multi-Meter (Incoming / Outgoing / Bus Section / Bus Tie)
- **Energy Meter:** Digital kWh & kVARh, 3P 4W; **`Class 0.2S`** (Incoming) / **`Class 0.5`** (Outgoing & Bus Section); inputs `5 A` & `100/√3 V`; measures/records bi-directional Wh/W, VARh/VAR, VAh/VA plus V, I, PF, Hz; programmable intervals `1, 5, 10, 15, 20, 30, 60 min`; `≥ 3` tariff modes; aux `110 V DC ± 10%`; `0–50°C`, `20–90% RH`; IEC 61850 comm (optical / RS485 / RJ45).
- **Watt/Var/A/V Meter:** Digital 3P 4W, **`Class 0.5`**, sampling `≥ 3 cycles/s`, LCD flush square case, aux `110 V DC ± 10%`.

### 3.4 Operational & Protection Notes (Lampiran II §6.2.30)
- **Bus Tie vs Bus Section:** Bus Tie connects two transformer-fed sections **with Synchro-check (`25`)** strictly for temporary load transfer during maintenance (not continuous parallel operation). Bus Section connects to a busbar without an Incoming cubicle via MV cable without sync.
- **Directional Earth Fault (`67N`) on Outgoing:** Required where neutral earthing uses high resistance (e.g., `500 Ω` NER) or where capacitive sympathetic tripping occurs on healthy feeders.
- **Under-Frequency (`81U`) Load Shedding:** Typically installed on Bus VT/LA or Incoming cubicle with selectable trip matrix to Outgoing feeders.
