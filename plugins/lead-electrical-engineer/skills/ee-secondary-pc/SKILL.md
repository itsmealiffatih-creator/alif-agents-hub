---
name: ee-secondary-pc
description: >-
  Detailed Secondary Electrical Engineering down to the single connector, ferrule,
  terminal block, and crimp lug. Covers Protection schemes & settings (ANSI C37.2,
  IEC 60255-151, 21/87L/87B/87T/87G/50BF/64/79/25), CT/VT sizing & knee-point
  calculations (IEC 61869-2, high-impedance 87B/REF), Control/Interlocking/AVR/OLTC,
  IEC 61850 (SCL/GOOSE/SV/PRP/HSR/PTP/cybersecurity), SCADA/RTU/metering,
  Singapore SPPG 230/400 kV 8DQ1 & Senoko GIS P&C/LCC/Stub/OFC/HRR/LMD/SAS,
  EMA/SPPG CT/VT schedules, PSO AGC, CSA CII/CCoP cybersecurity & AC/DC/UPS DB
  architectures, Panels & Cubicles, Terminal Blocks, Wiring, Ferruling, Lugs, DC
  Trip/Close Circuits, and Secondary Commissioning (SAT). Activate for any P&C,
  CT/VT, Singapore 230/400 kV GIS secondary/LCC/cybersecurity, panel wiring, terminal,
  cable schedule, SCADA, or IEC 61850 task.
---

# Secondary Electrical Engineering — P&C, SCADA & Panels (`ee-secondary-pc`)

> *"One loose ferrule, one reversed CT star-point, or one unsegregated trip supply can trip a 500 kV line — or worse, fail to trip during a busbar fault."*

## Mandatory Workflow Reminder
1. Run the **L1–L5 Clarification Funnel** (`/substation-lead` Rule 1) — especially **L4 (Interfaces & DC/SCADA)** and **L5 (Terminal type, wire size/color, ferrule convention, lug type, spare count, test block type)** — and obtain **"Confirm to proceed?"** before executing.
2. Machine-verify all CT knee-point, burden, high-Z stabilizing resistor, DC trip voltage drop, IDMT grading, and panel thermal/duct-fill calculations via [secondary_calcs.py](./scripts/secondary_calcs.py).
3. Apply the mandatory **Secondary Schematic Design Checks** in [panel_wiring_connector_reference.md](./references/panel_wiring_connector_reference.md) before issuing any schematic, terminal list, or panel spec.

---

## Bundled Python Calculation Engine (`scripts/secondary_calcs.py`)

Invoke directly from the workspace root:

```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" <subcommand> [options]
```

### Available Calculation Modules

1. **`ct-check`** — CT Lead Burden, Actual ALF', Knee-Point Voltage ($V_{k,req}$) & Transient Factor ($K_{td}$) per IEC 61869-2
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" ct-check --ratio 2000/1 --rct-ohm 6.5 --if-pri-ka 40 --lead-len-m 120 --lead-area-mm2 4.0 --loop-factor 2 --relay-ohm 0.1 --sn-va 15 --alf 20 --vk-avail 600 --xr 14 --freq 50 --tm-ms 40
   ```
2. **`high-z`** — High-Impedance Differential (87B / REF 64) Stabilizing Resistor, Setting Voltage, Required $V_k$, Peak Voltage $V_p$ & Metrosil Check
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" high-z --ratio 1200/1 --rct-ohm 4.5 --if-max-ka 31.5 --lead-len-m 80 --lead-area-mm2 4.0 --iset-a 0.1 --relay-ohm 0.2 --vk-avail 450 --safety-factor 1.25
   ```
3. **`dc-trip`** — DC Trip / Close Circuit Cable Voltage Drop & IEC 62271-100 Minimum Operating Voltage Verification
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" dc-trip --vn 110 --vbatt-min 93.5 --coil-type trip --coil-w 300 --length-m 180 --area-mm2 2.5 --temp-c 70
   ```
4. **`idmt`** — IEC 60255-151 / IEEE C37.112 IDMT Operating Time & Upstream Grading TMS Solver
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" idmt --curve iec_si --i-fault 4500 --i-set 600 --tms 0.20 --up-iset 900 --margin-s 0.35
   ```
5. **`panel-check`** — Cubicle Thermal Dissipation (IEC 60890 natural $\Delta T$ & fan airflow) + Wire Duct Fill Factor ($\le 70\%$)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-secondary-pc/scripts/secondary_calcs.py" panel-check --height-m 2.2 --width-m 0.8 --depth-m 0.8 --mounting middle_suite --heat-w 450 --tamb-c 40 --tmax-c 55 --duct-w-mm 60 --duct-h-mm 80 --wires "40:4.2,30:3.4,12:5.2"
   ```

Pass `--json` to any subcommand for machine-readable output.

---

## Reference Documentation & Templates (Read On Demand)

- [Protection, SCADA & IEC 61850 Reference](./references/protection_scada_61850_reference.md) — ANSI C37.2 device numbers, bay protection schemes (EHV line, 87B, 87T, 87G, 50BF, motor, feeder), setting coordination principles, IEC 61850 SCL/GOOSE/SV/PRP/HSR/PTP/cybersecurity, SCADA & tariff metering.
- [Singapore 230 kV / 400 kV 8DQ1 GIS — Secondary P&C, SAS, Metering & Aux Reference](./references/singapore_8dq1_gis_pc_scada_aux.md) — Singapore SPPG/EMA 8DQ1 GIS per-bay LCP schematics, 1½-CB Main 1/Main 2 & Stub AB/BC & CBF panel lineup, SPPG Protection/SCADA OFC Patching Panels, Online Tariff Metering, HRR/DFR, LMD, RTU/AGC, SAS + Cybersecurity Server, 110 V vs 220 V DC & zone-split 400 V ACDB/UPS, and multi-elevation LV cable routing.
- [Singapore Codes & Senoko 230 kV GIS — Secondary P&C, CT/VT Benchmarks, HRR, AGC, CSA Cybersecurity & Aux Reference](./references/singapore_senoko_pc_scada_aux_cyber.md) — EMA `100 ms` FCT / `200 ms` CBF & PE/SPPG gates, separate `25` synchrocheck & dual-mode sync, real Senoko SH-B 230 kV 1½-CB Class X CT schedule benchmarks, separate Main/Check tariff panels, 20 ms Excel HRR/FMS, PSO AGC (`1 s` / `< 1.5 s`, no shared gateways), CSA CII / CCoP Rev 2 cybersecurity (data diode, IDS/IPS, 18-mo SIEM, accredited VAPT), `220 V DC` Planté batteries (`2×100% + 3×100%` chargers) & `4 ms` STS UPS, MV/LV closed-transfer switchgear, cables, cubicles & EMC.
- [PLN CT, CVT, Protection & Metering Reference — SK DIR No. 216.K/DIR/2013](./references/pln_mtu_skdir216_ct_cvt_protection.md) — PLN standardized 70–500 kV CT core allocation & Class PX/5P20/TPY/0.2S knee-point rules, CVT burdens & voltage factors, CB clearing/aux/110 V DC interfaces, and 20 kV PHBTM relay/metering/IEC 61850 requirements.
- [Panels, Terminals, Wiring, Ferrules & Lugs Reference](./references/panel_wiring_connector_reference.md) — Cubicle construction, terminal block types & rules, wire sizes & color codes, double-end ferruling, crimp lugs, segregation, screen earthing, fiber optics, secondary drawing package list, and 10 mandatory schematic design checks.
- [Secondary Panel & Interconnection Schedule Templates](./resources/secondary_panel_schedules_template.md) — Terminal Block Schedule, Core Allocation / Interconnection Table, SCADA/IEC 61850 Signal List, and Wiring & Hardware Spec Table.

---

## Critical Secondary Safety Flags
- ⚠️ **NEVER OPEN-CIRCUIT AN ENERGIZED CT SECONDARY**: Lethal high voltages (`> 2–5 kV`) and core destruction occur immediately. Every CT circuit MUST have **dedicated CT shorting-link terminal blocks** (and/or FT/RTXP test blocks with make-before-break shorting) and **ring-type crimp lugs** (never fork/spade lugs on CT circuits!).
- ⚠️ **Single-Point CT Earthing**: Earth the CT star-point at **ONE point only** (typically in the protection panel or marshalling kiosk — verify utility standard). Dual earthing creates parallel earth-fault loops that shunt fault current away from relays and cause false trips or failure to operate!
- ⚠️ **Dual Trip Coils (TC1 / TC2) Segregation**: Main-1 protection → DC Supply 1 → Trip Relay 1 → Trip Coil 1; Main-2 protection → DC Supply 2 → Trip Relay 2 → Trip Coil 2. Never share an MCB, terminal strip bridge, or multi-core cable between redundant DC1 and DC2 trip circuits!
