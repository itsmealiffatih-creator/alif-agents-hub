#!/usr/bin/env python3
"""
MV Switchgear (20 kV / 33 kV Metal-Clad) Single-Line Diagram (SLD) Generator Machine.

Pure-Python DXF-first (AutoCAD AC1015, ISO A3 Landscape 420 x 297 mm) -> Direct Vector PDF Publisher.
Reuses the core Lead Electrical Engineer EHV/HV `sld_dxf_engine.py` (`DXFDocument`, `publish_dxf_to_pdf`,
strict AutoCAD lineweights 0.00 / 0.15 / 0.25 mm, Senoko/Siemens ISO A3 frame & pure-white flat tables,
100% Arial Regular with ZERO bold text).

Supported Panel Types:
  - outgoing     : Withdrawable VCB (-Q0), 2C/3C CT (-T1), IED Relay, CVI (-CVI), Arrester (-F),
                   Cable ES (-Q8), XLPE Cable Termination, Zero-Sequence CBCT (-T2)
  - incoming     : Withdrawable VCB (-Q0), 3C CT (-T1), Feeder/Incoming VT (-T5), IED Relay,
                   CVI (-CVI), Arrester (-F), Cable ES (-Q8), XLPE Cable Termination
  - bus_vt       : Above-busbar ES (-Q15), Arrester (-F), Withdrawable Plug (-Q1), HRC Fuse,
                   3-Winding VT Clover (-T15), VT MCB (-F9), Voltage Supervision IED (27/59)
  - bus_section  : Withdrawable Bus Section VCB (-Q0), 2C CT (-T1), IED Relay, CVI (-CVI),
                   lower copper Bus-Tie link crossing cleanly to adjacent Bus Riser cubicle
  - bus_riser    : Lower copper Bus-Tie receiver rising via Withdrawable Bus Riser Isolating
                   Carriage (-Q10) up to Bus Section 2 + Busbar ES (-Q15)
  - aux_trafo    : Load-Break Fuse-Switch Disconnector (-Q0/-F1) or Withdrawable VCB, CVI (-CVI),
                   Arrester (-F), Cable ES (-Q8), XLPE Termination, CBCT (-T2) + 2-Winding Aux Trafo
  - spare        : Busbar pass-through cubicle reserved for future feeder expansion

Usage:
  python mv_sld_engine.py --demo
  python mv_sld_engine.py --spec path/to/mv_spec.json --out-dir path/to/output
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Cleanly import shared EHV/HV SLD CAD engine
HERE = Path(__file__).resolve().parent
for _cand in (
    HERE,
    Path.home() / ".gemini" / "config" / "plugins" / "lead-electrical-engineer" / "skills" / "ee-sld-drawing-review" / "scripts",
):
    if (_cand / "sld_dxf_engine.py").exists() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))
        break

from sld_dxf_engine import (  # noqa: E402
    A3_H_MM,
    A3_W_MM,
    DXFDocument,
    LW_BUSBAR,
    LW_HAIRLINE,
    LW_OUTER_TB,
    publish_dxf_to_pdf,
)

MV_BLOCKS_JSON = next((p for p in (HERE.parent / "resources" / "mv_sld_blocks.json", HERE / "mv_sld_blocks.json") if p.exists()), HERE.parent / "resources" / "mv_sld_blocks.json")


# ----------------------------------------------------------------------
# Block Library Registration
# ----------------------------------------------------------------------
def register_mv_blocks(doc: DXFDocument, blocks_json: Path = MV_BLOCKS_JSON) -> Dict[str, Dict[str, Any]]:
    """Load all normalized MV switchgear vector blocks from JSON into native DXF BLOCKs."""
    data = json.loads(blocks_json.read_text(encoding="utf-8"))
    blocks_meta = data["blocks"]

    for bname, bdef in blocks_meta.items():
        for e in bdef["entities"]:
            t = e["type"]
            ltype = str(e.get("ltype", "CONTINUOUS")).upper()
            if t == "LINE":
                doc.add_line(
                    e["x1"], e["y1"], e["x2"], e["y2"],
                    layer="EQUIPMENT", lw=LW_HAIRLINE, ltype=ltype, block=bname,
                )
            elif t == "LWPOLYLINE":
                pts = [(p[0], p[1]) for p in e["pts"]]
                doc.add_polyline(
                    pts, closed=bool(e.get("closed", False)),
                    layer="EQUIPMENT", lw=LW_HAIRLINE, ltype=ltype, block=bname,
                )
            elif t == "CIRCLE":
                doc.add_circle(
                    e["cx"], e["cy"], e["r"],
                    layer="EQUIPMENT", lw=LW_HAIRLINE, block=bname,
                )
            elif t == "DOT":
                doc.add_dot(
                    e["cx"], e["cy"], r=e.get("r", 0.42),
                    layer="EQUIPMENT", block=bname,
                )
            elif t == "SOLID_TRI":
                p1, p2, p3 = e["pts"]
                doc.add_solid_tri(
                    (p1[0], p1[1]), (p2[0], p2[1]), (p3[0], p3[1]),
                    layer="EQUIPMENT", block=bname,
                )
            elif t == "TEXT":
                doc.add_text(
                    e["x"], e["y"], e["text"],
                    height_mm=e.get("height", 1.25),
                    bold=False,
                    halign=e.get("halign", "center"),
                    valign=e.get("valign", "middle"),
                    rotation=e.get("rotation", 0.0),
                    layer="TEXT",
                    block=bname,
                )

    return blocks_meta


# ----------------------------------------------------------------------
# Helper Drawing Primitives
# ----------------------------------------------------------------------
def _draw_multiline(
    doc: DXFDocument,
    x: float,
    y_top: float,
    lines: Sequence[str],
    height_mm: float = 1.22,
    line_step: float = 1.65,
    halign: str = "left",
) -> float:
    """Draw cleanly spaced multi-line Arial Regular text top-down. Returns y of last baseline."""
    y = y_top
    for ln in lines:
        if ln:
            doc.add_text(x, y, ln, height_mm=height_mm, bold=False, halign=halign, valign="middle")
        y -= line_step
    return y + line_step


def _draw_relay_with_text(
    doc: DXFDocument,
    x_tap: float,
    y_tap: float,
    ied_tag: str,
    ansi_lines: Sequence[str],
    sx: float = 0.92,
    sy: float = 0.95,
) -> None:
    """Insert MV_RELAY_BOX at (x_tap, y_tap) and populate IED header & ANSI codes cleanly inside."""
    doc.add_insert("MV_RELAY_BOX", x_tap, y_tap, sx=sx, sy=sy, layer="EQUIPMENT")
    cx = x_tap + 6.6 * sx
    hy = y_tap + 3.2 * sy
    doc.add_text(cx, hy, ied_tag, height_mm=1.18, bold=False, halign="center", valign="middle")
    # Center ANSI lines inside body region (y_tap - 4.4*sy .. y_tap + 2.0*sy -> center y_tap - 1.2*sy)
    n = len(ansi_lines)
    if n == 0:
        return
    step = 1.55 if n <= 3 else 1.32
    y_mid = y_tap - 1.2 * sy
    y0 = y_mid + (n - 1) * step / 2.0
    for i, ln in enumerate(ansi_lines):
        doc.add_text(cx, y0 - i * step, ln, height_mm=1.12, bold=False, halign="center", valign="middle")


def _draw_cable_arrow(doc: DXFDocument, x: float, y: float, direction: str = "down") -> None:
    """Crisp solid feeder flow arrowhead ('down' for outgoing, 'up' for incoming)."""
    if direction == "down":
        doc.add_solid_tri((x, y - 2.2), (x - 1.0, y), (x + 1.0, y), layer="EQUIPMENT")
    else:
        doc.add_solid_tri((x, y + 2.2), (x - 1.0, y), (x + 1.0, y), layer="EQUIPMENT")


# ----------------------------------------------------------------------
# Cubicle Renderers (100% Modular per Panel Type)
# ----------------------------------------------------------------------
def _render_cubicle_content(
    doc: DXFDocument,
    panel: Dict[str, Any],
    x_c: float,
    cub_w: float,
    y_bus: float,
    y_cub_bot: float,
    y_tie: float,
) -> Dict[str, Any]:
    """Render all MV equipment, conductors & annotations inside one cubicle. Returns bus-tie anchor info."""
    ptype = panel["type"].lower()
    info: Dict[str, Any] = {"x_c": x_c, "type": ptype}

    # Common vertical levels (mm)
    y_vcb_top = y_bus - 14.0        # 233.0
    y_vcb_bot = y_vcb_top - 28.0    # 205.0
    y_ct_top = y_vcb_bot - 6.0      # 199.0
    y_cvi = 152.0
    y_lower_tee = 141.0

    # --- 1. OUTGOING FEEDER CUBICLE ---
    if ptype == "outgoing":
        # Busbar tap dot + vertical drop to VCB
        doc.add_dot(x_c, y_bus, r=0.52, layer="EQUIPMENT")
        doc.add_line(x_c, y_bus, x_c, y_vcb_top, layer="PRIMARY")

        # Withdrawable VCB (-Q0 / -Q1)
        doc.add_insert("MV_VCB_WITHDRAWABLE", x_c, y_vcb_top, layer="EQUIPMENT")
        doc.add_text(x_c - 2.3, y_vcb_top - 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 2.3, y_vcb_bot + 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 11.4, panel.get("cb_tag", "-Q0"), height_mm=1.35, halign="left", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 13.5, panel.get("cb_rating", "630A"), height_mm=1.30, halign="left", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 15.6, panel.get("cb_sc_rating", "25kA/3s"), height_mm=1.18, halign="left", valign="middle")

        # Trunk from VCB bottom to CT top
        doc.add_line(x_c, y_vcb_bot, x_c, y_ct_top, layer="PRIMARY")

        # CT Stack (2C or 3C)
        ct_cores = panel.get("ct_cores", 2)
        ct_blk = "MV_CT_3C" if ct_cores >= 3 else "MV_CT_2C"
        ct_h = 19.4 if ct_cores >= 3 else 15.0
        y_ct_bot = y_ct_top - ct_h
        doc.add_insert(ct_blk, x_c, y_ct_top, layer="EQUIPMENT")

        # CT annotations cleanly center-aligned with each CT core circle on LEFT
        x_ct_lbl = x_c - 9.6
        doc.add_text(x_ct_lbl, y_ct_top - 1.5, panel.get("ct_tag", "-T1 L1,L2,L3"), height_mm=1.08, halign="center", valign="middle")
        ct_specs = list(panel.get("ct_specs", [
            "C1: 400-600/1A",
            "30VA Cl.5P20",
            "C2: 400-600/1A",
            "30VA Cl.0.2",
        ]))
        core_ys = [y_ct_top - 5.4, y_ct_top - 9.8] if ct_cores < 3 else [y_ct_top - 5.4, y_ct_top - 9.8, y_ct_top - 14.2]
        if len(ct_specs) == 2 * len(core_ys):
            for ci, cy in enumerate(core_ys):
                doc.add_text(x_ct_lbl, cy + 0.78, ct_specs[2 * ci], height_mm=1.05, halign="center", valign="middle")
                doc.add_text(x_ct_lbl, cy - 0.78, ct_specs[2 * ci + 1], height_mm=1.05, halign="center", valign="middle")
        else:
            for ci, cy in enumerate(core_ys):
                if ci < len(ct_specs):
                    doc.add_text(x_ct_lbl, cy, ct_specs[ci], height_mm=1.05, halign="center", valign="middle")

        # IED Protection Relay box connected via STRAIGHT horizontal line from CT Core 1 tap on RIGHT
        y_rel = y_ct_top - 5.4
        _draw_relay_with_text(
            doc, x_c + 4.2, y_rel,
            panel.get("ied_tag", "-F1 (7SJ85)"),
            panel.get("ansi_codes", ["50/51", "50N/51N", "49, 50BF"]),
            sx=0.92, sy=0.95,
        )

        # Trunk down to cable termination
        doc.add_line(x_c, y_ct_bot, x_c, y_cub_bot, layer="PRIMARY")

        # Capacitive Voltage Indicator (-CVI)
        doc.add_insert("MV_CVI_VPIS", x_c, y_cvi, layer="EQUIPMENT")
        doc.add_text(x_c + 5.8, y_cvi + 2.3, "-CVI", height_mm=1.18, halign="center", valign="middle")

        # Lower Cable Compartment: Arrester (-F) left + Earthing Switch (-Q8) right
        doc.add_dot(x_c, y_lower_tee, r=0.45, layer="EQUIPMENT")
        doc.add_line(x_c - 8.0, y_lower_tee, x_c + 8.0, y_lower_tee, layer="PRIMARY")
        doc.add_insert("MV_ARRESTER", x_c - 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c - 10.2, y_lower_tee - 5.0, "-F", height_mm=1.22, halign="right", valign="middle")
        doc.add_insert("MV_EARTH_SWITCH", x_c + 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c + 12.1, y_lower_tee - 5.2, "-Q8", height_mm=1.22, halign="left", valign="middle")

        # XLPE Cable Termination at cubicle bottom
        doc.add_insert("MV_CABLE_TERM", x_c, y_cub_bot, layer="EQUIPMENT")

        # External cable + Zero-Sequence CBCT (-T2) + Destination
        y_cbct = 104.0
        y_end = 82.0
        doc.add_line(x_c, y_cub_bot - 5.0, x_c, y_end, layer="PRIMARY")
        doc.add_insert("MV_CBCT", x_c, y_cbct, layer="EQUIPMENT")
        doc.add_text(x_c + 7.0, y_cbct + 0.9, panel.get("cbct_tag", "-T2"), height_mm=1.12, halign="left", valign="middle")
        doc.add_text(x_c + 7.0, y_cbct - 1.1, "50/1A 50N", height_mm=1.02, halign="left", valign="middle")

        # Cable spec cleanly on RIGHT of vertical external cable (zero line-through-text!)
        cable_lines = panel.get("cable_spec", ["20kV XLPE", "1x3x185 mm2"])
        _draw_multiline(doc, x_c + 2.0, 96.5, cable_lines, height_mm=1.10, line_step=1.60, halign="left")

        _draw_cable_arrow(doc, x_c, y_end, direction="down")
        dest_lines = panel.get("destination", ["TO MV FEEDER"])
        _draw_multiline(doc, x_c, y_end - 4.4, dest_lines, height_mm=1.22, line_step=1.75, halign="center")

    # --- 2. INCOMING FEEDER CUBICLE ---
    elif ptype == "incoming":
        doc.add_dot(x_c, y_bus, r=0.52, layer="EQUIPMENT")
        doc.add_line(x_c, y_bus, x_c, y_vcb_top, layer="PRIMARY")

        # Withdrawable VCB (-Q0 2500A)
        doc.add_insert("MV_VCB_WITHDRAWABLE", x_c, y_vcb_top, layer="EQUIPMENT")
        doc.add_text(x_c - 2.3, y_vcb_top - 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 2.3, y_vcb_bot + 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 11.4, panel.get("cb_tag", "-Q0"), height_mm=1.35, halign="left", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 13.5, panel.get("cb_rating", "2500A"), height_mm=1.30, halign="left", valign="middle")
        doc.add_text(x_c + 2.2, y_vcb_top - 15.6, panel.get("cb_sc_rating", "25kA/3s"), height_mm=1.18, halign="left", valign="middle")

        # Trunk to 3-Core CT
        doc.add_line(x_c, y_vcb_bot, x_c, y_ct_top, layer="PRIMARY")
        doc.add_insert("MV_CT_3C", x_c, y_ct_top, layer="EQUIPMENT")
        y_ct_bot = y_ct_top - 19.4

        # CT annotations cleanly center-aligned with each CT core circle on LEFT
        x_ct_lbl = x_c - 9.6
        doc.add_text(x_ct_lbl, y_ct_top - 1.5, panel.get("ct_tag", "-T1 L1,L2,L3"), height_mm=1.08, halign="center", valign="middle")
        ct_specs = list(panel.get("ct_specs", [
            "C1: 2500/1A",
            "Cl.PX",
            "C2: 2500/1A",
            "30VA Cl.5P20",
            "C3: 2500/1A",
            "30VA Cl.0.2s",
        ]))
        core_ys = [y_ct_top - 5.4, y_ct_top - 9.8, y_ct_top - 14.2]
        if len(ct_specs) == 6:
            for ci, cy in enumerate(core_ys):
                doc.add_text(x_ct_lbl, cy + 0.78, ct_specs[2 * ci], height_mm=1.04, halign="center", valign="middle")
                doc.add_text(x_ct_lbl, cy - 0.78, ct_specs[2 * ci + 1], height_mm=1.04, halign="center", valign="middle")
        else:
            for ci, cy in enumerate(core_ys):
                if ci < len(ct_specs):
                    doc.add_text(x_ct_lbl, cy, ct_specs[ci], height_mm=1.02, halign="center", valign="middle")

        # IED Protection Relay box connected via STRAIGHT horizontal line from CT Core 2 tap on RIGHT
        y_rel = y_ct_top - 9.8
        _draw_relay_with_text(
            doc, x_c + 4.2, y_rel,
            panel.get("ied_tag", "-F1 (7SJ85)"),
            panel.get("ansi_codes", ["50/51, 50N/51N", "67/67N, 27/59", "25, 50BF"]),
            sx=0.92, sy=0.98,
        )

        # Trunk down to cable termination
        doc.add_line(x_c, y_ct_bot, x_c, y_cub_bot, layer="PRIMARY")

        # Feeder / Incoming VT (-T5) tapped right below CT
        y_vt = 171.5
        doc.add_insert("MV_VT_FEEDER", x_c, y_vt, layer="EQUIPMENT")
        doc.add_text(x_c + 6.1, y_vt - 2.1, "-F9", height_mm=1.05, halign="center", valign="middle")
        vt_lines = panel.get("vt_specs", [
            "-T5 L1,L2,L3",
            "20/rt3 / 0.1/rt3 kV",
            "30VA Cl.0.2 / Cl.3P",
        ])
        _draw_multiline(doc, x_c + 8.6, y_vt - 4.8, vt_lines, height_mm=1.02, line_step=1.42, halign="center")

        # Capacitive Voltage Indicator (-CVI)
        doc.add_insert("MV_CVI_VPIS", x_c, y_cvi, layer="EQUIPMENT")
        doc.add_text(x_c + 5.8, y_cvi + 2.3, "-CVI", height_mm=1.18, halign="center", valign="middle")

        # Lower Cable Compartment: Arrester (-F) + Earthing Switch (-Q8)
        doc.add_dot(x_c, y_lower_tee, r=0.45, layer="EQUIPMENT")
        doc.add_line(x_c - 8.0, y_lower_tee, x_c + 8.0, y_lower_tee, layer="PRIMARY")
        doc.add_insert("MV_ARRESTER", x_c - 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c - 10.2, y_lower_tee - 5.0, "-F", height_mm=1.22, halign="right", valign="middle")
        doc.add_insert("MV_EARTH_SWITCH", x_c + 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c + 12.1, y_lower_tee - 5.2, "-Q8", height_mm=1.22, halign="left", valign="middle")

        # XLPE Cable Termination
        doc.add_insert("MV_CABLE_TERM", x_c, y_cub_bot, layer="EQUIPMENT")

        # Incoming cable + arrow pointing UP (supply into switchgear)
        y_end = 82.0
        doc.add_line(x_c, y_cub_bot - 5.0, x_c, y_end, layer="PRIMARY")
        cable_lines = panel.get("cable_spec", ["20kV XLPE", "4x3x(1x800 mm2)"])
        _draw_multiline(doc, x_c + 2.0, 99.5, cable_lines, height_mm=1.08, line_step=1.60, halign="left")
        _draw_cable_arrow(doc, x_c, y_end, direction="up")
        dest_lines = panel.get("destination", ["FROM 150/20kV TX"])
        _draw_multiline(doc, x_c, y_end - 3.6, dest_lines, height_mm=1.22, line_step=1.75, halign="center")

    # --- 3. BUSBAR VT CUBICLE ---
    elif ptype == "bus_vt":
        # Complete Busbar VT assembly anchored directly at Main Busbar (x_c, y_bus)
        doc.add_insert("MV_VT_BUSBAR", x_c, y_bus, layer="EQUIPMENT")
        # Crisp component designators matching DCI-SS-E-DR-602_R4 (=J104)
        doc.add_text(x_c - 6.0, y_bus + 5.8, "-Q15", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 8.2, y_bus - 9.0, "-F", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 2.3, y_bus - 21.0, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 2.1, y_bus - 28.0, "6A", height_mm=1.12, halign="right", valign="middle")
        doc.add_text(x_c + 2.0, y_bus - 28.0, "-F2", height_mm=1.12, halign="left", valign="middle")
        doc.add_text(x_c + 6.2, y_bus - 37.8, "-F9", height_mm=1.08, halign="center", valign="middle")

        # VT Rating annotations cleanly centered below VT truck box (y_bus - 46.5 = 200.5)
        vt_lines = panel.get("vt_specs", [
            "-T15 L1,L2,L3",
            "20/rt3 / 0.1/rt3 / 0.1/rt3 kV",
            "15VA Cl.0.2 / 15VA Cl.3P",
        ])
        _draw_multiline(doc, x_c, y_bus - 50.5, vt_lines, height_mm=1.14, line_step=1.75, halign="center")

        # Busbar Voltage Protection / Metering IED below VT text (routed cleanly into left tap!)
        y_ied = 175.0
        x_ied_tap = x_c - 6.8
        doc.add_line(x_c + 8.8, y_bus - 40.4, x_c + 12.6, y_bus - 40.4, layer="PRIMARY", ltype="DASHED")
        doc.add_line(x_c + 12.6, y_bus - 40.4, x_c + 12.6, y_ied + 7.2, layer="PRIMARY", ltype="DASHED")
        doc.add_line(x_c + 12.6, y_ied + 7.2, x_ied_tap, y_ied + 7.2, layer="PRIMARY", ltype="DASHED")
        doc.add_line(x_ied_tap, y_ied + 7.2, x_ied_tap, y_ied, layer="PRIMARY", ltype="DASHED")
        _draw_relay_with_text(
            doc, x_ied_tap, y_ied,
            panel.get("ied_tag", "-P1 (7VK87)"),
            panel.get("ansi_codes", ["27/59, 59N", "81U/81O, V"]),
            sx=1.05, sy=0.98,
        )

        # Busbar CVI indicator tapped cleanly if desired, or bus metering note
        note_lines = panel.get("note_lines", ["BUSBAR METERING", "& VOLTAGE SUPV."])
        _draw_multiline(doc, x_c, 145.0, note_lines, height_mm=1.15, line_step=1.75, halign="center")

    # --- 4. BUS SECTION VCB CUBICLE ---
    elif ptype == "bus_section":
        doc.add_dot(x_c, y_bus, r=0.52, layer="EQUIPMENT")
        doc.add_line(x_c, y_bus, x_c, y_vcb_top, layer="PRIMARY")

        # Vertical withdrawable Bus Section CB (-Q0 2500A)
        doc.add_insert("MV_BUS_SECTION_CB", x_c, y_vcb_top, layer="EQUIPMENT")
        doc.add_text(x_c - 2.3, y_vcb_top - 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c - 2.3, y_vcb_bot + 2.2, "-Q1", height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_c + 3.8, y_vcb_top - 11.4, panel.get("cb_tag", "-Q0"), height_mm=1.35, halign="left", valign="middle")
        doc.add_text(x_c + 3.8, y_vcb_top - 13.5, panel.get("cb_rating", "2500A"), height_mm=1.30, halign="left", valign="middle")
        doc.add_text(x_c + 3.8, y_vcb_top - 15.6, panel.get("cb_sc_rating", "25kA/3s"), height_mm=1.18, halign="left", valign="middle")

        # Trunk to 2-Core CT
        doc.add_line(x_c, y_vcb_bot, x_c, y_ct_top, layer="PRIMARY")
        doc.add_insert("MV_CT_2C", x_c, y_ct_top, layer="EQUIPMENT")
        y_ct_bot = y_ct_top - 15.0

        # CT annotations cleanly center-aligned with each CT core circle on LEFT
        x_ct_lbl = x_c - 9.6
        doc.add_text(x_ct_lbl, y_ct_top - 1.5, panel.get("ct_tag", "-T1 L1,L2,L3"), height_mm=1.08, halign="center", valign="middle")
        ct_specs = list(panel.get("ct_specs", [
            "C1: 2500/1A",
            "30VA Cl.5P20",
            "C2: 2500/1A",
            "30VA Cl.0.2",
        ]))
        core_ys = [y_ct_top - 5.4, y_ct_top - 9.8]
        if len(ct_specs) == 4:
            for ci, cy in enumerate(core_ys):
                doc.add_text(x_ct_lbl, cy + 0.78, ct_specs[2 * ci], height_mm=1.05, halign="center", valign="middle")
                doc.add_text(x_ct_lbl, cy - 0.78, ct_specs[2 * ci + 1], height_mm=1.05, halign="center", valign="middle")
        else:
            for ci, cy in enumerate(core_ys):
                if ci < len(ct_specs):
                    doc.add_text(x_ct_lbl, cy, ct_specs[ci], height_mm=1.05, halign="center", valign="middle")

        # IED Relay for Bus Section connected via STRAIGHT horizontal line from CT Core 1 tap
        y_rel = y_ct_top - 5.4
        _draw_relay_with_text(
            doc, x_c + 4.2, y_rel,
            panel.get("ied_tag", "-F1 (7SJ85)"),
            panel.get("ansi_codes", ["50/51, 50N/51N", "25 (SYNC)", "86, 50BF"]),
            sx=0.92, sy=0.95,
        )

        # Trunk down to lower bus-tie level y_tie
        doc.add_line(x_c, y_ct_bot, x_c, y_tie, layer="PRIMARY")
        doc.add_insert("MV_CVI_VPIS", x_c, y_cvi, layer="EQUIPMENT")
        doc.add_text(x_c + 5.8, y_cvi + 2.3, "-CVI", height_mm=1.18, halign="center", valign="middle")

        doc.add_text(x_c, 125.0, "NORMALLY OPEN (NO)", height_mm=1.18, halign="center", valign="middle")
        info["tie_anchor"] = (x_c, y_tie)

    # --- 5. BUS RISER CUBICLE ---
    elif ptype == "bus_riser":
        # Busbar Earthing Switch (-Q15) above Bus Section 2
        doc.add_insert("MV_BUS_EARTH_SWITCH", x_c, y_bus, layer="EQUIPMENT")
        doc.add_text(x_c - 6.0, y_bus + 5.8, "-Q15", height_mm=1.22, halign="right", valign="middle")

        # Vertical riser from Bus Section 2 down through withdrawable isolating link (-Q10) to y_tie
        doc.add_line(x_c, y_bus, x_c, y_vcb_top, layer="PRIMARY")
        doc.add_insert("MV_BUS_RISER_LINK", x_c, y_vcb_top, layer="EQUIPMENT")
        doc.add_text(x_c + 4.5, y_vcb_top - 12.2, panel.get("link_tag", "-Q10"), height_mm=1.35, halign="left", valign="middle")
        doc.add_text(x_c + 4.5, y_vcb_top - 14.4, panel.get("link_rating", "2500A"), height_mm=1.30, halign="left", valign="middle")
        doc.add_text(x_c + 4.5, y_vcb_top - 16.6, "ISOL. TRUCK", height_mm=1.08, halign="left", valign="middle")

        # Vertical copper riser bar down to y_tie
        doc.add_line(x_c, y_vcb_bot, x_c, y_tie, layer="PRIMARY")

        # Optional CVI on bus riser
        doc.add_insert("MV_CVI_VPIS", x_c, y_cvi, layer="EQUIPMENT")
        doc.add_text(x_c + 5.8, y_cvi + 2.3, "-CVI", height_mm=1.18, halign="center", valign="middle")

        # Riser busbar label cleanly on RIGHT side of vertical riser trunk (zero line-through-text!)
        _draw_multiline(doc, x_c + 2.4, 187.5, ["BUS RISER", "2500A COPPER", "TO BUS SEC. 2"], height_mm=1.14, line_step=1.75, halign="left")
        info["tie_anchor"] = (x_c, y_tie)

    # --- 6. AUXILIARY TRANSFORMER FEEDER CUBICLE ---
    elif ptype == "aux_trafo":
        doc.add_dot(x_c, y_bus, r=0.52, layer="EQUIPMENT")
        doc.add_line(x_c, y_bus, x_c, y_vcb_top, layer="PRIMARY")

        use_fuse_switch = panel.get("use_fuse_switch", True)
        if use_fuse_switch:
            # Load-Break Fuse-Switch Disconnector (-Q0 400A / -F1 25A HRC)
            doc.add_insert("MV_FUSE_SWITCH", x_c, y_vcb_top, layer="EQUIPMENT")
            y_sw_bot = y_vcb_top - 23.5
            doc.add_text(x_c + 2.2, y_vcb_top - 5.5, panel.get("sw_tag", "-Q0"), height_mm=1.32, halign="left", valign="middle")
            doc.add_text(x_c + 2.2, y_vcb_top - 7.7, panel.get("sw_rating", "400A LBS"), height_mm=1.22, halign="left", valign="middle")
            doc.add_text(x_c + 2.2, y_vcb_top - 16.0, panel.get("fuse_tag", "-F1"), height_mm=1.28, halign="left", valign="middle")
            doc.add_text(x_c + 2.2, y_vcb_top - 18.1, panel.get("fuse_rating", "25A HRC"), height_mm=1.20, halign="left", valign="middle")
            doc.add_line(x_c, y_sw_bot, x_c, y_cub_bot, layer="PRIMARY")
            # Thermal / Protection note cleanly on RIGHT side of vertical trunk (zero line-through-text!)
            _draw_multiline(
                doc, x_c + 2.4, 184.5,
                ["STRIKER-PIN TRIP", "FUSE-SWITCH", "INTERLOCKED", "WITH -Q8 ES"],
                height_mm=1.08, line_step=1.70, halign="left",
            )
        else:
            doc.add_insert("MV_VCB_WITHDRAWABLE", x_c, y_vcb_top, layer="EQUIPMENT")
            doc.add_text(x_c + 2.2, y_vcb_top - 11.4, panel.get("cb_tag", "-Q0"), height_mm=1.35, halign="left", valign="middle")
            doc.add_text(x_c + 2.2, y_vcb_top - 13.5, panel.get("cb_rating", "630A"), height_mm=1.30, halign="left", valign="middle")
            doc.add_text(x_c + 2.2, y_vcb_top - 15.6, panel.get("cb_sc_rating", "25kA/3s"), height_mm=1.18, halign="left", valign="middle")
            doc.add_line(x_c, y_vcb_bot, x_c, y_cub_bot, layer="PRIMARY")

        # CVI / VPIS
        doc.add_insert("MV_CVI_VPIS", x_c, y_cvi, layer="EQUIPMENT")
        doc.add_text(x_c + 5.8, y_cvi + 2.3, "-CVI", height_mm=1.18, halign="center", valign="middle")

        # Surge Arrester (-F) + Earthing Switch (-Q8)
        doc.add_dot(x_c, y_lower_tee, r=0.45, layer="EQUIPMENT")
        doc.add_line(x_c - 8.0, y_lower_tee, x_c + 8.0, y_lower_tee, layer="PRIMARY")
        doc.add_insert("MV_ARRESTER", x_c - 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c - 10.2, y_lower_tee - 5.0, "-F", height_mm=1.22, halign="right", valign="middle")
        doc.add_insert("MV_EARTH_SWITCH", x_c + 8.0, y_lower_tee, layer="EQUIPMENT")
        doc.add_text(x_c + 12.1, y_lower_tee - 5.2, "-Q8", height_mm=1.22, halign="left", valign="middle")

        # XLPE Cable Termination
        doc.add_insert("MV_CABLE_TERM", x_c, y_cub_bot, layer="EQUIPMENT")

        # Cable -> CBCT -> Aux Transformer -> LV exit
        y_cbct = 107.0
        y_tx_top = 96.0
        y_tx_bot = y_tx_top - 15.2  # 80.8
        doc.add_line(x_c, y_cub_bot - 5.0, x_c, y_tx_top, layer="PRIMARY")
        doc.add_insert("MV_CBCT", x_c, y_cbct, layer="EQUIPMENT")
        doc.add_text(x_c + 6.8, y_cbct + 0.8, "-T2", height_mm=1.08, halign="left", valign="middle")
        doc.add_text(x_c + 6.8, y_cbct - 1.1, "50N", height_mm=1.02, halign="left", valign="middle")

        doc.add_text(x_c - 4.0, 102.0, panel.get("cable_short", "1x3x95 mm2"), height_mm=1.05, halign="right", valign="middle")
        doc.add_text(x_c - 4.0, 100.3, "20kV XLPE", height_mm=1.02, halign="right", valign="middle")

        # 2-Winding Auxiliary Transformer (Dyn11)
        doc.add_insert("MV_AUX_TRAFO", x_c, y_tx_top, layer="EQUIPMENT")
        tx_lines = panel.get("tx_specs", ["AUX TRAFO", "400 kVA", "20/0.4 kV", "Dyn11, uk=4%"])
        _draw_multiline(doc, x_c - 4.2, y_tx_top - 3.6, tx_lines, height_mm=1.08, line_step=1.60, halign="right")

        # LV Output exit
        y_lv_end = 74.5
        doc.add_line(x_c, y_tx_bot, x_c, y_lv_end, layer="PRIMARY")
        _draw_cable_arrow(doc, x_c, y_lv_end, direction="down")
        dest_lines = panel.get("destination", ["TO 400V AC", "MAIN SWBD"])
        _draw_multiline(doc, x_c, y_lv_end - 4.0, dest_lines, height_mm=1.18, line_step=1.65, halign="center")

    # --- 7. SPARE CUBICLE ---
    elif ptype == "spare":
        doc.add_rect(x_c - 10.0, 145.0, x_c + 10.0, 225.0, layer="EQUIPMENT", ltype="DASHED")
        _draw_multiline(
            doc, x_c, 190.0,
            ["SPARE CUBICLE", "(FUTURE FEEDER)", "EQUIPPED FOR", "WITHDRAWABLE VCB"],
            height_mm=1.28, line_step=2.1, halign="center",
        )

    return info


# ----------------------------------------------------------------------
# Bottom Symbol Legend & MV Switchgear Technical Data Tables (White Flat)
# ----------------------------------------------------------------------
def _draw_bottom_legend_and_data(
    doc: DXFDocument,
    spec: Dict[str, Any],
    x_left: float,
    x_right: float,
    y_top: float,
    y_bot: float,
) -> None:
    """
    Pure white flat CAD tables (0.00 mm inner grid, 100% Arial Regular):
      - Left  : Compact MV Switchgear Symbol Legend with live scaled block INSERTs
      - Right : MV Switchgear Technical Data + ANSI Protection Code Key
    """
    gap = 4.0
    n_cols = 3
    n_rows = 4
    col_w = 34.5
    leg_w = col_w * n_cols          # 103.5 mm (ultra-crisp, zero wasted whitespace!)
    data_w = 62.0                   # 62.0 mm compact Tech Data & ANSI tables
    x_data = x_left + leg_w + gap

    # --- LEFT TABLE: MV SWITCHGEAR SYMBOL LEGEND ---
    title_h = 4.2
    doc.add_rect(x_left, y_bot, x_left + leg_w, y_top, layer="TABLES")
    doc.add_line(x_left, y_top - title_h, x_left + leg_w, y_top - title_h, layer="TABLES")
    doc.add_text(
        x_left + leg_w / 2.0, y_top - title_h / 2.0,
        "MV SWITCHGEAR SYMBOL LEGEND (IEC 60617 / IEC 62271-200)",
        height_mm=1.40, bold=False, halign="center", valign="middle",
    )

    grid_h = (y_top - title_h) - y_bot
    row_h = grid_h / n_rows

    # Draw crisp internal grid lines
    for c in range(1, n_cols):
        gx = x_left + c * col_w
        doc.add_line(gx, y_bot, gx, y_top - title_h, layer="TABLES")
    for r in range(1, n_rows):
        gy = y_bot + r * row_h
        doc.add_line(x_left, gy, x_left + leg_w, gy, layer="TABLES")

    # 12 key symbols (3 cols x 4 rows) using real MV DXF BLOCKs at clean miniature scale
    legend_items = [
        ("MV_VCB_WITHDRAWABLE", 0.30, 0.30, 0.4, 4.2, "Withdrawable VCB (-Q0)", "Draw-out (-Q1) + Spring + (M)"),
        ("MV_FUSE_SWITCH", 0.34, 0.34, 0.0, 4.0, "Fuse-Switch Disconn.", "Load-Break (-Q0) + HRC (-F1)"),
        ("MV_BUS_RISER_LINK", 0.30, 0.30, 0.0, 4.2, "Bus Riser Isol. Truck", "Withdrawable Link (-Q10)"),
        ("MV_CT_2C", 0.48, 0.48, -0.8, 3.6, "Current Transformer", "2C/3C (-T1), P1/P2 Polarity"),
        ("MV_CBCT", 0.72, 0.72, -1.6, 0.0, "Core Balance CT (CBCT)", "Zero-Sequence (-T2 / 50N)"),
        ("MV_VT_FEEDER", 0.56, 0.56, -4.1, 0.0, "Voltage Transformer", "3-Winding (-T5/-T15) + Fuse"),
        ("MV_ARRESTER", 0.62, 0.62, 0.0, 3.7, "Surge Arrester (-F)", "ZnO Gapless + 3-Bar Earth"),
        ("MV_EARTH_SWITCH", 0.58, 0.58, -0.5, 3.5, "Earthing Switch (-Q8)", "Cable / Busbar ES (-Q15)"),
        ("MV_CVI_VPIS", 0.78, 0.78, -3.8, 0.0, "Voltage Indicator (-CVI)", "Capacitive VPIS (IEC 61243)"),
        ("MV_CABLE_TERM", 0.90, 0.90, -0.6, 2.1, "XLPE Cable Termination", "Single/3-Core + Screen Earth"),
        ("MV_AUX_TRAFO", 0.50, 0.50, -1.0, 3.9, "Auxiliary Transformer", "2-Winding Dyn11 / Dyn5"),
        ("MV_RELAY_BOX", 0.52, 0.52, -3.5, 0.0, "IED Protection / BCU", "Numerical Relay (ANSI Codes)"),
    ]

    for idx, (bname, sx, sy, dx, dy, t1, t2) in enumerate(legend_items):
        r = idx // n_cols
        c = idx % n_cols
        cx0 = x_left + c * col_w
        cy_top = (y_top - title_h) - r * row_h
        cy_mid = cy_top - row_h / 2.0
        sym_x = cx0 + 6.0
        lbl_x = cx0 + 11.8
        doc.add_insert(bname, sym_x + dx, cy_mid + dy, sx=sx, sy=sy, layer="EQUIPMENT")
        doc.add_text(lbl_x, cy_mid + 1.45, t1, height_mm=1.14, bold=False, halign="left", valign="middle")
        doc.add_text(lbl_x, cy_mid - 1.45, t2, height_mm=1.00, bold=False, halign="left", valign="middle")

    # --- RIGHT TABLE: MV SWITCHGEAR TECHNICAL DATA & ANSI CODES ---
    tech_rows = spec.get("technical_data", [
        ("Switchgear Type", "Air-Insulated Metal-Clad (LSC2B-PM)"),
        ("Rated / Service Voltage", "24 kV / 20 kV, 3-Ph, 50 Hz"),
        ("Insulation Level (BIL / PF)", "125 kVpeak / 50 kVrms (1 min)"),
        ("Rated Busbar Current", "2500 A (Copper, Tin-Plated)"),
        ("Short-Time / Peak Withstand", "25 kA (3 s) / 63 kApeak"),
        ("Internal Arc / Enclosure", "IAC AFLR 25 kA (1 s) / IP4X"),
        ("Aux. Control / Motor Supply", "110 V DC / 230 V AC (50 Hz)"),
        ("Applicable Standards", "IEC 62271-200, -100, -102, IEC 61869"),
    ])

    ansi_rows = spec.get("ansi_legend", [
        ("50/51", "Inst./Time Overcurrent", "27/59", "Under/Overvoltage"),
        ("50N/51N", "Earth Fault Overcurrent", "59N", "Residual Overvoltage"),
        ("67/67N", "Directional OC / EF", "25", "Synchrocheck"),
        ("50BF", "Breaker Failure Prot.", "86 / 49", "Lockout / Thermal"),
    ])

    # Top sub-table: Technical Data (compact columns, zero wasted whitespace!)
    td_col_w = [25.5, data_w - 25.5]   # [25.5, 36.5] = 62.0 mm
    y_after_td = doc.draw_flat_table(
        x0=x_data,
        y_top=y_top,
        col_widths=td_col_w,
        title="MV SWITCHGEAR TECHNICAL DATA",
        headers=None,
        rows=tech_rows,
        title_h=4.0,
        row_h=3.25,
        title_sz=1.38,
        cell_sz=1.10,
        col_aligns=["left", "left"],
        pad_x=1.1,
    )

    # Bottom sub-table: ANSI Protection Code Key (compact 4-col table matching 62.0 mm width!)
    y_ansi_top = y_after_td - 2.0
    ansi_avail = y_ansi_top - y_bot
    ansi_title_h = 3.8
    ansi_row_h = max(2.8, (ansi_avail - ansi_title_h) / max(1, len(ansi_rows)))
    ac1 = 10.0
    ac2 = (data_w / 2.0) - ac1          # 21.0 mm
    doc.draw_flat_table(
        x0=x_data,
        y_top=y_ansi_top,
        col_widths=[ac1, ac2, ac1, ac2],
        title="ANSI / IEEE C37.2 PROTECTION CODE KEY",
        headers=None,
        rows=ansi_rows,
        title_h=ansi_title_h,
        row_h=ansi_row_h,
        title_sz=1.32,
        cell_sz=1.05,
        col_aligns=["center", "left", "center", "left"],
        pad_x=0.9,
    )


# ----------------------------------------------------------------------
# Main SLD Generator Entrypoint
# ----------------------------------------------------------------------
def generate_mv_sld(spec: Dict[str, Any], out_dxf: Path, out_pdf: Path) -> Dict[str, Any]:
    """Build native AC1015 DXF + publish vector PDF directly from DXF."""
    doc = DXFDocument(width_mm=A3_W_MM, height_mm=A3_H_MM, no_bold=True)
    blocks_meta = register_mv_blocks(doc, MV_BLOCKS_JSON)

    # 1. Senoko / Siemens Energy ISO A3 Frame & White Flat Title Block (no HV GIS sidebar legend)
    meta = spec.get("meta", {})
    ref_drawings = spec.get("ref_drawings", [])
    notes = spec.get("notes", [])
    revisions = spec.get("revisions", [])
    x_min, y_min, x_max, y_max = doc.draw_senoko_template_frame(
        meta=meta,
        ref_drawings=ref_drawings,
        notes=notes,
        revisions=revisions,
        include_sidebar_legends=False,
    )

    # 2. Compute Cubicle Geometry across usable canvas
    panels: List[Dict[str, Any]] = spec["panels"]
    n_panels = len(panels)
    x_swg_left = 10.0
    x_swg_right = 362.0
    cub_w = (x_swg_right - x_swg_left) / n_panels

    y_title = 283.5
    y_hdr_top = 279.5
    y_hdr_bot = 267.0
    y_bus = 247.0
    y_cub_bot = 118.0
    y_tie = 136.0

    # Outer Switchgear Lineup Enclosure & Header Grid (0.00 mm hairline)
    doc.add_rect(x_swg_left, y_cub_bot, x_swg_right, y_hdr_top, layer="EQUIPMENT")
    doc.add_line(x_swg_left, y_hdr_bot, x_swg_right, y_hdr_bot, layer="EQUIPMENT")

    # Vertical cubicle partition walls + header IDs
    centers: List[float] = []
    for idx, panel in enumerate(panels):
        xl = x_swg_left + idx * cub_w
        xr = xl + cub_w
        xc = (xl + xr) / 2.0
        centers.append(xc)

        if idx > 0:
            # Solid divider in header, dashed cubicle wall below header (exact H2/Siemens style)
            doc.add_line(xl, y_hdr_bot, xl, y_hdr_top, layer="EQUIPMENT")
            doc.add_line(xl, y_cub_bot, xl, y_hdr_bot, layer="EQUIPMENT", ltype="DASHED")

        # Bay Title cleanly above cubicle header
        title_str = panel.get("title", f"PANEL {idx + 1}")
        doc.add_text(xc, y_title, title_str, height_mm=1.80, bold=False, halign="center", valign="middle")

        # Cubicle Header Box (=J101 / FO101)
        doc.add_text(xc, y_hdr_top - 3.9, panel.get("cubicle_id", f"=J1{idx + 1:02d}"), height_mm=1.72, bold=False, halign="center", valign="middle")
        doc.add_text(xc, y_hdr_bot + 3.6, panel.get("feeder_id", ""), height_mm=1.55, bold=False, halign="center", valign="middle")

    # 3. Main MV Busbars (0.15 mm = LW_BUSBAR!)
    topology = spec.get("topology", "sectionalized").lower()
    bus_sections = spec.get("bus_sections", [])
    if topology == "sectionalized" and bus_sections:
        for bsec in bus_sections:
            i_start = int(bsec["start_index"])
            i_end = int(bsec["end_index"])
            bx0 = x_swg_left + i_start * cub_w + (2.5 if i_start > 0 else 1.5)
            bx1 = x_swg_left + (i_end + 1) * cub_w - (2.5 if i_end < n_panels - 1 else 1.5)
            doc.add_line(bx0, y_bus, bx1, y_bus, layer="BUSBAR", lw=LW_BUSBAR)
            # Place bus section label cleanly above busbar on first clear cubicle without above-busbar -Q15
            lbl_idx = i_start
            for cand in range(i_start, i_end + 1):
                if panels[cand]["type"].lower() not in ("bus_vt", "bus_riser"):
                    lbl_idx = cand
                    break
            lbl_x = x_swg_left + lbl_idx * cub_w + 2.2
            doc.add_text(lbl_x, y_bus + 3.4, bsec["label"], height_mm=1.52, bold=False, halign="left", valign="middle")
    else:
        bx0 = x_swg_left + 1.5
        bx1 = x_swg_right - 1.5
        doc.add_line(bx0, y_bus, bx1, y_bus, layer="BUSBAR", lw=LW_BUSBAR)
        bus_lbl = spec.get("busbar_label", "MAIN BUSBAR - 20kV, 2500A, 25kA/3s, 50Hz")
        doc.add_text(x_swg_left + 2.5, y_bus + 3.2, bus_lbl, height_mm=1.60, bold=False, halign="left", valign="middle")

    # 4. Render Each Cubicle & Connect Bus-Section -> Bus-Riser Lower Tie Bar
    panel_infos: List[Dict[str, Any]] = []
    for idx, panel in enumerate(panels):
        pinfo = _render_cubicle_content(
            doc=doc,
            panel=panel,
            x_c=centers[idx],
            cub_w=cub_w,
            y_bus=y_bus,
            y_cub_bot=y_cub_bot,
            y_tie=y_tie,
        )
        panel_infos.append(pinfo)

    # Connect adjacent bus_section -> bus_riser via horizontal 0.15 mm copper bus-tie bar at y_tie
    for idx in range(len(panel_infos) - 1):
        a, b = panel_infos[idx], panel_infos[idx + 1]
        if (a["type"] == "bus_section" and b["type"] == "bus_riser") or (
            a["type"] == "bus_riser" and b["type"] == "bus_section"
        ):
            xa, ya = a["tie_anchor"]
            xb, yb = b["tie_anchor"]
            doc.add_line(xa, ya, xb, yb, layer="BUSBAR", lw=LW_BUSBAR)
            # Place bus-tie label cleanly inside bus_riser cubicle (clear of dashed cubicle divider!)
            x_lbl_tie = xb if b["type"] == "bus_riser" else xa
            doc.add_text(
                x_lbl_tie, 125.0,
                "BUS-TIE 2500A",
                height_mm=1.18, bold=False, halign="center", valign="middle",
            )

    # 5. Bottom Symbol Legend & MV Switchgear Technical Data Tables
    _draw_bottom_legend_and_data(
        doc=doc,
        spec=spec,
        x_left=x_swg_left,
        x_right=x_swg_right,
        y_top=56.5,
        y_bot=7.5,
    )

    # 6. Save DXF & Publish Vector PDF directly from DXF (strictly no_bold=True)
    doc.save_dxf(out_dxf)
    pub_info = publish_dxf_to_pdf(out_dxf, out_pdf, no_bold=True)
    pub_info["registered_mv_blocks"] = len(blocks_meta)
    pub_info["panel_count"] = n_panels
    return pub_info


# ----------------------------------------------------------------------
# Default 10-Cubicle 20 kV 2500A 25kA/3s Sectionalized Metal-Clad Demo Spec
# ----------------------------------------------------------------------
def get_demo_spec() -> Dict[str, Any]:
    return {
        "topology": "sectionalized",
        "bus_sections": [
            {
                "start_index": 0,
                "end_index": 4,
                "label": "BUS SECTION 1 - 20kV, 2500A, 25kA/3s, 50Hz",
            },
            {
                "start_index": 5,
                "end_index": 9,
                "label": "BUS SECTION 2 - 20kV, 2500A, 25kA/3s, 50Hz",
            },
        ],
        "panels": [
            {
                "type": "outgoing",
                "title": "OUTGOING 1",
                "cubicle_id": "=J101",
                "feeder_id": "FO101",
                "cb_tag": "-Q0",
                "cb_rating": "630A",
                "cb_sc_rating": "25kA/3s",
                "ct_cores": 2,
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 400-600/1A", "30VA Cl.5P20", "C2: 400-600/1A", "30VA Cl.0.2"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51", "50N/51N", "49, 50BF"],
                "cable_spec": ["20kV XLPE", "1x3x185 mm2"],
                "destination": ["TO DATA HALL 1", "MV TX-1A (2.5 MVA)"],
            },
            {
                "type": "outgoing",
                "title": "OUTGOING 2",
                "cubicle_id": "=J102",
                "feeder_id": "FO102",
                "cb_tag": "-Q0",
                "cb_rating": "630A",
                "cb_sc_rating": "25kA/3s",
                "ct_cores": 2,
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 400-600/1A", "30VA Cl.5P20", "C2: 400-600/1A", "30VA Cl.0.2"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51", "50N/51N", "49, 50BF"],
                "cable_spec": ["20kV XLPE", "1x3x185 mm2"],
                "destination": ["TO DATA HALL 1", "MV TX-1B (2.5 MVA)"],
            },
            {
                "type": "incoming",
                "title": "INCOMING 1",
                "cubicle_id": "=J103",
                "feeder_id": "FI101",
                "cb_tag": "-Q0",
                "cb_rating": "2500A",
                "cb_sc_rating": "25kA/3s",
                "ct_cores": 3,
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 2500/1A", "Cl.PX", "C2: 2500/1A", "30VA Cl.5P20", "C3: 2500/1A", "30VA Cl.0.2s"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51, 50N/51N", "67/67N, 27/59", "25, 50BF"],
                "vt_specs": ["-T5 L1,L2,L3", "20/rt3 / 0.1/rt3 kV", "30VA Cl.0.2 / 3P"],
                "cable_spec": ["20kV XLPE", "4x3x(1x800 mm2)"],
                "destination": ["FROM POWER TX-1", "150/20kV 80 MVA"],
            },
            {
                "type": "bus_vt",
                "title": "BUS VT 1",
                "cubicle_id": "=J104",
                "feeder_id": "FB101",
                "vt_specs": [
                    "-T15 L1,L2,L3",
                    "20/rt3 / 0.1/rt3 / 0.1/rt3 kV",
                    "15VA Cl.0.2 / 15VA Cl.3P",
                ],
                "ied_tag": "-P1 (7VK87)",
                "ansi_codes": ["27/59, 59N", "81U/81O, V"],
                "note_lines": ["BUS SECTION 1", "VOLTAGE SUPV."],
            },
            {
                "type": "bus_section",
                "title": "BUS SECTION",
                "cubicle_id": "=J105",
                "feeder_id": "FC101",
                "cb_tag": "-Q0",
                "cb_rating": "2500A",
                "cb_sc_rating": "25kA/3s",
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 2500/1A", "30VA Cl.5P20", "C2: 2500/1A", "30VA Cl.0.2"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51, 50N/51N", "25 (SYNC)", "86, 50BF"],
            },
            {
                "type": "bus_riser",
                "title": "BUS RISER",
                "cubicle_id": "=J106",
                "feeder_id": "FR101",
                "link_tag": "-Q10",
                "link_rating": "2500A",
            },
            {
                "type": "bus_vt",
                "title": "BUS VT 2",
                "cubicle_id": "=J107",
                "feeder_id": "FB201",
                "vt_specs": [
                    "-T15 L1,L2,L3",
                    "20/rt3 / 0.1/rt3 / 0.1/rt3 kV",
                    "15VA Cl.0.2 / 15VA Cl.3P",
                ],
                "ied_tag": "-P2 (7VK87)",
                "ansi_codes": ["27/59, 59N", "81U/81O, V"],
                "note_lines": ["BUS SECTION 2", "VOLTAGE SUPV."],
            },
            {
                "type": "incoming",
                "title": "INCOMING 2",
                "cubicle_id": "=J108",
                "feeder_id": "FI201",
                "cb_tag": "-Q0",
                "cb_rating": "2500A",
                "cb_sc_rating": "25kA/3s",
                "ct_cores": 3,
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 2500/1A", "Cl.PX", "C2: 2500/1A", "30VA Cl.5P20", "C3: 2500/1A", "30VA Cl.0.2s"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51, 50N/51N", "67/67N, 27/59", "25, 50BF"],
                "vt_specs": ["-T5 L1,L2,L3", "20/rt3 / 0.1/rt3 kV", "30VA Cl.0.2 / 3P"],
                "cable_spec": ["20kV XLPE", "4x3x(1x800 mm2)"],
                "destination": ["FROM POWER TX-2", "150/20kV 80 MVA"],
            },
            {
                "type": "outgoing",
                "title": "OUTGOING 3",
                "cubicle_id": "=J109",
                "feeder_id": "FO201",
                "cb_tag": "-Q0",
                "cb_rating": "630A",
                "cb_sc_rating": "25kA/3s",
                "ct_cores": 2,
                "ct_tag": "-T1 L1,L2,L3",
                "ct_specs": ["C1: 400-600/1A", "30VA Cl.5P20", "C2: 400-600/1A", "30VA Cl.0.2"],
                "ied_tag": "-F1 (7SJ85)",
                "ansi_codes": ["50/51", "50N/51N", "49, 50BF"],
                "cable_spec": ["20kV XLPE", "1x3x185 mm2"],
                "destination": ["TO DATA HALL 2", "MV TX-2A (2.5 MVA)"],
            },
            {
                "type": "aux_trafo",
                "title": "400kVA AUX TRAFO",
                "cubicle_id": "=J110",
                "feeder_id": "FT201",
                "use_fuse_switch": True,
                "sw_tag": "-Q0",
                "sw_rating": "400A LBS",
                "fuse_tag": "-F1",
                "fuse_rating": "25A HRC",
                "cable_short": "1x3x95 mm2",
                "tx_specs": ["AUX TRAFO", "400 kVA", "20/0.4 kV", "Dyn11, uk=4%"],
                "destination": ["TO 400V AC", "MAIN SWBD"],
            },
        ],
        "meta": {
            "client": "SUBSTATION PROJECT\nOWNER",
            "pmc": "PROJECT MANAGEMENT\nCONSULTANT",
            "lead_consultant": "ENGINEERING\nCONSULTANT",
            "originator": "SIEMENS ENERGY\nGRID TECHNOLOGIES",
            "project": "150/20 kV GIS\nSUBSTATION PROJECT",
            "drawing_title": "20 kV METAL-CLAD\nSWITCHGEAR\nSINGLE LINE DIAGRAM",
            "designed_by": "EE LEAD",
            "drawn_by": "CAD AUTO",
            "date": "28-12-2026",
            "approved_by": "PE / EOR",
            "scale": "NTS",
            "sheet": "1 of 1",
            "project_id": "MV-20KV-SWG-01",
            "drawing_no": "SE-MV-E-SLD-602",
            "revision": "0",
            "job_no": "261228-MV",
            "status": "ISSUED FOR REVIEW",
        },
        "ref_drawings": [
            ("SE-HV-E-SLD-600", "Overall Substation SLD"),
            ("SE-HV-E-SLD-601", "150 kV GIS Single Line Diagram"),
            ("SE-LV-E-SLD-603", "400V AC Aux. Power SLD"),
            ("SE-DC-E-SLD-604", "110V DC Auxiliary SLD"),
            ("SE-MV-E-SPC-605", "20 kV Switchgear Tech. Spec."),
            ("SE-MV-E-STU-716", "Short-Circuit & Arc Flash Study"),
        ],
        "notes": [
            "1. ALL MV SWITCHGEAR PANELS SHALL BE AIR-INSULATED METAL-CLAD (LSC2B-PM, IAC AFLR 25 kA 1 s) PER IEC 62271-200.",
            "2. RATED VOLTAGE 24 kV, SERVICE VOLTAGE 20 kV, 3-PHASE, 50 Hz, RATED BUSBAR CURRENT 2500 A, Icw = 25 kA FOR 3 s.",
            "3. ALL WITHDRAWABLE VCB TRUCKS (-Q0/-Q1) SHALL BE MECHANICALLY & ELECTRICALLY INTERLOCKED WITH CABLE EARTHING SWITCH (-Q8).",
            "4. BUS SECTION VCB (=J105) OPERATES NORMALLY OPEN (NO); 2-OUT-OF-3 INTERLOCK WITH INCOMING 1 (=J103) & INCOMING 2 (=J108) WITH SYNCHROCHECK (25) BYPASS.",
            "5. ALL CT SECONDARY CIRCUITS SHALL BE WIRED VIA SHORTING TERMINAL BLOCKS; UNUSED CORES SHALL BE SHORTED AND EARTHED.",
            "6. ALL VT SECONDARY CIRCUITS SHALL BE PROTECTED BY AUXILIARY CONTACT-EQUIPPED MCB (-F9) FOR VT SUPERVISION (60).",
            "7. CAPACITIVE VOLTAGE INDICATORS (-CVI / VPIS) PER IEC 61243-5 SHALL BE PROVIDED ON ALL CABLE COMPARTMENTS & BUS RISER.",
            "8. ZERO-SEQUENCE CBCT (-T2) SHALL BE INSTALLED AROUND 3-PHASE XLPE CABLE WITH CABLE SCREEN EARTHED BACK THROUGH CBCT WINDOW.",
            "9. AUXILIARY TRANSFORMER FEEDER (=J110) EQUIPPED WITH 400A LOAD-BREAK FUSE-SWITCH (-Q0) & 25A HRC STRIKER-PIN FUSE (-F1).",
            "10. ALL NUMERICAL IED RELAYS COMMUNICATE VIA IEC 61850 STATION BUS (PRP) TO SUBSTATION AUTOMATION SYSTEM (SAS).",
        ],
        "revisions": [
            ("0", "Issued for Review", "EE", "28-12-26", "CHK", "28-12-26", "EOR", "28-12-26"),
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="MV Switchgear SLD Generator Machine (20 kV / 33 kV)")
    parser.add_argument("--demo", action="store_true", help="Generate default 10-cubicle 20 kV 2500A 25kA/3s demo SLD")
    parser.add_argument("--spec", type=str, help="Path to custom JSON specification file")
    parser.add_argument("--out-dir", type=str, default=str(HERE), help="Output directory for DXF and PDF")
    parser.add_argument("--name", type=str, default="MV_20kV_Switchgear_SLD_Rev0", help="Base filename without extension")
    args = parser.parse_args()

    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    elif args.demo or not args.spec:
        spec = get_demo_spec()

    out_dir = Path(args.out_dir)
    out_dxf = out_dir / f"{args.name}.dxf"
    out_pdf = out_dir / f"{args.name}.pdf"

    result = generate_mv_sld(spec, out_dxf, out_pdf)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
