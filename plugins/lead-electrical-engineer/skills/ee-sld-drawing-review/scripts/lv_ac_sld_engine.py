#!/usr/bin/env python3
"""
LV Switchgear / 400-230V AC Distribution Board & UPS Single-Line Diagram (SLD) Engine.

Pure-Python AutoCAD DXF (AC1015 / R2000, ISO A3 Landscape 420 x 297 mm) -> Direct Vector PDF
publisher built on top of `sld_dxf_engine.py` and the normalized `lv_ac_sld_blocks.json` library.

Drafting Standards Enforced:
  - ISO A3 Landscape (420.0 x 297.0 mm), native Y-up CAD coordinates.
  - Exact AutoCAD lineweights:
      0.00 mm (lw = 0)  : All general lines, conductors, equipment symbols, dashed frames, tables
      0.15 mm (lw = 15) : Main 400/230V AC Busbars & Bus Coupler main trunk
      0.25 mm (lw = 25) : Outer sheet frame & outer title block border
  - 100% Arial Regular (no_bold=True everywhere — zero bold fonts embedded in PDF).
  - Pure white flat tables (#FFFFFF, zero colored fills/shading).
  - Zero local file paths leaked on the drawing page.

CLI Usage:
  python lv_ac_sld_engine.py --demo
  python lv_ac_sld_engine.py --ups-demo
  python lv_ac_sld_engine.py --spec path/to/spec.json --out-dir path/to/out
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Import core EHV/HV DXF & PDF publishing engine cleanly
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

BLOCKS_JSON_PATH = next((p for p in (HERE.parent / "resources" / "lv_ac_sld_blocks.json", HERE / "lv_ac_sld_blocks.json") if p.exists()), HERE.parent / "resources" / "lv_ac_sld_blocks.json")


# ---------------------------------------------------------------------------
# Block Library Loader
# ---------------------------------------------------------------------------
def load_lv_ac_block_defs(blocks_path: Path = BLOCKS_JSON_PATH) -> Dict[str, Any]:
    return json.loads(blocks_path.read_text(encoding="utf-8"))


def register_lv_ac_blocks(doc: DXFDocument, blocks_path: Path = BLOCKS_JSON_PATH) -> List[str]:
    """Register all normalized LV AC & UPS vector blocks from lv_ac_sld_blocks.json into DXFDocument."""
    data = load_lv_ac_block_defs(blocks_path)
    registered: List[str] = []
    for bname, bdef in data["blocks"].items():
        for e in bdef["entities"]:
            t = e["type"]
            lt = str(e.get("ltype", "CONTINUOUS")).upper()
            ltype = "DASHED" if "DASH" in lt else "CONTINUOUS"
            ent_lw = int(e.get("lw", LW_HAIRLINE))
            if t == "LINE":
                doc.add_line(
                    e["x1"], e["y1"], e["x2"], e["y2"],
                    layer="EQUIPMENT", lw=ent_lw, ltype=ltype, block=bname,
                )
            elif t == "CIRCLE":
                doc.add_circle(
                    e["cx"], e["cy"], e["r"],
                    layer="EQUIPMENT", lw=ent_lw, block=bname,
                )
            elif t == "DOT":
                doc.add_dot(e["cx"], e["cy"], r=e["r"], layer="EQUIPMENT", block=bname)
            elif t == "LWPOLYLINE":
                pts = [(p[0], p[1]) for p in e["pts"]]
                doc.add_polyline(
                    pts, closed=bool(e.get("closed", False)),
                    layer="EQUIPMENT", lw=ent_lw, ltype=ltype, block=bname,
                )
            elif t == "SOLID":
                pts = [(p[0], p[1]) for p in e["pts"]]
                doc.add_solid_tri(pts[0], pts[1], pts[2], layer="EQUIPMENT", block=bname)
            elif t == "TEXT":
                doc.add_text(
                    e["x"], e["y"], e["text"],
                    height_mm=e["height"],
                    bold=False,
                    halign=e.get("halign", "center"),
                    valign=e.get("valign", "middle"),
                    rotation=e.get("rotation", 0.0),
                    layer="TEXT",
                    block=bname,
                )
        registered.append(bname)
    return registered


# ---------------------------------------------------------------------------
# Text Wrapping & Primitive Helpers
# ---------------------------------------------------------------------------
def wrap_text_lines(
    doc: DXFDocument,
    text: str,
    max_width_mm: float,
    height_mm: float,
    max_lines: int = 6,
) -> List[str]:
    """Word-wrap label text accurately using Arial Regular font metrics."""
    out: List[str] = []
    for para in str(text).split("\n"):
        words = para.strip().split()
        if not words:
            continue
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if doc.text_width_mm(cand, height_mm, bold=False) <= max_width_mm:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = w
        if cur:
            out.append(cur)
    return out[:max_lines]


def draw_dashed_box(
    doc: DXFDocument,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    title: str = "",
    title_above: bool = False,
    title_h: float = 2.25,
) -> None:
    """Draw a dashed equipment/board enclosure box at 0.00 mm lineweight."""
    doc.add_rect(x0, y0, x1, y1, layer="PRIMARY", lw=LW_HAIRLINE, ltype="DASHED")
    if title:
        if title_above:
            doc.add_text(x0 + 0.5, y1 + 2.0, title, height_mm=title_h, halign="left", valign="middle")
        else:
            doc.add_text(x0 + 2.2, y1 - 2.6, title, height_mm=title_h, halign="left", valign="middle")


def draw_cable_callout(doc: DXFDocument, x: float, y: float, cable_text: str, scale: float = 0.85) -> None:
    """Draw oval cable ring centered on vertical trunk with right-side cable specification."""
    doc.add_insert("LV_CABLE_RING", x, y, sx=scale, sy=scale)
    if cable_text:
        doc.add_text(x + 3.4 * scale + 0.6, y, cable_text, height_mm=1.50, halign="left", valign="middle")


def draw_status_lamp_row(
    doc: DXFDocument,
    x_right: float,
    y_lamp: float,
    tag: str,
    include_lor: bool = True,
    step_mm: float = 7.4,
) -> None:
    """Draw horizontal row of breaker status pilot lamps (CLOSE / OPEN / TRIP) + optional L-O-R."""
    items: List[Tuple[str, str, str]] = [
        ("LV_STATUS_LAMP", tag, "CLOSE"),
        ("LV_STATUS_LAMP", tag, "OPEN"),
        ("LV_STATUS_LAMP", tag, "TRIP"),
    ]
    if include_lor:
        items.append(("LV_SELECTOR_LOR", "L-O-R", ""))

    n = len(items)
    x_first = x_right - (n - 1) * step_mm
    for i, (blk, l1, l2) in enumerate(items):
        xi = x_first + i * step_mm
        doc.add_insert(blk, xi, y_lamp, sx=0.88, sy=0.88)
        doc.add_text(xi, y_lamp - 2.1, l1, height_mm=1.18, halign="center", valign="middle")
        if l2:
            doc.add_text(xi, y_lamp - 3.65, l2, height_mm=1.18, halign="center", valign="middle")


# ---------------------------------------------------------------------------
# Power Source Drawers (SST Transformer & Standby Diesel Generator Building)
# ---------------------------------------------------------------------------
def draw_aux_transformer(
    doc: DXFDocument,
    x: float,
    y_top: float,
    y_enclosure_top: float,
    spec: Dict[str, Any],
    scale: float = 0.90,
) -> None:
    """Draw Auxiliary Transformer (SST-1/SST-2) above board boundary with cable callout & entry arrow."""
    doc.add_insert("LV_AUX_TRAFO", x, y_top, sx=scale, sy=scale)
    y_trafo_bot = y_top - 15.40 * scale

    # Vertical feeder cable from transformer LV stem to enclosure top boundary
    doc.add_line(x, y_trafo_bot, x, y_enclosure_top, layer="PRIMARY", lw=LW_HAIRLINE)

    # Right-side transformer nameplate text
    tx = x + 4.0 * scale + 2.2
    y_mid = y_top - 7.0 * scale
    lines = spec.get("lines") or [
        "AUX. TRANSFORMER",
        f"{spec.get('name', 'SST-1')}; {spec.get('rating', '400kVA')}",
        spec.get("voltage", "20kV/400VAC"),
        spec.get("vector_group", "Dyn5"),
    ]
    step_y = 2.25
    y0 = y_mid + (len(lines) - 1) * step_y / 2.0
    for idx, ln in enumerate(lines):
        doc.add_text(tx, y0 - idx * step_y, ln, height_mm=1.60, halign="left", valign="middle")

    # Cable ring + callout midpoint between transformer bottom and enclosure top
    y_cable = (y_trafo_bot + y_enclosure_top) / 2.0 + 0.6
    draw_cable_callout(doc, x, y_cable, spec.get("cable", "4x2x(NYY 1x150mm2)"), scale=0.82)

    # Upward entry chevron arrow flush below enclosure top line
    doc.add_insert("LV_CABLE_ARROW_UP", x, y_enclosure_top, sx=0.82, sy=0.82)


def draw_genset_building(
    doc: DXFDocument,
    x: float,
    y_enclosure_top: float,
    spec: Dict[str, Any],
) -> None:
    """Draw DIESEL GENERATOR BUILDING enclosure with (G), metering pack, -QA1 MCCB & cable entry."""
    bx0 = x - 34.0
    bx1 = x + 84.0
    by0 = y_enclosure_top + 6.2
    by1 = 284.5
    draw_dashed_box(doc, bx0, by0, bx1, by1, title=spec.get("building_title", "DIESEL GENERATOR BUILDING"), title_above=True, title_h=2.0)

    # Generator circle (G)
    s_g = 0.86
    y_g = by1 - 6.0
    doc.add_insert("LV_GENSET", x, y_g, sx=s_g, sy=s_g)
    y_g_bot = y_g - 4.80 * s_g

    # Generator rating label on right
    gx_lbl = x + 4.80 * s_g + 2.5
    doc.add_text(gx_lbl, y_g + 2.1, spec.get("title", "STANDBY DIESEL GENERATOR"), height_mm=1.75, halign="left", valign="middle")
    doc.add_text(gx_lbl, y_g - 0.2, spec.get("rating", "400V, 315kW, 50Hz"), height_mm=1.60, halign="left", valign="middle")

    # Trunk from (G) down to generator breaker -QA1
    y_vt = y_g_bot - 4.8
    y_ct = y_vt - 5.2
    y_qa1 = y_ct - 2.5
    s_brk = 0.80
    y_qa1_bot = y_qa1 - 10.40 * s_brk

    doc.add_line(x, y_g_bot, x, y_qa1, layer="PRIMARY", lw=LW_HAIRLINE)

    # Compact Voltage Metering Tap (2A 3P fuse, -H01 lamp, VSS, V 0-500V)
    doc.add_dot(x, y_vt, r=0.35, layer="EQUIPMENT")
    doc.add_insert("LV_FUSE_SWITCH", x + 1.0, y_vt, sx=0.72, sy=0.72)
    doc.add_line(x, y_vt, x + 1.0, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_text(x + 3.8, y_vt + 1.85, spec.get("fuse_rating", "2A, 3P"), height_mm=1.15, halign="center", valign="middle")
    x_node = x + 9.4
    doc.add_line(x + 1.0 + 6.4 * 0.72, y_vt, x_node, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_dot(x_node, y_vt, r=0.35, layer="EQUIPMENT")

    # Lamp -H01 above node
    y_lamp = y_vt + 2.9
    doc.add_line(x_node, y_vt, x_node, y_lamp - 0.90, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_insert("LV_IND_LAMP", x_node, y_lamp, sx=0.72, sy=0.72)
    doc.add_text(x_node, y_lamp + 1.65, spec.get("lamp_tag", "-H01"), height_mm=1.08, halign="center", valign="middle")

    # VSS + Voltmeter on right
    x_vss = x_node + 4.4
    x_vm = x_vss + 5.6
    doc.add_line(x_node, y_vt, x_vss - 0.85, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_insert("LV_SELECTOR_VSS", x_vss, y_vt, sx=0.72, sy=0.72)
    doc.add_text(x_vss, y_vt + 1.75, "VSS", height_mm=1.08, halign="center", valign="middle")
    doc.add_line(x_vss + 0.85, y_vt, x_vm - 1.25, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_insert("LV_VOLTMETER", x_vm, y_vt, sx=0.72, sy=0.72)
    doc.add_text(x_vm + 1.85, y_vt, "0-500V", height_mm=1.15, halign="left", valign="middle")

    # CT + Wh + Ammeter row
    doc.add_insert("LV_CT_1C", x, y_ct, sx=0.78, sy=0.78)
    doc.add_text(x - 1.8, y_ct, spec.get("ct_ratio", "600/5A"), height_mm=1.18, halign="right", valign="middle")
    # Voltage drop from x_node down to Wh top
    doc.add_insert("LV_KWH_METER", x_node, y_ct, sx=0.72, sy=0.72)
    doc.add_line(x_node, y_vt, x_node, y_ct + 3.20 * 0.72, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_line(x + 1.45 * 0.78, y_ct, x_node - 2.40 * 0.72, y_ct, layer="PRIMARY", lw=LW_HAIRLINE)
    x_am = x_vm
    doc.add_line(x_node + 2.40 * 0.72, y_ct, x_am - 1.70 * 0.72, y_ct, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_insert("LV_AMMETER", x_am, y_ct, sx=0.72, sy=0.72)
    doc.add_text(x_am + 1.35, y_ct + 1.05, "3", height_mm=0.85, halign="left", valign="middle")
    doc.add_text(x_am + 1.85, y_ct, spec.get("ammeter_scale", "0-600A"), height_mm=1.15, halign="left", valign="middle")

    # Generator MCCB -QA1
    doc.add_insert("LV_MCCB_MOTORIZED", x, y_qa1, sx=s_brk, sy=s_brk)
    doc.add_text(x - 5.2, y_qa1 - 4.5, spec.get("breaker_tag", "-QA1"), height_mm=1.55, halign="right", valign="middle")
    doc.add_text(x - 5.2, y_qa1 - 6.6, spec.get("breaker_rating", "630A; 4P"), height_mm=1.45, halign="right", valign="middle")

    # Cable down from -QA1 through building wall to Board#1 top boundary
    doc.add_line(x, y_qa1_bot, x, y_enclosure_top, layer="PRIMARY", lw=LW_HAIRLINE)
    draw_cable_callout(doc, x, y_enclosure_top + 3.1, spec.get("cable", "4x2x(NYY 1x150mm2)"), scale=0.80)
    doc.add_insert("LV_CABLE_ARROW_UP", x, y_enclosure_top, sx=0.82, sy=0.82)


# ---------------------------------------------------------------------------
# Incomer Pack Drawer (-Q01 / -Q02 / -Q04)
# ---------------------------------------------------------------------------
def draw_incomer_pack(
    doc: DXFDocument,
    x: float,
    y_top: float,
    y_bus: float,
    spec: Dict[str, Any],
) -> Dict[str, Tuple[float, float]]:
    """
    Draw complete LV AC Incomer pack inside board enclosure:
      - SPD branch on left (-SPD1 / -SPD2 / -SPD3)
      - Voltage tap on right (-F11 fuse-switch, -H01 lamp, VSS, -P21 Voltmeter)
      - Motorized MCCB (-Q01 / -Q02 / -Q04) or Withdrawable ACB
      - Single-core CT (-T5.1 / -T5.2) + Ammeter (-P11 / -P12 / -P13) + optional kWh meter (P401/P402 -> to SAS)
      - Status pilot lamp row (CLOSE / OPEN / TRIP + optional L-O-R)
    Returns anchor dict {'motor_left': (mx, my), 'motor_right': (mxr, my)}.
    """
    span = y_top - y_bus
    y_spd = y_top - 6.5
    y_vt = y_top - 11.2
    y_brk = y_top - 16.5
    s_brk = 0.94
    brk_blk = "LV_ACB_WITHDRAWABLE" if spec.get("breaker_type", "MCCB").upper() == "ACB" else "LV_MCCB_MOTORIZED"
    brk_h = (14.00 if brk_blk == "LV_ACB_WITHDRAWABLE" else 10.40) * s_brk
    y_brk_bot = y_brk - brk_h
    y_ct = y_brk_bot - 4.0

    # Primary vertical conductor from top boundary -> breaker top, and breaker bottom -> busbar
    doc.add_line(x, y_top, x, y_brk, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_line(x, y_brk_bot, x, y_bus, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_dot(x, y_bus, r=0.45, layer="EQUIPMENT")

    # 1. Left Surge Protection Device (-SPD) branch
    if spec.get("spd_tag"):
        x_spd = x - 17.5
        doc.add_dot(x, y_spd, r=0.38, layer="EQUIPMENT")
        doc.add_line(x, y_spd, x_spd, y_spd, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_insert("LV_SPD", x_spd, y_spd, sx=0.86, sy=0.86)
        doc.add_text(x_spd - 2.0, y_spd - 4.4, spec["spd_tag"], height_mm=1.35, halign="right", valign="middle")
        doc.add_text(x_spd - 2.0, y_spd - 6.2, spec.get("spd_rating", "20kA"), height_mm=1.28, halign="right", valign="middle")

    # 2. Right Voltage Metering Branch (-F11, -H01, VSS, -P21)
    x_vnode = x + 19.5
    if spec.get("fuse_tag"):
        doc.add_dot(x, y_vt, r=0.38, layer="EQUIPMENT")
        s_fs = 0.88
        doc.add_insert("LV_FUSE_SWITCH", x + 2.0, y_vt, sx=s_fs, sy=s_fs)
        doc.add_line(x, y_vt, x + 2.0, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_text(x + 2.0 + 3.2 * s_fs, y_vt + 2.25, spec["fuse_tag"], height_mm=1.35, halign="center", valign="middle")
        doc.add_text(x + 2.0 + 3.2 * s_fs, y_vt - 1.70, spec.get("fuse_rating", "2A"), height_mm=1.25, halign="center", valign="middle")
        doc.add_line(x + 2.0 + 6.4 * s_fs, y_vt, x_vnode, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_dot(x_vnode, y_vt, r=0.38, layer="EQUIPMENT")

        # Indicator lamp (-H01/-H02/-H03) above voltage tap node
        y_hlamp = y_vt + 4.4
        doc.add_line(x_vnode, y_vt, x_vnode, y_hlamp - 1.25 * 0.88, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_insert("LV_IND_LAMP", x_vnode, y_hlamp, sx=0.88, sy=0.88)
        doc.add_text(x_vnode, y_hlamp + 2.2, spec.get("lamp_tag", "-H01"), height_mm=1.30, halign="center", valign="middle")

        # VSS + Voltmeter (-P21/-P22/-P23)
        x_vss = x_vnode + 6.8
        x_vm = x_vss + 8.5
        doc.add_line(x_vnode, y_vt, x_vss - 1.15 * 0.88, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_insert("LV_SELECTOR_VSS", x_vss, y_vt, sx=0.88, sy=0.88)
        doc.add_text(x_vss, y_vt + 2.15, "VSS", height_mm=1.28, halign="center", valign="middle")
        doc.add_line(x_vss + 1.15 * 0.88, y_vt, x_vm - 1.70 * 0.88, y_vt, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_insert("LV_VOLTMETER", x_vm, y_vt, sx=0.88, sy=0.88)
        doc.add_text(x_vm, y_vt + 2.60, spec.get("vm_tag", "-P21"), height_mm=1.32, halign="center", valign="middle")
        doc.add_text(x_vm + 2.2, y_vt, spec.get("vm_scale", "0-500V"), height_mm=1.28, halign="left", valign="middle")

    # 3. Main Motorized Incomer MCCB / ACB
    doc.add_insert(brk_blk, x, y_brk, sx=s_brk, sy=s_brk)
    doc.add_text(x - 6.0, y_brk - 6.0, spec["tag"], height_mm=1.65, halign="right", valign="middle")
    doc.add_text(x - 6.0, y_brk - 8.2, spec.get("rating", "630A; 4P"), height_mm=1.52, halign="right", valign="middle")

    # 4. Current Metering Row (-T5.1 CT -> -P11 Ammeter -> optional Wh kWh meter -> to SAS)
    if spec.get("ct_tag"):
        s_m = 0.88
        doc.add_insert("LV_CT_1C", x, y_ct, sx=s_m, sy=s_m)
        doc.add_text(x - 2.4, y_ct + 1.0, spec["ct_tag"], height_mm=1.35, halign="right", valign="middle")
        doc.add_text(x - 2.4, y_ct - 0.9, spec.get("ct_ratio", "600/5A"), height_mm=1.28, halign="right", valign="middle")

        x_am = x + 9.2
        doc.add_line(x + 1.45 * s_m, y_ct, x_am - 1.70 * s_m, y_ct, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_insert("LV_AMMETER", x_am, y_ct, sx=s_m, sy=s_m)
        doc.add_text(x_am + 1.60, y_ct + 1.25, "3", height_mm=0.95, halign="left", valign="middle")
        doc.add_text(x_am, y_ct + 2.55, spec.get("am_tag", "-P11"), height_mm=1.32, halign="center", valign="middle")
        doc.add_text(x_am, y_ct - 2.65, spec.get("am_scale", "0-600A"), height_mm=1.24, halign="center", valign="middle")

        if spec.get("kwh_tag"):
            x_wh = x_vnode
            doc.add_line(x_am + 1.70 * s_m, y_ct, x_wh - 2.40 * s_m, y_ct, layer="PRIMARY", lw=LW_HAIRLINE)
            doc.add_insert("LV_KWH_METER", x_wh, y_ct, sx=s_m, sy=s_m)
            # Voltage drop from x_vnode down to Wh meter top anchor
            doc.add_line(x_wh, y_vt, x_wh, y_ct + 3.20 * s_m, layer="PRIMARY", lw=LW_HAIRLINE)
            doc.add_text(x_wh, y_ct - 3.95, spec["kwh_tag"], height_mm=1.25, halign="center", valign="middle")
            # Lead to SAS
            doc.add_line(x_wh + 2.40 * s_m, y_ct, x_wh + 7.2, y_ct, layer="PRIMARY", lw=LW_HAIRLINE)
            doc.add_text(x_wh + 7.8, y_ct, "to SAS", height_mm=1.30, halign="left", valign="middle")

    # 5. Breaker Status Pilot Lamps (CLOSE / OPEN / TRIP + optional L-O-R)
    y_lamps = y_bus + 5.6
    draw_status_lamp_row(
        doc,
        x_right=x - 10.5,
        y_lamp=y_lamps,
        tag=spec["tag"],
        include_lor=bool(spec.get("has_lor", True)),
        step_mm=7.4,
    )

    y_m = y_brk - (4.85 if brk_blk == "LV_ACB_WITHDRAWABLE" else 2.85) * s_brk
    x_m_left = x - (6.80 if brk_blk == "LV_ACB_WITHDRAWABLE" else 4.80) * s_brk
    x_m_right = x - 2.40 * s_brk
    return {
        "motor_left": (x_m_left, y_m),
        "motor_center": (x - 3.60 * s_brk, y_m),
        "motor_right": (x_m_right, y_m),
        "trunk_x": (x, y_m),
    }


# ---------------------------------------------------------------------------
# Bus Coupler (-Q03) Drawer
# ---------------------------------------------------------------------------
def draw_bus_coupler(
    doc: DXFDocument,
    x_coupler: float,
    y_bus1: float,
    y_bus2: float,
    spec: Dict[str, Any],
) -> Tuple[float, float]:
    """
    Draw vertical busbar drop from Board#1 Busbar -> Motorized Bus Coupler (-Q03) -> Board#2 Busbar.
    Returns exact (x, y) interlock anchor on the right side of -Q03 (M) motor drive.
    """
    s_brk = 0.94
    y_brk = (y_bus1 + y_bus2) / 2.0 + 4.5
    y_brk_bot = y_brk - 10.40 * s_brk

    # Vertical main busbar trunk (0.15 mm LW_BUSBAR!) connecting Board#1 busbar to Board#2 busbar
    doc.add_line(x_coupler, y_bus1, x_coupler, y_brk, layer="BUSBAR", lw=LW_BUSBAR)
    doc.add_line(x_coupler, y_brk_bot, x_coupler, y_bus2, layer="BUSBAR", lw=LW_BUSBAR)

    # Motorized Bus Coupler MCCB with (M) on RIGHT
    doc.add_insert("LV_MCCB_MOTORIZED_R", x_coupler, y_brk, sx=s_brk, sy=s_brk)

    # Labels on right side below (M)
    tx = x_coupler + 2.4
    doc.add_text(tx, y_brk - 5.2, spec.get("tag", "-Q03"), height_mm=1.65, halign="left", valign="middle")
    doc.add_text(tx, y_brk - 7.3, spec.get("type_label", "MCCB 4P"), height_mm=1.50, halign="left", valign="middle")
    doc.add_text(tx, y_brk - 9.4, spec.get("rating", "630A"), height_mm=1.50, halign="left", valign="middle")

    # BUSBAR callout ring below -Q03
    y_ring = y_brk_bot - 4.2
    doc.add_insert("LV_CABLE_RING", x_coupler, y_ring, sx=0.82, sy=0.82)
    doc.add_text(x_coupler + 3.4, y_ring, spec.get("busbar_label", "BUSBAR"), height_mm=1.45, halign="left", valign="middle")

    # Status pilot lamps (-Q03 CLOSE / OPEN / TRIP) on left of coupler
    draw_status_lamp_row(
        doc,
        x_right=x_coupler - 8.0,
        y_lamp=y_brk - 8.2,
        tag=spec.get("tag", "-Q03"),
        include_lor=False,
        step_mm=7.4,
    )

    return (x_coupler + 4.80 * s_brk, y_brk - 2.85 * s_brk)


# ---------------------------------------------------------------------------
# Outgoing Feeders Drawer (Siemens Energy Reference Standard: Cable Spec +
# Dual Aux Rails + MCB/NC 21-22 Contact + Terminal Circle -X1.x (L1,N))
# ---------------------------------------------------------------------------
def _default_lv_ac_cable(poles: str, rating: str) -> Tuple[str, str, str, str]:
    """Return (cable_l1, cable_l2, cable_l3, phase_tag) matching rating & poles."""
    p = poles.upper().strip()
    try:
        amps = int("".join(ch for ch in rating if ch.isdigit()) or "16")
    except ValueError:
        amps = 16
    if amps <= 10:
        sz = "2.5mm2"
    elif amps <= 20:
        sz = "4mm2"
    elif amps <= 32:
        sz = "6mm2"
    elif amps <= 63:
        sz = "16mm2"
    elif amps <= 125:
        sz = "35mm2"
    else:
        sz = "120mm2"

    if "4P" in p:
        return ("1Rx4(L1,L2,L3,N)", f"1Cx{sz}", "PVC Insulation", "(L1,L2,L3,N)")
    if "3P" in p:
        return ("1Rx3(L1,L2,L3)", f"1Cx{sz}", "PVC Insulation", "(L1,L2,L3)")
    return ("1Rx2(L1,N)", f"1Cx{sz}", "PVC Insulation", "(L1,N)")


def _draw_cable_tick_and_spec(
    doc: DXFDocument,
    x: float,
    y_mid: float,
    l1: str,
    l2: str,
    l3: str,
    h_mm: float = 0.78,
    step_mm: float = 1.15,
) -> None:
    """Draw the crisp horizontal/diagonal conductor tick + 3-line cable spec on right."""
    doc.add_line(x - 0.55, y_mid, x + 0.55, y_mid, layer="PRIMARY", lw=LW_HAIRLINE)
    doc.add_line(x - 0.30, y_mid - 0.30, x + 0.30, y_mid + 0.30, layer="PRIMARY", lw=LW_HAIRLINE)
    tx = x + 0.90
    doc.add_text(tx, y_mid + step_mm, l1, height_mm=h_mm, halign="left", valign="middle")
    doc.add_text(tx, y_mid, l2, height_mm=h_mm, halign="left", valign="middle")
    doc.add_text(tx, y_mid - step_mm, l3, height_mm=h_mm, halign="left", valign="middle")


def draw_outgoing_feeders(
    doc: DXFDocument,
    x_start: float,
    x_end: float,
    y_bus: float,
    feeders: Sequence[Dict[str, Any]],
    max_per_row: int = 18,
) -> float:
    """
    Draw evenly spaced Siemens Energy standard outgoing DB feeders below a busbar:
      - Busbar tap dot + upper internal cable tick & 3-line cable spec
      - Continuous top & bottom horizontal auxiliary signaling rails across the row
      - MCB + mechanically linked NC auxiliary contact (21-22) with left-side 4-line spec
        (Tag / Rating / AT-2P or AT-4P / 15kA)
      - Lower cable tick & 3-line cable spec
      - Outgoing terminal circle (-X1.x  O  (L1,N)) + centered load description below
    Returns lowest Y coordinate used by feeder labels.
    """
    if not feeders:
        return y_bus - 10.0

    row1 = list(feeders[:max_per_row])
    row2 = list(feeders[max_per_row:])

    def _draw_row(row_items: List[Dict[str, Any]], rx0: float, rx1: float, y_row_bus: float) -> float:
        n = len(row_items)
        pitch = (rx1 - rx0) / max(1, n - 1) if n > 1 else 18.0
        max_lbl_w = max(8.5, (pitch - 4.2) if n > 1 else 18.0)

        # Compact vertical stack fitting cleanly inside 35 mm below busbar
        y_aux_top = y_row_bus - 6.8
        s_mcb = 0.92
        y_aux_bot = y_aux_top - 8.0 * s_mcb     # y_row_bus - 14.16
        y_term = y_aux_bot - 7.8                # y_row_bus - 21.96
        term_r = 0.68
        lowest_y = y_term - term_r

        # Continuous top & bottom horizontal auxiliary signaling rails across all feeders
        rail_l = rx0 - 5.2
        rail_r = (rx0 + (n - 1) * pitch if n > 1 else rx0) + 5.6
        doc.add_line(rail_l, y_aux_top, rail_r, y_aux_top, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_line(rail_l, y_aux_bot, rail_r, y_aux_bot, layer="PRIMARY", lw=LW_HAIRLINE)

        # Adaptive font sizing so adjacent feeders NEVER collide
        cable_h = 0.72 if pitch < 17.0 else 0.78
        cable_step = 1.08 if pitch < 17.0 else 1.14
        spec_h = 0.88 if pitch < 17.0 else 0.94
        spec_step = 1.32
        x_spec_off = 5.0 if pitch < 17.0 else 5.4

        for idx, f in enumerate(row_items):
            xf = rx0 + idx * pitch
            tag = f["tag"]
            poles = f.get("poles", "4P")
            rating = f.get("rating", "32A")
            ka_str = f.get("ka", "15kA")
            at_str = f.get("trip_type", f"AT-{poles}")

            c_l1, c_l2, c_l3, phase_tag = _default_lv_ac_cable(poles, rating)
            c_l1 = f.get("cable_line1", c_l1)
            c_l2 = f.get("cable_line2", c_l2)
            c_l3 = f.get("cable_line3", c_l3)
            phase_tag = f.get("phase_tag", phase_tag)

            # Derive terminal tag (-X1.5 from Q1.5)
            term_tag = f.get("terminal")
            if not term_tag:
                suffix = tag.lstrip("-Q").lstrip("Q")
                term_tag = f"-X{suffix}"

            # 1. Busbar tap dot + upper vertical wire to top aux rail + cable tick & spec
            doc.add_dot(xf, y_row_bus, r=0.38, layer="EQUIPMENT")
            doc.add_line(xf, y_row_bus, xf, y_aux_top, layer="PRIMARY", lw=LW_HAIRLINE)
            _draw_cable_tick_and_spec(
                doc, xf, (y_row_bus + y_aux_top) / 2.0,
                c_l1, c_l2, c_l3, h_mm=cable_h, step_mm=cable_step,
            )

            # 2. MCB + NC Aux Contact (21/22) block between top & bottom aux rails
            f_blk = f.get("symbol", "LV_MCB_AUX")
            doc.add_insert(f_blk, xf, y_aux_top, sx=s_mcb, sy=s_mcb)

            # Left-side 4-line breaker spec (Q1.5 / 4A / AT-2P / 15kA) left-aligned
            y_sp0 = y_aux_top - 1.70
            sx_l = xf - x_spec_off
            doc.add_text(sx_l, y_sp0, tag, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - spec_step, rating, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - 2 * spec_step, at_str, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - 3 * spec_step, ka_str, height_mm=spec_h, halign="left", valign="middle")

            # 3. Lower vertical wire from bottom aux rail to terminal circle top + cable tick & spec
            doc.add_line(xf, y_aux_bot, xf, y_term + term_r, layer="PRIMARY", lw=LW_HAIRLINE)
            _draw_cable_tick_and_spec(
                doc, xf, (y_aux_bot + y_term + term_r) / 2.0,
                c_l1, c_l2, c_l3, h_mm=cable_h, step_mm=cable_step,
            )

            # 4. Outgoing Terminal Circle (-X1.x  O  (L1,N))
            doc.add_circle(xf, y_term, term_r, layer="EQUIPMENT")
            doc.add_text(xf - term_r - 0.50, y_term, term_tag, height_mm=0.82, halign="right", valign="middle")
            doc.add_text(xf + term_r + 0.45, y_term, phase_tag, height_mm=0.74, halign="left", valign="middle")

            # 5. Centered multi-line load description cleanly below terminal circle
            desc_h = 0.96
            desc_lines = wrap_text_lines(doc, f.get("desc", "SPARE"), max_lbl_w, desc_h, max_lines=5)
            y_d0 = y_term - 2.15
            step_d = 1.42
            for li, dl in enumerate(desc_lines):
                yl = y_d0 - li * step_d
                doc.add_text(xf, yl, dl, height_mm=desc_h, halign="center", valign="middle")
                lowest_y = min(lowest_y, yl - 0.9)
        return lowest_y

    y_low = _draw_row(row1, x_start, x_end, y_bus)

    if row2:
        y_sub_bus = y_low - 3.8
        sub_x0 = x_start + (x_end - x_start) * 0.45
        sub_x1 = x_end
        doc.add_line(x_end, y_bus, x_end, y_sub_bus, layer="PRIMARY", lw=LW_HAIRLINE)
        doc.add_line(sub_x0, y_sub_bus, sub_x1, y_sub_bus, layer="PRIMARY", lw=LW_HAIRLINE)
        y_low = _draw_row(row2, sub_x0 + 4.0, sub_x1 - 2.0, y_sub_bus)

    return y_low


# ---------------------------------------------------------------------------
# Bottom Legends, Interlock Logic Tables & Supply Voltage Notes
# ---------------------------------------------------------------------------
def draw_bottom_legends_and_tables(
    doc: DXFDocument,
    x_left: float,
    y_top: float,
    spec: Dict[str, Any],
) -> None:
    """
    Draw the authentic Siemens Energy bottom strip:
      - Left: Compact flat white LEGENDS table with LIVE inserted CAD symbols
      - Center-Left: Note 1 + TABLE-1 BREAKER INCOMING TRAFO OPERATION + TABLE-2 BREAKER INCOMING GENSET OPERATION
      - Center-Right: Note 2 (SAS) + Note 3 + SUPPLY VOLTAGE + CABLE COLOR CODE (tight vertical spacing)
    """
    # --- 1. COMPACT LEGENDS TABLE (zero excessive column width!) ---
    col_sym_w = 15.0
    col_txt_w = 27.5
    tw = col_sym_w + col_txt_w      # 42.5 mm (tight fit to longest label!)
    hdr_h = 5.0
    row_h = 4.9

    legend_rows: List[Tuple[str, float, float, float, str]] = [
        # (block_name, scale, dx, dy, label)
        ("LV_MCCB_MOTORIZED", 0.36, 0.9, 1.87, "MCCB WITH MOTORIZE"),
        ("LV_MCB_AUX", 0.44, -0.5, 1.76, "MCB WITH AUX CONTACT"),
        ("LV_FUSE_SWITCH", 0.85, -2.7, -0.35, "FUSE"),
        ("LV_KWH_METER", 0.62, 0.0, 0.0, "kWh METER"),
        ("LV_AMMETER", 0.92, 0.0, 0.0, "AMPERE METER"),
        ("LV_VOLTMETER", 0.92, 0.0, 0.0, "VOLTMETER"),
        ("LV_IND_LAMP", 1.05, 0.0, 0.0, "INDICATOR LAMP"),
        ("LV_SELECTOR_VSS", 1.15, 0.0, 0.0, "VOLTAGE SELECTOR SWITCH"),
        ("LV_ELEC_INTERLOCK", 0.95, 0.0, 0.25, "ELECTRICAL INTERLOCKING"),
        ("LV_SPD_LEGEND", 0.86, -3.8, 0.0, "SURGE PROTECTION DEVICE"),
    ]

    # Header cell
    doc.add_rect(x_left, y_top - hdr_h, x_left + tw, y_top, layer="TABLES")
    doc.add_text(x_left + tw / 2.0, y_top - hdr_h / 2.0, "LEGENDS", height_mm=2.05, halign="center", valign="middle")

    y_cur = y_top - hdr_h
    for bname, sc, dx, dy, lbl in legend_rows:
        doc.add_rect(x_left, y_cur - row_h, x_left + tw, y_cur, layer="TABLES")
        doc.add_line(x_left + col_sym_w, y_cur, x_left + col_sym_w, y_cur - row_h, layer="TABLES")
        ym = y_cur - row_h / 2.0
        sym_cx = x_left + col_sym_w / 2.0
        if bname == "LV_MCB_AUX":
            # Add short horizontal top/bottom aux rail stubs in legend icon
            y_rt = ym + dy
            y_rb = y_rt - 8.0 * sc
            doc.add_line(sym_cx - 2.6, y_rt, sym_cx + 2.6, y_rt, layer="EQUIPMENT")
            doc.add_line(sym_cx - 2.6, y_rb, sym_cx + 2.6, y_rb, layer="EQUIPMENT")
        doc.add_insert(bname, sym_cx + dx, ym + dy, sx=sc, sy=sc)
        doc.add_text(x_left + col_sym_w + 1.6, ym, lbl, height_mm=1.35, halign="left", valign="middle")
        y_cur -= row_h

    # --- 2. LOGIC TABLES (TABLE-1 & TABLE-2) ---
    x_tab = x_left + tw + 10.0
    doc.add_text(
        x_tab, y_top - 1.5,
        "1. THE DETAILED LOGIC BREAKER OPERATION IS EXPLAINED AS TABLE-1 & TABLE-2",
        height_mm=1.45, halign="left", valign="middle",
    )

    # TABLE-1: BREAKER INCOMING TRAFO OPERATION
    y_t1_lbl = y_top - 5.4
    doc.add_text(x_tab, y_t1_lbl, "TABLE-1  BREAKER INCOMING TRAFO OPERATION", height_mm=1.45, halign="left", valign="middle")
    t1_rows = spec.get("table1_rows", [
        ["1", "1", "0"],
        ["1", "0", "1"],
        ["0", "1", "1"],
    ])
    y_t1_bot = doc.draw_flat_table(
        x0=x_tab,
        y_top=y_t1_lbl - 1.8,
        col_widths=[12.0, 12.0, 12.0],
        title=None,
        headers=["Q01", "Q02", "Q03"],
        rows=t1_rows,
        hdr_h=4.0,
        row_h=3.6,
        hdr_sz=1.42,
        cell_sz=1.38,
        col_aligns=["center", "center", "center"],
    )

    # TABLE-2: BREAKER INCOMING GENSET OPERATION
    y_t2_lbl = y_t1_bot - 3.6
    doc.add_text(x_tab, y_t2_lbl, "TABLE-2  BREAKER INCOMING GENSET OPERATION", height_mm=1.45, halign="left", valign="middle")
    t2_rows = spec.get("table2_rows", [
        ["1", "1", "0", "0"],
        ["0", "1", "1", "0"],
        ["1", "0", "1", "0"],
        ["0", "0", "1", "1"],
    ])
    doc.draw_flat_table(
        x0=x_tab,
        y_top=y_t2_lbl - 1.8,
        col_widths=[12.0, 12.0, 12.0, 12.0],
        title=None,
        headers=["Q01", "Q02", "Q03", "Q04"],
        rows=t2_rows,
        hdr_h=4.0,
        row_h=3.6,
        hdr_sz=1.42,
        cell_sz=1.38,
        col_aligns=["center", "center", "center", "center"],
    )

    # --- 3. SAS STATUS NOTES, SUPPLY VOLTAGE & CABLE COLOR CODE (compact vertical spacing!) ---
    x_notes = x_tab + 92.0
    doc.add_text(
        x_notes, y_top - 1.5,
        "2. THE STATUS OF INCOMER AND BUS COUPLER BREAKER (OPEN, CLOSE AND TRIPPED)",
        height_mm=1.45, halign="left", valign="middle",
    )
    doc.add_text(
        x_notes + 3.4, y_top - 3.9,
        "SHALL BE PROVIDED IN SUBSTATION AUTOMATION SYSTEM (SAS).",
        height_mm=1.45, halign="left", valign="middle",
    )
    doc.add_text(
        x_notes, y_top - 6.8,
        "3. BREAKER LOGIC CODE:  1 = CLOSED (ON),  0 = OPEN (OFF).",
        height_mm=1.45, halign="left", valign="middle",
    )

    # SUPPLY VOLTAGE block (decreased vertical whitespace!)
    y_sv = y_top - 11.2
    doc.add_text(x_notes, y_sv, "SUPPLY VOLTAGE :", height_mm=1.75, halign="left", valign="middle")
    doc.add_line(x_notes, y_sv - 1.3, x_notes + 31.0, y_sv - 1.3, layer="TABLES")

    sv_items = spec.get("supply_voltages", [
        ("PANEL SPACE HEATER", "230V AC"),
        ("MCCB MOTOR CHARGING", "230V AC"),
        ("CONTROL CIRCUIT", "110V DC"),
    ])
    for idx, (k, v) in enumerate(sv_items):
        yi = y_sv - 3.5 - idx * 2.85
        doc.add_text(x_notes + 2.0, yi, f"-  {k}", height_mm=1.45, halign="left", valign="middle")
        doc.add_text(x_notes + 50.0, yi, f":  {v}", height_mm=1.45, halign="left", valign="middle")

    # CABLE COLOR CODE block (decreased vertical whitespace!)
    y_cc = y_sv - 13.0
    doc.add_text(x_notes, y_cc, "CABLE COLOR CODE :", height_mm=1.65, halign="left", valign="middle")
    doc.add_line(x_notes, y_cc - 1.25, x_notes + 35.0, y_cc - 1.25, layer="TABLES")
    cc_items = spec.get("cable_colors", [
        ("POWER CIRCUIT (AC)", "L1: BROWN,  L2: BLACK,  L3: GREY,  N: BLUE"),
        ("CONTROL CIRCUIT (AC / DC)", "AC L: BROWN, N: BLUE  /  DC L+: BROWN, L-: GREY"),
        ("PROTECTIVE EARTH (PE)", "GREEN-YELLOW"),
    ])
    for idx, (k, v) in enumerate(cc_items):
        yi = y_cc - 3.4 - idx * 2.80
        doc.add_text(x_notes + 2.0, yi, f"-  {k}", height_mm=1.35, halign="left", valign="middle")
        doc.add_text(x_notes + 46.0, yi, f":  {v}", height_mm=1.35, halign="left", valign="middle")


# ---------------------------------------------------------------------------
# Main Dual-Board 400/230V ACDB SLD Builder
# ---------------------------------------------------------------------------
def build_acdb_sld(spec: Dict[str, Any], dxf_path: Path, pdf_path: Path) -> Dict[str, Any]:
    """Build complete Dual-Busbar 400/230V AC Distribution Board SLD (DXF + PDF)."""
    doc = DXFDocument(width_mm=A3_W_MM, height_mm=A3_H_MM, no_bold=True)
    registered = register_lv_ac_blocks(doc)

    # ISO A3 Landscape Frame + Right-Hand Title Block (no HV GIS sidebar legends)
    doc.draw_senoko_template_frame(
        meta=spec["meta"],
        ref_drawings=spec.get("ref_drawings", []),
        notes=spec.get("sidebar_notes", []),
        revisions=spec.get("revisions", []),
        include_sidebar_legends=False,
    )

    # Layout Coordinates (ISO A3 canvas x = 5.5..366.0 mm, y = 4.5..289.0 mm)
    x_enc0 = 11.5
    x_enc1 = 330.0
    x_coupler = 338.5

    y_b1_top = 243.5
    y_bus1 = 200.5
    y_b1_bot = 165.5

    y_b2_top = 143.5
    y_bus2 = 100.5
    y_b2_bot = 65.5

    x_q01 = 100.0
    x_q04 = 224.0
    x_q02 = 100.0

    # --- 1. TOP SOURCES: SST-1 & STANDBY DIESEL GENERATOR BUILDING ---
    draw_aux_transformer(doc, x_q01, y_top=279.0, y_enclosure_top=y_b1_top, spec=spec["sst1"], scale=0.88)
    draw_genset_building(doc, x_q04, y_enclosure_top=y_b1_top, spec=spec["genset"])

    # --- 2. BOARD #1 ENCLOSURE, INCOMERS (-Q01, -Q04), BUSBAR & OUTGOING FEEDERS ---
    draw_dashed_box(doc, x_enc0, y_b1_bot, x_enc1, y_b1_top, title=spec["board1"]["title"], title_above=False, title_h=2.25)

    # Main 400/230V Busbar #1 (0.15 mm LW_BUSBAR!) extending to Bus Coupler trunk
    doc.add_line(x_enc0 + 4.0, y_bus1, x_coupler, y_bus1, layer="BUSBAR", lw=LW_BUSBAR)
    doc.add_text(x_enc0 + 4.5, y_bus1 + 2.2, spec["board1"]["busbar_rating"], height_mm=1.60, halign="left", valign="middle")

    q01_anchors = draw_incomer_pack(doc, x_q01, y_b1_top, y_bus1, spec["board1"]["incomer_trafo"])
    q04_anchors = draw_incomer_pack(doc, x_q04, y_b1_top, y_bus1, spec["board1"]["incomer_genset"])

    draw_outgoing_feeders(
        doc,
        x_start=x_enc0 + 8.5,
        x_end=x_enc1 - 10.5,
        y_bus=y_bus1,
        feeders=spec["board1"]["feeders"],
        max_per_row=18,
    )

    # --- 3. SST-2 IN CORRIDOR BETWEEN BOARD #1 & BOARD #2 ---
    draw_aux_transformer(doc, x_q02, y_top=163.2, y_enclosure_top=y_b2_top, spec=spec["sst2"], scale=0.82)

    # --- 4. BOARD #2 ENCLOSURE, INCOMER (-Q02), BUSBAR & OUTGOING FEEDERS ---
    draw_dashed_box(doc, x_enc0, y_b2_bot, x_enc1, y_b2_top, title=spec["board2"]["title"], title_above=False, title_h=2.25)

    # Main 400/230V Busbar #2 (0.15 mm LW_BUSBAR!) extending to Bus Coupler trunk
    doc.add_line(x_enc0 + 4.0, y_bus2, x_coupler, y_bus2, layer="BUSBAR", lw=LW_BUSBAR)
    doc.add_text(x_enc0 + 4.5, y_bus2 + 2.2, spec["board2"]["busbar_rating"], height_mm=1.60, halign="left", valign="middle")

    q02_anchors = draw_incomer_pack(doc, x_q02, y_b2_top, y_bus2, spec["board2"]["incomer_trafo"])

    draw_outgoing_feeders(
        doc,
        x_start=x_enc0 + 8.5,
        x_end=x_enc1 - 10.5,
        y_bus=y_bus2,
        feeders=spec["board2"]["feeders"],
        max_per_row=18,
    )

    # --- 5. BUS COUPLER (-Q03) CONNECTING BOARD #1 & BOARD #2 ---
    q03_il_pt = draw_bus_coupler(doc, x_coupler, y_bus1, y_bus2, spec["coupler"])

    # --- 6. ELECTRICAL INTERLOCK DASHED BUS (-Q01 <-> -Q04 <-> -Q03 <-> -Q02) ---
    # Clean perimeter orthogonal corridors: ZERO crossings through any feeder or SST-2!
    mx1_l, my1 = q01_anchors["motor_left"]
    mx4_l, my4 = q04_anchors["motor_left"]
    mx2_l, my2 = q02_anchors["motor_left"]
    mx3_r, my3 = q03_il_pt

    x_il_mid = (x_q01 + x_q04) / 2.0 + 3.0
    x_il_right_rail = 360.0
    x_il_left_rail = 7.8

    # 6a. Horizontal interlock between -Q01 (right of blade) and -Q04 (M) via LV_ELEC_INTERLOCK
    doc.add_line(x_q01 + 1.5, my1, x_il_mid - 1.40, my1, layer="PRIMARY", ltype="DASHED")
    doc.add_insert("LV_ELEC_INTERLOCK", x_il_mid, my1 - 0.85, sx=1.0, sy=1.0)
    doc.add_text(x_il_mid + 2.4, my1 - 1.35, "ELECTRICAL", height_mm=1.25, halign="left", valign="middle")
    doc.add_text(x_il_mid + 2.4, my1 - 2.95, "INTERLOCK", height_mm=1.25, halign="left", valign="middle")
    doc.add_line(x_il_mid + 1.40, my1, mx4_l, my4, layer="PRIMARY", ltype="DASHED")

    # 6b. Interlock from -Q04 (right of blade) -> clean right outside rail -> -Q03 (M)
    x_q03_tri = (mx3_r + x_il_right_rail) / 2.0
    doc.add_line(x_q04 + 1.5, my4, x_il_right_rail, my4, layer="PRIMARY", ltype="DASHED")
    doc.add_line(x_il_right_rail, my4, x_il_right_rail, my3, layer="PRIMARY", ltype="DASHED")
    doc.add_line(mx3_r, my3, x_q03_tri - 1.33, my3, layer="PRIMARY", ltype="DASHED")
    doc.add_insert("LV_ELEC_INTERLOCK", x_q03_tri, my3 - 0.81, sx=0.95, sy=0.95)
    doc.add_line(x_q03_tri + 1.33, my3, x_il_right_rail, my3, layer="PRIMARY", ltype="DASHED")
    doc.add_text(x_q03_tri, my3 + 3.6, "ELECTRICAL", height_mm=1.18, halign="center", valign="middle")
    doc.add_text(x_q03_tri, my3 + 2.0, "INTERLOCK", height_mm=1.18, halign="center", valign="middle")

    # 6c. Interlock from -Q01 (M) left -> clean left outside rail (x=7.8) -> Board#2 -Q02 (M) left
    x_q02_tri = 46.0
    doc.add_line(mx1_l, my1, x_il_left_rail, my1, layer="PRIMARY", ltype="DASHED")
    doc.add_line(x_il_left_rail, my1, x_il_left_rail, my2, layer="PRIMARY", ltype="DASHED")
    doc.add_line(x_il_left_rail, my2, x_q02_tri - 1.40, my2, layer="PRIMARY", ltype="DASHED")
    doc.add_insert("LV_ELEC_INTERLOCK", x_q02_tri, my2 - 0.85, sx=1.0, sy=1.0)
    doc.add_text(x_q02_tri + 2.4, my2 - 1.35, "ELECTRICAL", height_mm=1.25, halign="left", valign="middle")
    doc.add_text(x_q02_tri + 2.4, my2 - 2.95, "INTERLOCK", height_mm=1.25, halign="left", valign="middle")
    doc.add_line(x_q02_tri + 1.40, my2, mx2_l, my2, layer="PRIMARY", ltype="DASHED")

    # --- 7. BOTTOM LEGENDS, TABLE-1, TABLE-2 & SUPPLY VOLTAGE NOTES ---
    draw_bottom_legends_and_tables(doc, x_left=x_enc0, y_top=60.8, spec=spec)

    # Save native DXF and publish direct vector PDF (100% Arial Regular!)
    doc.save_dxf(dxf_path)
    pub_info = publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)
    pub_info["registered_lv_blocks"] = len(registered)
    return pub_info


# ---------------------------------------------------------------------------
# Optional UPS / 230V AC Essential SLD Builder (--ups-demo)
# ---------------------------------------------------------------------------
def build_ups_sld(spec: Dict[str, Any], dxf_path: Path, pdf_path: Path) -> Dict[str, Any]:
    """Build Dual-Redundant 230V AC UPS & Essential Distribution Board SLD (DXF + PDF)."""
    doc = DXFDocument(width_mm=A3_W_MM, height_mm=A3_H_MM, no_bold=True)
    registered = register_lv_ac_blocks(doc)

    doc.draw_senoko_template_frame(
        meta=spec["meta"],
        ref_drawings=spec.get("ref_drawings", []),
        notes=spec.get("sidebar_notes", []),
        revisions=spec.get("revisions", []),
        include_sidebar_legends=False,
    )

    # Two redundant UPS trains (UPS-1 & UPS-2) feeding UPS DB#1 & DB#2 with Static & Manual Bypass
    trains = [
        {"name": "UPS-1 (10 kVA)", "x": 86.0, "x_byp": 134.0, "src_main": "FROM 400/230V AC DB#1 (-Q1.8)", "src_byp": "FROM 400/230V AC DB#1 (-Q1.9)", "bat": "UPS BATTERY-1 (110VDC)", "bat_side": -1, "db_title": "230VAC UPS DISTRIBUTION BOARD#1", "db_x0": 18.0, "db_x1": 176.0, "q_prefix": "Q1"},
        {"name": "UPS-2 (10 kVA)", "x": 266.0, "x_byp": 218.0, "src_main": "FROM 400/230V AC DB#2 (-Q2.8)", "src_byp": "FROM 400/230V AC DB#2 (-Q2.9)", "bat": "UPS BATTERY-2 (110VDC)", "bat_side": 1, "db_title": "230VAC UPS DISTRIBUTION BOARD#2", "db_x0": 192.0, "db_x1": 350.0, "q_prefix": "Q2"},
    ]

    for idx, tr in enumerate(trains):
        xu = tr["x"]
        xb = tr["x_byp"]
        bs = tr["bat_side"]

        # Dashed UPS Cabinet Enclosure
        c_x0 = min(xu, xb) - 24.0
        c_x1 = max(xu, xb) + 24.0
        draw_dashed_box(doc, c_x0, 166.0, c_x1, 256.0, title=tr["name"], title_above=False, title_h=2.0)

        # Top supply arrows & headers
        doc.add_text(xu, 274.0, tr["src_main"], height_mm=1.55, halign="center", valign="middle")
        doc.add_line(xu, 271.5, xu, 246.0, layer="PRIMARY")
        doc.add_insert("LV_CABLE_ARROW_UP", xu, 256.0, sx=0.82, sy=0.82)
        draw_cable_callout(doc, xu, 263.5, "1Rx4Cx10mm2 NYFGbY", scale=0.75)

        doc.add_text(xb, 274.0, tr["src_byp"], height_mm=1.55, halign="center", valign="middle")
        doc.add_line(xb, 271.5, xb, 246.0, layer="PRIMARY")
        doc.add_insert("LV_CABLE_ARROW_UP", xb, 256.0, sx=0.82, sy=0.82)

        # Input MCBs
        doc.add_insert("LV_MCB_SIMPLE", xu, 246.0, sx=0.88, sy=0.88)
        doc.add_text(xu + 1.8, 242.5, f"-Q1{'A' if idx == 0 else 'B'} (32A)", height_mm=1.30, halign="left", valign="middle")
        doc.add_insert("LV_MCB_SIMPLE", xb, 246.0, sx=0.88, sy=0.88)
        doc.add_text(xb + 1.8, 242.5, f"-Q4{'A' if idx == 0 else 'B'} (32A)", height_mm=1.30, halign="left", valign="middle")

        # Rectifier -> DC Bus -> Battery Bank -> Inverter
        y_rec = 231.0
        y_dc = 221.0
        y_inv = 211.0
        y_sts = 195.0
        y_mbs = 179.0

        doc.add_line(xu, 246.0 - 7.2 * 0.88, xu, y_rec + 3.2, layer="PRIMARY")
        doc.add_insert("LV_UPS_RECTIFIER", xu, y_rec, sx=1.0, sy=1.0)
        doc.add_text(xu + 4.4, y_rec, "RECTIFIER", height_mm=1.30, halign="left", valign="middle")

        doc.add_line(xu, y_rec - 3.2, xu, y_inv + 3.2, layer="PRIMARY")
        doc.add_dot(xu, y_dc, r=0.40, layer="EQUIPMENT")
        x_bat = xu + bs * 36.0
        doc.add_line(xu, y_dc, x_bat - bs * 3.0, y_dc, layer="PRIMARY")
        doc.add_insert("LV_BATTERY_BANK", x_bat, y_dc, sx=1.0, sy=1.0)
        doc.add_text(x_bat, y_dc - 4.8, tr["bat"], height_mm=1.25, halign="center", valign="middle")

        doc.add_insert("LV_UPS_INVERTER", xu, y_inv, sx=1.0, sy=1.0)
        doc.add_text(xu + 4.4, y_inv, "INVERTER", height_mm=1.30, halign="left", valign="middle")

        # Static Transfer Switch (STS) receiving Inverter + Bypass line
        doc.add_line(xu, y_inv - 3.2, xu, y_sts + 3.4, layer="PRIMARY")
        doc.add_insert("LV_UPS_STATIC_SWITCH", xu, y_sts, sx=1.0, sy=1.0)
        doc.add_text(xu + 4.4, y_sts + 1.2, "STATIC", height_mm=1.20, halign="left", valign="middle")
        doc.add_text(xu + 4.4, y_sts - 0.8, "SWITCH", height_mm=1.20, halign="left", valign="middle")

        # Bypass line down to STS & Manual Bypass
        doc.add_line(xb, 246.0 - 7.2 * 0.88, xb, y_mbs + 5.0, layer="PRIMARY")
        doc.add_dot(xb, y_sts, r=0.38, layer="EQUIPMENT")
        x_sts_side = xu + (3.4 if xb > xu else -3.4)
        doc.add_line(xb, y_sts, x_sts_side, y_sts, layer="PRIMARY")

        # Manual Maintenance Bypass Switch
        doc.add_line(xu, y_sts - 3.4, xu - 1.8, y_mbs + 3.2, layer="PRIMARY")
        doc.add_line(xb, y_mbs + 5.0, xu + 1.8, y_mbs + 5.0, layer="PRIMARY")
        doc.add_line(xu + 1.8, y_mbs + 5.0, xu + 1.8, y_mbs + 3.2, layer="PRIMARY")
        doc.add_insert("LV_UPS_MANUAL_BYPASS", xu, y_mbs, sx=1.0, sy=1.0)
        doc.add_text(xu + 4.4, y_mbs, "MANUAL BYPASS", height_mm=1.22, halign="left", valign="middle")

        # UPS Distribution Board Enclosure
        db_x0, db_x1 = tr["db_x0"], tr["db_x1"]
        y_db_top, y_db_bus, y_db_bot = 152.0, 114.0, 74.0
        draw_dashed_box(doc, db_x0, y_db_bot, db_x1, y_db_top, title=tr["db_title"], title_above=False, title_h=1.95)
        doc.add_line(xu, y_mbs - 3.2, xu, y_db_top, layer="PRIMARY")
        doc.add_insert("LV_CABLE_ARROW_UP", xu, y_db_top, sx=0.80, sy=0.80)

        # Incomer MCCB + 27/59 OV/UV Relay + Frequency Meter + Busbar
        doc.add_line(xu, y_db_top, xu, 138.0, layer="PRIMARY")
        doc.add_insert("LV_MCCB_MOTORIZED", xu, 138.0, sx=0.85, sy=0.85)
        doc.add_text(xu - 5.2, 133.5, "-Q01 (63A; 2P)", height_mm=1.35, halign="right", valign="middle")
        doc.add_line(xu, 138.0 - 10.4 * 0.85, xu, y_db_bus, layer="PRIMARY")
        doc.add_dot(xu, y_db_bus, r=0.42, layer="EQUIPMENT")

        # OV/UV Relay & Frequency Meter tap
        doc.add_dot(xu, 144.0, r=0.36, layer="EQUIPMENT")
        doc.add_line(xu, 144.0, xu + 14.0, 144.0, layer="PRIMARY")
        doc.add_insert("LV_OV_UV_RELAY", xu + 16.8, 144.0, sx=0.90, sy=0.90)
        doc.add_line(xu + 19.6, 144.0, xu + 28.0, 144.0, layer="PRIMARY")
        doc.add_insert("LV_FREQ_METER", xu + 29.7, 144.0, sx=0.88, sy=0.88)
        doc.add_text(xu + 29.7, 140.5, "45-55Hz", height_mm=1.12, halign="center", valign="middle")

        # Main 230V AC UPS Busbar (0.15 mm LW_BUSBAR!)
        doc.add_line(db_x0 + 4.0, y_db_bus, db_x1 - 4.0, y_db_bus, layer="BUSBAR", lw=LW_BUSBAR)
        doc.add_text(db_x0 + 4.5, y_db_bus + 2.1, "230VAC, 1Ph+N+PE, 100A, 10kA/1s", height_mm=1.45, halign="left", valign="middle")

        # 8 outgoing 2P MCB feeders
        ups_loads = [
            "SAS SERVER-1", "SAS SERVER-2", "HMI WORKSTATION", "GATEWAY PANEL",
            "CCTV & ACCESS", "FIRE ALARM SYS", "SPARE", "SPARE",
        ]
        f_list = [
            {"tag": f"{tr['q_prefix']}.{fi+1}", "poles": "2P", "rating": "16A" if fi < 6 else "10A", "desc": ld, "symbol": "LV_MCB_AUX"}
            for fi, ld in enumerate(ups_loads)
        ]
        draw_outgoing_feeders(doc, db_x0 + 10.0, db_x1 - 11.0, y_db_bus, f_list, max_per_row=10)

    # Bottom UPS Legends Strip (compact column widths, zero wasted whitespace!)
    ups_leg = [
        ("LV_UPS_RECTIFIER", 0.65, "RECTIFIER (AC/DC)"),
        ("LV_UPS_INVERTER", 0.65, "INVERTER (DC/AC)"),
        ("LV_UPS_STATIC_SWITCH", 0.62, "STATIC TRANSFER SWITCH"),
        ("LV_UPS_MANUAL_BYPASS", 0.65, "MANUAL BYPASS SWITCH"),
        ("LV_BATTERY_BANK", 0.68, "UPS BATTERY BANK"),
        ("LV_OV_UV_RELAY", 0.85, "27/59 OVER/UNDER VOLTAGE RELAY"),
        ("LV_FREQ_METER", 0.90, "FREQUENCY METER"),
        ("LV_MCCB_MOTORIZED", 0.40, "MOTORIZED MCCB"),
    ]
    x_l, y_l = 18.0, 62.0
    col_w_u = 48.0
    sym_w_u = 15.0
    doc.add_rect(x_l, y_l - 5.2, x_l + 2 * col_w_u, y_l, layer="TABLES")
    doc.add_text(x_l + col_w_u, y_l - 2.6, "UPS SLD LEGENDS", height_mm=1.85, halign="center", valign="middle")
    for idx, (bn, sc, lb) in enumerate(ups_leg):
        col = idx // 4
        row = idx % 4
        cx = x_l + col * col_w_u
        cy = y_l - 5.2 - row * 5.6
        doc.add_rect(cx, cy - 5.6, cx + col_w_u, cy, layer="TABLES")
        doc.add_line(cx + sym_w_u, cy, cx + sym_w_u, cy - 5.6, layer="TABLES")
        dy = 2.0 if bn == "LV_MCCB_MOTORIZED" else 0.0
        doc.add_insert(bn, cx + sym_w_u / 2.0, cy - 2.8 + dy, sx=sc, sy=sc)
        doc.add_text(cx + sym_w_u + 1.6, cy - 2.8, lb, height_mm=1.28, halign="left", valign="middle")

    doc.save_dxf(dxf_path)
    pub_info = publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)
    pub_info["registered_lv_blocks"] = len(registered)
    return pub_info


# ---------------------------------------------------------------------------
# Default Realistic Specifications (--demo & --ups-demo)
# ---------------------------------------------------------------------------
def default_acdb_demo_spec() -> Dict[str, Any]:
    return {
        "mode": "acdb",
        "meta": {
            "client": "UTILITY / DATA CENTER\nSUBSTATION OWNER",
            "pmc": "PROJECT MANAGEMENT\nCONSULTANT (PMC)",
            "lead_consultant": "ELECTRICAL ENGINEERING\nCONSULTANT",
            "originator": "SIEMENS ENERGY\nGRID TECHNOLOGIES",
            "project": "150/20 kV GIS SUBSTATION\nAUXILIARY POWER SYSTEM",
            "drawing_title": "400/230V AC DISTRIBUTION BOARD\nSINGLE LINE DIAGRAM",
            "designed_by": "Lead EE",
            "drawn_by": "CAD Eng.",
            "date": "2026-12-28",
            "approved_by": "Ir. Lead EE",
            "scale": "NTS",
            "sheet": "1 of 1",
            "project_id": "SE-LV-ACDB-2026",
            "drawing_no": "SE-SS-DR-E-603",
            "revision": "0",
            "job_no": "400V-ACDB-01",
            "status": "IFA",
        },
        "ref_drawings": [
            ("SE-SS-DR-E-600", "Overall Substation SLD"),
            ("SE-SS-DR-E-602", "20kV MV Switchgear SLD"),
            ("SE-SS-DR-E-604", "110V DC Distribution SLD"),
            ("SE-SS-DR-E-605", "48V DC Distribution SLD"),
            ("SE-SS-DR-E-606", "230V AC UPS SLD"),
            ("SE-SS-E-708", "AC & DC Load Schedule"),
        ],
        "sidebar_notes": [
            "1. All LV switchgear assemblies shall comply with IEC 61439-1 & 61439-2, Form 4b, IP42 indoor.",
            "2. Main busbars rated 400/230V AC, 50Hz, 3Ph+N+PE, 1200A continuous, 16kA for 1s, electrolytic copper.",
            "3. Automatic Transfer Scheme (ATS) interlocks -Q01, -Q02, -Q03 & -Q04 per Table-1 and Table-2.",
            "4. All incoming and bus coupler MCCBs shall be motorized with 110VDC control and SAS status feedback.",
            "5. Surge Protection Devices (-SPD1/-SPD2/-SPD3) Type 1+2, 20kA (8/20us), with backup MCB disconnect.",
            "6. All outgoing MCBs shall be equipped with 1NO+1NC auxiliary/trip contact wired to marshalling terminals.",
            "7. Outputs support and do not replace independent review and approval by the licensed Engineer of Record.",
        ],
        "revisions": [
            ("0", "Issued for Approval", "LEE", "28.12.26", "CHK", "28.12.26", "APP", "28.12.26"),
        ],
        "sst1": {
            "name": "SST-1",
            "rating": "400kVA",
            "voltage": "20kV/400VAC",
            "vector_group": "Dyn5",
            "cable": "4x2x(NYY 1x150mm2)",
        },
        "sst2": {
            "name": "SST-2",
            "rating": "400kVA",
            "voltage": "20kV/400VAC",
            "vector_group": "Dyn5",
            "cable": "4x2x(NYY 1x150mm2)",
        },
        "genset": {
            "building_title": "DIESEL GENERATOR BUILDING",
            "title": "STANDBY DIESEL GENERATOR",
            "rating": "400V, 315kW, 50Hz",
            "fuse_rating": "2A, 3P",
            "lamp_tag": "-H01",
            "ct_ratio": "600/5A",
            "ammeter_scale": "0-600A",
            "breaker_tag": "-QA1",
            "breaker_rating": "630A; 4P",
            "cable": "4x2x(NYY 1x150mm2)",
        },
        "coupler": {
            "tag": "-Q03",
            "type_label": "MCCB 4P",
            "rating": "630A",
            "busbar_label": "BUSBAR",
        },
        "board1": {
            "title": "400/230VAC DISTRIBUTION BOARD#1",
            "busbar_rating": "400/230V, 50Hz, 1200A, 3Ph+N+PE, 16kA",
            "incomer_trafo": {
                "tag": "-Q01",
                "rating": "630A; 4P",
                "breaker_type": "MCCB",
                "spd_tag": "-SPD1",
                "spd_rating": "20kA",
                "fuse_tag": "-F11",
                "fuse_rating": "2A",
                "lamp_tag": "-H01",
                "vm_tag": "-P21",
                "vm_scale": "0-500V",
                "ct_tag": "-T5.1",
                "ct_ratio": "600/5A",
                "am_tag": "-P11",
                "am_scale": "0-600A",
                "kwh_tag": "P401",
                "has_lor": True,
            },
            "incomer_genset": {
                "tag": "-Q04",
                "rating": "630A; 4P",
                "breaker_type": "MCCB",
                "spd_tag": "-SPD3",
                "spd_rating": "20kA",
                "fuse_tag": "-F13",
                "fuse_rating": "2A",
                "lamp_tag": "-H03",
                "vm_tag": "-P23",
                "vm_scale": "0-500V",
                "ct_tag": "-T5.2",
                "ct_ratio": "600/5A",
                "am_tag": "-P13",
                "am_scale": "0-600A",
                "kwh_tag": "",
                "has_lor": False,
            },
            "feeders": [
                {"tag": "Q1.1", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-1 SRC 1"},
                {"tag": "Q1.2", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-3 SRC 1"},
                {"tag": "Q1.3", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-5 SRC 1"},
                {"tag": "Q1.4", "poles": "4P", "rating": "20A", "desc": "LCC SUPPLY SOCKET TRAFO-1"},
                {"tag": "Q1.5", "poles": "4P", "rating": "20A", "desc": "LCC SUPPLY SOCKET TRAFO-3"},
                {"tag": "Q1.6", "poles": "4P", "rating": "63A", "desc": "110VDC BATTERY CHARGER-1"},
                {"tag": "Q1.7", "poles": "2P", "rating": "32A", "desc": "48VDC BATTERY CHARGER-1"},
                {"tag": "Q1.8", "poles": "2P", "rating": "32A", "desc": "UPS PANEL SUPPLY-1"},
                {"tag": "Q1.9", "poles": "2P", "rating": "32A", "desc": "UPS MAINT. BYPASS SUPPLY-1"},
                {"tag": "Q1.10", "poles": "4P", "rating": "63A", "desc": "150kV GIS HEATING & LIGHTING"},
                {"tag": "Q1.11", "poles": "2P", "rating": "25A", "desc": "RELAY CTRL PANEL H&L SUPPLY"},
                {"tag": "Q1.12", "poles": "4P", "rating": "32A", "desc": "EOT CRANE POWER SUPPLY"},
                {"tag": "Q1.13", "poles": "4P", "rating": "63A", "desc": "LIGHTING & SMALL POWER LP-B"},
                {"tag": "Q1.14", "poles": "4P", "rating": "63A", "desc": "HVAC / ACMV CONTROL SDB-1"},
                {"tag": "Q1.15", "poles": "2P", "rating": "20A", "desc": "SERVER & TELECOM ROOM PANEL"},
                {"tag": "Q1.16", "poles": "2P", "rating": "16A", "desc": "FIRE PREV. PANEL TRAFO-1"},
                {"tag": "Q1.17", "poles": "4P", "rating": "32A", "desc": "SPARE"},
                {"tag": "Q1.18", "poles": "2P", "rating": "20A", "desc": "SPARE"},
            ],
        },
        "board2": {
            "title": "400/230VAC DISTRIBUTION BOARD#2",
            "busbar_rating": "400/230V, 50Hz, 1200A, 3Ph+N+PE, 16kA",
            "incomer_trafo": {
                "tag": "-Q02",
                "rating": "630A; 4P",
                "breaker_type": "MCCB",
                "spd_tag": "-SPD2",
                "spd_rating": "20kA",
                "fuse_tag": "-F12",
                "fuse_rating": "2A",
                "lamp_tag": "-H02",
                "vm_tag": "-P22",
                "vm_scale": "0-500V",
                "ct_tag": "-T5.1",
                "ct_ratio": "600/5A",
                "am_tag": "-P12",
                "am_scale": "0-600A",
                "kwh_tag": "P402",
                "has_lor": True,
            },
            "feeders": [
                {"tag": "Q2.1", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-1 SRC 2"},
                {"tag": "Q2.2", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-3 SRC 2"},
                {"tag": "Q2.3", "poles": "4P", "rating": "63A", "desc": "LCC SUPPLY FAN+OLTC TRAFO-5 SRC 2"},
                {"tag": "Q2.4", "poles": "4P", "rating": "20A", "desc": "LCC SUPPLY SOCKET TRAFO-2"},
                {"tag": "Q2.5", "poles": "4P", "rating": "20A", "desc": "LCC SUPPLY SOCKET TRAFO-4"},
                {"tag": "Q2.6", "poles": "4P", "rating": "63A", "desc": "110VDC BATTERY CHARGER-2"},
                {"tag": "Q2.7", "poles": "2P", "rating": "32A", "desc": "48VDC BATTERY CHARGER-2"},
                {"tag": "Q2.8", "poles": "2P", "rating": "32A", "desc": "UPS PANEL SUPPLY-2"},
                {"tag": "Q2.9", "poles": "2P", "rating": "32A", "desc": "UPS MAINT. BYPASS SUPPLY-2"},
                {"tag": "Q2.10", "poles": "4P", "rating": "63A", "desc": "20kV BLDG LIGHTING & SOCKET"},
                {"tag": "Q2.11", "poles": "4P", "rating": "63A", "desc": "LIGHTING & SMALL POWER LP-A"},
                {"tag": "Q2.12", "poles": "4P", "rating": "63A", "desc": "HVAC / ACMV CONTROL SDB-2"},
                {"tag": "Q2.13", "poles": "2P", "rating": "20A", "desc": "FIRE ALARM PANEL 150kV BLDG"},
                {"tag": "Q2.14", "poles": "2P", "rating": "16A", "desc": "FIRE PREV. PANEL TRAFO-2"},
                {"tag": "Q2.15", "poles": "2P", "rating": "16A", "desc": "FIRE PREV. PANEL TRAFO-4"},
                {"tag": "Q2.16", "poles": "4P", "rating": "250A", "desc": "400VAC SUB-DIST. BOARD#3"},
                {"tag": "Q2.17", "poles": "4P", "rating": "32A", "desc": "SPARE"},
                {"tag": "Q2.18", "poles": "2P", "rating": "20A", "desc": "SPARE"},
            ],
        },
    }


def default_ups_demo_spec() -> Dict[str, Any]:
    spec = default_acdb_demo_spec()
    spec["mode"] = "ups"
    spec["meta"]["drawing_title"] = "230V AC UPS & ESSENTIAL\nSINGLE LINE DIAGRAM"
    spec["meta"]["drawing_no"] = "SE-SS-DR-E-606"
    spec["meta"]["job_no"] = "230V-UPS-01"
    return spec


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="LV AC Switchgear / 400-230V ACDB & UPS SLD Generator")
    parser.add_argument("--demo", action="store_true", help="Generate default 400/230V Dual-Busbar ACDB demo SLD")
    parser.add_argument("--ups-demo", action="store_true", help="Generate optional 230V AC Redundant UPS demo SLD")
    parser.add_argument("--spec", type=str, default="", help="Path to custom JSON specification")
    parser.add_argument("--out-dir", type=str, default=str(Path(__file__).resolve().parent), help="Output directory")
    parser.add_argument("--basename", type=str, default="", help="Output file basename without extension")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    elif args.ups_demo:
        spec = default_ups_demo_spec()
    else:
        spec = default_acdb_demo_spec()

    mode = spec.get("mode", "acdb").lower()
    if args.basename:
        base = args.basename
    elif mode == "ups":
        base = "LV_230V_UPS_Essential_SLD_Rev0"
    else:
        base = "LV_400V_ACDB_Switchgear_SLD_Rev0"

    dxf_path = out_dir / f"{base}.dxf"
    pdf_path = out_dir / f"{base}.pdf"

    if mode == "ups":
        res = build_ups_sld(spec, dxf_path, pdf_path)
    else:
        res = build_acdb_sld(spec, dxf_path, pdf_path)

    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
