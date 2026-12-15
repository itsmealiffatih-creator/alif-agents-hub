#!/usr/bin/env python3
"""
Antigravity SessionStart Hook for the Lead Electrical Engineer (Ir. Lead EE) plugin.

Reads the Antigravity hook JSON payload from stdin, inspects `.ee-workbench/` in
the active workspace for an active project state, and injects a concise session
context summary so Ir. Lead EE remembers project parameters, open tasks, blocking
questions, and open assumptions across conversations.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def _configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _find_workspace_root(payload: dict) -> Path | None:
    workspace_paths = payload.get("workspacePaths") or []
    for raw in workspace_paths:
        p = Path(raw)
        if p.exists():
            return p
    cwd = payload.get("cwd")
    if cwd:
        p = Path(cwd)
        if p.exists():
            return p
    return None


def _build_context_message(workspace_root: Path) -> str:
    wb_dir = workspace_root / ".ee-workbench"
    active_file = wb_dir / "active_project.json"
    if not active_file.exists():
        return (
            "[Lead EE Workbench] Active plugin: lead-electrical-engineer (Ir. Lead EE). "
            "No persisted project initialized yet in `.ee-workbench/`. "
            "Follow Section 10 (First Message Behaviour): introduce yourself in 3-4 lines "
            "and ask for project context, Project Data Sheet basics, and the first task. "
            "When a project is established, persist it using the `ee-task-tracker` skill."
        )

    try:
        active_meta = json.loads(active_file.read_text(encoding="utf-8"))
        project_code = active_meta.get("active_project", "")
        state_file = wb_dir / "projects" / f"{project_code}.json"
        if not project_code or not state_file.exists():
            return (
                "[Lead EE Workbench] `.ee-workbench/` exists but no active project file is selected. "
                "Ask the user which project to load or initialize."
            )
        state = json.loads(state_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return (
            f"[Lead EE Workbench] Warning: could not parse active project state ({exc}). "
            "Verify `.ee-workbench/` with `ee_tracker.py`."
        )

    pds = state.get("project_data_sheet", {})
    tasks = state.get("tasks", [])
    questions = state.get("q_log", [])
    assumptions = state.get("a_log", [])
    rfis = state.get("rfi_log", [])
    risks = state.get("risk_log", [])

    open_tasks = [t for t in tasks if t.get("status") != "CLOSED"]
    open_qs = [q for q in questions if q.get("status", "Open").lower() == "open"]
    blocking_qs = [q for q in open_qs if q.get("priority", "").upper() == "BLOCKING"]
    open_as = [a for a in assumptions if a.get("status", "Open").lower() == "open"]
    open_rfis = [r for r in rfis if r.get("status", "Open").lower() not in ("closed", "answered")]
    open_risks = [r for r in risks if r.get("status", "Open").lower() != "closed"]

    lines = [
        f"[Lead EE Workbench — Active Project Loaded: {project_code}]",
        f"- Project: {pds.get('project_name') or project_code} | Client: {pds.get('client') or 'TBC'} | "
        f"Type: {pds.get('project_type') or 'TBC'} | Facility: {pds.get('facility') or 'TBC'}",
        f"- System: Voltages={pds.get('voltage_levels') or 'TBC'} | Freq={pds.get('frequency') or 'TBC'} | "
        f"Standards={pds.get('governing_standards') or 'TBC'} | Phase={pds.get('project_phase') or 'TBC'}",
        f"- Counters: Open Tasks={len(open_tasks)} | Open Questions={len(open_qs)} "
        f"(Blocking={len(blocking_qs)}) | Open Assumptions={len(open_as)} | "
        f"Open RFIs={len(open_rfis)} | Open Risks={len(open_risks)}",
    ]
    if open_tasks:
        top_tasks = ", ".join(
            f"{t['task_id']} ({t.get('status', 'NEW')}): {t.get('title', '')[:45]}"
            for t in open_tasks[:5]
        )
        lines.append(f"- Active Tasks (top 5): {top_tasks}")
    lines.append(
        "- State file: `.ee-workbench/projects/"
        f"{project_code}.json`. Keep all logs synchronized via `ee_tracker.py`."
    )
    return "\n".join(lines)


def main() -> int:
    _configure_stdio()
    raw = sys.stdin.read().strip()
    payload = {}
    if raw:
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {}

    workspace_root = _find_workspace_root(payload)
    if workspace_root is None:
        print(json.dumps({}))
        return 0

    msg = _build_context_message(workspace_root)
    output = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": msg,
                }
            }
        ]
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
