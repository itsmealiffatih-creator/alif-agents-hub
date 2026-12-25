---
name: ee-mv-lv-oil-gas
description: >-
  MV/LV electrical distribution and Oil & Gas facility engineering (onshore & offshore:
  CPF, FPSO, wellhead platforms, refineries, LNG, pipelines, terminals, E-houses/LER).
  Covers load list & demand analysis, MV/LV switchgear & MCC (IEC 62271-200, IEC 61439,
  IAC), cable sizing (IEC 60364/60502/60287), motor starting & re-acceleration, PMS/ELMS
  load shedding, IFC-grade DC & UPS battery/charger/ventilation/DC-fault sizing
  (IEEE 485/1115/1184/946/1635, IEC 62485-2, NFPA 70E D.5 + live-formula Excel export),
  hazardous areas (IEC 60079, API RP 505, Ex glands, IS loop entity checks), offshore
  IEC 61892, lighting, heat tracing, static earthing, and arc flash. Activate for MV/LV
  distribution, industrial, data center MV/LV, or Oil & Gas electrical tasks.
---

# MV/LV & Oil & Gas Facility Electrical Engineering (`ee-mv-lv-oil-gas`)

## Mandatory Workflow Reminder
1. Run the **L1–L5 Clarification Funnel** (`/substation-lead` Rule 1) and obtain **"Confirm to proceed?"** before executing.
2. Check **Hazardous Area Classification** (Zone 0/1/2, Gas Group IIA/IIB/IIC, T-class) in L3 for every Oil & Gas or petrochemical facility — never specify non-Ex equipment or wrong gland types in classified areas!
3. Run [mvlv_calcs.py](./scripts/mvlv_calcs.py) (and [ieee_battery_calc.py](./scripts/ieee_battery_calc.py) for full IEEE 485/1115/1184 battery specs & live-formula `.xlsx` workbooks) to machine-verify all numerical calculations.
4. Deliver calculations in the mandatory 9-section format (`ee-primary-hv/resources/calculation_sheet_template.md`).

---

## Bundled Python Calculation Engine (`scripts/mvlv_calcs.py`)

Invoke directly from the workspace root:

```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" <subcommand> [options]
```

### Available Calculation Modules

1. **`cable`** — MV/LV Cable Sizing & Verification (IEC 60364-5-52 / IEC 60502 / IEC 60287): ampacity with derating, running & starting voltage drop, adiabatic short-circuit withstand, parallel runs
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" cable --power-kw 160 --voltage-v 400 --pf 0.85 --eff 0.94 --length-m 120 --k-amb 0.87 --k-grp 0.80 --ik-ka 25 --tk-s 0.2 --vd-limit-pct 3.0 --start-mult 6.5 --start-pf 0.25 --start-vd-limit-pct 10.0
   ```
2. **`motor-start`** — Motor Starting Voltage Dip & Torque Check (IEC 60034 / IEEE 399): exact phasor divider through upstream grid, transformer, and feeder cable
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" motor-start --motor-kw 1200 --voltage-kv 6.6 --pf 0.88 --eff 0.95 --lrc-mult 6.0 --start-pf 0.20 --starter dol --tx-mva 10 --tx-uk-pct 8.0 --grid-sk-mva 250 --cable-r-ohm 0.04 --cable-x-ohm 0.03
   ```
3. **`battery`** — IFC-Grade DC Battery, Charger, H₂ Ventilation & DC Short-Circuit / Arc Flash Sizing (**IEEE 485-2020** Lead-Acid VLA/VRLA & **IEEE 1115-2014** Ni-Cd L/M/H full multi-section `S=1..N` matrix, exact Table 1 `T_f` / per-period `T_t`, random load, OEM `R_T`/`K_T`/`cell_amps` curves via `--spec`, **IEEE 946** charger & DC SC, **IEC 62485-2 & IEEE 1635** H₂ ventilation, **NFPA 70E Annex D.5** DC arc flash, and live-formula `--export-xlsx`)
   ```powershell
   # Quick CLI multi-section IEEE 1115 Ni-Cd run with end-of-autonomy peak & Excel export:
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" battery --chem nicd_med --vn 110 --periods "1:85:InitTrip,59:35:Emerg,419:20:Cont,1:100:EndTrip" --random-load-a 20 --temp-c 15 --dc-cable-drop-v 3.0 --export-xlsx Battery_Calc.xlsx
   # Full IFC run with OEM datasheet curve JSON spec:
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/ieee_battery_calc.py" --export-xlsx Battery_IFC.xlsx dc --spec "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/resources/sample_ieee485_battery_spec.json"
   ```
4. **`ups-battery`** — UPS Constant-Power (Watts/Cell) Battery Sizing (**IEEE Std 1184**, inverter efficiency, max EOD DC current, OEM `cell_watts` catalog matching, H₂ ventilation, DC fault & live-formula `--export-xlsx`)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" ups-battery --spec "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/resources/sample_ieee1184_ups_spec.json" --export-xlsx UPS_Battery_Calc.xlsx
   ```
5. **`load-list`** — Load List Demand, Diversity & UPS / Transformer / DG Sizing (O&G Continuous / Intermittent / Standby)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" load-list --cont-kw 1800 --int-kw 950 --stby-kw 600 --pf 0.85 --df-int 0.4 --df-stby 0.1 --margin-pct 15 --redundancy n_plus_1
   ```
6. **`is-loop`** — Intrinsic Safety (IS) Loop Entity Parameter Check (IEC 60079-14, incl. 50% combined C & L rule)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-mv-lv-oil-gas/scripts/mvlv_calcs.py" is-loop --uo 28.0 --io 93.0 --po 0.65 --co 0.083 --lo 4.2 --ui 30.0 --ii 100.0 --pi 0.75 --ci 0.005 --li 0.05 --length-m 250 --c-per-km 0.15 --l-per-km 0.8
   ```

Pass `--json` to any subcommand for machine-readable output.

---

## Reference Documentation (Read On Demand)

- [IEEE Stationary Battery, UPS, Charger, Ventilation & DC Fault Reference](./references/ieee_battery_dc_sizing_reference.md) — Complete IFC methodology for **IEEE 485-2020** (Lead-Acid multi-section `R_T`/`K_T` matrix + exact Table 1 `T_f`), **IEEE 1115-2014** (Ni-Cd L/M/H per-period `T_t`), **IEEE 1184** (UPS W/cell), **IEEE 946** (cell window, dropper diodes, charger, DC short-circuit), **IEC 62485-2 & IEEE 1635** (H₂ ventilation), and **NFPA 70E Annex D.5** (DC arc flash), plus OEM JSON spec workflow (`resources/sample_ieee485_battery_spec.json`, `resources/sample_ieee1184_ups_spec.json`).
- [MV/LV & Oil & Gas Facility Design Reference](./references/mvlv_og_design_reference.md) — Switchgear/MCC forms & IAC, power distribution schemes, PMS/ELMS, motor re-acceleration, offshore IEC 61892/DNV, E-House/LER interfaces, lighting, heat tracing, static earthing, and arc flash.
- [PLN 20 kV MV Switchgear Cubicle (PHBTM) Spec — SK DIR No. 216.K/DIR/2013](./references/pln_mtu_skdir216_phbtm_20kv.md) — Complete PT PLN (Persero) TPG tables & selection rules for all 8 GI 20 kV PHBTM cubicle types (Incoming, Outgoing, Bus Tie, Bus Section, Bus Risers, Bus VT/LA, Bus PS), IAC AFLR 25 kA-1s, LSC2B, CB/CT/VT, relays, energy meters & IEC 61850 interfaces.
- [Hazardous Area Classification & Ex Equipment Reference](./references/hazardous_area_ex_reference.md) — IEC 60079 / API RP 505 / NEC 500-505 zones, EPL, Gas Groups, T-classes, Ex protection methods, barrier vs compression glands, IEC 60079-17 inspections, and Shell DEP / Petronas PTS rules.

---

## Critical MV/LV & O&G Safety Flags
- ⚠️ **Hazardous Area Ignition Risk**: Never mix Ex d / Ex e / Ex i requirements or omit barrier glands where IEC 60079-14 Clause 10.6.2 requires them (e.g., Zone 1 Ex d > 2 L or IIC or cable with unfilled interstices!).
- ⚠️ **Arc Flash (IEEE 1584-2018 / NFPA 70E)**: Analytical screening estimates NEVER replace a full ETAP/SKM/EasyPower arc flash study with verified upstream protective relay/fuse clearing times and bolted-to-arcing fault current ratios.
- ⚠️ **Offshore & Fire-Survival Circuits**: Emergency shutdown (ESD), Fire & Gas (F&G), firewater pumps, deluge valves, and escape lighting require **fire-resistant cables (IEC 60331)** + **LSZH / flame retardant (IEC 60332-3-22 Cat A)** + dedicated segregated routing!
