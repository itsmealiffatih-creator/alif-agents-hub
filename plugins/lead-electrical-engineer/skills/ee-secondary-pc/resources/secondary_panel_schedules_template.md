# Secondary Panel & Interconnection Schedule Templates

---

## 1. Terminal Block Schedule Template

**Panel Tag:** `{{=E01+P01}}` | **Terminal Strip:** `{{-X1 (CT) / -X3 (DC1)}}` | **Spare Provided:** `>= 20%`

| Term No. | Terminal Type | Internal Connection (Device:Pin) | Internal Wire (mm² / Color / Ferrule) | Bridge / Link | External Cable Tag | Core No. | External Destination | Remarks |
|---|---|---|---|---|---|---|---|---|
| `X1:1` | CT Disconnect / Shorting (6 mm²) | `-F01:I1a (S1)` | `4.0 mm² / Red / X1:1-F01:I1a` | — | `CAB-150-01-CT1` | `1` | `MK-01:X1:1 (L1 S1)` | Ring lug |
| `X1:2` | CT Disconnect / Shorting (6 mm²) | `-F01:I1b (S2)` | `4.0 mm² / Red / X1:2-F01:I1b` | Bridge `2-4-6-7` | `CAB-150-01-CT1` | `2` | `MK-01:X1:2 (L1 S2)` | Star point |
| `X1:7` | PE Earth Terminal (6 mm²) | Panel Earth Bar | `4.0 mm² / G-Y / PE` | Star earth link | — | — | Single-point CT earth | ⚠️ Earth ONCE only |
| `X3:1` | Knife-Disconnect (2.5 mm²) | `-Q11:2 (DC1+)` | `2.5 mm² / Grey / X3:1-Q11:2` | — | `CAB-150-01-TR1` | `1` | `CB-01:TC1 (+)` | Dedicated DC1 cable |
| `X3:20` | Feed-through (Spare) | — | — | — | — | — | SPARE | 20% spare |

---

## 2. Cable & Core Allocation Schedule Template

| Cable Tag | From Panel / Equip | To Panel / Equip | Cable Type & Spec | Voltage Grade | Cores × mm² | Length (m) | Gland Type (From / To) | Screen Earth | Core Allocation (Core → Function) |
|---|---|---|---|---|---|---|---|---|---|
| `CAB-150-01-CT1` | `Bay 01 CT MK` | `CRP-01 (-X1)` | Cu Stranded, XLPE/LSZH, SWA, Screened | `0.6/1 kV` | `7C × 4.0` | `120` | EMC Brass IP66 / IP54 | Both ends (EMC) | `1:L1, 2:L2, 3:L3, 4:N, 5-7:Spare` |
| `CAB-150-01-TR1` | `CRP-01 (-X3)` | `CB-01 LCC` | Cu Stranded, XLPE/LSZH, SWA | `0.6/1 kV` | `7C × 2.5` | `120` | Brass IP66 / IP54 | Both ends | `1:TC1+, 2:TC1-, 3:TCS1, 4:52a, 5:52b, 6-7:Spare` |

---

## 3. SCADA / IEC 61850 Signal List Template

| Signal ID | Bay / Equip | Signal Description | Type (`DI`/`DO`/`AI`/`AO`/`DPI`) | Hardwired Terminal / IED Pin | IEC 61850 LN.DO.DA | Protocol Address (IEC 104 / Modbus) | Alarm Priority (`Crit`/`Maj`/`Min`/`Event`) | SOE (1 ms) |
|---|---|---|---|---|---|---|---|---|
| `SIG-001` | `Bay 01 CB` | Circuit Breaker Position (Open/Close) | `DPI` | `-BCU01:BI1/BI2` | `XCBR1.Pos.stVal` | `IOA 1001` | Event | Yes |
| `SIG-002` | `Bay 01 CB` | CB Trip Command (Remote) | `DO` | `-BCU01:BO1` | `CSWI1.Pos.Oper` | `IOA 2001` | Control (SBO) | Yes |
| `SIG-003` | `Bay 01 Prot` | Main-1 Protection Trip (87L/21) | `DI` | `-F01:BO3` | `PTRC1.Tr.general` | `IOA 1015` | Critical | Yes |
| `SIG-004` | `Bay 01 CB` | SF₆ Gas Pressure Stage 2 Lockout | `DI` | `-BCU01:BI8` | `SIMG1.PresAlm.stVal` | `IOA 1020` | Critical | Yes |
| `SIG-005` | `Bay 01 Meas` | Phase Currents Ia/Ib/Ic, MW, MVAR | `AI` | Internal CT/VT | `MMXU1.A / TotW / TotVAr` | `IOA 3001-3005` | Telemetry | No |

---

## 4. Wiring, Ferrule & Hardware Specification Summary

| Item | Specification | Standard / Verification |
|---|---|---|
| Internal Wiring | Flexible annealed Cu Class 5, LSZH (`H07Z-K`), 450/750 V | IEC 60228, IEC 60332-1 |
| Ferrules / Markers | Captive heat-shrink / closed sleeve, thermal-transfer printed, double-end Own/Remote | Client Spec / IEC 61082 |
| Crimp Lugs | Tinned Cu pre-insulated **Ring** (CT/power/earth); **Pin/Bootlace** (spring terminals) | DIN 46228 / UL 486 |
| Wire Ducts | Halogen-free slotted PVC/PC/ABS trunking, fill **`<= 70%`** (`<= 60%` target) | EN 50085 |
| Terminal Spares | Minimum **`20%`** spare terminals per strip + **`20%`** spare cores per multi-core cable | Utility / O&G Practice |
