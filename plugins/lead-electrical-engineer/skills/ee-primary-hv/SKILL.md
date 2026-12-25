---
name: ee-primary-hv
description: >-
  Primary EHV/HV Substation (66 kV to 500 kV AIS/GIS/Hybrid) and Power Plant
  electrical engineering skill. Covers substation layouts and clearances, IEC 60071
  insulation coordination and surge arresters, IEC 60909 short-circuit and IEC 60865
  busbar mechanical/thermal duty, IEC 60076 power transformers and NER/NGR, generator
  step-up / GCB / IPB, IEEE 80 earthing grids, IEEE 998 / IEC 62305 lightning rolling
  sphere, HV cables (IEC 60840/62067/60287), power system studies, Siemens Energy
  8DQ1 230/400 kV GIS Singapore EPC deliverables (gas compartment SLD, UHF PDM,
  cable sealing end/ECC, civil interfaces), Senoko 230 kV GIS / CCPP Singapore codes
  (EMA Transmission Code, IEC 62271-209 TPD-15, POW/soft-start energization, SBD/QRA/FM,
  earthing/CP), and ASEAN utility grid codes (PLN SPLN, PLN SK DIR 216.K/DIR/2013 MTU
  specs, TNB, EMA/SPPG). Activate for any HV primary equipment calculation, 8DQ1 or
  Singapore 230/400 kV GIS engineering, TPG/datasheet, substation or power plant design,
  or HV specification task.
---

# Primary EHV/HV Substation & Power Plant Engineering (`ee-primary-hv`)

## Mandatory Workflow Reminder
Before executing any HV calculation or design deliverable:
1. Run the **L1–L5 Clarification Funnel** (`/substation-lead` Rule 1) and obtain **"Confirm to proceed?"**.
2. Verify consistency with the active **Project Data Sheet** (`ee-task-tracker`).
3. Run [hv_calcs.py](./scripts/hv_calcs.py) to machine-verify all numerical calculations.
4. Format the final output strictly using the 9-section [Calculation Sheet Template](./resources/calculation_sheet_template.md).

---

## Bundled Python Calculation Engine (`scripts/hv_calcs.py`)

Invoke directly from the workspace root:

```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" <subcommand> [options]
```

### Available Calculation Modules

1. **`insulation`** — Insulation Coordination, Altitude Correction, Creepage & Surge Arrester (IEC 60071-1/-2, IEC 60815, IEC 60099-4/-5)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" insulation --um-kv 170 --bil-kv 750 --altitude-m 1200 --pollution heavy --earthing solid --upl-kv 400 --tov-factor 1.4
   ```
2. **`short-circuit`** — Short-Circuit Peak, DC Time Constant, Thermal Equivalent Current & Rigid Busbar Forces (IEC 60909-0, IEC 60865-1)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" short-circuit --ik-ka 40 --xr 14 --freq 50 --tk-s 1.0 --bus-span-m 6.0 --phase-spacing-m 2.5 --tube-od-mm 120 --tube-id-mm 104 --rp02-mpa 160
   ```
3. **`transformer`** — Power Transformer Ratings, Regulation, LV Fault Level, Losses Capitalization & NER Sizing (IEC 60076 / IEC 60909)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" transformer --mva 60 --hv-kv 150 --lv-kv 20 --uk-pct 12.5 --ur-pct 0.5 --grid-sk-mva 10000 --pf 0.9 --ner-if-a 300 --ner-time-s 10
   ```
4. **`earthing`** — Substation Earthing Grid Preliminary Design (IEEE 80-2013 / IEC 61936-1): Conductor sizing, Sverak $R_g$, GPR, $C_s$, 50/70 kg Step & Touch limits, Mesh ($E_m$) & Step ($E_s$) voltage checks
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" earthing --ig-ka 15 --if-total-ka 40 --sf 0.6 --tc-s 0.5 --rho 100 --rho-s 3000 --hs-m 0.15 --lx-m 80 --ly-m 60 --dx-m 8 --dy-m 8 --h-m 0.6 --n-rods 20 --l-rod-m 3.0
   ```
5. **`lightning`** — Direct Stroke Shielding via Rolling Sphere Method (IEC 62305-3 / IEEE 998 EGM)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-primary-hv/scripts/hv_calcs.py" lightning --mode ieee998 --bil-kv 750 --surge-z 400 --mast-h-m 22 --object-h-m 8 --mast-spacing-m 28
   ```

Pass `--json` to any subcommand to emit machine-readable JSON for Excel/CSV post-processing or automated verification.

---

## Reference Documentation (Read On Demand)

- [HV Standards & ASEAN Grid Codes (PLN SPLN, TNB, EMA)](./references/hv_standards_and_asean_codes.md) — IEC/IEEE standard catalog, regional Indonesia/Malaysia/Singapore utility voltage levels, BIL, fault levels, creepage, and Grid Code compliance checkpoints.
- [Singapore 230 kV / 400 kV Siemens Energy 8DQ1 GIS EPC Reference](./references/singapore_230kv_8dq1_gis_epc.md) — Complete primary & EPC interface guide for Singapore SPPG/EMA 8DQ1 GIS projects: gas compartment SLD, mechanical key interlocks, UHF PDM, civil/building services & embedded plate/opening interfaces, 230 kV cable sealing ends (IEC 62271-209) & sheath bonding/ECC, power transformer/DGA/AVR/NGR, and Singapore LEW power-up gates.
- [Singapore Codes & Senoko 230 kV GIS / Power Plant Primary Reference](./references/singapore_230kv_senoko_gis_substation.md) — Complete Singapore statutory hierarchy (EMA/SPPG/PSO/MHA SBD/SCDF QRA/BCA/MOM DfS/CSA CCoP), 8-diameter 1½-CB 230 kV GIS ratings (`4000 A / 63 kA / 1050 kVp`), IEC 62271-209:2019 Fig. 4 (`TPD-15`) GIS-to-EHV cable demarcation, GSUT/GCB/IPBD/UT/ST/UAT/BSDG specs, Point-on-Wave vs Generator/AVR soft-start energization, IEEE 80/SS 551/CP/LPS, and GIS building civil/fire/FM coating criteria.
- [PLN MTU Technical Specifications — SK DIR No. 216.K/DIR/2013](./references/pln_mtu_skdir216_hv_equipment.md) — Complete PT PLN (Persero) Technical Particular Guarantee (TPG) tables, selection criteria, and procurement syntax rules for 70/150/275/500 kV AIS Circuit Breakers (PMT), Disconnectors (PMS), Current Transformers (CT), Capacitive Voltage Transformers (CVT), and Lightning Arresters (LA).
- [HV Primary Design Formulas, Clearances & Checks](./references/hv_formulas_and_design_checks.md) — IEC 61936-1 air clearances, busbar scheme selection matrix, AIS vs GIS vs Hybrid comparison, power plant GSU/GCB/IPB/generator earthing, HV cable bonding & SVL, OHL interface, and "what could go wrong on site" checks.
- [9-Section Calculation Sheet Template](./resources/calculation_sheet_template.md) — Mandatory deliverable template for every calculation.

---

## Critical HV Safety & Verification Flags
- ⚠️ **Software verification mandatory**: Final earthing grid (non-uniform/two-layer soil, transferred potentials, fence earthing) MUST be verified in **CDEGS / ETAP / XGSLab**. Final insulation coordination/TRV/switching transients MUST be verified in **PSCAD / EMTP-RV / PowerFactory**. Final load flow, short-circuit, stability, harmonics, and grid code FRT MUST be verified in **DIgSILENT PowerFactory / ETAP / PSS®E**.
- ⚠️ **DC time constant check**: Whenever $X/R > 14.1$ (at 50 Hz, $\tau > 45\text{ ms}$) or $X/R > 17.0$ (at 60 Hz, $\tau > 45\text{ ms}$), immediately flag special circuit breaker breaking duty (IEC 62271-100 / IEC/IEEE 62271-37-013 for GCB) — standard 45 ms breakers may be underrated for asymmetrical breaking!
- ⚠️ **Altitude > 1000 m ASL**: Always apply IEC 60071-2 $K_a$ correction to external insulation (air clearances, bushings, AIS switchgear, post insulators) AND verify thermal derating of air-cooled transformers/conductors.
