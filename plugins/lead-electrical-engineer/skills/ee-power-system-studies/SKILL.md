---
name: ee-power-system-studies
description: >-
  Technical Power System Analysis and formal Electrical Power System Study Report
  generation. Covers multi-bus AC Newton-Raphson Load Flow & N-1 Contingency Analysis,
  multi-bus IEC 60909-0 Short-Circuit (3-ph, 1-ph earth fault, peak, thermal, switchgear
  duty audit), Harmonic Distortion & Resonance Screening (IEEE 519-2022 / IEC 61000-3-6),
  Arc Flash Hazard Screening (IEEE 1584 / Lee Method / NFPA 70E), Transient Stability
  (SMIB Equal-Area + RK4 CCT) & Grid Code Compliance (PLN/TNB/EMA FRT, reactive power,
  frequency droop, SSR awareness), ETAP/DIgSILENT PowerFactory model QA, and automated
  full Study Report creation. Activate for any power system study, network modeling,
  contingency, harmonic, arc flash, stability, grid code compliance, or study report task.
---

# Technical Power System Analysis & Study Reporting (`ee-power-system-studies`)

## Mandatory Workflow Reminder
1. Run the **L1–L5 Clarification Funnel** (`/substation-lead` Rule 1) — verify network topology/SLD, base MVA, voltage levels, equipment impedances ($X/R$, $u_k\%$, vector groups, NERs), operating cases (`Max Load / Min Gen`, `Min Load / Max Gen`, `N-1`, `Islanded`), and governing utility/client acceptance criteria — and get **"Confirm to proceed?"**.
2. Machine-verify all multi-bus studies and generate formal reports using [power_studies.py](./scripts/power_studies.py) (powered by `numpy`).
3. Structure every formal study report per [power_system_study_report_template.md](./resources/power_system_study_report_template.md) and include explicit software verification flags (**ETAP / DIgSILENT PowerFactory / PSCAD / PSS®E / SKM / EasyPower**) wherever commercial dynamic/EMT certification is required.

---

## Bundled Multi-Bus Power System Engine (`scripts/power_studies.py`)

Invoke directly from the workspace root:

```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" <subcommand> [options]
```

Start from or adapt [sample_network.json](./resources/sample_network.json) (a realistic 5-bus `150 kV / 20 kV / 0.4 kV` GIS Substation & Data Center/Industrial network with parallel transformers, NER earthing, capacitor bank, harmonic load, and standby generator!).

### Available Study & Reporting Modules

1. **`load-flow`** — Multi-Bus AC Newton-Raphson Power Flow + Automated N-1 Contingency Analysis
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" load-flow --network "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/resources/sample_network.json" --n-minus-1
   ```
2. **`short-circuit`** — Multi-Bus IEC 60909-0 Short-Circuit Study (3-ph $I_k''$, 1-ph $I_{k1}''$, Peak $i_p$, DC $\tau$, Thermal $I_{th}$, and Switchgear Duty Audit via $Z_1$ & $Z_0$ matrices)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" short-circuit --network "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/resources/sample_network.json" --case max
   ```
3. **`harmonics`** — IEEE 519-2022 & IEC 61000-3-6 Harmonic Distortion ($THD_V$, $TDD$) & Capacitor Parallel Resonance Screening
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" harmonics --v-kv 20 --sk-mva 450 --il-a 600 --qcap-mvar 4.5 --spectrum "5:18,7:12,11:7,13:5,17:3,19:2" --freq 50
   ```
4. **`arc-flash`** — Arc Flash Incident Energy & Boundary Screening (IEEE 1584-2018 Annex D Lee Method & NFPA 70E PPE Category Mapping)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" arc-flash --v-kv 20 --ibf-ka 18.5 --t-clear-s 0.25 --working-dist-mm 910
   ```
5. **`grid-code`** — Transient Stability Critical Clearing Time (SMIB Equal-Area + RK4 Swing Integration), Reactive Power Capability (with GSU losses), & Primary Frequency Droop / RoCoF Screening
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" grid-code --p-mw 150 --s-mva 176.5 --h-s 4.5 --xdp-pu 0.25 --xt-pu 0.12 --xline-pu 0.15 --freq 50 --t-clear-ms 100 --pf-lag 0.85 --pf-lead 0.95 --droop-pct 4.0 --df-hz -0.5
   ```
6. **`generate-report`** — **End-to-End Formal Electrical Power System Study Report Generator** (runs N-0 Load Flow, N-1 Contingencies, IEC 60909 Max/Min Short-Circuit & Equipment Duty Audit, Harmonics, Arc Flash, and Grid Code Checks from a network JSON and writes a full client-ready `.md` report!)
   ```powershell
   python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-power-system-studies/scripts/power_studies.py" generate-report --network "<project_network.json>" --output "<Study_Report.md>" --project-name "JKT03 150/20 kV Substation" --doc-no "JKT03-E-STU-0001" --rev "A"
   ```
7. **Formal Microsoft Word (`.docx`) Study Report Delivery** — Pair with the bundled **`ee-docx-reports`** skill and **`docx-engineering-report`** agent (`skills/ee-docx-reports/scripts/docx_engine.py render-study`) to render `power_studies.py --json` outputs directly into the branded `Load_Flow_Study_Report_Template.docx`, validate OOXML integrity, refresh Word TOC/TOF/TOT/SEQ/REF/PAGE fields, and export a QA PDF.

Pass `--json` to any individual analysis subcommand for machine-readable output.

---

## Reference Documentation & Templates (Read On Demand)

- [Power System Study Methodologies & Acceptance Criteria](./references/study_methodologies_and_criteria.md) — Governing acceptance criteria for Load Flow, Short-Circuit, Motor Starting, Harmonics (IEEE 519-2022 / IEC 61000-3-6), Arc Flash (IEEE 1584-2018 / NFPA 70E), Dynamic Stability / Grid Code (PLN/TNB/EMA FRT/LVRT/Reactive/Freq/SSR), and EMT/TRV studies.
- [ETAP / DIgSILENT PowerFactory Model Data & QA Audit Guide](./references/etaps_powerfactory_model_qa.md) — Input data checklist for commercial software models, typical pitfalls, Lead Engineer study audit checks, and **ETAP `ZNyn11` aux/earthing transformer (`Dyn11` + independent Zig-Zag) & NER/NGR modeling + 4-test SLG verification guide**.
- [Electrical Power System Study Report Template](./resources/power_system_study_report_template.md) — Complete client/utility-grade study report structure.
- [Sample 5-Bus Network JSON Model](./resources/sample_network.json) — Ready-to-edit schema template for multi-bus studies and automated reporting.

---

## Mandatory Study Verification & Sign-Off Disclaimer
- ⚠️ **Commercial Software Certification**: `power_studies.py` provides machine-verified steady-state AC Newton-Raphson load flow, N-1 contingency, IEC 60909 sequence short-circuit, IEEE 519 harmonic screening, Lee arc-flash screening, and SMIB RK4 stability screening for FEED, design verification, checker audits, and rapid sensitivity runs. Final statutory/utility Grid Code submissions, full multi-machine transient stability/SSR, detailed IEEE 1584-2018 electrode-specific arc-flash labeling, and EMT/TRV insulation coordination **MUST** be executed and stamped in certified commercial tools (**DIgSILENT PowerFactory, ETAP, PSCAD, PSS®E, SKM, EasyPower**) by a licensed engineer.
