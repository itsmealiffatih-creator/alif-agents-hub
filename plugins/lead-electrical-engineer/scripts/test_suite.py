#!/usr/bin/env python3
"""
Automated Verification Suite for the unified `lead-electrical-engineer` Antigravity Plugin (v2.1.0).

Validates:
1. Plugin manifest (plugin.json) JSON syntax, name, and version.
2. Both bundled agents (`substation-lead.md` and `docx-engineering-report.md`) YAML frontmatter.
3. All 10 SKILL.md YAML frontmatter blocks, internal relative links, and zero stale laptop paths.
4. ee_tracker.py full project/task/log lifecycle & session_start.py helper in an isolated temp workspace.
5. hv_calcs.py, mvlv_calcs.py, secondary_calcs.py, power_studies.py, docx_engine.py, sld_review_tools.py, and pdf_markup_engine.py.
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
    print("[PASS] mvlv_calcs.py all 5 modules & analytical assertions verified")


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

    print("[PASS] ee-sld-drawing-review (inspect, audit-ct, build-crs, annotate-pdf) verified cleanly")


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
    test_secondary_calcs()
    test_power_system_studies()
    test_docx_reports()
    test_sld_drawing_review()
    test_pdf_review_markup()
    print("\nALL UNIFIED PLUGIN VERIFICATION TESTS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
