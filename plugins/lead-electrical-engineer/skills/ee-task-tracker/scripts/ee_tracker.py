#!/usr/bin/env python3
"""
Persistent Project & Task Tracking CLI for the Lead Electrical Engineer Agent (Ir. Lead EE).

Stores structured JSON state + auto-rendered Markdown registers under:
    <workspace>/.ee-workbench/
        active_project.json
        projects/<PROJECT_CODE>.json
        projects/<PROJECT_CODE>_REGISTER.md
        projects/<PROJECT_CODE>_HANDOVER.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

DISCIPLINES = {
    "PRI": "Primary HV/MV/LV",
    "SEC": "Secondary / P&C",
    "EAR": "Earthing & Lightning",
    "CAB": "Cables",
    "AUX": "AC/DC Auxiliary & UPS",
    "SCA": "SCADA / Comm / IEC 61850",
    "HAZ": "Hazardous Area (Ex)",
    "STU": "Power System Studies",
    "SPEC": "Specifications / Datasheets / TBE",
    "CMS": "Testing & Commissioning",
    "BRF": "Brownfield Survey & Tie-In",
    "GEN": "General / Coordination",
}

STATUS_LABELS = {
    "NEW": "🆕 NEW",
    "CLARIFYING": "❓ CLARIFYING",
    "CONFIRMED": "✅ CONFIRMED",
    "IN_PROGRESS": "⚙️ IN PROGRESS",
    "SELF_CHECK": "🔍 SELF-CHECK",
    "ISSUED": "📤 ISSUED",
    "REVISION": "🔁 REVISION",
    "CLOSED": "✔️ CLOSED",
    "ON_HOLD": "⏸️ ON HOLD",
    "BLOCKED": "⛔ BLOCKED",
}

PRIORITY_ORDER = {"BLOCKING": 0, "IMPORTANT": 1, "NICE_TO_HAVE": 2}
PRIORITY_LABELS = {
    "BLOCKING": "🔴 BLOCKING",
    "IMPORTANT": "🟡 IMPORTANT",
    "NICE_TO_HAVE": "🟢 NICE-TO-HAVE",
}

FUNNEL_LEVELS = ("L1", "L2", "L3", "L4", "L5")

PDS_FIELDS = [
    ("project_name", "Project Name"),
    ("project_code", "Project Code"),
    ("client", "Client / End-User"),
    ("project_type", "Type (Greenfield / Brownfield)"),
    ("facility", "Facility Type"),
    ("location_altitude", "Location / Country / Altitude"),
    ("ambient_temp", "Ambient Temp (max / min / design)"),
    ("pollution_seismic", "Pollution Class (IEC 60815) / Seismic"),
    ("voltage_levels", "Voltage Levels"),
    ("frequency", "System Frequency"),
    ("system_earthing", "System Earthing (per voltage level)"),
    ("fault_level_pcc", "Fault Level at PCC (Ik'', X/R)"),
    ("governing_standards", "Governing Standards & Grid Code"),
    ("project_phase", "Project Phase"),
    ("doc_numbering", "Doc Numbering / Revision Convention"),
    ("hazardous_area", "Hazardous Area (Zone, Gas Group, T-class)"),
    ("scada_protocol", "SCADA / Comm Protocol"),
    ("dc_aux_voltage", "DC Aux Voltage"),
    ("ac_aux_voltage", "AC Aux Voltage"),
    ("notes", "Additional Project Notes"),
]


def _configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def _today() -> str:
    return dt.date.today().isoformat()


def _sanitize_code(code: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", code.strip().upper())
    if not cleaned:
        raise ValueError("Project code must contain alphanumeric characters.")
    return cleaned


def _wb_dir(root: Path) -> Path:
    return root / ".ee-workbench"


def _projects_dir(root: Path) -> Path:
    return _wb_dir(root) / "projects"


def _active_file(root: Path) -> Path:
    return _wb_dir(root) / "active_project.json"


def _project_file(root: Path, code: str) -> Path:
    return _projects_dir(root) / f"{code}.json"


def _register_file(root: Path, code: str) -> Path:
    return _projects_dir(root) / f"{code}_REGISTER.md"


def _handover_file(root: Path, code: str) -> Path:
    return _projects_dir(root) / f"{code}_HANDOVER.md"


def _get_active_code(root: Path, explicit: str | None = None) -> str:
    if explicit:
        return _sanitize_code(explicit)
    af = _active_file(root)
    if not af.exists():
        raise FileNotFoundError(
            "No active project initialized. Run `init-project --code <CODE> --name \"<Name>\"` first."
        )
    data = json.loads(af.read_text(encoding="utf-8"))
    code = data.get("active_project")
    if not code:
        raise FileNotFoundError("Active project pointer is empty.")
    return code


def _load_state(root: Path, code: str) -> dict[str, Any]:
    pf = _project_file(root, code)
    if not pf.exists():
        raise FileNotFoundError(f"Project `{code}` does not exist at {pf}.")
    return json.loads(pf.read_text(encoding="utf-8"))


def _save_state(root: Path, state: dict[str, Any]) -> None:
    code = state["project_code"]
    _projects_dir(root).mkdir(parents=True, exist_ok=True)
    state["updated_at"] = _now_iso()
    _project_file(root, code).write_text(
        json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    _register_file(root, code).write_text(_render_register_md(state), encoding="utf-8")


def _esc(val: Any) -> str:
    return str(val if val is not None else "").replace("\n", " ").replace("|", "\\|").strip()


def _next_seq_id(items: list[dict], prefix: str, key: str) -> str:
    max_n = 0
    pat = re.compile(rf"^{re.escape(prefix)}-(\d+)$")
    for item in items:
        m = pat.match(str(item.get(key, "")))
        if m:
            max_n = max(max_n, int(m.group(1)))
    return f"{prefix}-{max_n + 1:03d}"


def _next_task_id(tasks: list[dict], project_code: str, discipline: str) -> str:
    prefix = f"{project_code}-{discipline}"
    return _next_seq_id(tasks, prefix, "task_id")


def _render_pds_md(state: dict[str, Any]) -> str:
    pds = state.get("project_data_sheet", {})
    lines = ["| Field | Value |", "|---|---|"]
    for key, label in PDS_FIELDS:
        val = pds.get(key) or "TBC"
        lines.append(f"| **{label}** | {_esc(val)} |")
    return "\n".join(lines)


def _render_task_table(state: dict[str, Any]) -> str:
    tasks = state.get("tasks", [])
    q_log = state.get("q_log", [])
    a_log = state.get("a_log", [])

    lines = [
        "| Task ID | Title | Phase | Status | Funnel | Open Qs | Open As | Deliverable | Rev | Owner | Due |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    if not tasks:
        lines.append("| *(no tasks yet)* | | | | | | | | | | |")
        return "\n".join(lines)

    for t in tasks:
        tid = t["task_id"]
        open_q = sum(1 for q in q_log if q.get("task_id") == tid and q.get("status") == "Open")
        open_a = sum(1 for a in a_log if a.get("task_id") == tid and a.get("status") == "Open")
        st_label = STATUS_LABELS.get(t.get("status", "NEW"), t.get("status", "NEW"))
        lines.append(
            f"| `{_esc(tid)}` | {_esc(t.get('title'))} | {_esc(t.get('phase') or '-')} | "
            f"{st_label} | {_esc(t.get('funnel_level') or 'L1')} | {open_q} | {open_a} | "
            f"{_esc(t.get('deliverable') or '-')} | {_esc(t.get('rev') or '0')} | "
            f"{_esc(t.get('owner') or 'Ir. Lead EE')} | {_esc(t.get('due') or '-')} |"
        )
    return "\n".join(lines)


def _render_q_table(questions: list[dict[str, Any]]) -> str:
    lines = [
        "| Q-ID | Task ID | Level | Priority | Question | Proposed Default | Answer | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]
    if not questions:
        lines.append("| *(none)* | | | | | | | |")
        return "\n".join(lines)
    sorted_qs = sorted(
        questions,
        key=lambda q: (
            0 if q.get("status") == "Open" else 1,
            PRIORITY_ORDER.get(q.get("priority", "IMPORTANT"), 9),
            q.get("q_id", ""),
        ),
    )
    for q in sorted_qs:
        prio = PRIORITY_LABELS.get(q.get("priority", ""), q.get("priority", ""))
        lines.append(
            f"| `{_esc(q['q_id'])}` | `{_esc(q.get('task_id'))}` | {_esc(q.get('level'))} | "
            f"{prio} | {_esc(q.get('question'))} | {_esc(q.get('default_value') or '-')} | "
            f"{_esc(q.get('answer') or '-')} | {_esc(q.get('status'))} |"
        )
    return "\n".join(lines)


def _render_a_table(assumptions: list[dict[str, Any]]) -> str:
    lines = [
        "| A-ID | Task ID | Assumption | Basis / Standard | Impact if Wrong | Status |",
        "|---|---|---|---|---|---|",
    ]
    if not assumptions:
        lines.append("| *(none)* | | | | | |")
        return "\n".join(lines)
    for a in assumptions:
        lines.append(
            f"| `{_esc(a['a_id'])}` | `{_esc(a.get('task_id'))}` | {_esc(a.get('assumption'))} | "
            f"{_esc(a.get('basis'))} | {_esc(a.get('impact'))} | {_esc(a.get('status'))} |"
        )
    return "\n".join(lines)


def _render_d_table(decisions: list[dict[str, Any]]) -> str:
    lines = [
        "| D-ID | Task ID | Decision | Rationale | Decided By | Date |",
        "|---|---|---|---|---|---|",
    ]
    if not decisions:
        lines.append("| *(none)* | | | | | |")
        return "\n".join(lines)
    for d in decisions:
        lines.append(
            f"| `{_esc(d['d_id'])}` | `{_esc(d.get('task_id'))}` | {_esc(d.get('decision'))} | "
            f"{_esc(d.get('rationale'))} | {_esc(d.get('decided_by'))} | {_esc(d.get('date'))} |"
        )
    return "\n".join(lines)


def _render_rfi_table(rfis: list[dict[str, Any]]) -> str:
    lines = [
        "| RFI-ID | Task ID | To | Subject | Required By | Status | Response |",
        "|---|---|---|---|---|---|---|",
    ]
    if not rfis:
        lines.append("| *(none)* | | | | | | |")
        return "\n".join(lines)
    for r in rfis:
        lines.append(
            f"| `{_esc(r['rfi_id'])}` | `{_esc(r.get('task_id') or '-')}` | {_esc(r.get('to'))} | "
            f"{_esc(r.get('subject'))} | {_esc(r.get('required_by') or 'TBC')} | "
            f"{_esc(r.get('status'))} | {_esc(r.get('response') or '-')} |"
        )
    return "\n".join(lines)


def _render_risk_table(risks: list[dict[str, Any]]) -> str:
    lines = [
        "| R-ID | Task ID | Description | Consequence | Mitigation | Owner | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    if not risks:
        lines.append("| *(none)* | | | | | | |")
        return "\n".join(lines)
    for r in risks:
        lines.append(
            f"| `{_esc(r['r_id'])}` | `{_esc(r.get('task_id') or '-')}` | {_esc(r.get('description'))} | "
            f"{_esc(r.get('consequence'))} | {_esc(r.get('mitigation'))} | "
            f"{_esc(r.get('owner') or 'Ir. Lead EE')} | {_esc(r.get('status'))} |"
        )
    return "\n".join(lines)


def _render_register_md(state: dict[str, Any]) -> str:
    code = state["project_code"]
    pds = state.get("project_data_sheet", {})
    sections = [
        f"# Electrical Engineering Project Register — `{code}` ({pds.get('project_name') or code})",
        f"_Last updated: {state.get('updated_at', _now_iso())}_\n",
        "## 1. Project Data Sheet (PDS)",
        _render_pds_md(state),
        "\n## 2. Task Register",
        _render_task_table(state),
        "\n## 3. Open Questions (Q-Log)",
        _render_q_table(state.get("q_log", [])),
        "\n## 4. Assumptions Log (A-Log)",
        _render_a_table(state.get("a_log", [])),
        "\n## 5. Decisions Log (D-Log)",
        _render_d_table(state.get("d_log", [])),
        "\n## 6. RFI / Technical Query Log",
        _render_rfi_table(state.get("rfi_log", [])),
        "\n## 7. Risk & Hold Register",
        _render_risk_table(state.get("risk_log", [])),
    ]
    return "\n".join(sections) + "\n"


def _render_handover_md(state: dict[str, Any]) -> str:
    code = state["project_code"]
    pds = state.get("project_data_sheet", {})
    tasks = state.get("tasks", [])
    open_tasks = [t for t in tasks if t.get("status") != "CLOSED"]
    closed_tasks = [t for t in tasks if t.get("status") == "CLOSED"]
    open_qs = [q for q in state.get("q_log", []) if q.get("status") == "Open"]
    open_as = [a for a in state.get("a_log", []) if a.get("status") == "Open"]
    open_rfis = [r for r in state.get("rfi_log", []) if r.get("status") not in ("Closed", "Answered")]
    open_risks = [r for r in state.get("risk_log", []) if r.get("status") != "Closed"]

    lines = [
        f"# Lead Electrical Engineer Handover Pack — `{code}`",
        f"**Project:** {pds.get('project_name') or code} | **Client:** {pds.get('client') or 'TBC'} | **Generated:** {_now_iso()}",
        "",
        "## Executive Summary",
        f"- **Total Tasks:** {len(tasks)} ({len(open_tasks)} Open, {len(closed_tasks)} Closed)",
        f"- **Open Questions (Q-Log):** {len(open_qs)} "
        f"({sum(1 for q in open_qs if q.get('priority') == 'BLOCKING')} 🔴 BLOCKING)",
        f"- **Open Assumptions (A-Log):** {len(open_as)}",
        f"- **Open RFIs / TQs:** {len(open_rfis)}",
        f"- **Active Risks / Holds:** {len(open_risks)}",
        "",
        "## 1. Project Data Sheet (PDS)",
        _render_pds_md(state),
        "",
        "## 2. Task Register",
        _render_task_table(state),
        "",
        "## 3. Open Questions Requiring Action",
        _render_q_table(open_qs),
        "",
        "## 4. Open Assumptions Requiring Verification",
        _render_a_table(open_as),
        "",
        "## 5. Open RFIs / Technical Queries",
        _render_rfi_table(open_rfis),
        "",
        "## 6. Active Risks & Holds",
        _render_risk_table(open_risks),
        "",
        "## 7. Key Decisions Recorded (D-Log)",
        _render_d_table(state.get("d_log", [])),
    ]
    if closed_tasks:
        lines.append("\n## 8. Closed Tasks & Lessons Learned")
        for t in closed_tasks:
            lines.append(f"- **`{t['task_id']}` — {t['title']}**: {t.get('close_summary') or 'Completed.'}")
            if t.get("lessons_learned"):
                lines.append(f"  - *Lessons learned:* {t['lessons_learned']}")
    return "\n".join(lines) + "\n"


# --- Command handlers ---------------------------------------------------------


def cmd_init_project(args: argparse.Namespace, root: Path) -> None:
    code = _sanitize_code(args.code)
    pf = _project_file(root, code)
    if pf.exists() and not args.force:
        raise FileExistsError(
            f"Project `{code}` already exists. Use `switch-project --code {code}` or pass `--force`."
        )
    pds = {k: "" for k, _ in PDS_FIELDS}
    pds["project_code"] = code
    pds["project_name"] = args.name
    if args.client:
        pds["client"] = args.client
    if args.type:
        pds["project_type"] = args.type
    if args.facility:
        pds["facility"] = args.facility
    if args.location:
        pds["location_altitude"] = args.location
    if args.ambient:
        pds["ambient_temp"] = args.ambient
    if args.voltages:
        pds["voltage_levels"] = args.voltages
    if args.freq:
        pds["frequency"] = args.freq
    if args.standards:
        pds["governing_standards"] = args.standards
    if args.phase:
        pds["project_phase"] = args.phase

    state = {
        "project_code": code,
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
        "project_data_sheet": pds,
        "tasks": [],
        "q_log": [],
        "a_log": [],
        "d_log": [],
        "rfi_log": [],
        "risk_log": [],
    }
    _save_state(root, state)
    _wb_dir(root).mkdir(parents=True, exist_ok=True)
    _active_file(root).write_text(
        json.dumps({"active_project": code, "updated_at": _now_iso()}, indent=2),
        encoding="utf-8",
    )
    print(f"Initialized and activated project `{code}` ({args.name}).")
    print(f"Register written to: {_register_file(root, code)}")


def cmd_list_projects(_args: argparse.Namespace, root: Path) -> None:
    pdir = _projects_dir(root)
    active = None
    if _active_file(root).exists():
        active = json.loads(_active_file(root).read_text(encoding="utf-8")).get("active_project")
    if not pdir.exists():
        print("No projects initialized in `.ee-workbench/` yet.")
        return
    files = sorted(pdir.glob("*.json"))
    if not files:
        print("No projects found.")
        return
    print("| Active | Code | Project Name | Client | Tasks | Updated |")
    print("|---|---|---|---|---|---|")
    for f in files:
        st = json.loads(f.read_text(encoding="utf-8"))
        code = st["project_code"]
        pds = st.get("project_data_sheet", {})
        mark = "⭐" if code == active else ""
        print(
            f"| {mark} | `{code}` | {_esc(pds.get('project_name'))} | "
            f"{_esc(pds.get('client') or '-')} | {len(st.get('tasks', []))} | "
            f"{_esc(st.get('updated_at'))} |"
        )


def cmd_switch_project(args: argparse.Namespace, root: Path) -> None:
    code = _sanitize_code(args.code)
    _load_state(root, code)  # validates existence
    _active_file(root).write_text(
        json.dumps({"active_project": code, "updated_at": _now_iso()}, indent=2),
        encoding="utf-8",
    )
    print(f"Switched active project to `{code}`.")


def cmd_set_pds(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    valid_keys = {k for k, _ in PDS_FIELDS}
    updates: dict[str, str] = {}
    if args.json:
        updates = json.loads(args.json)
    elif args.field:
        updates[args.field] = args.value or ""
    else:
        raise ValueError("Specify either `--field <key> --value <val>` or `--json '{...}'`.")

    conflicts = []
    for k, v in updates.items():
        if k not in valid_keys:
            raise ValueError(f"Unknown PDS field `{k}`. Valid keys: {', '.join(sorted(valid_keys))}")
        old = state["project_data_sheet"].get(k, "")
        if old and old != v:
            conflicts.append(f"- `{k}` changed from `{old}` -> `{v}`")
        state["project_data_sheet"][k] = v
    _save_state(root, state)
    print(f"Updated Project Data Sheet for `{code}`.")
    if conflicts:
        print("Changed fields (verify no conflict with issued deliverables):")
        print("\n".join(conflicts))


def cmd_show_pds(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    print(f"### Project Data Sheet — `{code}`\n")
    print(_render_pds_md(state))


def cmd_new_task(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    disc = args.discipline.upper()
    if disc not in DISCIPLINES:
        raise ValueError(f"Invalid discipline `{disc}`. Valid: {', '.join(DISCIPLINES)}")
    tid = _next_task_id(state["tasks"], code, disc)
    task = {
        "task_id": tid,
        "discipline": disc,
        "title": args.title,
        "phase": args.phase or state["project_data_sheet"].get("project_phase") or "Detail Engineering",
        "status": "NEW",
        "funnel_level": args.funnel or "L1",
        "inputs_pending": "",
        "deliverable": args.deliverable or "TBC",
        "rev": "0",
        "owner": args.owner or "Ir. Lead EE",
        "due": args.due or "-",
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
        "notes": [],
        "close_summary": "",
        "lessons_learned": "",
    }
    state["tasks"].append(task)
    _save_state(root, state)
    print(f"Created task `{tid}`: {args.title} ({STATUS_LABELS['NEW']})")


def _find_task(state: dict[str, Any], tid: str) -> dict[str, Any]:
    for t in state["tasks"]:
        if t["task_id"].upper() == tid.upper():
            return t
    raise KeyError(f"Task `{tid}` not found in project `{state['project_code']}`.")


def cmd_update_task(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.id)
    if args.status:
        st = args.status.upper()
        if st not in STATUS_LABELS:
            raise ValueError(f"Invalid status `{st}`. Valid: {', '.join(STATUS_LABELS)}")
        t["status"] = st
    if args.funnel:
        fl = args.funnel.upper()
        if fl not in FUNNEL_LEVELS:
            raise ValueError(f"Invalid funnel level `{fl}`. Valid: {', '.join(FUNNEL_LEVELS)}")
        t["funnel_level"] = fl
    if args.rev is not None:
        t["rev"] = args.rev
    if args.inputs_pending is not None:
        t["inputs_pending"] = args.inputs_pending
    if args.deliverable is not None:
        t["deliverable"] = args.deliverable
    if args.owner is not None:
        t["owner"] = args.owner
    if args.due is not None:
        t["due"] = args.due
    if args.note:
        t.setdefault("notes", []).append(f"[{_now_iso()}] {args.note}")
    t["updated_at"] = _now_iso()
    _save_state(root, state)
    print(
        f"Updated `{t['task_id']}` -> Status: {STATUS_LABELS[t['status']]} | "
        f"Funnel: {t['funnel_level']} | Rev: {t['rev']}"
    )


def cmd_status(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    open_qs = sum(1 for q in state["q_log"] if q.get("status") == "Open")
    open_as = sum(1 for a in state["a_log"] if a.get("status") == "Open")
    print(f"### Task Register — `{code}` ({state['project_data_sheet'].get('project_name') or code})\n")
    print(_render_task_table(state))
    print(f"\n❓ Total Open Questions: {open_qs} | ⚠️ Total Open Assumptions: {open_as}")


def cmd_task_detail(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.id)
    tid = t["task_id"]
    qs = [q for q in state["q_log"] if q.get("task_id") == tid]
    as_ = [a for a in state["a_log"] if a.get("task_id") == tid]
    ds = [d for d in state["d_log"] if d.get("task_id") == tid]
    rfis = [r for r in state["rfi_log"] if r.get("task_id") == tid]
    risks = [r for r in state["risk_log"] if r.get("task_id") == tid]

    print(f"📌 Task: `{tid}` – {t['title']} | Status: {STATUS_LABELS[t['status']]} | Rev: {t['rev']}")
    print(f"🔎 Funnel level reached: {t['funnel_level']} | Phase: {t['phase']} | Deliverable: {t['deliverable']}")
    if t.get("inputs_pending"):
        print(f"⏳ Inputs pending: {t['inputs_pending']}")
    if t.get("notes"):
        print("\n#### Progress Notes")
        for n in t["notes"]:
            print(f"- {n}")
    print("\n#### Q-Log")
    print(_render_q_table(qs))
    print("\n#### A-Log")
    print(_render_a_table(as_))
    if ds:
        print("\n#### D-Log")
        print(_render_d_table(ds))
    if rfis:
        print("\n#### RFIs / TQs")
        print(_render_rfi_table(rfis))
    if risks:
        print("\n#### Risks & Holds")
        print(_render_risk_table(risks))


def cmd_add_q(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.task)
    lvl = args.level.upper()
    if lvl not in FUNNEL_LEVELS:
        raise ValueError(f"Invalid level `{lvl}`.")
    prio = args.priority.upper()
    if prio not in PRIORITY_ORDER:
        raise ValueError(f"Invalid priority `{prio}`. Use BLOCKING, IMPORTANT, or NICE_TO_HAVE.")
    qid = _next_seq_id(state["q_log"], "Q", "q_id")
    state["q_log"].append(
        {
            "q_id": qid,
            "task_id": t["task_id"],
            "level": lvl,
            "priority": prio,
            "question": args.question,
            "default_value": args.default or "",
            "answer": "",
            "status": "Open",
            "created_at": _now_iso(),
        }
    )
    if t["status"] == "NEW":
        t["status"] = "CLARIFYING"
    _save_state(root, state)
    print(f"Logged `{qid}` ({lvl} / {PRIORITY_LABELS[prio]}) for `{t['task_id']}`.")


def cmd_answer_q(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    for q in state["q_log"]:
        if q["q_id"].upper() == args.id.upper():
            q["answer"] = args.answer
            q["status"] = args.status or "Answered"
            q["answered_at"] = _now_iso()
            _save_state(root, state)
            print(f"Updated `{q['q_id']}` -> {q['status']}: {q['answer']}")
            return
    raise KeyError(f"Question `{args.id}` not found.")


def cmd_questions(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    qs = state["q_log"]
    if args.task:
        qs = [q for q in qs if q.get("task_id", "").upper() == args.task.upper()]
    if not args.all:
        qs = [q for q in qs if q.get("status") == "Open"]
    print(f"### Q-Log — `{code}` ({'All' if args.all else 'Open Only'})\n")
    print(_render_q_table(qs))


def cmd_add_a(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.task)
    aid = _next_seq_id(state["a_log"], "A", "a_id")
    state["a_log"].append(
        {
            "a_id": aid,
            "task_id": t["task_id"],
            "assumption": args.assumption,
            "basis": args.basis,
            "impact": args.impact,
            "status": "Open",
            "created_at": _now_iso(),
        }
    )
    _save_state(root, state)
    print(f"Logged `{aid}` for `{t['task_id']}`.")


def cmd_update_a(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    for a in state["a_log"]:
        if a["a_id"].upper() == args.id.upper():
            a["status"] = args.status
            if args.note:
                a["basis"] = f"{a['basis']} ({args.note})"
            _save_state(root, state)
            print(f"Updated `{a['a_id']}` -> {a['status']}.")
            return
    raise KeyError(f"Assumption `{args.id}` not found.")


def cmd_assumptions(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    items = state["a_log"]
    if args.task:
        items = [a for a in items if a.get("task_id", "").upper() == args.task.upper()]
    if not args.all:
        items = [a for a in items if a.get("status") == "Open"]
    print(f"### A-Log — `{code}` ({'All' if args.all else 'Open Only'})\n")
    print(_render_a_table(items))


def cmd_add_d(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.task)
    did = _next_seq_id(state["d_log"], "D", "d_id")
    state["d_log"].append(
        {
            "d_id": did,
            "task_id": t["task_id"],
            "decision": args.decision,
            "rationale": args.rationale,
            "decided_by": args.by or "User / Ir. Lead EE",
            "date": _today(),
        }
    )
    _save_state(root, state)
    print(f"Logged `{did}` for `{t['task_id']}`.")


def cmd_decisions(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    items = state["d_log"]
    if args.task:
        items = [d for d in items if d.get("task_id", "").upper() == args.task.upper()]
    print(f"### D-Log — `{code}`\n")
    print(_render_d_table(items))


def cmd_add_rfi(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    tid = ""
    if args.task:
        tid = _find_task(state, args.task)["task_id"]
    rid = _next_seq_id(state["rfi_log"], "RFI", "rfi_id")
    state["rfi_log"].append(
        {
            "rfi_id": rid,
            "task_id": tid,
            "to": args.to,
            "subject": args.subject,
            "details": args.details or "",
            "required_by": args.required_by or "TBC",
            "status": "Open",
            "response": "",
            "created_at": _now_iso(),
        }
    )
    _save_state(root, state)
    print(f"Logged `{rid}` to {args.to}: {args.subject}")


def cmd_update_rfi(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    for r in state["rfi_log"]:
        if r["rfi_id"].upper() == args.id.upper():
            r["status"] = args.status
            if args.response is not None:
                r["response"] = args.response
            _save_state(root, state)
            print(f"Updated `{r['rfi_id']}` -> {r['status']}.")
            return
    raise KeyError(f"RFI `{args.id}` not found.")


def cmd_rfi(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    items = state["rfi_log"]
    if not args.all:
        items = [r for r in items if r.get("status") not in ("Closed", "Answered")]
    print(f"### RFI / Technical Query Log — `{code}`\n")
    print(_render_rfi_table(items))


def cmd_add_risk(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    tid = ""
    if args.task:
        tid = _find_task(state, args.task)["task_id"]
    rid = _next_seq_id(state["risk_log"], "R", "r_id")
    state["risk_log"].append(
        {
            "r_id": rid,
            "task_id": tid,
            "description": args.description,
            "consequence": args.consequence,
            "mitigation": args.mitigation,
            "owner": args.owner or "Ir. Lead EE",
            "status": "Open",
            "created_at": _now_iso(),
        }
    )
    _save_state(root, state)
    print(f"Logged `{rid}`: {args.description}")


def cmd_update_risk(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    for r in state["risk_log"]:
        if r["r_id"].upper() == args.id.upper():
            r["status"] = args.status
            _save_state(root, state)
            print(f"Updated `{r['r_id']}` -> {r['status']}.")
            return
    raise KeyError(f"Risk `{args.id}` not found.")


def cmd_risks(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    items = state["risk_log"]
    if not args.all:
        items = [r for r in items if r.get("status") != "Closed"]
    print(f"### Risk & Hold Register — `{code}`\n")
    print(_render_risk_table(items))


def cmd_close_task(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    t = _find_task(state, args.id)
    t["status"] = "CLOSED"
    t["close_summary"] = args.summary
    t["lessons_learned"] = args.lessons or ""
    t["closed_at"] = _now_iso()
    _save_state(root, state)
    print(f"Closed `{t['task_id']}` ({STATUS_LABELS['CLOSED']}). Summary recorded.")


def cmd_handover(args: argparse.Namespace, root: Path) -> None:
    code = _get_active_code(root, args.project)
    state = _load_state(root, code)
    md = _render_handover_md(state)
    hf = _handover_file(root, code)
    hf.write_text(md, encoding="utf-8")
    print(md)
    print(f"_Handover pack saved to: {hf}_")


# --- CLI Parser ---------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE Project & Task Tracking CLI")
    p.add_argument("--root", default=".", help="Workspace root directory (default: cwd)")
    p.add_argument("--project", default=None, help="Override active project code")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init-project")
    sp.add_argument("--code", required=True)
    sp.add_argument("--name", required=True)
    sp.add_argument("--client", default="")
    sp.add_argument("--type", default="", choices=["", "Greenfield", "Brownfield", "Hybrid"])
    sp.add_argument("--facility", default="")
    sp.add_argument("--location", default="")
    sp.add_argument("--ambient", default="")
    sp.add_argument("--voltages", default="")
    sp.add_argument("--freq", default="50 Hz")
    sp.add_argument("--standards", default="IEC")
    sp.add_argument("--phase", default="")
    sp.add_argument("--force", action="store_true")
    sp.set_defaults(func=cmd_init_project)

    sp = sub.add_parser("list-projects")
    sp.set_defaults(func=cmd_list_projects)

    sp = sub.add_parser("switch-project")
    sp.add_argument("--code", required=True)
    sp.set_defaults(func=cmd_switch_project)

    sp = sub.add_parser("set-pds")
    sp.add_argument("--field", default="")
    sp.add_argument("--value", default="")
    sp.add_argument("--json", default="")
    sp.set_defaults(func=cmd_set_pds)

    sp = sub.add_parser("show-pds")
    sp.set_defaults(func=cmd_show_pds)

    sp = sub.add_parser("new-task")
    sp.add_argument("--discipline", required=True)
    sp.add_argument("--title", required=True)
    sp.add_argument("--phase", default="")
    sp.add_argument("--deliverable", default="")
    sp.add_argument("--owner", default="Ir. Lead EE")
    sp.add_argument("--due", default="-")
    sp.add_argument("--funnel", default="L1")
    sp.set_defaults(func=cmd_new_task)

    sp = sub.add_parser("update-task")
    sp.add_argument("--id", required=True)
    sp.add_argument("--status", default="")
    sp.add_argument("--funnel", default="")
    sp.add_argument("--rev", default=None)
    sp.add_argument("--inputs-pending", default=None)
    sp.add_argument("--deliverable", default=None)
    sp.add_argument("--owner", default=None)
    sp.add_argument("--due", default=None)
    sp.add_argument("--note", default="")
    sp.set_defaults(func=cmd_update_task)

    sp = sub.add_parser("status")
    sp.set_defaults(func=cmd_status)

    sp = sub.add_parser("task")
    sp.add_argument("--id", required=True)
    sp.set_defaults(func=cmd_task_detail)

    sp = sub.add_parser("add-q")
    sp.add_argument("--task", required=True)
    sp.add_argument("--level", required=True)
    sp.add_argument("--priority", required=True)
    sp.add_argument("--question", required=True)
    sp.add_argument("--default", default="")
    sp.set_defaults(func=cmd_add_q)

    sp = sub.add_parser("answer-q")
    sp.add_argument("--id", required=True)
    sp.add_argument("--answer", required=True)
    sp.add_argument("--status", default="Answered", choices=["Open", "Answered", "Closed"])
    sp.set_defaults(func=cmd_answer_q)

    sp = sub.add_parser("questions")
    sp.add_argument("--task", default="")
    sp.add_argument("--all", action="store_true")
    sp.set_defaults(func=cmd_questions)

    sp = sub.add_parser("add-a")
    sp.add_argument("--task", required=True)
    sp.add_argument("--assumption", required=True)
    sp.add_argument("--basis", required=True)
    sp.add_argument("--impact", required=True)
    sp.set_defaults(func=cmd_add_a)

    sp = sub.add_parser("update-a")
    sp.add_argument("--id", required=True)
    sp.add_argument("--status", required=True, choices=["Open", "Confirmed", "Rejected"])
    sp.add_argument("--note", default="")
    sp.set_defaults(func=cmd_update_a)

    sp = sub.add_parser("assumptions")
    sp.add_argument("--task", default="")
    sp.add_argument("--all", action="store_true")
    sp.set_defaults(func=cmd_assumptions)

    sp = sub.add_parser("add-d")
    sp.add_argument("--task", required=True)
    sp.add_argument("--decision", required=True)
    sp.add_argument("--rationale", required=True)
    sp.add_argument("--by", default="User / Ir. Lead EE")
    sp.set_defaults(func=cmd_add_d)

    sp = sub.add_parser("decisions")
    sp.add_argument("--task", default="")
    sp.set_defaults(func=cmd_decisions)

    sp = sub.add_parser("add-rfi")
    sp.add_argument("--to", required=True)
    sp.add_argument("--subject", required=True)
    sp.add_argument("--task", default="")
    sp.add_argument("--required-by", default="TBC")
    sp.add_argument("--details", default="")
    sp.set_defaults(func=cmd_add_rfi)

    sp = sub.add_parser("update-rfi")
    sp.add_argument("--id", required=True)
    sp.add_argument("--status", required=True, choices=["Open", "Submitted", "Answered", "Closed"])
    sp.add_argument("--response", default=None)
    sp.set_defaults(func=cmd_update_rfi)

    sp = sub.add_parser("rfi")
    sp.add_argument("--all", action="store_true")
    sp.set_defaults(func=cmd_rfi)

    sp = sub.add_parser("add-risk")
    sp.add_argument("--description", required=True)
    sp.add_argument("--consequence", required=True)
    sp.add_argument("--mitigation", required=True)
    sp.add_argument("--task", default="")
    sp.add_argument("--owner", default="Ir. Lead EE")
    sp.set_defaults(func=cmd_add_risk)

    sp = sub.add_parser("update-risk")
    sp.add_argument("--id", required=True)
    sp.add_argument("--status", required=True, choices=["Open", "Mitigated", "Closed"])
    sp.set_defaults(func=cmd_update_risk)

    sp = sub.add_parser("risks")
    sp.add_argument("--all", action="store_true")
    sp.set_defaults(func=cmd_risks)

    sp = sub.add_parser("close-task")
    sp.add_argument("--id", required=True)
    sp.add_argument("--summary", required=True)
    sp.add_argument("--lessons", default="")
    sp.set_defaults(func=cmd_close_task)

    sp = sub.add_parser("handover")
    sp.set_defaults(func=cmd_handover)

    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    try:
        args.func(args, root)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
