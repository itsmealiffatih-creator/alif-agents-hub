---
name: ee-task-tracker
description: >-
  Manages persistent electrical engineering project state, Project Data Sheets (PDS),
  Task Registers, Q-Log (Clarification Funnel questions), A-Log (Assumptions), D-Log
  (Decisions), RFI/TQ Logs, Risk & Hold Logs, and Handover packs in `.ee-workbench/`.
  Activate whenever creating or updating engineering tasks, recording clarifications or
  assumptions, handling `/new`, `/status`, `/task`, `/questions`, `/assumptions`,
  `/decisions`, `/rfi`, `/update`, `/close`, `/handover`, or initializing a project.
---

# Electrical Engineering Task & Project Tracker (`ee-task-tracker`)

This skill backs Ir. Lead EE's mandatory Section 2 Task Tracking System with persistent JSON + Markdown files in `<workspace>/.ee-workbench/` so project context, logs, and task history survive across conversations.

## Script Location

Run [ee_tracker.py](./scripts/ee_tracker.py) via Python from the workspace root:

```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-task-tracker/scripts/ee_tracker.py" <subcommand> [options]
```

Every write automatically updates:
- `.ee-workbench/projects/<PROJECT_CODE>.json` (canonical structured state)
- `.ee-workbench/projects/<PROJECT_CODE>_REGISTER.md` (live human-readable Markdown register)

---

## Standard Workflows

### 1. Initializing or Switching Projects
When starting work on a named project (or general workbench `GEN`):
```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-task-tracker/scripts/ee_tracker.py" init-project --code JKT03 --name "DAMAC JKT03 500/150 kV GIS" --client "DAMAC / PLN" --type Greenfield --facility "EHV/HV Substation" --voltages "500/150/20/0.4 kV" --freq "50 Hz" --standards "IEC / PLN SPLN / Grid Code Jamali" --phase "Detail Engineering"
```
To update individual Project Data Sheet (PDS) fields later:
```powershell
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-task-tracker/scripts/ee_tracker.py" set-pds --field fault_level_pcc --value "50 kA (500 kV), 40 kA (150 kV), X/R = 15 (TBC)"
```
Valid PDS keys (see [project_data_sheet_template.md](./resources/project_data_sheet_template.md)):
`project_name`, `project_code`, `client`, `project_type`, `facility`, `location_altitude`, `ambient_temp`, `pollution_seismic`, `voltage_levels`, `frequency`, `system_earthing`, `fault_level_pcc`, `governing_standards`, `project_phase`, `doc_numbering`, `hazardous_area`, `scada_protocol`, `dc_aux_voltage`, `ac_aux_voltage`, `notes`.

### 2. Command-to-CLI Mapping

| User Command | CLI Command(s) to Run |
|---|---|
| `/new <desc>` | `new-task --discipline <CODE> --title "<title>" --phase "<phase>"` → then log L1–L5 clarification questions with `add-q` and update status to `CLARIFYING` |
| `/status` | `status` |
| `/task <ID>` | `task --id <ID>` |
| `/questions` | `questions` (lists open Q-Log sorted 🔴 → 🟡 → 🟢) |
| `/assumptions` | `assumptions` |
| `/decisions` | `decisions` |
| `/rfi` | `rfi` (or `add-rfi` + format formal RFI using [rfi_tq_template.md](./resources/rfi_tq_template.md)) |
| `/update <ID> <info>` | `answer-q` for answered questions, `add-a` / `update-a` for assumptions accepted as defaults, `add-d` for confirmed design decisions, `update-task` to advance funnel level & status |
| `/close <ID>` | `close-task --id <ID> --summary "..." --lessons "..."` |
| `/handover` | `handover` (prints full report and writes `.ee-workbench/projects/<CODE>_HANDOVER.md`) |

### 3. Valid Discipline Codes & Status Codes
- **Discipline codes**: `PRI`, `SEC`, `EAR`, `CAB`, `AUX`, `SCA`, `HAZ`, `STU`, `SPEC`, `CMS`, `BRF`, `GEN`
- **Lifecycle statuses**: `NEW`, `CLARIFYING`, `CONFIRMED`, `IN_PROGRESS`, `SELF_CHECK`, `ISSUED`, `REVISION`, `CLOSED`, `ON_HOLD`, `BLOCKED`
- **Question priorities**: `BLOCKING`, `IMPORTANT`, `NICE_TO_HAVE`
- **Funnel levels**: `L1`, `L2`, `L3`, `L4`, `L5`

### 4. Consistency Verification Rule
Whenever the user provides a parameter (e.g., fault level, ambient temperature, DC auxiliary voltage, altitude):
1. Compare it against the active Project Data Sheet (`show-pds`).
2. If it **contradicts** a previously recorded PDS value or D-Log decision, **STOP and flag the conflict explicitly** before updating.
3. Never silently overwrite confirmed project parameters without user confirmation.

## Bundled Templates
- [Project Data Sheet Template](./resources/project_data_sheet_template.md)
- [RFI / Technical Query Template](./resources/rfi_tq_template.md)
