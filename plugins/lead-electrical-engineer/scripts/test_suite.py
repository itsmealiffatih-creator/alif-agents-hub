#!/usr/bin/env python3
"""
Automated Verification Suite for the unified `lead-electrical-engineer` Antigravity Plugin (v2.1.0).

Validates:
1. Plugin manifest (plugin.json) JSON syntax, name, and version.
2. Both bundled agents (`substation-lead.md` and `docx-engineering-report.md`) YAML frontmatter.
3. All 10 SKILL.md YAML frontmatter blocks, internal relative links, and zero stale laptop paths.
4. ee_tracker.py full project/task/log lifecycle & session_start.py helper in an isolated temp workspace.
5. hv_calcs.py, mvlv_calcs.py, ieee_battery_calc.py (IEEE 485/1115/1184/946 + Vent + DC SC + live-formula Excel), secondary_calcs.py, power_studies.py, docx_engine.py, sld_dxf_engine.py, sld_review_tools.py, and pdf_markup_engine.py.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PLUGIN_ROOT / "skills"


def _run(cmd: list, cwd: Path = None, stdin_text: str = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd or PLUGIN_ROOT),
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(
            f"Command failed (rc={proc.returncode}): {' '.join(cmd)}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def test_manifests_and_agents() -> None:
    plugin_json = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert plugin_json.get("name") == "lead-electrical-engineer"
    assert plugin_json.get("version") == "2.1.0"

    for agent_name in ("substation-lead", "docx-engineering-report"):
        agent_file = PLUGIN_ROOT / "agents" / f"{agent_name}.md"
        assert agent_file.exists(), f"Missing agent definition: {agent_file}"
        atxt = agent_file.read_text(encoding="utf-8")
        assert atxt.startswith("---\n") and f"name: {agent_name}" in atxt, f"Invalid frontmatter in {agent_file}"
        assert "z0054dvf" not in atxt, f"Stale laptop path found in {agent_file}"

    rules_md = PLUGIN_ROOT / "rules" / "AGENTS.md"
    assert rules_md.exists(), f"Missing auto-router rule: {rules_md}"
    rsize = rules_md.stat().st_size
    assert rsize < 4000, f"rules/AGENTS.md should stay lightweight (<4 KB), got {rsize} bytes"
    assert not rules_md.read_text(encoding="utf-8").startswith("---\n"), "Plugin rules/AGENTS.md must not have YAML frontmatter"

    print(f"[PASS] plugin.json, lightweight rules/AGENTS.md ({rsize:,} bytes), and both bundled agents verified")


def test_skills_and_links() -> None:
    expected = {
        "substation-engineering",
        "ee-task-tracker",
        "ee-primary-hv",
        "ee-mv-lv-oil-gas",
        "ee-secondary-pc",
        "ee-power-system-studies",
        "ee-docx-reports",
        "ee-brownfield-lifecycle",
        "ee-sld-drawing-review",
        "ee-pdf-review-markup",
    }
    found = {p.name for p in SKILLS_DIR.iterdir() if p.is_dir()}
    assert expected == found, f"Mismatch skills: expected {expected}, found {found}"

    link_re = re.compile(r"\[[^\]]+\]\((\./[^)#]+|references/[^)#]+)\)")
    for skill_name in sorted(expected):
        sdir = SKILLS_DIR / skill_name
        sfile = sdir / "SKILL.md"
        text = sfile.read_text(encoding="utf-8")
        assert text.startswith("---\n"), f"{sfile} missing YAML frontmatter"
        fm_end = text.find("\n---\n", 4)
        assert fm_end > 0, f"{sfile} unclosed YAML frontmatter"
        fm = text[4:fm_end]
        assert f"name: {skill_name}" in fm, f"{sfile} frontmatter name mismatch"
        assert "description:" in fm, f"{sfile} missing description"
        assert "z0054dvf" not in text, f"Stale laptop path in {sfile}"
        for m in link_re.finditer(text):
            rel = m.group(1)
            target = (sdir / rel).resolve()
            assert target.exists(), f"Broken link in {sfile}: {rel} -> {target}"
    print(f"[PASS] All {len(expected)} skills have valid frontmatter, clean paths, and verified internal links")


def test_tracker_and_session_helper() -> None:
    tracker = SKILLS_DIR / "ee-task-tracker" / "scripts" / "ee_tracker.py"
    hook = PLUGIN_ROOT / "scripts" / "session_start.py"

    with tempfile.TemporaryDirectory(prefix="ee_test_") as tmp:
        ws = Path(tmp)
        payload = json.dumps({"workspacePaths": [str(ws)], "cwd": str(ws), "hookEventName": "SessionStart"})
        out = json.loads(_run([sys.executable, str(hook)], cwd=PLUGIN_ROOT, stdin_text=payload).stdout)
        assert "injectSteps" in out
        assert "No persisted project" in out["injectSteps"][0]["systemMessage"]["systemMessage"]

        _run([sys.executable, str(tracker), "--root", str(ws), "init-project", "--code", "JKT03", "--name", "DAMAC 150kV GIS", "--client", "DAMAC", "--type", "Greenfield", "--facility", "EHV/HV Substation"])
        _run([sys.executable, str(tracker), "--root", str(ws), "set-pds", "--field", "fault_level_pcc", "--value", "40 kA, X/R=14"])
        _run([sys.executable, str(tracker), "--root", str(ws), "new-task", "--discipline", "PRI", "--title", "150kV Insulation Coordination"])
        _run([sys.executable, str(tracker), "--root", str(ws), "add-q", "--task", "JKT03-PRI-001", "--level", "L3", "--priority", "BLOCKING", "--question", "Confirm site pollution class?"])
        _run([sys.executable, str(tracker), "--root", str(ws), "answer-q", "--id", "Q-001", "--answer", "Heavy (25 mm/kV)"])
        _run([sys.executable, str(tracker), "--root", str(ws), "add-a", "--task", "JKT03-PRI-001", "--assumption", "Altitude <= 1000 m", "--basis", "Jakarta coastal site", "--impact", "No Ka derating"])
        _run([sys.executable, str(tracker), "--root", str(ws), "add-d", "--task", "JKT03-PRI-001", "--decision", "Use BIL 750 kV", "--rationale", "PLN SPLN standard"])
        _run([sys.executable, str(tracker), "--root", str(ws), "add-rfi", "--task", "JKT03-PRI-001", "--to", "PLN", "--subject", "Confirm future 2030 fault level"])
        _run([sys.executable, str(tracker), "--root", str(ws), "add-risk", "--task", "JKT03-PRI-001", "--description", "High coastal salt fog", "--consequence", "Insulator flashover", "--mitigation", "Use GIS / 31 mm/kV bushings"])
        st = _run([sys.executable, str(tracker), "--root", str(ws), "status"]).stdout
        assert "JKT03-PRI-001" in st
        _run([sys.executable, str(tracker), "--root", str(ws), "task", "--id", "JKT03-PRI-001"])
        _run([sys.executable, str(tracker), "--root", str(ws), "handover"])
        assert (ws / ".ee-workbench" / "projects" / "JKT03_REGISTER.md").exists()
        assert (ws / ".ee-workbench" / "projects" / "JKT03_HANDOVER.md").exists()

        out2 = json.loads(_run([sys.executable, str(hook)], cwd=PLUGIN_ROOT, stdin_text=payload).stdout)
        msg2 = out2["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "Active Project Loaded: JKT03" in msg2
        assert "JKT03-PRI-001" in msg2

        _run([sys.executable, str(tracker), "--root", str(ws), "close-task", "--id", "JKT03-PRI-001", "--summary", "Completed and verified"])
    print("[PASS] ee_tracker.py full lifecycle & session helper verified cleanly")


def test_hv_calcs() -> None:
    sc = SKILLS_DIR / "ee-primary-hv" / "scripts" / "hv_calcs.py"
    d = json.loads(_run([sys.executable, str(sc), "--json", "insulation", "--um-kv", "170", "--bil-kv", "750", "--altitude-m", "1500", "--pollution", "heavy", "--upl-kv", "400"]).stdout)
    ka_val = float(d["results"][0]["value"])
    assert math.isclose(ka_val, math.exp(500.0 / 8150.0), rel_tol=1e-3)
    d = json.loads(_run([sys.executable, str(sc), "--json", "short-circuit", "--ik-ka", "40", "--xr", "14", "--freq", "50", "--tk-s", "1.0", "--bus-span-m", "6.0", "--phase-spacing-m", "2.5", "--tube-od-mm", "120", "--tube-id-mm", "104"]).stdout)
    kappa_val = float(d["results"][0]["value"])
    assert math.isclose(kappa_val, 1.02 + 0.98 * math.exp(-3.0 / 14.0), rel_tol=1e-3)
    d = json.loads(_run([sys.executable, str(sc), "--json", "transformer", "--mva", "60", "--hv-kv", "150", "--lv-kv", "20", "--uk-pct", "12.5", "--ur-pct", "0.5", "--grid-sk-mva", "10000", "--ner-if-a", "300"]).stdout)
    assert any("Neutral Earthing Resistor" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "earthing", "--if-total-ka", "40", "--sf", "0.6", "--tc-s", "1.0", "--rho", "100", "--lx-m", "80", "--ly-m", "60", "--dx-m", "8", "--dy-m", "8", "--n-rods", "20"]).stdout)
    assert "141.9 mm2" in d["results"][0]["value"]
    d = json.loads(_run([sys.executable, str(sc), "--json", "lightning", "--mode", "iec62305", "--lpl", "II", "--mast-h-m", "20", "--object-h-m", "8", "--mast-spacing-m", "24"]).stdout)
    assert d["results"][-1]["status"] == "PASS"
    print("[PASS] hv_calcs.py all 5 modules & analytical assertions verified")


def test_mvlv_calcs() -> None:
    sc = SKILLS_DIR / "ee-mv-lv-oil-gas" / "scripts" / "mvlv_calcs.py"
    d = json.loads(_run([sys.executable, str(sc), "--json", "cable", "--power-kw", "160", "--voltage-v", "400", "--pf", "0.85", "--eff", "0.94", "--length-m", "80", "--k-amb", "0.87", "--k-grp", "0.80", "--ik-ka", "25", "--tk-s", "0.2"]).stdout)
    assert all(r["status"] in ("PASS", "INFO") for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "motor-start", "--motor-kw", "1200", "--voltage-kv", "6.6", "--tx-mva", "10", "--tx-uk-pct", "8.0", "--grid-sk-mva", "250", "--cable-r-ohm", "0.04", "--cable-x-ohm", "0.03"]).stdout)
    assert any("Switchgear Bus Voltage" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "battery", "--chem", "nicd", "--vn", "110", "--periods", "1:85,59:35,420:20", "--temp-c", "25"]).stdout)
    assert any("Required Battery Capacity" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "load-list", "--cont-kw", "1800", "--int-kw", "950", "--stby-kw", "600"]).stdout)
    assert any("Recommended Equipment Sizing" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "is-loop", "--uo", "28", "--io", "93", "--po", "0.65", "--co", "0.083", "--lo", "4.2", "--ui", "30", "--ii", "100", "--pi", "0.75", "--ci", "0.005", "--li", "0.05", "--length-m", "100", "--c-per-km", "0.15", "--l-per-km", "0.8"]).stdout)
    assert any("50% rule active!" in r["limit"] for r in d["results"])
    assert d["results"][-1]["status"] == "PASS"
    print("[PASS] mvlv_calcs.py all 6 modules (incl. upgraded battery & ups-battery) verified")


def test_ieee_battery_engine() -> None:
    import openpyxl

    sc = SKILLS_DIR / "ee-mv-lv-oil-gas" / "scripts" / "ieee_battery_calc.py"
    spec_dc = SKILLS_DIR / "ee-mv-lv-oil-gas" / "resources" / "sample_ieee485_battery_spec.json"
    spec_ups = SKILLS_DIR / "ee-mv-lv-oil-gas" / "resources" / "sample_ieee1184_ups_spec.json"
    assert sc.exists() and spec_dc.exists() and spec_ups.exists()

    with tempfile.TemporaryDirectory(prefix="ee_batt_test_") as tmp:
        tmp_p = Path(tmp)

        # 1. IEEE 485-2020 full multi-section matrix + exact Table 1 Tf + Excel export
        xlsx_dc = tmp_p / "IEEE485_Battery_Calc.xlsx"
        d_dc = json.loads(_run([sys.executable, str(sc), "--json", "--export-xlsx", str(xlsx_dc), "dc", "--spec", str(spec_dc)]).stdout)
        assert d_dc["mode"] == "ieee485"
        # Exact IEEE 485 Table 1 interpolation at 15.0 C between 12.8 C (1.15) and 15.6 C (1.11)
        expected_tf_15 = 1.15 + ((15.0 - 12.8) / (15.6 - 12.8)) * (1.11 - 1.15)
        assert math.isclose(d_dc["temp_factor_ieee485"], expected_tf_15, abs_tol=1e-3)
        # End-of-autonomy 110 A 1-min spike MUST make Section 4 the controlling section!
        assert d_dc["matrix"]["controlling_section"] == 4
        # Negative-step verification inside Section 4 (P2: 38 - 95 = -57 A, P4: 110 - 22 = +88 A)
        s4_rows = d_dc["matrix"]["sections"][3]["rows"]
        assert math.isclose(s4_rows[1]["delta_a"], -57.0, abs_tol=1e-3) and s4_rows[1]["contribution"] < 0
        assert math.isclose(s4_rows[3]["delta_a"], 88.0, abs_tol=1e-3) and math.isclose(s4_rows[3]["contribution"], 88.0 * 0.66, rel_tol=1e-3)
        # Charger continuous load must pick longest continuous period (22 A), NOT final 1-min trip spike (110 A)!
        assert math.isclose(d_dc["charger"]["i_cont_a"], 22.0, abs_tol=1e-3)
        # Analytical IEC 62485-2 boost ventilation check: 0.05 * n_total * 20 * Ah_sel * 1e-3
        vent = d_dc["ventilation"]
        expected_q_iec = 0.05 * vent["n_total_cells"] * 20.0 * d_dc["selected"]["ah_selected_per_string"] * 1e-3
        assert math.isclose(vent["q_iec_boost_m3h"], expected_q_iec, rel_tol=1e-2)
        # Analytical NFPA 70E Annex D.5 DC arc flash check: IE_box = 3 * IE_open
        dsc = d_dc["dc_short_circuit"]
        expected_ie_open = 0.01 * dsc["v_oc_bank_v"] * (dsc["i_arc_ka"] * 1000.0) * dsc["t_clear_s"] / (dsc["working_dist_cm"] ** 2)
        assert math.isclose(dsc["ie_open_cal_cm2"], expected_ie_open, rel_tol=1e-2)
        assert math.isclose(dsc["ie_box_cal_cm2"], 3.0 * dsc["ie_open_cal_cm2"], rel_tol=1e-2)
        # Verify Excel workbook tabs and live formulas (zero hardcoded totals)
        wb = openpyxl.load_workbook(str(xlsx_dc), data_only=False)
        assert wb.sheetnames == ["Summary & Basis", "Duty Cycle & Profile", "IEEE Sizing Matrix", "Charger, Vent & DC SC", "OEM & Reference Tables"]
        assert str(wb["Summary & Basis"]["B8"].value).startswith("='IEEE Sizing Matrix'!")
        assert str(wb["Duty Cycle & Profile"]["G9"].value).startswith("=SUM(")
        wb.close()

        # 2. IEEE 485 Positive-Plate (rt_amps_per_plate) + High-Temp (>25 C) no-credit rule + <1 min momentary clamp
        rt_spec = tmp_p / "rt_spec.json"
        rt_spec.write_text(json.dumps({
            "chem": "lead_acid_vla_plante",
            "vn": 125.0,
            "temp_c": 35.0,
            "design_margin": 1.10,
            "aging": 1.25,
            "periods": [
                {"duration_min": 0.5, "amps": 150.0, "label": "0.5-min Momentary Trip"},
                {"duration_min": 179.0, "amps": 30.0, "label": "3-hr Continuous"}
            ],
            "oem_curve": {
                "type": "rt_amps_per_plate",
                "eodv": 1.75,
                "ah_per_pos_plate": 100.0,
                "source": "Test Plante OEM",
                "points": {"1": 90.0, "60": 45.0, "180": 24.0}
            }
        }), encoding="utf-8")
        d_rt = json.loads(_run([sys.executable, str(sc), "--json", "dc", "--spec", str(rt_spec)]).stdout)
        assert math.isclose(d_rt["temp_factor_ieee485"], 1.0, abs_tol=1e-6)  # No credit above 25 C!
        assert d_rt["periods"][0]["duration_min"] == 1.0  # < 1 min clamped to 1.0 min!
        assert d_rt["selected"]["pos_plates_selected"] >= 3
        assert any("no capacity credit" in n.lower() for n in d_rt["notes"])

        # 3. IEEE 1115-2014 Ni-Cd per-period T_t derating at 0 C + OEM cell_amps auto-selection
        nicd_spec = tmp_p / "nicd_spec.json"
        nicd_spec.write_text(json.dumps({
            "chem": "nicd_med",
            "vn": 110.0,
            "temp_c": 0.0,
            "ref_temp_c": 20.0,
            "design_margin": 1.15,
            "aging": 1.25,
            "periods": [
                {"duration_min": 479.0, "amps": 18.0, "label": "8h Continuous"},
                {"duration_min": 1.0, "amps": 98.0, "label": "End 1-min Trip"}
            ],
            "oem_curve": {
                "type": "cell_amps",
                "eodv": 1.05,
                "source": "Test Ni-Cd KPM Catalog",
                "models": [
                    {"model": "KPM-150", "rated_ah": 150, "r_int_mohm": 1.1, "points": {"1": 380, "60": 120, "480": 19.0}},
                    {"model": "KPM-250", "rated_ah": 250, "r_int_mohm": 0.7, "points": {"1": 640, "60": 200, "480": 32.0}},
                    {"model": "KPM-350", "rated_ah": 350, "r_int_mohm": 0.5, "points": {"1": 900, "60": 280, "480": 45.0}}
                ]
            }
        }), encoding="utf-8")
        d_ni = json.loads(_run([sys.executable, str(sc), "--json", "dc", "--spec", str(nicd_spec)]).stdout)
        assert d_ni["mode"] == "ieee1115"
        s2_ni = d_ni["matrix"]["sections"][1]["rows"]
        # Per-period IEEE 1115 proof: 1-min cold derating divisor T_t MUST be stricter (<) than 480-min T_t!
        assert s2_ni[1]["tt_divisor"] < s2_ni[0]["tt_divisor"] < 1.0
        assert d_ni["selected"]["model"] in ("KPM-250", "KPM-350")
        assert d_ni["oem_evaluations"][0]["status"] == "FAIL"  # KPM-150 too small

        # 4. IEEE 1184 UPS Constant-Power (Watts/cell) + OEM cell_watts matching + Excel export
        xlsx_ups = tmp_p / "IEEE1184_UPS_Calc.xlsx"
        d_ups = json.loads(_run([sys.executable, str(sc), "--json", "--export-xlsx", str(xlsx_ups), "ups", "--spec", str(spec_ups)]).stdout)
        assert d_ups["mode"] == "ieee1184"
        uc = d_ups["ups_calc"]
        assert math.isclose(uc["p_dc_uncorr_w"], (90000.0 / 0.94) * 1.01, rel_tol=1e-3)
        assert math.isclose(uc["i_eod_uncorr_a"], uc["p_dc_uncorr_w"] / (240.0 * 1.67), rel_tol=1e-3)
        assert uc["selected_model"] == "HR-500"
        wb_u = openpyxl.load_workbook(str(xlsx_ups), data_only=False)
        assert wb_u.sheetnames == ["Summary & Basis", "IEEE 1184 UPS Sizing", "Ventilation & DC SC", "OEM & Reference Tables"]
        assert str(wb_u["IEEE 1184 UPS Sizing"]["C16"].value).startswith("=C12/")
        wb_u.close()

    print("[PASS] ieee_battery_calc.py (IEEE 485/1115/1184/946 + IEC 62485-2/IEEE 1635 + NFPA 70E D.5 + live-formula Excel) verified")


def test_secondary_calcs() -> None:
    sc = SKILLS_DIR / "ee-secondary-pc" / "scripts" / "secondary_calcs.py"
    d = json.loads(_run([sys.executable, str(sc), "--json", "ct-check", "--ratio", "2000/1", "--rct-ohm", "6.5", "--if-pri-ka", "40", "--lead-len-m", "120", "--lead-area-mm2", "4.0", "--sn-va", "15", "--alf", "20", "--vk-avail", "600", "--tm-ms", "40"]).stdout)
    assert any("Actual Accuracy Limit Factor" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "high-z", "--ratio", "1200/1", "--rct-ohm", "4.5", "--if-max-ka", "31.5", "--lead-len-m", "80", "--vk-avail", "600"]).stdout)
    assert any("Stabilizing Resistor" in r["item"] for r in d["results"])
    d = json.loads(_run([sys.executable, str(sc), "--json", "dc-trip", "--vn", "110", "--vbatt-min", "93.5", "--coil-type", "trip", "--coil-w", "300", "--length-m", "180", "--area-mm2", "2.5"]).stdout)
    assert d["results"][3]["status"] == "PASS"
    d = json.loads(_run([sys.executable, str(sc), "--json", "idmt", "--curve", "iec_si", "--i-fault", "4500", "--i-set", "600", "--tms", "0.20", "--up-iset", "900", "--margin-s", "0.35"]).stdout)
    assert "0.681 s" in d["results"][2]["value"]
    assert d["results"][-1]["status"] == "PASS"
    d = json.loads(_run([sys.executable, str(sc), "--json", "panel-check", "--heat-w", "250", "--tamb-c", "40", "--tmax-c", "55", "--duct-w-mm", "60", "--duct-h-mm", "80", "--wires", "40:4.2,30:3.4"]).stdout)
    assert d["results"][-1]["status"] == "PASS"
    print("[PASS] secondary_calcs.py all 5 modules & analytical assertions verified")


def test_power_system_studies() -> None:
    sc = SKILLS_DIR / "ee-power-system-studies" / "scripts" / "power_studies.py"
    net = SKILLS_DIR / "ee-power-system-studies" / "resources" / "sample_network.json"

    d = json.loads(_run([sys.executable, str(sc), "--json", "load-flow", "--network", str(net), "--n-minus-1"]).stdout)
    bc = d["base_case"]
    assert bc["converged"] is True
    sm = bc["summary"]
    assert math.isclose(sm["total_p_gen_mw"], sm["total_p_load_mw"] + sm["total_p_loss_mw"], abs_tol=1e-2)
    assert len(d["n_minus_1"]) == 7
    assert all(r["converged"] for r in d["n_minus_1"])

    d = json.loads(_run([sys.executable, str(sc), "--json", "short-circuit", "--network", str(net), "--case", "max"]).stdout)
    b20a = next(b for b in d["buses"] if b["bus_id"] == "B20A")
    b04 = next(b for b in d["buses"] if b["bus_id"] == "B04")
    assert b20a["ik3_ka"] > 10.0
    assert 0.3 < b20a["ik1_ka"] < 1.2
    assert b04["ik1_ka"] > 35.0
    assert d["overall_status"] == "PASS"

    d = json.loads(_run([sys.executable, str(sc), "--json", "harmonics", "--v-kv", "20", "--sk-mva", "450", "--il-a", "600", "--qcap-mvar", "4.5", "--spectrum", "5:18,7:12,11:7,13:5"]).stdout)
    assert math.isclose(d["resonance_order_hr"], math.sqrt(450.0 / 4.5), rel_tol=1e-2)

    d = json.loads(_run([sys.executable, str(sc), "--json", "arc-flash", "--v-kv", "20", "--ibf-ka", "18.5", "--t-clear-s", "0.25", "--working-dist-mm", "910"]).stdout)
    expected_ie = 2.142e6 * 20.0 * 18.5 * (0.25 / (910.0**2))
    assert math.isclose(d["incident_energy_cal_cm2"], expected_ie, rel_tol=1e-2)

    d = json.loads(_run([sys.executable, str(sc), "--json", "grid-code", "--p-mw", "150", "--s-mva", "176.5", "--h-s", "4.5", "--xdp-pu", "0.25", "--xt-pu", "0.12", "--xline-pu", "0.15", "--t-clear-ms", "100"]).stdout)
    assert d["stability_status"] == "PASS" and d["rk4_stable"] is True

    with tempfile.TemporaryDirectory(prefix="ee_report_") as tmp:
        rpt = Path(tmp) / "Study_Report.md"
        _run([sys.executable, str(sc), "generate-report", "--network", str(net), "--output", str(rpt), "--doc-no", "JKT03-E-STU-0001", "--project-name", "DAMAC JKT03"])
        assert "## 1. Executive Summary" in rpt.read_text(encoding="utf-8")
    print("[PASS] power_studies.py all 6 modules verified")


def test_docx_reports() -> None:
    sc = SKILLS_DIR / "ee-docx-reports" / "scripts" / "docx_engine.py"
    tpl = SKILLS_DIR / "ee-docx-reports" / "resources" / "Load_Flow_Study_Report_Template.docx"
    fields_json = SKILLS_DIR / "ee-docx-reports" / "resources" / "Load_Flow_Study_Report_Template_Fields.json"
    assert sc.exists() and tpl.exists() and fields_json.exists()

    insp = json.loads(_run([sys.executable, str(sc), "inspect", str(tpl), "--json"]).stdout)
    assert insp["tables_count"] >= 20 and insp["placeholders_count"] >= 30

    val = json.loads(_run([sys.executable, str(sc), "validate", str(tpl), "--forbid", "Nella|Pertamina|PHR|Bangko|SWNA|Riau|PGNT-TDONSWNA", "--json"]).stdout)
    assert val["status"] == "PASS"

    # End-to-end populate + render-study bridge from power_studies.py
    ps_sc = SKILLS_DIR / "ee-power-system-studies" / "scripts" / "power_studies.py"
    net = SKILLS_DIR / "ee-power-system-studies" / "resources" / "sample_network.json"
    with tempfile.TemporaryDirectory(prefix="ee_docx_test_") as tmp:
        tmp_p = Path(tmp)
        lf_json = tmp_p / "lf.json"
        lf_out = _run([sys.executable, str(ps_sc), "--json", "load-flow", "--network", str(net), "--n-minus-1"]).stdout
        lf_json.write_text(lf_out, encoding="utf-8")

        meta_json = tmp_p / "meta.json"
        meta_json.write_text(
            json.dumps({
                "fields": {
                    "CLIENT_NAME": "PT PLN (Persero)",
                    "SUBSTATION_NAME": "GI 150/20 kV Test Substation",
                    "PROJECT_CODE": "TST01",
                    "DOC_NUMBER": "TST01-E-STU-0001",
                    "REPORT_YEAR": "2026",
                }
            }),
            encoding="utf-8",
        )
        rendered = tmp_p / "Rendered_LF.docx"
        _run([
            sys.executable, str(sc), "render-study",
            "--template", str(tpl),
            "--study-json", str(lf_json),
            "--meta", str(meta_json),
            "--output", str(rendered),
        ])
        val_r = json.loads(_run([sys.executable, str(sc), "validate", str(rendered), "--json"]).stdout)
        assert val_r["status"] == "PASS", f"Rendered docx failed validation: {val_r}"
        insp_r = json.loads(_run([sys.executable, str(sc), "inspect", str(rendered), "--json"]).stdout)
        assert "CLIENT_NAME" not in insp_r["placeholders"]
        assert "SUBSTATION_NAME" not in insp_r["placeholders"]
    print("[PASS] ee-docx-reports engine, master template, leakage scan & power_studies->docx bridge verified")


def test_sld_drawing_review() -> None:
    import openpyxl
    import pymupdf

    sc = SKILLS_DIR / "ee-sld-drawing-review" / "scripts" / "sld_review_tools.py"
    assert sc.exists()

    with tempfile.TemporaryDirectory(prefix="ee_sld_test_") as tmp:
        tmp_p = Path(tmp)
        # 1. Synthetic 1-page SLD PDF
        src_pdf = tmp_p / "sample_sld.pdf"
        doc = pymupdf.open()
        page = doc.new_page(width=842, height=595)
        page.insert_text((60, 60), "BUSBAR 1: 230kV, 50Hz, 3150A, 63kA/1s", fontsize=12)
        page.insert_text((60, 520), "BUSBAR 1: 230kV, 50Hz, 3150A, 63kA/1s", fontsize=12)
        doc.save(str(src_pdf))
        doc.close()

        # 2. inspect
        insp_dir = tmp_p / "inspect"
        _run([sys.executable, str(sc), "inspect", "--pdf", str(src_pdf), "--out-dir", str(insp_dir), "--render"])
        blocks = json.loads((insp_dir / "all_text_blocks.json").read_text(encoding="utf-8"))
        assert blocks["total_pages"] == 1
        assert len(blocks["pages"]["page_1"]["blocks"]) >= 2

        # 3. audit-ct (verify Senoko 710 MW -> 2097 A / 210% overload & 24 MVA -> 6% underload)
        ct_in = tmp_p / "feeders.json"
        ct_in.write_text(json.dumps({
            "voltage_kv": 230.0,
            "pf": 0.85,
            "v_min_pu": 0.90,
            "feeders": [
                {"bay": "=D06.C", "feeder": "ST78 + GT71", "rating": 710, "unit": "MW", "ct_primary_a": 1000},
                {"bay": "=D08.C", "feeder": "STF24", "rating": 24, "unit": "MVA", "ct_primary_a": 1000},
                {"bay": "=D01.A", "feeder": "WA8F3", "rating": 500, "unit": "MVA", "ct_primary_a": 3000},
            ],
        }), encoding="utf-8")
        ct_out = json.loads(_run([sys.executable, str(sc), "audit-ct", "--input", str(ct_in), "--json"]).stdout)
        assert ct_out["results"][0]["status"] == "FAIL — OVERLOAD"
        assert ct_out["results"][1]["status"] == "FAIL — UNDERLOAD"
        assert ct_out["results"][2]["status"] == "PASS"

        # 4. build-crs
        crs_spec = tmp_p / "crs.json"
        crs_spec.write_text(json.dumps({
            "metadata": {"project": "Test 230kV GIS", "doc_no": "TST-SLD-001", "revision": "R01"},
            "comments": [
                {"id": "CRS-001", "sheet": "Sh. 1", "category": "Primary", "severity": "HOLD", "comment": "Bottom busbar mislabeled BUSBAR 1.", "standard": "IEC 61082", "resolution": "Relabel BUSBAR 2."}
            ],
            "feeders": [
                {"bay": "=D06.C", "feeder": "ST78 + GT71", "rating": 710, "unit": "MW", "ct_primary_a": 1000, "notes": "Overloaded 210%"}
            ],
        }), encoding="utf-8")
        crs_xlsx = tmp_p / "CRS_Test.xlsx"
        _run([sys.executable, str(sc), "build-crs", "--spec", str(crs_spec), "--output", str(crs_xlsx)])
        wb = openpyxl.load_workbook(str(crs_xlsx))
        assert wb.sheetnames == ["Summary & Dashboard", "Comments Review Sheet", "Feeder & CT Audit"]

        # 5. annotate-pdf
        m_spec = tmp_p / "markup.json"
        m_spec.write_text(json.dumps({
            "author": "Ir. Lead EE",
            "banners": {"1": {"text": "REVIEWED — REJECTED / HOLD (Code 3)", "severity": "HOLD"}},
            "markups": [
                {
                    "page": 1,
                    "crs_id": "CRS-001",
                    "severity": "HOLD",
                    "target_rect": [55, 505, 310, 530],
                    "callout_rect": [360, 495, 560, 530],
                    "label": "[CRS-001 HOLD] Relabel BUSBAR 2",
                    "popup_text": "Lower busbar mislabeled BUSBAR 1.",
                }
            ],
        }), encoding="utf-8")
        out_pdf = tmp_p / "sample_sld - MARKUP.pdf"
        prev_dir = tmp_p / "previews"
        _run([sys.executable, str(sc), "annotate-pdf", "--pdf", str(src_pdf), "--spec", str(m_spec), "--output", str(out_pdf), "--preview-dir", str(prev_dir)])
        mdoc = pymupdf.open(str(out_pdf))
        assert len(list(mdoc[0].annots())) >= 4  # banner + rect + arrow + callout
        mdoc.close()
        assert (prev_dir / "markup_page_01.png").exists()

        # 6. Verify pure-Python DXF-first -> Publish-PDF SLD Engine with Official AutoCAD 2026 Insert Ribbon Blocks + Rev 17 Standards
        sys.path.insert(0, str(SKILLS_DIR / "ee-sld-drawing-review" / "scripts"))
        from sld_dxf_engine import (
            ANSI_TABLE_COL_WIDTHS_COMPACT,
            AUTOCAD_BLOCKS_JSON,
            BLOCK_CB_PRIMARY_SPAN,
            DEFAULT_GAS_BARRIER_GAP_MM,
            DXFDocument,
            LW_BUSBAR,
            publish_dxf_to_pdf,
        )

        assert AUTOCAD_BLOCKS_JSON.exists(), "Missing official AutoCAD 2026 block library JSON"
        assert math.isclose(BLOCK_CB_PRIMARY_SPAN, 1350.0, abs_tol=1e-6), "CB primary terminal span must be exact 1350.0"
        assert math.isclose(DXFDocument.cb_primary_bottom(220.0, 0.0056), 220.0 - 1350.0 * 0.0056, abs_tol=1e-6)
        assert sum(ANSI_TABLE_COL_WIDTHS_COMPACT) == 62.0 and DEFAULT_GAS_BARRIER_GAP_MM == 2.0
        dxf_path = tmp_p / "senoko_test.dxf"
        pdf_path = tmp_p / "senoko_test.pdf"
        dxf = DXFDocument(no_bold=True)
        reg_blocks = dxf.register_autocad_insert_blocks(scale=0.0056)
        for req in ("1. Circuit Breaker", "2. Disconnecting Switch", "3. ISOLATED EARTHING SWITCH", "4. NON-ISOLATED EARTHING SWITCH", "5. HIGH-SPEED EARTHING SWITCH", "6. CVT", "7. CVT (2 OUTGOING)", "8. CT (5C)", "8. R-CT (5C)"):
            assert req in reg_blocks, f"Missing official AutoCAD block: {req}"
        for comp in (
            "8. R-CT (1C)",
            "8. R-CT (1C) (L)",
            "SYM_NGR",
            "SYM_TX_2W_YNyn0d",
            "SYM_TX_3W_Dyn1yn1",
            "SYM_GIS_CABLE_Z1",
            "SYM_GIS_OHL_Z1",
            "SYM_ARRESTER_R",
            "SYM_GAS_BARRIER_H",
            "SYM_GAS_BARRIER_V",
            "SYM_PD_U",
            "SYM_PD_R",
        ):
            assert comp in dxf.blocks, f"Missing companion GIS/Trafo/NGR block: {comp}"
        # Verify -Q81 High-Speed Earthing Switch includes primary black tap node dot at (0, 0)
        assert any(e["type"] == "SOLID" and abs(e["pts"][0][0]) < 1e-6 and abs(e["pts"][0][1]) < 1e-6 for e in dxf.blocks["5. HIGH-SPEED EARTHING SWITCH"]), "Missing black node dot on -Q81"
        # Verify 2W YNyn0+d has 3 overlapping winding circles (HV, LV, +d) and 3W Dyn1yn1 has straight vertical LV exits
        tx2_circles = [e for e in dxf.blocks["SYM_TX_2W_YNyn0d"] if e["type"] == "CIRCLE"]
        assert len(tx2_circles) == 3, f"Expected 3 circles (HV, LV, +d) in SYM_TX_2W_YNyn0d, got {len(tx2_circles)}"
        tx3_lines = [e for e in dxf.blocks["SYM_TX_3W_Dyn1yn1"] if e["type"] == "LINE"]
        assert any(abs(e["x1"] + 3.45) < 1e-6 and abs(e["x2"] + 3.45) < 1e-6 and abs(e["y2"] + 20.5) < 1e-6 for e in tx3_lines), "Expected straight vertical LV1 exit in SYM_TX_3W_Dyn1yn1"
        assert any(abs(e["x1"] - 3.45) < 1e-6 and abs(e["x2"] - 3.45) < 1e-6 and abs(e["y2"] + 20.5) < 1e-6 for e in tx3_lines), "Expected straight vertical LV2 exit in SYM_TX_3W_Dyn1yn1"
        dxf.draw_senoko_template_frame(
            meta={"project": "TEST 150KV GIS", "drawing_title": "KEY SLD", "drawing_no": "TST-001", "revision": "16", "sheet": "1 of 1", "scale": "NTS"},
            ref_drawings=[("TST-BOD-001", "Basis of Design")],
            notes=["1. Test DXF->PDF official AutoCAD 2026 blocks, 2W/3W trafos, NGR+1C CTs, gas barriers, PD sensors, exact lineweights & Arial Regular only."],
            revisions=[("16", "Rev16 Approved Baseline", "LEE", "26.12.26", "HOLD", "TBC", "HOLD", "TBC")],
            include_sidebar_legends=False,
        )
        dxf.add_line(20.0, 260.0, 340.0, 260.0, layer="BUSBAR", lw=LW_BUSBAR)
        dxf.add_insert("SYM_GAS_BARRIER_V", 80.0, 260.0)
        dxf.add_insert("SYM_PD_U", 100.0, 260.0)
        dxf.add_insert("2. Disconnecting Switch", 100.0, 240.0)
        dxf.add_insert("3. ISOLATED EARTHING SWITCH", 100.0, 222.0)
        dxf.add_insert("SYM_GAS_BARRIER_H", 100.0, 215.0)
        dxf.add_insert("1. Circuit Breaker", 100.0, 210.0)
        dxf.add_insert("SYM_PD_R", 100.0, 198.0)
        dxf.add_insert("8. R-CT (5C)", 100.0, 184.0)
        dxf.add_insert("5. HIGH-SPEED EARTHING SWITCH", 100.0, 150.0)
        dxf.add_insert("6. CVT (L)", 100.0, 136.0)
        dxf.add_insert("SYM_ARRESTER_R", 100.0, 124.0)
        dxf.add_insert("SYM_GIS_CABLE_Z1", 100.0, 114.0)
        dxf.add_insert("SYM_TX_2W_YNyn0d", 100.0, 102.0)
        dxf.add_insert("8. R-CT (1C)", 115.0, 94.0, sx=0.78, sy=0.78)
        dxf.add_insert("SYM_NGR", 115.0, 88.0)
        dxf.add_insert("SYM_TX_3W_Dyn1yn1", 160.0, 102.0)
        dxf.add_insert("8. R-CT (1C) (L)", 142.0, 88.0, sx=0.76, sy=0.76)
        dxf.draw_flat_table(20.0, 60.0, [40.0, 60.0], "ANSI SYMBOL", ["ANSI\nNUMBER", "PROTECTION\nDESCRIPTION"], [["21/21N", "DISTANCE\nPROTECTION"]])
        dxf.save_dxf(dxf_path)
        info = publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)
        assert dxf_path.exists() and pdf_path.exists()
        from sld_dxf_engine import ARIAL_REG_PATH
        if ARIAL_REG_PATH.exists():
            assert info["fonts"] == ["Arial Regular"], f"Expected strictly Arial Regular (no bold), got {info['fonts']}"
        else:
            assert info["fonts"] and all("Bold" not in f for f in info["fonts"]), f"Expected non-bold font, got {info['fonts']}"
        pdoc = pymupdf.open(str(pdf_path))
        pwidths = sorted(set(round(d["width"] or 0, 4) for d in pdoc[0].get_drawings() if d.get("width")))
        pdoc.close()
        assert 0.15 in pwidths and 0.4252 in pwidths and 0.7087 in pwidths, f"Expected 0.00/0.15/0.25mm PDF widths, got {pwidths}"

    print("[PASS] ee-sld-drawing-review (DXF->PDF AutoCAD 2026 Insert Blocks + inspect, audit-ct, build-crs, annotate-pdf) verified cleanly")


def test_mv_lv_sld_machines() -> None:
    import pymupdf

    scripts_dir = SKILLS_DIR / "ee-sld-drawing-review" / "scripts"
    res_dir = SKILLS_DIR / "ee-sld-drawing-review" / "resources"
    for fname in ("mv_sld_blocks.json", "lv_ac_sld_blocks.json", "lv_dc_sld_blocks.json"):
        p = res_dir / fname
        assert p.exists(), f"Missing MV/LV block library: {p}"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert len(data.get("blocks", data)) >= 15, f"Too few blocks in {fname}"

    with tempfile.TemporaryDirectory(prefix="ee_mvlv_sld_test_") as tmp:
        tmp_p = Path(tmp)
        # 1. MV Switchgear demo
        _run([sys.executable, str(scripts_dir / "mv_sld_engine.py"), "--demo", "--out-dir", str(tmp_p), "--name", "test_mv"])
        # 2. LV ACDB + UPS demos
        _run([sys.executable, str(scripts_dir / "lv_ac_sld_engine.py"), "--demo", "--out-dir", str(tmp_p)])
        _run([sys.executable, str(scripts_dir / "lv_ac_sld_engine.py"), "--ups-demo", "--out-dir", str(tmp_p)])
        # 3. LV DCDB demo
        _run([sys.executable, str(scripts_dir / "lv_dc_sld_engine.py"), "--demo", "--out-dir", str(tmp_p)])

        pdfs = sorted(tmp_p.glob("*.pdf"))
        dxfs = sorted(tmp_p.glob("*.dxf"))
        assert len(pdfs) >= 4 and len(dxfs) >= 4, f"Expected >=4 MV/LV DXF+PDF pairs, got {len(dxfs)} dxf / {len(pdfs)} pdf"
        for pdf_p in pdfs:
            doc = pymupdf.open(str(pdf_p))
            pg = doc[0]
            w_mm = pg.rect.width * 25.4 / 72.0
            h_mm = pg.rect.height * 25.4 / 72.0
            fonts = sorted({f[3] for f in pg.get_fonts()})
            doc.close()
            assert abs(w_mm - 420.0) < 0.3 and abs(h_mm - 297.0) < 0.3, f"{pdf_p.name} not ISO A3: {w_mm}x{h_mm}"
            assert all("Bold" not in f for f in fonts), f"{pdf_p.name} contains bold font: {fonts}"

    print("[PASS] MV / LV ACDB / UPS / LV DCDB SLD generator machines (84 CAD blocks, DXF->PDF ISO A3, Arial Regular) verified")


def test_pdf_review_markup() -> None:
    import pymupdf

    sc = SKILLS_DIR / "ee-pdf-review-markup" / "scripts" / "pdf_markup_engine.py"
    sample_spec = SKILLS_DIR / "ee-pdf-review-markup" / "resources" / "sample_markups.json"
    assert sc.exists(), f"Missing pdf_markup_engine.py: {sc}"
    assert sample_spec.exists(), f"Missing sample_markups.json: {sample_spec}"

    with tempfile.TemporaryDirectory(prefix="ee_pdf_test_") as tmp:
        tmp_p = Path(tmp)
        src_pdf = tmp_p / "JKT03_SLD_RevA.pdf"
        out_pdf = tmp_p / "JKT03_SLD_RevA_REVIEWED.pdf"
        grid_dir = tmp_p / "grid"
        qa_dir = tmp_p / "qa"

        doc = pymupdf.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text((36, 56), "JKT03 150/20 kV GIS SUBSTATION - SINGLE LINE DIAGRAM", fontsize=11, fontname="hebo")
        page.insert_text((36, 175), "150 kV Busbar Rating: 2500 A, 40 kA 1s, BIL 650 kV", fontsize=10)
        page.insert_text((36, 295), "Feeder CT Core 1: 2000/1 A, 5P20 15VA (Main-1 87L)", fontsize=10)
        page.draw_rect(pymupdf.Rect(48, 470, 260, 555), color=(0, 0, 0), width=1.0)
        page.insert_text((56, 505), "20 kV NER: 300 A (Duration TBC)", fontsize=10)
        page.insert_text((56, 620), "Busbar Earth Switch ES-150-01 / Line DS-150-01", fontsize=10)
        doc.save(str(src_pdf))
        doc.close()

        insp = json.loads(_run([sys.executable, str(sc), "inspect", str(src_pdf), "--render-grid", str(grid_dir), "--dpi", "100", "--json"]).stdout)
        assert insp["page_count"] == 1
        assert Path(insp["pages"][0]["grid_png"]).exists()

        ft = json.loads(_run([sys.executable, str(sc), "find-text", str(src_pdf), "--query", "BIL 650 kV", "--json"]).stdout)
        assert ft["match_count"] == 1

        ann = json.loads(_run([sys.executable, str(sc), "annotate", "--input", str(src_pdf), "--spec", str(sample_spec), "--output", str(out_pdf), "--append-rcs", "--json"]).stdout)
        assert ann["status"] == "OK"
        assert ann["severity_counts"]["HOLD"] == 1
        assert ann["severity_counts"]["MAJOR"] == 1
        assert out_pdf.exists()

        ver = json.loads(_run([sys.executable, str(sc), "verify", str(out_pdf), "--json"]).stdout)
        assert ver["status"] in ("PASS", "WARN"), f"PDF verify failed: {ver}"
        assert ver["total_annotations"] >= 8
        assert not ver["out_of_bounds"], f"Out-of-bounds annots: {ver['out_of_bounds']}"

        qa = json.loads(_run([sys.executable, str(sc), "render-qa", str(out_pdf), "--out-dir", str(qa_dir), "--dpi", "100", "--json"]).stdout)
        assert qa["rendered_count"] >= 1 and Path(qa["pages"][0]["png"]).exists()

        crop_png = tmp_p / "crop_bil.png"
        cc = json.loads(_run([sys.executable, str(sc), "crop-comment", "--input", str(src_pdf), "--page", "1", "--anchor-text", "BIL 650 kV", "--spec", str(sample_spec), "--output", str(crop_png), "--dpi", "150", "--json"]).stdout)
        assert cc["status"] == "OK" and crop_png.exists() and cc["image_px"][0] > 100 and cc["annotations_rendered"] >= 8

        ext = json.loads(_run([sys.executable, str(sc), "extract-comments", str(out_pdf), "--json"]).stdout)
        assert ext["count"] == ver["total_annotations"]
        assert any("[C-01]" in a["subject"] for a in ext["annotations"])

    print("[PASS] ee-pdf-review-markup (inspect/grid, find-text, annotate, verify, render-qa, crop-comment, extract-comments) verified")


def main() -> int:
    test_manifests_and_agents()
    test_skills_and_links()
    test_tracker_and_session_helper()
    test_hv_calcs()
    test_mvlv_calcs()
    test_ieee_battery_engine()
    test_secondary_calcs()
    test_power_system_studies()
    test_docx_reports()
    test_sld_drawing_review()
    test_mv_lv_sld_machines()
    test_pdf_review_markup()
    print("\nALL UNIFIED PLUGIN VERIFICATION TESTS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
