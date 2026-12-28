#!/usr/bin/env python3
"""
LV DC Distribution Board (110V / 125V / 48V / 24V DC + Battery & Charger) SLD Generator Machine.

Pure-Python AutoCAD DXF (AC1015, ISO A3 Landscape 420 x 297 mm) -> Direct Vector PDF Publisher.
Reuses the core `DXFDocument` & `publish_dxf_to_pdf` engine from `ee-sld-drawing-review/scripts/sld_dxf_engine.py`
and loads normalized Siemens Energy LV DC CAD blocks from `lv_dc_sld_blocks.json`.

Strict CAD Drafting Compliance:
  - Lineweights: 0.00 mm (general/symbols/tables/inner TB), 0.15 mm (Main DC Busbars & Bus Tie),
    0.25 mm (outer sheet border & outer title block frame).
  - Pure white flat tables (#FFFFFF, zero colored fills).
  - 100% Arial Regular (ZERO bold text anywhere on the drawing).
  - Zero local file paths leaked on the drawing.

Usage:
  python lv_dc_sld_engine.py --demo
  python lv_dc_sld_engine.py --spec my_48v_dcdb_spec.json --out-dir ./out
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# Import core EHV/HV SLD DXF engine cleanly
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
    _pt_to_mm_x,
    _pt_to_mm_y,
    publish_dxf_to_pdf,
)

BLOCKS_JSON_PATH = next((p for p in (HERE.parent / "resources" / "lv_dc_sld_blocks.json", HERE / "lv_dc_sld_blocks.json") if p.exists()), HERE.parent / "resources" / "lv_dc_sld_blocks.json")


# ----------------------------------------------------------------------
# Block Library Loader (loads lv_dc_sld_blocks.json into DXFDocument)
# ----------------------------------------------------------------------
def register_lv_dc_blocks(doc: DXFDocument, blocks_path: Path = BLOCKS_JSON_PATH, scale: float = 1.0) -> Dict[str, Dict]:
    """Load all LV DC CAD BLOCK definitions from JSON into `doc.blocks` at 0.00 mm lineweight & Arial Regular."""
    lib = json.loads(blocks_path.read_text(encoding="utf-8"))
    blocks_meta: Dict[str, Dict] = lib["blocks"]

    for bname, bdef in blocks_meta.items():
        for e in bdef["entities"]:
            t = e["type"]
            ltype = str(e.get("ltype", "CONTINUOUS")).upper()
            ent_lw = int(e.get("lw", LW_HAIRLINE))
            if t == "LINE":
                doc.add_line(
                    e["x1"] * scale,
                    e["y1"] * scale,
                    e["x2"] * scale,
                    e["y2"] * scale,
                    layer="EQUIPMENT",
                    lw=ent_lw,
                    ltype=ltype,
                    block=bname,
                )
            elif t == "LWPOLYLINE":
                pts = [(p[0] * scale, p[1] * scale) for p in e["pts"]]
                doc.add_polyline(
                    pts,
                    closed=bool(e.get("closed", False)),
                    layer="EQUIPMENT",
                    lw=ent_lw,
                    ltype=ltype,
                    block=bname,
                )
            elif t == "CIRCLE":
                doc.add_circle(
                    e["cx"] * scale,
                    e["cy"] * scale,
                    e["r"] * scale,
                    layer="EQUIPMENT",
                    lw=ent_lw,
                    block=bname,
                )
            elif t == "DOT":
                doc.add_dot(
                    e["cx"] * scale,
                    e["cy"] * scale,
                    r=e["r"] * scale,
                    layer="EQUIPMENT",
                    block=bname,
                )
            elif t == "SOLID":
                pts = [(p[0] * scale, p[1] * scale) for p in e["pts"]]
                doc.add_solid_tri(pts[0], pts[1], pts[2], layer="EQUIPMENT", block=bname)
            elif t == "TEXT":
                doc.add_text(
                    e["x"] * scale,
                    e["y"] * scale,
                    e["text"],
                    height_mm=e["height"] * scale,
                    bold=False,
                    halign=e.get("halign", "center"),
                    valign=e.get("valign", "middle"),
                    rotation=float(e.get("rotation", 0.0)),
                    layer="TEXT",
                    block=bname,
                )

    return blocks_meta


# ----------------------------------------------------------------------
# Helper Geometry Primitives (Small SAS Arrows, Multiline Text, etc.)
# ----------------------------------------------------------------------
def _draw_small_right_arrow(doc: DXFDocument, x0: float, y: float, x1: float, label: str = "", sub_label: str = "") -> None:
    """Draw a crisp small signal arrow pointing right (e.g. 4-20mA To SAS)."""
    doc.add_line(x0, y, x1, y, layer="PRIMARY")
    doc.add_line(x1 - 1.15, y + 0.55, x1, y, layer="PRIMARY")
    doc.add_line(x1 - 1.15, y - 0.55, x1, y, layer="PRIMARY")
    if label:
        doc.add_text(x1 + 0.9, y, label, height_mm=1.15, halign="left", valign="middle")
    if sub_label:
        doc.add_text((x0 + x1) / 2.0, y - 1.25, sub_label, height_mm=0.95, halign="center", valign="middle")


def _draw_multiline(
    doc: DXFDocument,
    x: float,
    y_top: float,
    lines: Sequence[str],
    height_mm: float = 1.25,
    line_step: float = 1.9,
    halign: str = "center",
) -> None:
    for idx, ln in enumerate(lines):
        if ln:
            doc.add_text(x, y_top - idx * line_step, ln, height_mm=height_mm, halign=halign, valign="middle")


def _wrap_text(doc: DXFDocument, text_str: str, max_w: float, height_mm: float) -> List[str]:
    words = text_str.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if not cur or doc.text_width_mm(cand, height_mm) <= max_w:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ----------------------------------------------------------------------
# Draw One Complete LV DC Board Half (System 1 or System 2)
# ----------------------------------------------------------------------
def _draw_dc_board_system(
    doc: DXFDocument,
    sys_cfg: Dict,
    nominal_v: str,
    y_offset: float,
    x_encl_l: float,
    x_encl_r: float,
    x_inc: float,
    x_bus_r_tie: float,
    x_interlock_trunk: float,
) -> Dict[str, float]:
    """
    Draw one complete LV DC system (AC incomer -> Charger + Fuse Box + Battery Bank ->
    Dashed Distribution Board enclosure -> SPD, 59/27, V+VT, Motorized 2P MCCB, Shunt+A+AT,
    EFM/IMD, Main Busbar, and 1-row or 2-row Outgoing 2P MCB Feeders).

    Returns key connection coordinates (`y_bus`, `y_interlock`) for bus coupler & interlock wiring.
    """
    # Vertical coordinates relative to base top-half reference (y_offset = 0.0 for Board #1, -145.0 for Board #2)
    y_ac_hdr_top = 287.2 + y_offset
    y_ac_line_top = 278.5 + y_offset
    y_chg = 260.5 + y_offset                # Charger center (box 255.0..266.0)
    y_encl_top = 245.5 + y_offset           # Dashed board enclosure top
    y_encl_bot = 154.5 + y_offset           # Dashed board enclosure bottom
    y_bus = 196.0 + y_offset                # Main DC Busbar elevation

    feeders: List[Dict] = sys_cfg.get("feeders", [])
    two_row = len(feeders) > 24

    # Adjust busbar elevation slightly upward if 2-row feeders are used
    if two_row:
        y_bus = 204.0 + y_offset

    # ------------------------------------------------------------------
    # 1. AC Incomer Header & Cable
    # ------------------------------------------------------------------
    ac_src_lines = sys_cfg.get("ac_source_lines", ["FROM 400/230V AC", "DISTRIBUTION BOARD #1", "-Q1.21"])
    _draw_multiline(doc, x_inc, y_ac_hdr_top, ac_src_lines, height_mm=1.85, line_step=2.55, halign="center")

    doc.add_line(x_inc, y_ac_line_top, x_inc, y_chg + 5.5, layer="PRIMARY")
    doc.add_insert("DC_CABLE_OVAL", x_inc, y_chg + 14.5)
    ac_cable = sys_cfg.get("ac_cable", "1x(NYSY 4x16mm2), 3Ph, 3W")
    doc.add_line(x_inc + 1.6, y_chg + 14.5, x_inc + 4.0, y_chg + 14.5, layer="PRIMARY")
    doc.add_text(x_inc + 4.8, y_chg + 14.5, ac_cable, height_mm=1.45, halign="left", valign="middle")
    doc.add_insert("DC_FLOW_ARROW_UP", x_inc, y_chg + 9.5)

    # ------------------------------------------------------------------
    # 2. Battery Charger + Battery Fuse Box + Battery Bank
    # ------------------------------------------------------------------
    doc.add_insert("DC_BATTERY_CHARGER", x_inc, y_chg)
    chg_name = sys_cfg.get("charger_name", f"{nominal_v} BATTERY CHARGER 1")
    chg_rating = sys_cfg.get("charger_rating", "150A")
    doc.add_text(x_inc - 7.5, y_chg + 2.2, chg_name, height_mm=1.85, halign="right", valign="middle")
    doc.add_text(x_inc - 7.5, y_chg - 0.6, chg_rating, height_mm=1.65, halign="right", valign="middle")

    # Optional Silicon Voltage Dropper below charger if specified
    y_chg_bot = y_chg - 5.5
    if sys_cfg.get("include_voltage_dropper", False):
        doc.add_line(x_inc, y_chg_bot, x_inc, y_chg_bot - 1.2, layer="PRIMARY")
        doc.add_insert("DC_VOLTAGE_DROPPER", x_inc, y_chg_bot - 1.2, sx=0.72, sy=0.72)
        doc.add_text(x_inc - 4.0, y_chg_bot - 4.5, "SILICON DROPPER", height_mm=1.15, halign="right", valign="middle")
        y_dc_cable_top = y_chg_bot - 1.2 - 9.2 * 0.72
    else:
        y_dc_cable_top = y_chg_bot

    # Horizontal link: Charger right -> Fuse Box -> Battery Bank
    x_fuse = x_inc + 22.0
    x_bat_oval = x_inc + 40.0
    x_bat = x_inc + 52.0
    doc.add_line(x_inc + 5.5, y_chg, x_fuse - 5.0, y_chg, layer="PRIMARY")
    doc.add_insert("DC_FUSE_BOX", x_fuse, y_chg)
    doc.add_line(x_fuse + 5.0, y_chg, x_bat, y_chg, layer="PRIMARY")

    # Fuse Box label directly below Fuse Box
    fb_label = sys_cfg.get("fuse_box_label", "FUSE BOX")
    fb_rating = sys_cfg.get("fuse_box_rating", "150A")
    doc.add_text(x_fuse, y_chg - 3.0, fb_label, height_mm=1.55, halign="center", valign="middle")
    doc.add_text(x_fuse, y_chg - 5.2, fb_rating, height_mm=1.50, halign="center", valign="middle")

    # Optional Battery Discharge Test Link tapped downward between Fuse Box and Battery
    if sys_cfg.get("include_discharge_link", False):
        x_tst = x_fuse + 10.5
        doc.add_dot(x_tst, y_chg, r=0.4)
        doc.add_insert("DC_TEST_DISCHARGE_LINK", x_tst, y_chg, sx=0.75, sy=0.75)
        doc.add_text(x_tst, y_chg - 7.5, "TEST LINK", height_mm=1.05, halign="center", valign="middle")

    # Battery Cable Oval + Leader
    doc.add_insert("DC_CABLE_OVAL_V", x_bat_oval, y_chg)
    bat_cable = sys_cfg.get("battery_cable", "2x(NYY 1x50mm2), (+)(-), 2W")
    doc.add_line(x_bat_oval, y_chg - 1.6, x_bat_oval, y_encl_top + 3.2, layer="PRIMARY")
    doc.add_line(x_bat_oval, y_encl_top + 3.2, x_bat_oval + 4.0, y_encl_top + 3.2, layer="PRIMARY")
    doc.add_text(x_bat_oval + 4.8, y_encl_top + 3.2, bat_cable, height_mm=1.35, halign="left", valign="middle")

    # Battery Bank symbol + specs
    doc.add_insert("DC_BATTERY_BANK", x_bat, y_chg)
    bat_lines = sys_cfg.get(
        "battery_lines",
        [
            f"{nominal_v} BATTERY BANK 1",
            "300 AH, Ni-Cd (87+9 CELLS)",
            "1.14V/CELL (FINAL)",
            "1.40V/CELL (FLOAT)",
        ],
    )
    _draw_multiline(doc, x_bat + 12.0, y_chg + 3.8, bat_lines, height_mm=1.50, line_step=2.35, halign="left")

    # ------------------------------------------------------------------
    # 3. Dashed Distribution Board Enclosure
    # ------------------------------------------------------------------
    doc.add_rect(x_encl_l, y_encl_bot, x_encl_r, y_encl_top, layer="EQUIPMENT", ltype="DASHED")
    board_title = sys_cfg.get("board_title", f"{nominal_v} DISTRIBUTION BOARD #1")
    doc.add_text(x_encl_l + 1.0, y_encl_top + 2.3, board_title, height_mm=2.05, halign="left", valign="middle")

    # ------------------------------------------------------------------
    # 4. DC Incomer Cable, Entry Arrows, SPD, Metering & Protection
    # ------------------------------------------------------------------
    doc.add_line(x_inc, y_dc_cable_top, x_inc, y_bus, layer="PRIMARY")

    # Cable arrows & DC incomer cable oval
    doc.add_insert("DC_FLOW_ARROW_DOWN", x_inc, y_encl_top + 6.8)
    doc.add_insert("DC_CABLE_OVAL", x_inc, y_encl_top + 3.2)
    dc_cable = sys_cfg.get("dc_incomer_cable", "2x(NYY 1x95mm2), (+)(-), 2W")
    doc.add_line(x_inc - 1.6, y_encl_top + 3.2, x_inc - 4.0, y_encl_top + 3.2, layer="PRIMARY")
    doc.add_text(x_inc - 4.8, y_encl_top + 3.2, dc_cable, height_mm=1.35, halign="right", valign="middle")
    doc.add_insert("DC_FLOW_ARROW_UP", x_inc, y_encl_top - 2.3)

    # Optional Blocking Diode below entry arrow
    if sys_cfg.get("include_blocking_diode", False):
        doc.add_insert("DC_BLOCKING_DIODE", x_inc, y_encl_top - 4.2, sx=0.75, sy=0.75)

    # Left branch: DC Surge Protection Device (-SPD1 / -SPD2)
    y_spd_tap = y_encl_top - 5.2
    x_spd = x_inc - 14.5
    doc.add_dot(x_inc, y_spd_tap, r=0.45)
    doc.add_line(x_inc, y_spd_tap, x_spd, y_spd_tap, layer="PRIMARY")
    doc.add_insert("DC_SPD", x_spd, y_spd_tap, sx=0.92, sy=0.92)
    spd_tag = sys_cfg.get("spd_tag", "-SPD1")
    spd_rating = sys_cfg.get("spd_rating", "20kA")
    doc.add_text(x_spd - 2.6, y_spd_tap - 6.2, spd_tag, height_mm=1.40, halign="right", valign="middle")
    doc.add_text(x_spd - 2.6, y_spd_tap - 8.2, spd_rating, height_mm=1.25, halign="right", valign="middle")

    # Right branch: Voltage Metering + 59/27 OV/UV Relay + Lamp + VT to SAS
    y_vm_tap = y_encl_top - 9.4
    doc.add_dot(x_inc, y_vm_tap, r=0.45)
    x_f11 = x_inc + 12.0
    x_ovuv = x_inc + 25.5
    x_lamp = x_inc + 35.0
    x_vm = x_inc + 45.0
    doc.add_line(x_inc, y_vm_tap, x_f11 - 4.0, y_vm_tap, layer="PRIMARY")
    doc.add_insert("DC_FUSE", x_f11, y_vm_tap)
    doc.add_text(x_f11, y_vm_tap + 3.0, sys_cfg.get("ctrl_fuse_tag", "-F11"), height_mm=1.15, halign="center", valign="middle")
    doc.add_text(x_f11, y_vm_tap - 1.6, sys_cfg.get("ctrl_fuse_rating", "2A"), height_mm=1.15, halign="center", valign="middle")
    doc.add_line(x_f11 + 4.0, y_vm_tap, x_vm - 1.85, y_vm_tap, layer="PRIMARY")

    # 59/27 Relay tapped UP
    doc.add_dot(x_ovuv, y_vm_tap, r=0.38)
    doc.add_line(x_ovuv, y_vm_tap, x_ovuv, y_vm_tap + 3.2, layer="PRIMARY")
    doc.add_insert("DC_OV_UV_RELAY", x_ovuv, y_vm_tap + 4.45)

    # Indicator Lamp 'R' tapped UP + Voltage Transducer 'VT' tapped DOWN
    doc.add_dot(x_lamp, y_vm_tap, r=0.38)
    doc.add_line(x_lamp, y_vm_tap, x_lamp, y_vm_tap + 3.2, layer="PRIMARY")
    doc.add_insert("DC_IND_LAMP", x_lamp, y_vm_tap + 4.45)
    doc.add_text(x_lamp, y_vm_tap + 6.7, "R", height_mm=1.15, halign="center", valign="middle")

    doc.add_line(x_lamp, y_vm_tap, x_lamp, y_vm_tap - 3.2, layer="PRIMARY")
    doc.add_insert("DC_VOLT_TRANSDUCER", x_lamp, y_vm_tap - 4.45)
    _draw_small_right_arrow(
        doc,
        x_lamp + 1.85,
        y_vm_tap - 4.45,
        x_lamp + 11.5,
        label="To SAS",
        sub_label="(4-20mA)",
    )

    # Voltmeter (V)
    doc.add_insert("DC_VOLTMETER", x_vm, y_vm_tap)
    doc.add_text(x_vm + 2.6, y_vm_tap, sys_cfg.get("voltmeter_scale", "0-150V"), height_mm=1.35, halign="left", valign="middle")

    # ------------------------------------------------------------------
    # 5. Motorized 2P DC MCCB Incomer (-Q01 / -Q02)
    # ------------------------------------------------------------------
    y_mccb_top = y_encl_top - 17.5 if not two_row else y_encl_top - 15.8
    mccb_scale = 1.0 if not two_row else 0.88
    # Clear vertical trunk through the MCCB body so blade is visually open!
    # Re-draw trunk in segments: top down to y_mccb_top, then y_mccb_bot down to y_bus
    # Remove the continuous vertical line we added earlier and replace with segmented trunk!
    # (Remove last added continuous line cleanly by finding it)
    for idx in range(len(doc.entities) - 1, -1, -1):
        e = doc.entities[idx]
        if (
            e["type"] == "LINE"
            and abs(e["x1"] - x_inc) < 1e-4
            and abs(e["x2"] - x_inc) < 1e-4
            and abs(e["y1"] - y_dc_cable_top) < 1e-4
            and abs(e["y2"] - y_bus) < 1e-4
        ):
            doc.entities.pop(idx)
            break

    y_mccb_bot = y_mccb_top - 14.0 * mccb_scale
    y_shunt_top = y_mccb_bot - (2.4 if not two_row else 1.5)
    shunt_scale = 1.0 if not two_row else 0.86
    y_shunt_bot = y_shunt_top - 7.0 * shunt_scale

    # Segmented incomer trunk (so open MCCB blade & shunt bar stay crisp!)
    doc.add_line(x_inc, y_dc_cable_top, x_inc, y_mccb_top, layer="PRIMARY")
    doc.add_insert("DC_MCCB_MOTORIZED_2P", x_inc, y_mccb_top, sx=mccb_scale, sy=mccb_scale)
    doc.add_line(x_inc, y_mccb_bot, x_inc, y_shunt_top, layer="PRIMARY")
    doc.add_insert("DC_SHUNT_RESISTOR", x_inc, y_shunt_top, sx=shunt_scale, sy=shunt_scale)
    doc.add_line(x_inc, y_shunt_bot, x_inc, y_bus, layer="PRIMARY")
    doc.add_dot(x_inc, y_bus, r=0.55)

    # MCCB Tag & Rating (left of trip unit box)
    incomer_tag = sys_cfg.get("incomer_tag", "-Q01")
    incomer_rating = sys_cfg.get("incomer_rating", "250A; 2P")
    doc.add_text(x_inc - 3.6, y_mccb_top - 7.4 * mccb_scale, incomer_tag, height_mm=1.80, halign="right", valign="middle")
    doc.add_text(x_inc - 3.6, y_mccb_top - 10.0 * mccb_scale, incomer_rating, height_mm=1.55, halign="right", valign="middle")

    # Electrical Interlock horizontal dashed line exiting RIGHT from MCCB blade midpoint
    y_interlock = y_mccb_top - 3.9 * mccb_scale
    doc.add_line(x_inc - 0.92 * mccb_scale, y_interlock, x_interlock_trunk, y_interlock, layer="EQUIPMENT", ltype="DASHED")

    # ------------------------------------------------------------------
    # 6. Current Shunt + AT Transducer + Ammeter (A) + Status Pilots
    # ------------------------------------------------------------------
    y_sh_top_sense = y_shunt_top - 1.25 * shunt_scale
    y_sh_bot_sense = y_shunt_top - 5.75 * shunt_scale
    y_sh_mid = (y_sh_top_sense + y_sh_bot_sense) / 2.0

    # Shunt rating on left
    shunt_rating = sys_cfg.get("shunt_rating", "0-250A")
    shunt_mv = sys_cfg.get("shunt_mv", "60mV")
    doc.add_text(x_inc - 4.0, y_sh_mid + 1.0, shunt_rating, height_mm=1.20, halign="right", valign="middle")
    doc.add_text(x_inc - 4.0, y_sh_mid - 1.1, shunt_mv, height_mm=1.15, halign="right", valign="middle")

    # Current Transducer (AT) & Ammeter (A) connected across shunt voltage-sense leads
    x_at = x_inc + 10.2
    x_amp = x_inc + 20.5
    doc.add_line(x_inc + 2.6 * shunt_scale, y_sh_top_sense, x_amp, y_sh_top_sense, layer="PRIMARY")
    doc.add_line(x_inc + 2.6 * shunt_scale, y_sh_bot_sense, x_amp, y_sh_bot_sense, layer="PRIMARY")

    # AT branch
    doc.add_dot(x_at, y_sh_top_sense, r=0.35)
    doc.add_dot(x_at, y_sh_bot_sense, r=0.35)
    doc.add_line(x_at, y_sh_top_sense, x_at, y_sh_mid + 1.25, layer="PRIMARY")
    doc.add_line(x_at, y_sh_bot_sense, x_at, y_sh_mid - 1.25, layer="PRIMARY")
    doc.add_insert("DC_CURR_TRANSDUCER", x_at, y_sh_mid)
    # 4-20mA To SAS arrow below AT
    y_at_sas = y_sh_bot_sense - 2.3
    doc.add_line(x_at, y_sh_mid - 1.25, x_at, y_at_sas, layer="PRIMARY")
    _draw_small_right_arrow(doc, x_at, y_at_sas, x_at + 10.5, label="To SAS", sub_label="(4-20mA)")

    # Ammeter (A)
    doc.add_line(x_amp, y_sh_top_sense, x_amp, y_sh_mid + 1.85, layer="PRIMARY")
    doc.add_line(x_amp, y_sh_bot_sense, x_amp, y_sh_mid - 1.85, layer="PRIMARY")
    doc.add_insert("DC_AMMETER", x_amp, y_sh_mid)
    doc.add_text(x_amp + 2.6, y_sh_mid, sys_cfg.get("ammeter_scale", "0-250A"), height_mm=1.35, halign="left", valign="middle")

    # Breaker Status Pilots (CLOSE / OPEN / TRIP + L-O-R) neatly on left above busbar
    y_pilots = y_bus + 8.8
    pilot_xs = [x_inc - 39.0, x_inc - 31.5, x_inc - 24.0, x_inc - 16.0]
    pilot_labels = [
        (incomer_tag, "CLOSE"),
        (incomer_tag, "OPEN"),
        (incomer_tag, "TRIP"),
        ("", "L-O-R"),
    ]
    for pi, (px, (l1, l2)) in enumerate(zip(pilot_xs, pilot_labels)):
        if pi < 3:
            doc.add_insert("DC_STATUS_LED", px, y_pilots)
        else:
            doc.add_insert("DC_LOR_SELECTOR", px, y_pilots)
        if l1:
            doc.add_text(px, y_pilots - 2.5, l1, height_mm=1.10, halign="center", valign="middle")
            doc.add_text(px, y_pilots - 4.3, l2, height_mm=1.10, halign="center", valign="middle")
        else:
            doc.add_text(px, y_pilots - 3.2, l2, height_mm=1.15, halign="center", valign="middle")

    # ------------------------------------------------------------------
    # 7. DC Earth Fault / Insulation Monitoring Device (EFM / IMD / 64D) on Busbar
    # ------------------------------------------------------------------
    if sys_cfg.get("include_efm", True):
        x_efm_tap = x_inc + 88.0
        x_efm_box = x_efm_tap + 10.0
        y_efm_top = y_bus + 12.6
        doc.add_dot(x_efm_tap, y_bus, r=0.50)
        doc.add_line(x_efm_tap, y_bus, x_efm_tap, y_efm_top, layer="PRIMARY")
        doc.add_line(x_efm_tap, y_efm_top, x_efm_box, y_efm_top, layer="PRIMARY")
        doc.add_insert("DC_EFM_IMD", x_efm_box, y_efm_top)
        efm_tag = sys_cfg.get("efm_tag", "-K11")
        doc.add_text(x_efm_box, y_efm_top + 3.2, f"{efm_tag} EFM / IMD", height_mm=1.35, halign="center", valign="middle")
        doc.add_text(x_efm_box, y_efm_top + 1.2, "DC EARTH FAULT", height_mm=1.10, halign="center", valign="middle")
        _draw_small_right_arrow(doc, x_efm_box + 3.2, y_efm_top - 4.6, x_efm_box + 12.0, label="To SAS", sub_label="Alarm")

    # ------------------------------------------------------------------
    # 8. Main DC Busbar (0.15 mm lineweight!)
    # ------------------------------------------------------------------
    x_bus_l = x_encl_l + 3.5
    doc.add_line(x_bus_l, y_bus, x_bus_r_tie, y_bus, layer="BUSBAR", lw=LW_BUSBAR)
    bus_label = sys_cfg.get("busbar_label", f"{nominal_v} - MAIN BUSBAR-1  300A; 16kA/1s, Cu")
    doc.add_text(x_bus_l + 0.8, y_bus + 2.3, bus_label, height_mm=1.80, halign="left", valign="middle")

    # ------------------------------------------------------------------
    # 9. Outgoing 2-Pole DC MCB Feeders (Siemens Energy Reference Standard)
    # ------------------------------------------------------------------
    def _default_dc_cable(rating: str) -> Tuple[str, str, str]:
        try:
            amps = int("".join(ch for ch in rating if ch.isdigit()) or "20")
        except ValueError:
            amps = 20
        if amps <= 10:
            sz = "2.5mm2"
        elif amps <= 20:
            sz = "4mm2"
        elif amps <= 32:
            sz = "6mm2"
        elif amps <= 63:
            sz = "16mm2"
        else:
            sz = "35mm2"
        return ("1Rx2(L+,L-)", f"1Cx{sz}", "PVC Insulation")

    def _draw_dc_cable_spec(x: float, y_mid: float, l1: str, l2: str, l3: str, h_mm: float, step_mm: float) -> None:
        doc.add_line(x - 0.50, y_mid, x + 0.50, y_mid, layer="PRIMARY")
        doc.add_line(x - 0.28, y_mid - 0.28, x + 0.28, y_mid + 0.28, layer="PRIMARY")
        tx = x + 0.85
        doc.add_text(tx, y_mid + step_mm, l1, height_mm=h_mm, halign="left", valign="middle")
        doc.add_text(tx, y_mid, l2, height_mm=h_mm, halign="left", valign="middle")
        doc.add_text(tx, y_mid - step_mm, l3, height_mm=h_mm, halign="left", valign="middle")

    def _draw_feeder_row(row_feeders: List[Dict], y_row_bus: float, compact: bool = False) -> None:
        n_f = len(row_feeders)
        if n_f == 0:
            return
        x_start = x_encl_l + 8.5
        x_end = x_encl_r - 10.5
        pitch = (x_end - x_start) / max(1, n_f - 1) if n_f > 1 else 16.0

        y_aux_top = y_row_bus - (5.2 if compact else 7.4)
        mcb_s = 0.72 if compact else 0.94
        y_aux_bot = y_aux_top - 8.0 * mcb_s
        y_term = y_aux_bot - (5.6 if compact else 8.0)
        term_r = 0.55 if compact else 0.70

        # Continuous top & bottom horizontal auxiliary signaling rails across all feeders
        rail_l = x_start - 5.0
        rail_r = (x_start + (n_f - 1) * pitch if n_f > 1 else x_start) + 5.2
        doc.add_line(rail_l, y_aux_top, rail_r, y_aux_top, layer="PRIMARY")
        doc.add_line(rail_l, y_aux_bot, rail_r, y_aux_bot, layer="PRIMARY")

        cable_h = 0.62 if compact else (0.70 if pitch < 17.0 else 0.76)
        cable_step = 0.92 if compact else (1.06 if pitch < 17.0 else 1.14)
        spec_h = 0.76 if compact else (0.86 if pitch < 17.0 else 0.94)
        spec_step = 1.08 if compact else 1.34
        x_spec_off = 4.3 if compact else (4.9 if pitch < 17.0 else 5.3)
        lbl_h = 0.88 if compact else 1.02
        lbl_step = 1.25 if compact else 1.55

        for i, fdr in enumerate(row_feeders):
            fx = x_start + i * pitch
            tag = fdr["tag"]
            poles = fdr.get("poles", "2P")
            rating = fdr.get("rating", "25A")
            ka_str = fdr.get("ka", "15kA")
            at_str = fdr.get("trip_type", f"AT-{poles}")
            phase_tag = fdr.get("phase_tag", "(L+,L-)")

            c_l1, c_l2, c_l3 = _default_dc_cable(rating)
            c_l1 = fdr.get("cable_line1", c_l1)
            c_l2 = fdr.get("cable_line2", c_l2)
            c_l3 = fdr.get("cable_line3", c_l3)

            term_tag = fdr.get("terminal")
            if not term_tag:
                suffix = tag.lstrip("-Q").lstrip("Q")
                term_tag = f"-X{suffix}"

            # 1. Busbar tap dot + upper vertical wire to top aux rail + cable tick & spec
            doc.add_dot(fx, y_row_bus, r=0.40)
            doc.add_line(fx, y_row_bus, fx, y_aux_top, layer="PRIMARY")
            _draw_dc_cable_spec(fx, (y_row_bus + y_aux_top) / 2.0, c_l1, c_l2, c_l3, cable_h, cable_step)

            # 2. MCB + NC Aux Contact (21/22) block between top & bottom aux rails
            doc.add_insert("DC_MCB_2P", fx, y_aux_top, sx=mcb_s, sy=mcb_s)

            # Left-side 4-line breaker spec (Q1.5 / 20A / AT-2P / 15kA) left-aligned
            y_sp0 = y_aux_top - (1.35 if compact else 1.72)
            sx_l = fx - x_spec_off
            doc.add_text(sx_l, y_sp0, tag, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - spec_step, rating, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - 2 * spec_step, at_str, height_mm=spec_h, halign="left", valign="middle")
            doc.add_text(sx_l, y_sp0 - 3 * spec_step, ka_str, height_mm=spec_h, halign="left", valign="middle")

            # 3. Lower vertical wire from bottom aux rail to terminal circle top + cable tick & spec
            doc.add_line(fx, y_aux_bot, fx, y_term + term_r, layer="PRIMARY")
            _draw_dc_cable_spec(fx, (y_aux_bot + y_term + term_r) / 2.0, c_l1, c_l2, c_l3, cable_h, cable_step)

            # 4. Outgoing Terminal Circle (-X1.x  O  (L+,L-))
            doc.add_circle(fx, y_term, term_r, layer="EQUIPMENT")
            doc.add_text(fx - term_r - 0.45, y_term, term_tag, height_mm=0.78 if not compact else 0.66, halign="right", valign="middle")
            doc.add_text(fx + term_r + 0.42, y_term, phase_tag, height_mm=0.74 if not compact else 0.62, halign="left", valign="middle")

            # 5. Load description centered below terminal circle
            desc_lines = fdr.get("desc_lines")
            if not desc_lines:
                desc_lines = _wrap_text(doc, fdr.get("desc", "SPARE"), max_w=max(8.5, pitch - 1.6), height_mm=lbl_h)
            _draw_multiline(doc, fx, y_term - (1.8 if compact else 2.4), desc_lines, height_mm=lbl_h, line_step=lbl_step, halign="center")

    if not two_row:
        _draw_feeder_row(feeders, y_bus, compact=False)
    else:
        split_idx = (len(feeders) + 1) // 2
        row1 = feeders[:split_idx]
        row2 = feeders[split_idx:]
        _draw_feeder_row(row1, y_bus, compact=True)
        # Sub-busbar row 2 tapped cleanly down left side
        y_bus_row2 = y_bus - 26.5
        doc.add_line(x_bus_l, y_bus, x_bus_l, y_bus_row2, layer="BUSBAR", lw=LW_BUSBAR)
        doc.add_line(x_bus_l, y_bus_row2, x_encl_r - 6.0, y_bus_row2, layer="BUSBAR", lw=LW_BUSBAR)
        _draw_feeder_row(row2, y_bus_row2, compact=True)

    return {"y_bus": y_bus, "y_interlock": y_interlock}


# ----------------------------------------------------------------------
# Draw Right-Hand Sidebar: LEGENDS Table, TABLE-1 BREAKER OPERATION & Notes
# ----------------------------------------------------------------------
def _draw_lvdc_sidebar_legends_and_notes(doc: DXFDocument, spec: Dict) -> None:
    """
    Populate the right-hand vertical NOTES box of the Senoko ISO A3 Title Block
    with:
      1. Pure-white flat LEGENDS table using LIVE CAD BLOCK INSERTs
      2. Note 1 + TABLE-1 BREAKER OPERATION interlock truth table
      3. Note 2 (SAS status reporting)
      4. SUPPLY VOLTAGE schedule
    """
    rx0 = _pt_to_mm_x(1043.5)           # 368.12 mm
    rx1 = _pt_to_mm_x(1178.8)           # 415.85 mm
    y_notes_hdr = _pt_to_mm_y(87.1)     # 266.27 mm
    y_notes_bot = _pt_to_mm_y(400.0)    # 155.89 mm

    # Remove the default "General Notes:" heading emitted by draw_senoko_template_frame(include_sidebar_legends=False)
    doc.entities = [
        e for e in doc.entities
        if not (e["type"] == "TEXT" and e.get("text") == "General Notes:" and e.get("x", 0) > rx0)
    ]

    pad = 1.4
    tx0 = rx0 + pad
    tx1 = rx1 - pad
    tw = tx1 - tx0
    col_sym_w = 11.4
    x_split = tx0 + col_sym_w
    x_sym_c = tx0 + col_sym_w / 2.0
    x_lbl = x_split + 1.1

    y = y_notes_hdr - 1.3

    # --- 1. LEGENDS TABLE (14 rows, pure white flat grid, 0.00 mm) ---
    hdr_h = 3.8
    doc.add_rect(tx0, y - hdr_h, tx1, y, layer="TABLES")
    doc.add_text(tx0 + tw / 2.0, y - hdr_h / 2.0, "LEGENDS", height_mm=1.75, halign="center", valign="middle")
    y -= hdr_h

    legend_items = [
        ("mccb", "MCCB WITH MOTORIZE", 5.1),
        ("busbar", "BUSBAR", 3.6),
        ("fuse", "FUSE", 3.8),
        ("ammeter", "AMPERE METER", 3.8),
        ("voltmeter", "VOLTAGE METER", 3.8),
        ("lamp", "INDICATOR LAMP", 3.8),
        ("mcb2p", "MINIATURE CIRCUIT BREAKER\nMCB - 2 POLE", 5.0),
        ("ovuv", "OVERVOLTAGE/UNDERVOLTAGE", 3.8),
        ("shunt", "SHUNT RESISTOR", 4.5),
        ("interlock", "ELECTRICAL INTERLOCKING", 3.8),
        ("vt", "VOLTAGE TRANSDUCER", 3.8),
        ("at", "CURRENT TRANSDUCER", 3.8),
        ("spd", "SURGE PROTECTION DEVICE", 3.9),
        ("efm", "EARTH FAULT MONITOR (EFM)", 4.0),
    ]

    for kind, lbl, rh in legend_items:
        ym = y - rh / 2.0
        doc.add_rect(tx0, y - rh, tx1, y, layer="TABLES")
        doc.add_line(x_split, y, x_split, y - rh, layer="TABLES")

        # Live CAD block symbol centered inside symbol cell!
        if kind == "mccb":
            doc.add_insert("DC_MCCB_MOTORIZED_2P", x_sym_c + 1.1, y - 0.35, sx=0.31, sy=0.31)
        elif kind == "busbar":
            doc.add_line(x_sym_c - 3.6, ym, x_sym_c + 3.6, ym, layer="BUSBAR", lw=LW_BUSBAR)
        elif kind == "fuse":
            doc.add_insert("DC_FUSE", x_sym_c, ym - 0.35, sx=0.76, sy=0.76)
        elif kind == "ammeter":
            doc.add_insert("DC_AMMETER", x_sym_c, ym, sx=0.72, sy=0.72)
        elif kind == "voltmeter":
            doc.add_insert("DC_VOLTMETER", x_sym_c, ym, sx=0.72, sy=0.72)
        elif kind == "lamp":
            doc.add_insert("DC_IND_LAMP", x_sym_c, ym, sx=0.92, sy=0.92)
        elif kind == "mcb2p":
            doc.add_insert("DC_MCB_2P_LEGEND", x_sym_c, ym, sx=0.82, sy=0.82)
        elif kind == "ovuv":
            doc.add_insert("DC_OV_UV_RELAY", x_sym_c, ym, sx=0.86, sy=0.86)
        elif kind == "shunt":
            doc.add_insert("DC_SHUNT_RESISTOR", x_sym_c, ym + 1.75, sx=0.50, sy=0.50)
        elif kind == "interlock":
            doc.add_insert("DC_ELEC_INTERLOCK", x_sym_c - 0.9, ym, sx=0.76, sy=0.76)
        elif kind == "vt":
            doc.add_insert("DC_VOLT_TRANSDUCER", x_sym_c, ym, sx=0.86, sy=0.86)
        elif kind == "at":
            doc.add_insert("DC_CURR_TRANSDUCER", x_sym_c, ym, sx=0.86, sy=0.86)
        elif kind == "spd":
            doc.add_insert("DC_SPD_H", x_sym_c, ym, sx=0.88, sy=0.88)
        elif kind == "efm":
            doc.add_insert("DC_EFM_IMD_LEGEND", x_sym_c, ym, sx=0.88, sy=0.88)

        # Label text (1 or 2 lines, Arial Regular)
        llines = lbl.split("\n")
        if len(llines) == 1:
            doc.add_text(x_lbl, ym, llines[0], height_mm=1.28, halign="left", valign="middle")
        else:
            doc.add_text(x_lbl, ym + 1.0, llines[0], height_mm=1.22, halign="left", valign="middle")
            doc.add_text(x_lbl, ym - 1.0, llines[1], height_mm=1.22, halign="left", valign="middle")

        y -= rh

    # --- 2. NOTE 1 + TABLE-1 BREAKER OPERATION ---
    y -= 2.6
    doc.add_text(tx0, y, "1. THE DETAILED LOGIC BREAKER OPERATION IS", height_mm=1.22, halign="left", valign="middle")
    y -= 2.0
    doc.add_text(tx0 + 1.6, y, "EXPLAINED AS TABLE-1", height_mm=1.22, halign="left", valign="middle")
    y -= 2.8

    doc.add_text(tx0, y, "TABLE-1  BREAKER OPERATION", height_mm=1.28, halign="left", valign="middle")
    y -= 1.6

    # Interlock truth table (with exact Siemens Energy diagonal Condition/Outcome cell!)
    cws = [24.2, 6.9, 6.9, 6.9]  # sum = 44.9 mm == tw
    t_hdr_h = 5.5
    t_row_h = 4.0
    t_x1 = tx0 + sum(cws)
    x_c1 = tx0 + cws[0]
    x_c2 = x_c1 + cws[1]
    x_c3 = x_c2 + cws[2]

    # Header row
    doc.add_rect(tx0, y - t_hdr_h, t_x1, y, layer="TABLES")
    doc.add_line(x_c1, y, x_c1, y - t_hdr_h, layer="TABLES")
    doc.add_line(x_c2, y, x_c2, y - t_hdr_h, layer="TABLES")
    doc.add_line(x_c3, y, x_c3, y - t_hdr_h, layer="TABLES")
    # Diagonal split inside CONDITION / OUTCOME cell
    doc.add_line(tx0, y, x_c1, y - t_hdr_h, layer="TABLES")
    doc.add_text(x_c1 - 1.0, y - 1.45, "OUTCOME", height_mm=1.12, halign="right", valign="middle")
    doc.add_text(tx0 + 0.9, y - t_hdr_h + 1.4, "CONDITION", height_mm=1.12, halign="left", valign="middle")
    for idx_b, btag in enumerate(["Q01", "Q02", "Q03"]):
        bx = x_c1 + (idx_b + 0.5) * cws[1]
        doc.add_text(bx, y - t_hdr_h / 2.0, btag, height_mm=1.22, halign="center", valign="middle")
    y -= t_hdr_h

    logic_rows = spec.get(
        "interlock_table",
        [
            ("NORMAL\nINCOMING 1 AND 2", "ON", "ON", "OFF"),
            ("INCOMING 1 - OFF", "OFF", "ON", "ON"),
            ("INCOMING 2 - OFF", "ON", "OFF", "ON"),
        ],
    )
    for cond, s1, s2, s3 in logic_rows:
        rh_eff = 4.7 if "\n" in cond else t_row_h
        doc.add_rect(tx0, y - rh_eff, t_x1, y, layer="TABLES")
        doc.add_line(x_c1, y, x_c1, y - rh_eff, layer="TABLES")
        doc.add_line(x_c2, y, x_c2, y - rh_eff, layer="TABLES")
        doc.add_line(x_c3, y, x_c3, y - rh_eff, layer="TABLES")
        clines = cond.split("\n")
        if len(clines) == 1:
            doc.add_text(tx0 + 0.9, y - rh_eff / 2.0, clines[0], height_mm=1.16, halign="left", valign="middle")
        else:
            doc.add_text(tx0 + 0.9, y - rh_eff / 2.0 + 0.95, clines[0], height_mm=1.14, halign="left", valign="middle")
            doc.add_text(tx0 + 0.9, y - rh_eff / 2.0 - 0.95, clines[1], height_mm=1.14, halign="left", valign="middle")
        for idx_s, st in enumerate([s1, s2, s3]):
            bx = x_c1 + (idx_s + 0.5) * cws[1]
            doc.add_text(bx, y - rh_eff / 2.0, st, height_mm=1.20, halign="center", valign="middle")
        y -= rh_eff

    # --- 3. NOTE 2 (SAS Status Reporting) ---
    y -= 2.8
    note2 = spec.get(
        "sas_note",
        "2. THE STATUS OF INCOMER AND BUS COUPLER BREAKER OPEN, CLOSE AND TRIPPED SHALL BE PROVIDED IN SUBSTATION AUTOMATION SYSTEM (SAS).",
    )
    for nl in _wrap_text(doc, note2, max_w=tw, height_mm=1.18):
        if y > y_notes_bot + 10.5:
            doc.add_text(tx0, y, nl, height_mm=1.18, halign="left", valign="middle")
            y -= 2.0

    # --- 4. SUPPLY VOLTAGE SCHEDULE ---
    y -= 1.8
    if y > y_notes_bot + 6.5:
        doc.add_text(tx0, y, "SUPPLY VOLTAGE :", height_mm=1.26, halign="left", valign="middle")
        doc.add_line(tx0, y - 1.0, tx0 + 19.2, y - 1.0, layer="TABLES")
        y -= 2.4
        supply_rows = spec.get(
            "supply_voltages",
            [
                ("PANEL SPACE HEATER", "230V AC"),
                ("MCCB MOTOR CHARGING", spec.get("nominal_voltage", "110V DC")),
                ("CONTROL", spec.get("nominal_voltage", "110V DC")),
            ],
        )
        for item, val in supply_rows:
            if y > y_notes_bot + 1.2:
                doc.add_text(tx0, y, f"-  {item}", height_mm=1.16, halign="left", valign="middle")
                doc.add_text(tx0 + 30.8, y, f":  {val}", height_mm=1.16, halign="left", valign="middle")
                y -= 2.05


# ----------------------------------------------------------------------
# Main LV DC Distribution Board SLD Generator
# ----------------------------------------------------------------------
def generate_lv_dc_sld(spec: Dict, dxf_path: Path, pdf_path: Path) -> Dict:
    """Generate both native AutoCAD `.dxf` and published vector `.pdf` from an LV DCDB spec dict."""
    doc = DXFDocument(width_mm=A3_W_MM, height_mm=A3_H_MM, no_bold=True)
    register_lv_dc_blocks(doc)

    # 1. ISO A3 Landscape Senoko/Siemens Energy Frame & Right-Hand Title Block
    meta = spec.get("meta", {})
    ref_drawings = spec.get("ref_drawings", [])
    revisions = spec.get("revisions", [])
    doc.draw_senoko_template_frame(
        meta=meta,
        ref_drawings=ref_drawings,
        notes=[],
        revisions=revisions,
        include_sidebar_legends=False,
    )

    # 2. Populate right-hand sidebar with LV DC Legends (live CAD blocks), Interlock Logic Table & Supply Voltage
    _draw_lvdc_sidebar_legends_and_notes(doc, spec)

    # 3. Main Drawing Geometry Coordinates
    nominal_v = spec.get("nominal_voltage", "110V DC")
    x_encl_l = 9.0
    x_encl_r = 326.0
    x_inc = 152.0
    x_bus_coupler = 338.0
    x_interlock_trunk = 353.5

    # System 1 (Top Half: Board #1)
    s1_info = _draw_dc_board_system(
        doc=doc,
        sys_cfg=spec["system_1"],
        nominal_v=nominal_v,
        y_offset=0.0,
        x_encl_l=x_encl_l,
        x_encl_r=x_encl_r,
        x_inc=x_inc,
        x_bus_r_tie=x_bus_coupler,
        x_interlock_trunk=x_interlock_trunk,
    )

    # System 2 (Bottom Half: Board #2)
    s2_info = _draw_dc_board_system(
        doc=doc,
        sys_cfg=spec["system_2"],
        nominal_v=nominal_v,
        y_offset=-145.5,
        x_encl_l=x_encl_l,
        x_encl_r=x_encl_r,
        x_inc=x_inc,
        x_bus_r_tie=x_bus_coupler,
        x_interlock_trunk=x_interlock_trunk,
    )

    # ------------------------------------------------------------------
    # 4. Bus Coupler (-Q03) & Electrical Interlocking between -Q01, -Q02, -Q03
    # ------------------------------------------------------------------
    bc = spec.get("bus_coupler", {})
    bc_tag = bc.get("tag", "-Q03")
    bc_rating = bc.get("rating", "250A; 2P")
    y_bc_top = (s1_info["y_bus"] + s2_info["y_bus"]) / 2.0 + 7.0   # ~130.25 mm
    y_bc_bot = y_bc_top - 14.0                                      # ~116.25 mm

    # Bus Tie vertical bars (0.15 mm busbar weight!)
    doc.add_line(x_bus_coupler, s1_info["y_bus"], x_bus_coupler, y_bc_top, layer="BUSBAR", lw=LW_BUSBAR)
    doc.add_line(x_bus_coupler, y_bc_bot, x_bus_coupler, s2_info["y_bus"], layer="BUSBAR", lw=LW_BUSBAR)
    doc.add_insert("DC_MCCB_MOTORIZED_2P_R", x_bus_coupler, y_bc_top)

    # Bus Coupler label cleanly on left of -Q03
    doc.add_text(x_bus_coupler - 3.6, y_bc_top - 7.5, bc_tag, height_mm=1.80, halign="right", valign="middle")
    doc.add_text(x_bus_coupler - 3.6, y_bc_top - 10.1, bc_rating, height_mm=1.55, halign="right", valign="middle")

    # Bus Coupler Status Indicators (-Q03 CLOSE / OPEN / TRIP) cleanly on LEFT of -Q03 in open middle band
    y_bc_pilots = y_bc_bot - 2.0
    bc_pilot_xs = [x_bus_coupler - 28.0, x_bus_coupler - 19.5, x_bus_coupler - 11.0]
    for px, st_lbl in zip(bc_pilot_xs, ["CLOSE", "OPEN", "TRIP"]):
        doc.add_insert("DC_STATUS_LED", px, y_bc_pilots)
        doc.add_text(px, y_bc_pilots - 2.5, bc_tag, height_mm=1.12, halign="center", valign="middle")
        doc.add_text(px, y_bc_pilots - 4.4, st_lbl, height_mm=1.12, halign="center", valign="middle")

    # Optional bus tie cable annotation cleanly on LEFT of tie trunk above Board #2 top border (zero interlock crossing!)
    bc_cable = bc.get("tie_cable", "2x(NYY 1x95mm2)")
    if bc_cable:
        y_bc_cbl = 103.8
        doc.add_insert("DC_CABLE_OVAL", x_bus_coupler, y_bc_cbl)
        doc.add_line(x_bus_coupler - 1.6, y_bc_cbl, x_bus_coupler - 4.2, y_bc_cbl, layer="PRIMARY")
        doc.add_text(x_bus_coupler - 5.0, y_bc_cbl + 1.0, bc_cable, height_mm=1.22, halign="right", valign="middle")
        doc.add_text(x_bus_coupler - 5.0, y_bc_cbl - 1.0, "(+)(-), 2W", height_mm=1.12, halign="right", valign="middle")

    # Vertical Electrical Interlock Dashed Bus joining -Q01, -Q03, -Q02
    y_bc_ilk = y_bc_top - 3.9
    doc.add_line(x_interlock_trunk, s1_info["y_interlock"], x_interlock_trunk, s2_info["y_interlock"], layer="EQUIPMENT", ltype="DASHED")
    doc.add_line(x_bus_coupler + 6.55, y_bc_ilk, x_interlock_trunk, y_bc_ilk, layer="EQUIPMENT", ltype="DASHED")
    # Electrical Interlocking triangle right on the vertical interlock trunk
    doc.add_insert("DC_ELEC_INTERLOCK", x_interlock_trunk, y_bc_ilk)
    doc.add_text(x_interlock_trunk + 1.0, y_bc_ilk + 4.6, "ELECTRICAL", height_mm=1.20, halign="center", valign="middle")
    doc.add_text(x_interlock_trunk + 1.0, y_bc_ilk + 2.8, "INTERLOCK", height_mm=1.20, halign="center", valign="middle")

    # 5. Save DXF & Publish Vector PDF (strict no_bold=True -> 100% Arial Regular!)
    doc.save_dxf(dxf_path)
    result = publish_dxf_to_pdf(dxf_path, pdf_path, no_bold=True)
    return result


# ----------------------------------------------------------------------
# Realistic Dual-System 110V DC Distribution Board Demo Spec
# ----------------------------------------------------------------------
def build_demo_110v_dcdb_spec() -> Dict:
    """Build a complete, realistic Dual-System 110V DC Distribution Board SLD specification (20 feeders/board)."""
    board1_feeders = [
        {"tag": "Q1.1", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E01", "INCOMER-1"]},
        {"tag": "Q1.2", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E02", "INCOMER-2"]},
        {"tag": "Q1.3", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E03", "BUS COUPLER"]},
        {"tag": "Q1.4", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E04", "TRAFO-1"]},
        {"tag": "Q1.5", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E05", "TRAFO-2"]},
        {"tag": "Q1.6", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E06", "TRAFO-3"]},
        {"tag": "Q1.7", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E07", "TRAFO-4"]},
        {"tag": "Q1.8", "poles": "2P", "rating": "20A", "desc_lines": ["MAIN PROT.", "BAY =E08", "FEEDER-1"]},
        {"tag": "Q1.9", "poles": "2P", "rating": "20A", "desc_lines": ["BUSBAR", "PROTECTION", "SYSTEM #1"]},
        {"tag": "Q1.10", "poles": "2P", "rating": "25A", "desc_lines": ["150kV GIS", "LCC E01-E04", "SUPPLY #1"]},
        {"tag": "Q1.11", "poles": "2P", "rating": "25A", "desc_lines": ["150kV GIS", "LCC E05-E08", "SUPPLY #1"]},
        {"tag": "Q1.12", "poles": "2P", "rating": "20A", "desc_lines": ["TRAFO-1 & 2", "COOLING CC", "SUPPLY #1"]},
        {"tag": "Q1.13", "poles": "2P", "rating": "20A", "desc_lines": ["TRAFO-3 & 4", "COOLING CC", "SUPPLY #1"]},
        {"tag": "Q1.14", "poles": "2P", "rating": "63A", "desc_lines": ["INVERTER /", "UPS SYSTEM", "SUPPLY #1"]},
        {"tag": "Q1.15", "poles": "2P", "rating": "32A", "desc_lines": ["20kV MV SWGR", "LINE UP-1", "CONTROL #1"]},
        {"tag": "Q1.16", "poles": "2P", "rating": "32A", "desc_lines": ["20kV MV SWGR", "LINE UP-2", "CONTROL #1"]},
        {"tag": "Q1.17", "poles": "2P", "rating": "20A", "desc_lines": ["FIRE PREV.", "PANEL-1", "DC SUPPLY"]},
        {"tag": "Q1.18", "poles": "2P", "rating": "20A", "desc_lines": ["MOTORIZED", "ACDB #1", "CONTROL"]},
        {"tag": "Q1.19", "poles": "2P", "rating": "25A", "desc_lines": ["SPARE"]},
        {"tag": "Q1.20", "poles": "2P", "rating": "32A", "desc_lines": ["SPARE"]},
    ]

    board2_feeders = [
        {"tag": "Q2.1", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E01", "INCOMER-1"]},
        {"tag": "Q2.2", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E02", "INCOMER-2"]},
        {"tag": "Q2.3", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E03", "BUS COUPLER"]},
        {"tag": "Q2.4", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E04", "TRAFO-1"]},
        {"tag": "Q2.5", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E05", "TRAFO-2"]},
        {"tag": "Q2.6", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E06", "TRAFO-3"]},
        {"tag": "Q2.7", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E07", "TRAFO-4"]},
        {"tag": "Q2.8", "poles": "2P", "rating": "20A", "desc_lines": ["BACKUP PROT.", "BAY =E08", "FEEDER-1"]},
        {"tag": "Q2.9", "poles": "2P", "rating": "20A", "desc_lines": ["BUSBAR", "PROTECTION", "SYSTEM #2"]},
        {"tag": "Q2.10", "poles": "2P", "rating": "25A", "desc_lines": ["150kV GIS", "LCC E01-E04", "SUPPLY #2"]},
        {"tag": "Q2.11", "poles": "2P", "rating": "25A", "desc_lines": ["150kV GIS", "LCC E05-E08", "SUPPLY #2"]},
        {"tag": "Q2.12", "poles": "2P", "rating": "20A", "desc_lines": ["TRAFO-1 & 2", "COOLING CC", "SUPPLY #2"]},
        {"tag": "Q2.13", "poles": "2P", "rating": "20A", "desc_lines": ["TRAFO-3 & 4", "COOLING CC", "SUPPLY #2"]},
        {"tag": "Q2.14", "poles": "2P", "rating": "63A", "desc_lines": ["INVERTER /", "UPS SYSTEM", "SUPPLY #2"]},
        {"tag": "Q2.15", "poles": "2P", "rating": "32A", "desc_lines": ["20kV MV SWGR", "LINE UP-1", "CONTROL #2"]},
        {"tag": "Q2.16", "poles": "2P", "rating": "32A", "desc_lines": ["20kV MV SWGR", "LINE UP-2", "CONTROL #2"]},
        {"tag": "Q2.17", "poles": "2P", "rating": "20A", "desc_lines": ["FIRE PREV.", "PANEL-2", "DC SUPPLY"]},
        {"tag": "Q2.18", "poles": "2P", "rating": "20A", "desc_lines": ["MOTORIZED", "ACDB #2", "CONTROL"]},
        {"tag": "Q2.19", "poles": "2P", "rating": "25A", "desc_lines": ["SPARE"]},
        {"tag": "Q2.20", "poles": "2P", "rating": "32A", "desc_lines": ["SPARE"]},
    ]

    return {
        "nominal_voltage": "110V DC",
        "system_1": {
            "ac_source_lines": ["FROM 400/230V AC", "DISTRIBUTION BOARD #1", "-Q1.21"],
            "ac_cable": "1x(NYSY 4x16mm2), 3Ph, 3W",
            "charger_name": "110VDC BATTERY CHARGER 1",
            "charger_rating": "150A",
            "fuse_box_label": "FUSE BOX",
            "fuse_box_rating": "150A",
            "battery_cable": "2x(NYY 1x50mm2), (+)(-), 2W",
            "battery_lines": [
                "110VDC BATTERY BANK 1",
                "300 AH, Ni-Cd (87+9 CELLS)",
                "1.14V/CELL (FINAL)",
                "1.40V/CELL (FLOAT)",
            ],
            "board_title": "110VDC DISTRIBUTION BOARD #1",
            "dc_incomer_cable": "2x(NYY 1x95mm2), (+)(-), 2W",
            "spd_tag": "-SPD1",
            "spd_rating": "20kA",
            "ctrl_fuse_tag": "-F11",
            "ctrl_fuse_rating": "2A",
            "voltmeter_scale": "0-150V",
            "incomer_tag": "-Q01",
            "incomer_rating": "250A; 2P",
            "shunt_rating": "0-250A",
            "shunt_mv": "60mV",
            "ammeter_scale": "0-250A",
            "include_efm": True,
            "efm_tag": "-K11",
            "busbar_label": "110V DC - MAIN BUSBAR-1  300A; 16kA/1s, Cu",
            "feeders": board1_feeders,
        },
        "system_2": {
            "ac_source_lines": ["FROM 400/230V AC", "DISTRIBUTION BOARD #2", "-Q2.21"],
            "ac_cable": "1x(NYSY 4x16mm2), 3Ph, 3W",
            "charger_name": "110VDC BATTERY CHARGER 2",
            "charger_rating": "150A",
            "fuse_box_label": "FUSE BOX",
            "fuse_box_rating": "150A",
            "battery_cable": "2x(NYY 1x50mm2), (+)(-), 2W",
            "battery_lines": [
                "110VDC BATTERY BANK 2",
                "300 AH, Ni-Cd (87+9 CELLS)",
                "1.14V/CELL (FINAL)",
                "1.40V/CELL (FLOAT)",
            ],
            "board_title": "110VDC DISTRIBUTION BOARD #2",
            "dc_incomer_cable": "2x(NYY 1x95mm2), (+)(-), 2W",
            "spd_tag": "-SPD2",
            "spd_rating": "20kA",
            "ctrl_fuse_tag": "-F21",
            "ctrl_fuse_rating": "2A",
            "voltmeter_scale": "0-150V",
            "incomer_tag": "-Q02",
            "incomer_rating": "250A; 2P",
            "shunt_rating": "0-250A",
            "shunt_mv": "60mV",
            "ammeter_scale": "0-250A",
            "include_efm": True,
            "efm_tag": "-K21",
            "busbar_label": "110V DC - MAIN BUSBAR-2  300A; 16kA/1s, Cu",
            "feeders": board2_feeders,
        },
        "bus_coupler": {
            "tag": "-Q03",
            "rating": "250A; 2P",
            "tie_cable": "2x(NYY 1x95mm2)",
        },
        "supply_voltages": [
            ("PANEL SPACE HEATER", "230V AC"),
            ("MCCB MOTOR CHARGING", "110V DC"),
            ("CONTROL", "110V DC"),
        ],
        "ref_drawings": [
            ("SE-SS-E-603", "400/230V AC SLD"),
            ("SE-SS-E-605", "48V DC SLD"),
            ("SE-SS-E-708", "AC & DC Load List"),
        ],
        "revisions": [
            ("0", "Issued for Approval", "EE", "28-12-26", "LE", "28-12-26", "PM", "28-12-26"),
        ],
        "meta": {
            "client": "GRID SUBSTATION\nUTILITY OWNER",
            "pmc": "PROJECT MANAGEMENT\nCONSULTANT",
            "lead_consultant": "SUBSTATION ENGINEERING\nCONSULTANT",
            "originator": "SIEMENS ENERGY\nGRID TECHNOLOGIES",
            "project": "150/20 kV GIS\nSUBSTATION PROJECT",
            "drawing_title": "110V DC DISTRIBUTION BOARD\nSINGLE LINE DIAGRAM",
            "designed_by": "Lead EE",
            "drawn_by": "SLD Engine",
            "date": "28-12-2026",
            "approved_by": "Principal EE",
            "scale": "NTS",
            "sheet": "1 of 1",
            "project_id": "SE-GIS-150KV",
            "drawing_no": "SE-SS-DR-E-604",
            "revision": "0",
            "job_no": "261228",
            "status": "IFA",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="LV DC Distribution Board SLD Generator (DXF -> PDF)")
    parser.add_argument("--demo", action="store_true", help="Generate default Dual-System 110V DCDB demo SLD")
    parser.add_argument("--spec", type=str, default=None, help="Path to custom LV DCDB JSON spec file")
    parser.add_argument("--out-dir", type=str, default=str(Path(__file__).resolve().parent), help="Output directory")
    parser.add_argument("--basename", type=str, default="LV_110V_DCDB_SLD_Rev0", help="Output file basename (without ext)")
    args = parser.parse_args()

    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    else:
        spec = build_demo_110v_dcdb_spec()

    out_dir = Path(args.out_dir)
    dxf_path = out_dir / f"{args.basename}.dxf"
    pdf_path = out_dir / f"{args.basename}.pdf"

    res = generate_lv_dc_sld(spec, dxf_path, pdf_path)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
