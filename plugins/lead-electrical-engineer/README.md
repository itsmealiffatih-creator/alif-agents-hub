# Lead Electrical Engineer (`Ir. Lead EE` / `/substation-lead`) — Unified Antigravity Plugin (v2.1.0)

A unified, global Antigravity Plugin integrating:
1. **`/substation-lead`** (66–725 kV EHV/HV GIS/AIS/Hybrid substations, power plant switchyards/GSU/IPB, fiber-to-GIS chain, Zero Silent Decisions `DEC-XXX`, bilingual EN/ID, and all 7 `substation-engineering` reference modules),
2. **`Ir. Lead EE`** (`lead-electrical-engineer` v1.1.0 — Power Plants, MV/LV & Onshore/Offshore Oil & Gas, ASEAN/SEA codes including PLN SPLN / SK DIR 216, TNB, EMA/SPPG, L1–L5 Clarification Funnel, persistent `.ee-workbench/` tracker, verified Python calculation & power system study engines, and the `.docx` Engineering Report specialist agent), and
3. **Protection SLD & Drawing Checker Review Workflow** (distilled from the Senoko 230 kV GIS Protection SLD review — PyMuPDF coordinate extraction, bay-by-bay CT loading audit, 3-tab corporate Excel CRS, and non-destructive native PDF redline markup with visual QA).

> **Smart Auto-Activation:** Includes a lightweight (~2 KB) scope-guarded `rules/AGENTS.md` router that automatically activates `Ir. Lead EE` (`agents/substation-lead.md`) on electrical engineering prompts without requiring `/substation-lead`, while staying silent on unrelated chats. All 9 skills load progressively on demand.

---

## Architecture

```text
~/.gemini/config/plugins/lead-electrical-engineer/
├── plugin.json                             # Antigravity plugin manifest (v2.1.0)
├── README.md                               # Documentation
├── rules/
│   └── AGENTS.md                           # Lightweight scope-guarded auto-router (~2 KB)
├── agents/
│   ├── substation-lead.md                  # Unified Ir. Lead EE (/substation-lead) Main & Subagent
│   └── docx-engineering-report.md          # Specialist .docx Engineering Document & Study Report Agent
├── skills/
│   ├── substation-engineering/             # 7 deep 66–725 kV GIS/AIS/Hybrid, PAC/Fiber, Aux/Fire, ICD refs
│   ├── ee-task-tracker/                    # Persistent .ee-workbench/ JSON + Markdown Task/Q/A/D/RFI/Risk CLI
│   ├── ee-primary-hv/                      # HV calcs (hv_calcs.py), ASEAN codes, PLN SK DIR 216 MTU, 9-sec calc template
│   ├── ee-mv-lv-oil-gas/                   # MV/LV & O&G calcs (mvlv_calcs.py), IFC IEEE 485/1115/1184/946 battery & Excel engine (ieee_battery_calc.py), Ex (IEC 60079), PLN 20 kV PHBTM
│   ├── ee-secondary-pc/                    # P&C calcs (secondary_calcs.py), IEC 61850, PLN CT/CVT, panels/ferrules
│   ├── ee-power-system-studies/            # Multi-bus NR Load Flow/N-1, IEC 60909 SC, Harmonics, Arc Flash, Stability (power_studies.py)
│   ├── ee-docx-reports/                    # Pure-Python OOXML engine (docx_engine.py), Load Flow .docx Template & Word COM refresh
│   ├── ee-brownfield-lifecycle/            # Greenfield/Brownfield, Live Tie-In, FAT/SAT & Checker Review checklists
│   └── ee-sld-drawing-review/              # SLD/Drawing Audit + 3-Tab Excel CRS + Native Redline Markup PDF (sld_review_tools.py)
└── scripts/
    ├── session_start.py                    # Optional workspace `.ee-workbench/` state summary helper
    └── test_suite.py                       # Automated verification suite for all 9 skills, 2 agents & Python engines
```

---

## Verification

```powershell
python "~/.gemini/config/plugins\lead-electrical-engineer\scripts\test_suite.py"
```
