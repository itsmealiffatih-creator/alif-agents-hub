#!/usr/bin/env python3
"""
Pure-Python AutoCAD DXF (AC1015 / R2000) SLD Engine & Direct DXF-to-PDF Publisher.

Strictly enforces the standing Lead Electrical Engineer SLD Drafting Standard
(derived from the Senoko 230 kV GIS Key Single-Line Diagram reference):
  1. Workflow: Author native AutoCAD `.dxf` (ISO A3 Landscape 420.0 x 297.0 mm,
     native CAD coordinates with Y-up) -> Publish `.pdf` directly from the `.dxf`.
  2. Strict AutoCAD Lineweights (DXF group code 370, hundredths of mm):
       - 0.00 mm (lw = 0)  : All general lines, conductors, equipment symbols, inner tables
       - 0.15 mm (lw = 15) : Main HV Busbars (BUSBAR-1, BUSBAR-2)
       - 0.25 mm (lw = 25) : Outer sheet frame & outer title block border
  3. Strict Senoko Reference Equipment Symbols (defined as reusable DXF BLOCKs & exact geometry):
       - CB (-Q01): open blade + 'x' cross contact + spring square + (M) motor drive
       - DS (-Q1/-Q2/-Q91): T-bar fixed contact + open blade + (M) motor drive
       - Maint. ES (-Q1.1/-Q61.1/-Q53/-Q15): T-bar + open blade + dashed link + 3-bar earth + (M)
       - High-Speed Make-Proof FES (-Q81): ES blade/T-bar/dashed earth + spring square + (M)
       - CT (-CT1/-CT2): stacked touching open circles + solid P1/P2 polarity dots + numbered taps
       - VT (-T5/-T15) + Isolator (-Q65/-Q66): disconnectable plug isolator + 4-circle clover VT
       - GIS Cable Sealing End (-Z1): GIS test/interface flange + open cone termination
       - SF6-to-Air OHL Bushing (-Z1) & ZnO Surge Arrester (-F1)
       - Rotated vertical Bay Identification Box (=E01..=E08)
  4. White Flat Tables Only (zero colored fills, zero shaded headers, 0.00 mm inner grid).
  5. 100% Arial Font Everywhere (DXF STYLE ARIAL/ARIAL_BOLD -> embedded Windows Arial TTF in PDF).

Zero external CAD/MCP dependencies (requires only Python stdlib + PyMuPDF for PDF publish).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
import pymupdf

AUTOCAD_BLOCKS_JSON = Path(__file__).resolve().parent.parent / "resources" / "autocad_sld_blocks.json"
DEFAULT_CAD_BLOCK_SCALE = 0.0052  # Converts native AutoCAD block units (~1641 CB, 500/CT core) to ISO A3 mm

# Exact native AutoCAD 2026 primary-terminal & visual-envelope constants (Rev 17)
# IMPORTANT: '1. Circuit Breaker' motor (M) extends to -1641.25, while its bottom primary
# conductor terminal ends at -1350.00! Always connect primary trunks to BLOCK_CB_PRIMARY_SPAN.
BLOCK_CB_PRIMARY_SPAN = 1350.0
BLOCK_CB_VISUAL_SPAN = 1641.25
BLOCK_DS_PRIMARY_SPAN = 1417.504
BLOCK_CT_CORE_STEP = 500.0
BLOCK_ES_MOTOR_TOP = 1146.25      # Top of (M) motor circle above tap (0,0) on -Q1.1/-Q61.1/-Q15/-Q81
BLOCK_ES_BOTTOM_MARGIN = 200.0    # Earth bar bottom extent below tap (0,0)

# Compact Rev 17 ANSI SYMBOL 4-column table widths (eliminating dead whitespace, total = 62.0 mm)
ANSI_TABLE_COL_WIDTHS_COMPACT = [9.5, 21.5, 9.5, 21.5]
DEFAULT_GAS_BARRIER_GAP_MM = 2.0  # Uniform symmetric clearance between gas barrier and nearest symbol edge

# ISO A3 Landscape in millimeters (AutoCAD native WCS)
A3_W_MM = 420.0
A3_H_MM = 297.0
MM_TO_PT = 72.0 / 25.4

# Strict AutoCAD lineweights (DXF code 370, in 1/100 mm)
LW_HAIRLINE = 0     # 0.00 mm -> All lines, symbols, inner title block & table grids
LW_BUSBAR = 15      # 0.15 mm -> Main HV/MV/LV Busbars (BUSBAR-1, BUSBAR-2)
LW_CB_MAIN = 18     # 0.18 mm -> Exact 0.50 pt LV main CB symbol power-path strokes
LW_OUTER_TB = 25    # 0.25 mm -> Outer drawing border & outer title block frame

# PDF plot widths corresponding to AutoCAD 0.00 mm / 0.15 mm / 0.18 mm / 0.25 mm
PDF_LW_MAP = {
    0: 0.15,                    # AutoCAD 0.00 mm hairline plot width
    15: 0.15 * MM_TO_PT,        # Exact 0.15 mm = 0.4252 pt
    18: 0.50,                   # Exact 0.50 pt (LV main CB symbol)
    25: 0.25 * MM_TO_PT,        # Exact 0.25 mm = 0.7087 pt
}

ARIAL_REG_PATH = Path(r"C:\Windows\Fonts\arial.ttf")
ARIAL_BOLD_PATH = Path(r"C:\Windows\Fonts\arialbd.ttf")


def _pt_to_mm_x(x_pt: float) -> float:
    return x_pt * (25.4 / 72.0)


def _pt_to_mm_y(y_pt_topdown: float) -> float:
    """Convert top-down PDF points on A3 (842 pt) to bottom-up CAD millimeters (297 mm)."""
    return A3_H_MM - y_pt_topdown * (25.4 / 72.0)


class DXFDocument:
    """Pure-Python AutoCAD R2000 (AC1015) DXF writer with exact lineweights, Arial styles & blocks."""

    def __init__(self, width_mm: float = A3_W_MM, height_mm: float = A3_H_MM, no_bold: bool = False) -> None:
        self.width_mm = width_mm
        self.height_mm = height_mm
        self.no_bold = no_bold
        self._handle = 0x100
        self.layers: Dict[str, Dict] = {}
        self.blocks: Dict[str, List[Dict]] = {}
        self.entities: List[Dict] = []

        # Standard layers enforcing exact AutoCAD lineweights (0.00 / 0.15 / 0.25 mm)
        self.add_layer("0", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)
        self.add_layer("OUTER_TITLEBLOCK", color=7, ltype="CONTINUOUS", lw=LW_OUTER_TB)
        self.add_layer("INNER_TITLEBLOCK", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)
        self.add_layer("BUSBAR", color=7, ltype="CONTINUOUS", lw=LW_BUSBAR)
        self.add_layer("PRIMARY", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)
        self.add_layer("EQUIPMENT", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)
        self.add_layer("TABLES", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)
        self.add_layer("TEXT", color=7, ltype="CONTINUOUS", lw=LW_HAIRLINE)

        # Load Arial metrics for accurate word wrapping & text alignment
        self._font_reg = pymupdf.Font(fontfile=str(ARIAL_REG_PATH)) if ARIAL_REG_PATH.exists() else pymupdf.Font("helv")
        self._font_bold = pymupdf.Font(fontfile=str(ARIAL_BOLD_PATH)) if ARIAL_BOLD_PATH.exists() else pymupdf.Font("hebo")

    def _next_handle(self) -> str:
        self._handle += 1
        return f"{self._handle:X}"

    def add_layer(self, name: str, color: int = 7, ltype: str = "CONTINUOUS", lw: int = LW_HAIRLINE) -> None:
        self.layers[name] = {"name": name, "color": color, "ltype": ltype, "lw": lw}

    def text_width_mm(self, s: str, height_mm: float, bold: bool = False) -> float:
        f = self._font_bold if (bold and not self.no_bold) else self._font_reg
        # In PDF/TrueType, em-size font size ~= cap-height / 0.72; CAD text height = cap-height
        # Use direct pt-equivalent scaling so DXF & published PDF metrics stay tightly locked
        return f.text_length(s, fontsize=height_mm * MM_TO_PT) / MM_TO_PT

    @staticmethod
    def cb_primary_bottom(y_top: float, scale: float) -> float:
        """Exact Y of bottom primary conductor terminal of '1. Circuit Breaker' (-1350.0 native units)."""
        return y_top - BLOCK_CB_PRIMARY_SPAN * scale

    @staticmethod
    def ds_primary_bottom(y_top: float, scale: float) -> float:
        """Exact Y of bottom primary conductor terminal of '2. Disconnecting Switch' (-1417.504 native units)."""
        return y_top - BLOCK_DS_PRIMARY_SPAN * scale

    @staticmethod
    def ct_primary_bottom(y_top: float, n_cores: int, scale: float) -> float:
        """Exact Y of bottom primary conductor terminal of '8. CT / R-CT (nC)' (-(n+1)*500 native units)."""
        return y_top - (n_cores + 1) * BLOCK_CT_CORE_STEP * scale

    @staticmethod
    def es_motor_top_y(y_tap: float, scale: float) -> float:
        """Exact Y of the top edge of the (M) motor circle above tap (0,0) on ES/HSES blocks."""
        return y_tap + BLOCK_ES_MOTOR_TOP * scale

    # ------------------------------------------------------------------
    # Entity builders (target either model space or a named DXF BLOCK)
    # ------------------------------------------------------------------
    def _target(self, block: Optional[str]) -> List[Dict]:
        if block is None:
            return self.entities
        return self.blocks.setdefault(block, [])

    def add_line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        layer: str = "PRIMARY",
        lw: Optional[int] = None,
        ltype: str = "CONTINUOUS",
        block: Optional[str] = None,
    ) -> None:
        eff_lw = self.layers[layer]["lw"] if lw is None else lw
        self._target(block).append({
            "type": "LINE",
            "layer": layer,
            "lw": eff_lw,
            "ltype": ltype,
            "x1": x1, "y1": y1, "x2": x2, "y2": y2,
        })

    def add_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        layer: str = "TABLES",
        lw: Optional[int] = None,
        ltype: str = "CONTINUOUS",
        block: Optional[str] = None,
    ) -> None:
        eff_lw = self.layers[layer]["lw"] if lw is None else lw
        self._target(block).append({
            "type": "LWPOLYLINE",
            "layer": layer,
            "lw": eff_lw,
            "ltype": ltype,
            "closed": True,
            "pts": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
        })

    def add_polyline(
        self,
        pts: Sequence[Tuple[float, float]],
        closed: bool = False,
        layer: str = "EQUIPMENT",
        lw: Optional[int] = None,
        ltype: str = "CONTINUOUS",
        block: Optional[str] = None,
    ) -> None:
        eff_lw = self.layers[layer]["lw"] if lw is None else lw
        self._target(block).append({
            "type": "LWPOLYLINE",
            "layer": layer,
            "lw": eff_lw,
            "ltype": ltype,
            "closed": closed,
            "pts": list(pts),
        })

    def add_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        layer: str = "EQUIPMENT",
        lw: Optional[int] = None,
        block: Optional[str] = None,
    ) -> None:
        eff_lw = self.layers[layer]["lw"] if lw is None else lw
        self._target(block).append({
            "type": "CIRCLE",
            "layer": layer,
            "lw": eff_lw,
            "cx": cx, "cy": cy, "r": r,
        })

    def add_dot(
        self,
        cx: float,
        cy: float,
        r: float = 0.48,
        layer: str = "EQUIPMENT",
        block: Optional[str] = None,
    ) -> None:
        """Filled solid node / polarity dot using DXF SOLID octagon + circle."""
        n = 8
        pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        # Fan triangles as 4-point SOLIDs (p0, p1, p2, p2)
        for i in range(n):
            p1 = pts[i]
            p2 = pts[(i + 1) % n]
            self._target(block).append({
                "type": "SOLID",
                "layer": layer,
                "lw": LW_HAIRLINE,
                "pts": [(cx, cy), p1, p2, p2],
            })

    def add_solid_tri(
        self,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        p3: Tuple[float, float],
        layer: str = "EQUIPMENT",
        block: Optional[str] = None,
    ) -> None:
        self._target(block).append({
            "type": "SOLID",
            "layer": layer,
            "lw": LW_HAIRLINE,
            "pts": [p1, p2, p3, p3],
        })

    def add_text(
        self,
        x: float,
        y: float,
        text: str,
        height_mm: float = 1.6,
        bold: bool = False,
        halign: str = "left",    # left | center | right
        valign: str = "baseline",  # baseline | middle | top
        rotation: float = 0.0,
        layer: str = "TEXT",
        block: Optional[str] = None,
    ) -> None:
        if not text:
            return
        use_bold = bold and not self.no_bold
        self._target(block).append({
            "type": "TEXT",
            "layer": layer,
            "lw": LW_HAIRLINE,
            "x": x, "y": y,
            "text": str(text),
            "height": height_mm,
            "style": "ARIAL_BOLD" if use_bold else "ARIAL",
            "halign": halign,
            "valign": valign,
            "rotation": rotation,
        })

    def add_insert(
        self,
        block_name: str,
        x: float,
        y: float,
        sx: float = 1.0,
        sy: float = 1.0,
        rotation: float = 0.0,
        layer: str = "EQUIPMENT",
    ) -> None:
        self.entities.append({
            "type": "INSERT",
            "layer": layer,
            "lw": LW_HAIRLINE,
            "name": block_name,
            "x": x, "y": y, "sx": sx, "sy": sy, "rotation": rotation,
        })

    # ------------------------------------------------------------------
    # Register Official AutoCAD 2026 Insert Block Library (from resources/autocad_sld_blocks.json)
    # ------------------------------------------------------------------
    def register_autocad_insert_blocks(self, scale: float = DEFAULT_CAD_BLOCK_SCALE) -> List[str]:
        """
        Load all 17 official AutoCAD 2026 Insert Ribbon blocks (extracted from the user's
        live AutoCAD 2026 GIS Tinga-Tinga / Senoko Protection SLD session) directly from
        `resources/autocad_sld_blocks.json` at `scale` mm/unit, strictly at 0.00 mm lineweight
        and 100% Arial font.

        Official block names registered:
          - '1. Circuit Breaker'
          - '2. Disconnecting Switch', '2. Disconnecting Switch reverse', '2. Disconnecting Switch (R)'
          - '3. ISOLATED EARTHING SWITCH'
          - '4. NON-ISOLATED EARTHING SWITCH'
          - '5. HIGH-SPEED EARTHING SWITCH'
          - '6. CVT', '6. CVT (L)'
          - '7. CVT (2 OUTGOING)'
          - '8. CT (2C)', '8. CT (3C)', '8. CT (4C)', '8. CT (5C)'
          - '8. R-CT (2C)', '8. R-CT (3C)', '8. R-CT (4C)', '8. R-CT (5C)'
          - 'ATS'
        Plus GIS termination & arrester helper blocks (`SYM_GIS_CABLE_Z1`, `SYM_GIS_OHL_Z1`, `SYM_ARRESTER_R`).
        """
        data = json.loads(AUTOCAD_BLOCKS_JSON.read_text(encoding="utf-8"))
        registered: List[str] = []

        def _emit_json_block(bname: str, ents: Sequence[Dict], sx: float, sy: float) -> None:
            for e in ents:
                t = e["type"]
                lt_raw = str(e.get("ltype", "CONTINUOUS")).upper()
                ltype = "DASHED" if ("DASH" in lt_raw or "ISO" in lt_raw) else "CONTINUOUS"
                if t == "LINE":
                    self.add_line(e["x1"] * sx, e["y1"] * sy, e["x2"] * sx, e["y2"] * sy, layer="EQUIPMENT", ltype=ltype, block=bname)
                elif t == "CIRCLE":
                    self.add_circle(e["cx"] * sx, e["cy"] * sy, e["r"] * abs(sx), layer="EQUIPMENT", block=bname)
                elif t == "DOT":
                    self.add_dot(e["cx"] * sx, e["cy"] * sy, r=max(0.28, e["r"] * abs(sx)), layer="EQUIPMENT", block=bname)
                elif t == "LWPOLYLINE":
                    pts = [(p[0] * sx, p[1] * sy) for p in e["pts"]]
                    self.add_polyline(pts, closed=bool(e.get("closed", False)), layer="EQUIPMENT", ltype=ltype, block=bname)
                elif t == "TEXT":
                    txt_s = e["text"]
                    h_mm = max(0.85, e["height"] * abs(sy))
                    # Keep motor 'M' big, crisp & centered inside its circle (~80% fill, zero overlap with circle!)
                    if txt_s.strip() == "M":
                        self.add_text(e["x"] * sx, e["y"] * sy, "M", height_mm=h_mm * 1.45, halign="center", valign="middle", layer="TEXT", block=bname)
                    else:
                        al = "right" if sx > 0 else "left"
                        self.add_text(e["x"] * sx, e["y"] * sy, txt_s, height_mm=h_mm * 1.15, halign=al, valign="middle", layer="TEXT", block=bname)

        for bname, bdef in data["blocks"].items():
            # ATS is natively ~85 units wide (different unit scale from 1641-unit HV GIS blocks)
            eff_s = scale if bname != "ATS" else 0.14
            _emit_json_block(bname, bdef["entities"], eff_s, eff_s)
            # Add crisp black primary tap node dot on High-Speed Earthing Switch (-Q81) just like -Q1.1/-Q61.1!
            if bname == "5. HIGH-SPEED EARTHING SWITCH":
                self.add_dot(0.0, 0.0, r=max(0.45, 80.0 * eff_s), layer="EQUIPMENT", block=bname)
            registered.append(bname)

        # Mirror-safe convenience variants (upright Arial text, zero mirrored letters!)
        if "2. Disconnecting Switch" in data["blocks"]:
            _emit_json_block("2. Disconnecting Switch (R)", data["blocks"]["2. Disconnecting Switch"]["entities"], -scale, scale)
            registered.append("2. Disconnecting Switch (R)")
        if "3. ISOLATED EARTHING SWITCH" in data["blocks"]:
            _emit_json_block("3. ISOLATED EARTHING SWITCH (R)", data["blocks"]["3. ISOLATED EARTHING SWITCH"]["entities"], -scale, scale)
            registered.append("3. ISOLATED EARTHING SWITCH (R)")
        if "6. CVT" in data["blocks"]:
            _emit_json_block("6. CVT (L)", data["blocks"]["6. CVT"]["entities"], -scale, scale)
            registered.append("6. CVT (L)")

        # Official 1-Core CT Blocks matching exact AutoCAD 2026 '8. R-CT' geometry (for Neutral / NGR / REF CTs!):
        # P1 top (winding side) / P2 bottom (NGR/earth side), span 0 -> -1000 native units, circle r=250 at (0,-500)
        ct1_r_ents = [
            {"type": "LINE", "x1": 0.0, "y1": 0.0, "x2": 0.0, "y2": -1000.0},
            {"type": "CIRCLE", "cx": 0.0, "cy": -500.0, "r": 250.0},
            {"type": "LINE", "x1": 250.0, "y1": -500.0, "x2": 550.0, "y2": -500.0},
            {"type": "DOT", "cx": 0.0, "cy": -187.5, "r": 62.5},
            {"type": "DOT", "cx": 0.0, "cy": -812.5, "r": 62.5},
            {"type": "TEXT", "x": -340.0, "y": -200.0, "text": "P1", "height": 135.0},
            {"type": "TEXT", "x": -340.0, "y": -820.0, "text": "P2", "height": 135.0},
        ]
        _emit_json_block("8. R-CT (1C)", ct1_r_ents, scale, scale)
        _emit_json_block("8. R-CT (1C) (L)", ct1_r_ents, -scale, scale)
        registered.extend(["8. R-CT (1C)", "8. R-CT (1C) (L)"])

        # Companion GIS termination, surge arrester, gas barrier, PD, NGR & Power Transformer blocks
        self._register_companion_gis_blocks()
        return registered

    def _register_companion_gis_blocks(self) -> None:
        """Companion GIS termination (-Z1 Cable Sealing End / OHL Bushing) and Surge Arrester (-F1) blocks at 0.00 mm."""
        # Exact DAMAC 150kV GIS Cable Sealing End (-Z1):
        # Twin GIS cable-box sealing flanges + hollow inverted trapezoid (wider flat top tapering to narrower flat bottom)
        b = "SYM_GIS_CABLE_Z1"
        self.add_line(-2.2, 0.0, 2.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.0, 0.0, -5.4, layer="EQUIPMENT", block=b)
        self.add_line(-2.2, -3.0, 2.2, -3.0, layer="EQUIPMENT", block=b)
        self.add_polyline([(-2.15, -5.4), (2.15, -5.4), (0.92, -8.15), (-0.92, -8.15)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -8.15, 0.0, -11.8, layer="EQUIPMENT", block=b)

        b = "SYM_GIS_OHL_Z1"
        self.add_line(-2.2, 0.0, 2.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -0.8, 0.0, -2.4, layer="EQUIPMENT", block=b)
        self.add_line(-2.2, -3.2, 2.2, -3.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -3.2, 0.0, -11.8, layer="EQUIPMENT", block=b)
        for dy in (-4.8, -6.1, -7.4, -8.7):
            self.add_line(-1.85, dy, 1.85, dy, layer="EQUIPMENT", block=b)

        # Exact DAMAC 150kV GIS Horizontal Surge Arrester (-F1) facing RIGHT:
        # Tap dot + horizontal lead + hollow horizontal rectangle + solid filled triangle pointing to 3-bar earth!
        b = "SYM_ARRESTER_R"
        self.add_dot(0.0, 0.0, r=0.48, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.0, 4.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_rect(4.2, -1.10, 8.4, 1.10, layer="EQUIPMENT", block=b)
        self.add_solid_tri((5.65, 0.62), (5.65, -0.62), (7.10, 0.0), layer="EQUIPMENT", block=b)
        self.add_line(8.4, 0.0, 10.6, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(10.6, -1.45, 10.6, 1.45, layer="EQUIPMENT", block=b)
        self.add_line(11.15, -0.95, 11.15, 0.95, layer="EQUIPMENT", block=b)
        self.add_line(11.70, -0.48, 11.70, 0.48, layer="EQUIPMENT", block=b)

        # GIS Gas-Tight Compartment Separation (exact reference: single crisp solid perpendicular bar across conductor)
        # Horizontal bar across a vertical conductor:
        b = "SYM_GAS_BARRIER_H"
        self.add_solid_tri((-2.1, -0.14), (2.1, -0.14), (2.1, 0.14), layer="EQUIPMENT", block=b)
        self.add_solid_tri((-2.1, -0.14), (2.1, 0.14), (-2.1, 0.14), layer="EQUIPMENT", block=b)

        # Vertical bar across a horizontal busbar / tee branch:
        b = "SYM_GAS_BARRIER_V"
        self.add_solid_tri((-0.14, -2.1), (0.14, -2.1), (0.14, 2.1), layer="EQUIPMENT", block=b)
        self.add_solid_tri((-0.14, -2.1), (0.14, 2.1), (-0.14, 2.1), layer="EQUIPMENT", block=b)

        # UHF Partial Discharge (PD) Sensor — exact reference symbol:
        # Solid dot on conductor + small capacitive gap + T-plate + stem + outer solid dot + 'PD' on top!
        # Branching UP from horizontal busbar:
        b = "SYM_PD_U"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.90, 0.95, 0.90, 0.95, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.95, 0.0, 2.35, layer="EQUIPMENT", block=b)
        self.add_dot(0.0, 2.50, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(0.0, 3.80, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching DOWN from horizontal busbar (with 'PD' on top of symbol above busbar):
        b = "SYM_PD_D"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.90, -0.95, 0.90, -0.95, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -0.95, 0.0, -2.35, layer="EQUIPMENT", block=b)
        self.add_dot(0.0, -2.50, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(0.0, 1.35, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching RIGHT from vertical bay conductor (with 'PD' on top of symbol):
        b = "SYM_PD_R"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(0.95, -0.90, 0.95, 0.90, layer="EQUIPMENT", block=b)
        self.add_line(0.95, 0.0, 2.35, 0.0, layer="EQUIPMENT", block=b)
        self.add_dot(2.50, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(1.65, 1.75, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching LEFT from vertical bay conductor (with 'PD' on top of symbol):
        b = "SYM_PD_L"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.95, -0.90, -0.95, 0.90, layer="EQUIPMENT", block=b)
        self.add_line(-0.95, 0.0, -2.35, 0.0, layer="EQUIPMENT", block=b)
        self.add_dot(-2.50, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(-1.65, 1.75, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # IEC 60617 Neutral Grounding Resistor (NGR) block — top terminal (0,0), bottom terminal (0,-4.0)
        b = "SYM_NGR"
        self.add_rect(-0.90, -4.0, 0.90, 0.0, layer="EQUIPMENT", block=b)

        # BIG Two-Winding Power Transformer (YNyn0+d, IEC 60617) — HV tap (0,0), LV exit (0,-19.8)
        # Neutral horizontal taps extend ALL THE WAY to the exact star apex (cx, cy) of both Y windings!
        # Stabilizing tertiary delta (+d) is enclosed in its own circle overlapping BOTH HV & LV winding circles!
        # External HV NGR + official 8. R-CT (1C) blocks attach cleanly at HV neutral exit (+4.2, -6.2).
        b = "SYM_TX_2W_YNyn0d"
        self.add_line(0.0, 0.0, 0.0, -2.0, layer="EQUIPMENT", block=b)
        # HV circle (center 0, -6.2, r=4.2) + internal Y + OLTC diagonal arrow (clear of +d circle!)
        self.add_circle(0.0, -6.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, 0.0, -4.3, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, -1.65, -7.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, 1.65, -7.15, layer="EQUIPMENT", block=b)
        # HV neutral horizontal line extending ALL THE WAY from Y star apex (0, -6.2) out to circle edge (+4.2, -6.2)!
        self.add_line(0.0, -6.2, 4.2, -6.2, layer="EQUIPMENT", block=b)
        self.add_line(-4.4, -6.5, 4.4, -3.3, layer="EQUIPMENT", block=b)
        self.add_solid_tri((4.78, -3.16), (3.55, -3.14), (3.92, -4.10), layer="EQUIPMENT", block=b)
        # LV circle (center 0, -13.2, r=4.2) + internal y + neutral earth line ALL THE WAY from y star apex (0, -13.2)!
        self.add_circle(0.0, -13.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, 0.0, -11.3, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, -1.65, -14.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, 1.65, -14.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, -6.2, -13.2, layer="EQUIPMENT", block=b)
        self.add_line(-6.2, -13.2, -6.2, -15.6, layer="EQUIPMENT", block=b)
        self.add_line(-7.25, -15.6, -5.15, -15.6, layer="EQUIPMENT", block=b)
        self.add_line(-6.88, -16.10, -5.52, -16.10, layer="EQUIPMENT", block=b)
        self.add_line(-6.52, -16.60, -5.88, -16.60, layer="EQUIPMENT", block=b)
        # Buried stabilizing tertiary delta (+d) circle overlapping BOTH HV & LV winding circles!
        # Center (-4.55, -9.7), r=2.85 -> dist to HV & LV centers = 5.74 < 4.2+2.85 = 7.05 (1.31 mm symmetric overlap!)
        self.add_circle(-4.55, -9.7, 2.85, layer="EQUIPMENT", block=b)
        self.add_polyline([(-4.95, -8.73), (-6.00, -10.55), (-3.90, -10.55)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -17.4, 0.0, -19.8, layer="EQUIPMENT", block=b)

        # BIG Three-Winding Power Transformer (Dyn1yn1, IEC 60617) — HV tap (0,0), LV1 (-4.4,-20.5), LV2 (+4.4,-20.5)
        # LV1 & LV2 neutral horizontal lines extend ALL THE WAY to the exact star apex of each y winding!
        # External LV1/LV2 NGR + official 8. R-CT (1C) blocks attach cleanly at (-7.25, -12.7) and (+7.25, -12.7).
        b = "SYM_TX_3W_Dyn1yn1"
        self.add_line(0.0, 0.0, 0.0, -2.0, layer="EQUIPMENT", block=b)
        # HV circle (center 0, -6.2, r=4.2) + internal Delta (D) + OLTC diagonal arrow
        self.add_circle(0.0, -6.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_polyline([(0.0, -4.3), (-1.75, -7.3), (1.75, -7.3)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(-4.6, -8.8, 4.3, -3.5, layer="EQUIPMENT", block=b)
        self.add_solid_tri((4.65, -3.28), (3.45, -3.45), (4.00, -4.35), layer="EQUIPMENT", block=b)
        # LV1 circle (bottom-left -3.45, -12.7, r=3.8) + internal y + neutral line ALL THE WAY from (-3.45, -12.7) left!
        self.add_circle(-3.45, -12.7, 3.8, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -3.45, -11.0, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -4.92, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -1.98, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -7.25, -12.7, layer="EQUIPMENT", block=b)
        # LV2 circle (bottom-right +3.45, -12.7, r=3.8) + internal y + neutral line ALL THE WAY from (+3.45, -12.7) right!
        self.add_circle(3.45, -12.7, 3.8, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 3.45, -11.0, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 1.98, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 4.92, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 7.25, -12.7, layer="EQUIPMENT", block=b)
        # Straight vertical twin LV outgoing leads at x = -3.45 and x = +3.45 down to y = -20.5 (zero jogs!)
        self.add_line(-3.45, -16.5, -3.45, -20.5, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -16.5, 3.45, -20.5, layer="EQUIPMENT", block=b)

    def register_senoko_symbol_blocks(self) -> None:
        """
        Register the official AutoCAD 2026 Insert Ribbon blocks (primary) plus legacy aliases
        so all callers automatically inherit the exact AutoCAD 2026 block geometry.
        """
        if AUTOCAD_BLOCKS_JSON.exists():
            self.register_autocad_insert_blocks()
        # Keep legacy compatibility blocks if any external script references SYM_* names directly
        self._register_legacy_aliases()

    def _register_legacy_aliases(self) -> None:
        """Legacy SYM_* compatibility aliases (prefer exact AutoCAD 2026 Insert Ribbon block names)."""
        # 1. SYM_DS_L — Vertical Disconnector, motor (M) on LEFT (origin = vertical center (0,0), span y = -4.0..+4.0 mm)
        b = "SYM_DS_L"
        self.add_line(0, 4.0, 0, 1.5, layer="EQUIPMENT", block=b)
        self.add_line(-1.25, 1.5, 1.25, 1.5, layer="EQUIPMENT", block=b)        # T-bar fixed contact
        self.add_line(0, -1.5, -2.0, 1.85, layer="EQUIPMENT", block=b)          # Open blade leaning up-left
        self.add_line(0, -1.5, 0, -4.0, layer="EQUIPMENT", block=b)
        self.add_line(-1.0, 0.15, -3.5, 0.15, layer="EQUIPMENT", block=b)       # Mechanical linkage to (M)
        self.add_circle(-4.85, 0.15, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(-4.85, 0.15, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 2. SYM_DS_R — Vertical Disconnector, motor (M) on RIGHT
        b = "SYM_DS_R"
        self.add_line(0, 4.0, 0, 1.5, layer="EQUIPMENT", block=b)
        self.add_line(-1.25, 1.5, 1.25, 1.5, layer="EQUIPMENT", block=b)
        self.add_line(0, -1.5, 2.0, 1.85, layer="EQUIPMENT", block=b)
        self.add_line(0, -1.5, 0, -4.0, layer="EQUIPMENT", block=b)
        self.add_line(1.0, 0.15, 3.5, 0.15, layer="EQUIPMENT", block=b)
        self.add_circle(4.85, 0.15, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(4.85, 0.15, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 3. SYM_CB_L — Vertical SF6 Circuit Breaker (-Q01): blade + 'x' cross contact + spring square + (M) below
        # Origin = vertical center (0,0), primary span y = -4.5..+4.5 mm
        b = "SYM_CB_L"
        self.add_line(0, 4.5, 0, 1.8, layer="EQUIPMENT", block=b)
        # Fixed contact 'x' cross
        self.add_line(-0.85, 1.8 - 0.85, 0.85, 1.8 + 0.85, layer="EQUIPMENT", block=b)
        self.add_line(-0.85, 1.8 + 0.85, 0.85, 1.8 - 0.85, layer="EQUIPMENT", block=b)
        # Open CB blade leaning up-left
        self.add_line(0, -1.8, -2.1, 1.8, layer="EQUIPMENT", block=b)
        self.add_line(0, -1.8, 0, -4.5, layer="EQUIPMENT", block=b)
        # Linkage -> stored-energy spring square -> vertical stem down -> (M) motor drive
        self.add_line(-1.05, 0.0, -3.7, 0.0, layer="EQUIPMENT", block=b)
        self.add_rect(-6.5, -1.4, -3.7, 1.4, layer="EQUIPMENT", block=b)
        self.add_line(-5.1, -1.4, -5.1, -3.15, layer="EQUIPMENT", block=b)
        self.add_circle(-5.1, -4.5, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(-5.1, -4.5, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 4. SYM_ES_MAINT_L — Maintenance Earthing Switch branching LEFT from node dot at (0,0)
        b = "SYM_ES_MAINT_L"
        self.add_dot(0, 0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(0, 0, -3.5, 0, layer="EQUIPMENT", block=b)
        self.add_line(-3.5, 0, -6.9, 1.7, layer="EQUIPMENT", block=b)           # Open blade leaning up-left
        self.add_line(-7.2, -1.1, -7.2, 1.1, layer="EQUIPMENT", block=b)        # Vertical T-bar fixed contact
        self.add_line(-7.2, 0, -11.4, 0, layer="EQUIPMENT", ltype="DASHED", block=b)  # Dashed earth link
        # 3-bar vertical IEC earth pointing left
        self.add_line(-11.4, -1.65, -11.4, 1.65, layer="EQUIPMENT", block=b)
        self.add_line(-12.2, -1.05, -12.2, 1.05, layer="EQUIPMENT", block=b)
        self.add_line(-13.0, -0.45, -13.0, 0.45, layer="EQUIPMENT", block=b)
        # Motor (M) below blade midpoint
        self.add_line(-5.2, 0.85, -5.2, -2.55, layer="EQUIPMENT", block=b)
        self.add_circle(-5.2, -3.9, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(-5.2, -3.9, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 5. SYM_ES_FES_L — High-Speed Make-Proof Earthing Switch (-Q81) branching LEFT from (0,0)
        # Exact Senoko -Q81: ES blade + T-bar + dashed earth + spring square + horizontal link to (M)
        b = "SYM_ES_FES_L"
        self.add_dot(0, 0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(0, 0, -3.5, 0, layer="EQUIPMENT", block=b)
        self.add_line(-3.5, 0, -6.9, 1.7, layer="EQUIPMENT", block=b)
        self.add_line(-7.2, -1.1, -7.2, 1.1, layer="EQUIPMENT", block=b)
        self.add_line(-7.2, 0, -11.4, 0, layer="EQUIPMENT", ltype="DASHED", block=b)
        self.add_line(-11.4, -1.65, -11.4, 1.65, layer="EQUIPMENT", block=b)
        self.add_line(-12.2, -1.05, -12.2, 1.05, layer="EQUIPMENT", block=b)
        self.add_line(-13.0, -0.45, -13.0, 0.45, layer="EQUIPMENT", block=b)
        # Vertical link down to spring square + horizontal link right to (M)
        self.add_line(-5.2, 0.85, -5.2, -2.4, layer="EQUIPMENT", block=b)
        self.add_rect(-6.5, -5.0, -3.9, -2.4, layer="EQUIPMENT", block=b)
        self.add_line(-3.9, -3.7, -2.85, -3.7, layer="EQUIPMENT", block=b)
        self.add_circle(-1.5, -3.7, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(-1.5, -3.7, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 6. SYM_BB_ES_DOWN — Vertical Busbar Earthing Switch (-Q15, right end of busbar pointing down)
        b = "SYM_BB_ES_DOWN"
        self.add_dot(0, 0, r=0.5, layer="EQUIPMENT", block=b)
        self.add_line(0, 0, 0, -2.8, layer="EQUIPMENT", block=b)
        self.add_line(0, -2.8, -1.65, -6.0, layer="EQUIPMENT", block=b)
        self.add_line(-1.1, -6.3, 1.1, -6.3, layer="EQUIPMENT", block=b)
        self.add_line(0, -6.3, 0, -9.8, layer="EQUIPMENT", ltype="DASHED", block=b)
        self.add_line(-1.6, -9.8, 1.6, -9.8, layer="EQUIPMENT", block=b)
        self.add_line(-1.0, -10.55, 1.0, -10.55, layer="EQUIPMENT", block=b)
        self.add_line(-0.45, -11.3, 0.45, -11.3, layer="EQUIPMENT", block=b)
        self.add_line(-0.8, -4.4, 2.35, -4.4, layer="EQUIPMENT", block=b)
        self.add_circle(3.7, -4.4, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(3.7, -4.4, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 7. SYM_BB_ES_UP — Vertical Busbar Earthing Switch pointing UP
        b = "SYM_BB_ES_UP"
        self.add_dot(0, 0, r=0.5, layer="EQUIPMENT", block=b)
        self.add_line(0, 0, 0, 2.8, layer="EQUIPMENT", block=b)
        self.add_line(0, 2.8, -1.65, 6.0, layer="EQUIPMENT", block=b)
        self.add_line(-1.1, 6.3, 1.1, 6.3, layer="EQUIPMENT", block=b)
        self.add_line(0, 6.3, 0, 9.8, layer="EQUIPMENT", ltype="DASHED", block=b)
        self.add_line(-1.6, 9.8, 1.6, 9.8, layer="EQUIPMENT", block=b)
        self.add_line(-1.0, 10.55, 1.0, 10.55, layer="EQUIPMENT", block=b)
        self.add_line(-0.45, 11.3, 0.45, 11.3, layer="EQUIPMENT", block=b)
        self.add_line(-0.8, 4.4, 2.35, 4.4, layer="EQUIPMENT", block=b)
        self.add_circle(3.7, 4.4, 1.35, layer="EQUIPMENT", block=b)
        self.add_text(3.7, 4.4, "M", height_mm=1.45, halign="center", valign="middle", layer="TEXT", block=b)

        # 8. SYM_VT_CLOVER_L — Exact Senoko Multi-Winding VT (-T5/-T15) + Isolator (-Q65/-Q66) branching LEFT from (0,0)
        b = "SYM_VT_CLOVER_L"
        self.add_dot(0, 0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(0, 0, -2.6, 0, layer="EQUIPMENT", block=b)
        # Disconnectable VT plug/isolator (-Q65 / -Q66)
        self.add_line(-2.6, -1.0, -2.6, 1.0, layer="EQUIPMENT", block=b)
        self.add_line(-4.3, -1.0, -4.3, 1.0, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -1.05, -3.45, -2.9, layer="EQUIPMENT", block=b)
        self.add_line(-4.35, -2.9, -2.55, -2.9, layer="EQUIPMENT", block=b)
        self.add_line(-4.3, 0, -6.1, 0, layer="EQUIPMENT", block=b)
        # 4 interlocking clover circles (1 primary + 3 secondary windings)
        self.add_circle(-7.35, 0.0, 1.25, layer="EQUIPMENT", block=b)           # Primary
        self.add_circle(-8.85, 1.05, 1.12, layer="EQUIPMENT", block=b)          # W1 top
        self.add_circle(-8.85, -1.05, 1.12, layer="EQUIPMENT", block=b)         # W2 bottom
        self.add_circle(-9.85, 0.0, 1.12, layer="EQUIPMENT", block=b)           # W3 outer
        # Tiny earth reference stub on outer side
        self.add_line(-10.97, 0.0, -11.9, 0.0, layer="EQUIPMENT", block=b)

        # 9. SYM_GIS_CABLE_Z1 — Exact DAMAC 150kV GIS Cable Sealing End (-Z1): twin flanges + inverted trapezoid pointing DOWN from (0,0)
        b = "SYM_GIS_CABLE_Z1"
        self.add_line(-2.2, 0.0, 2.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.0, 0.0, -5.4, layer="EQUIPMENT", block=b)
        self.add_line(-2.2, -3.0, 2.2, -3.0, layer="EQUIPMENT", block=b)
        self.add_polyline([(-2.15, -5.4), (2.15, -5.4), (0.92, -8.15), (-0.92, -8.15)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -8.15, 0.0, -11.8, layer="EQUIPMENT", block=b)

        # 10. SYM_GIS_OHL_Z1 — Matching GIS Flange + Monochrome SF6/Air Bushing pointing DOWN from (0,0)
        b = "SYM_GIS_OHL_Z1"
        self.add_line(-2.2, 0.0, 2.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -0.8, 0.0, -2.4, layer="EQUIPMENT", block=b)
        self.add_line(-2.2, -3.2, 2.2, -3.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -3.2, 0.0, -11.8, layer="EQUIPMENT", block=b)
        for dy in (-4.8, -6.1, -7.4, -8.7):
            self.add_line(-1.85, dy, 1.85, dy, layer="EQUIPMENT", block=b)

        # 11. SYM_ARRESTER_R — Monochrome ZnO Surge Arrester branching RIGHT from (0,0)
        # Exact DAMAC 150kV GIS Horizontal Surge Arrester (-F1) facing RIGHT:
        # Tap dot + horizontal lead + hollow horizontal rectangle + solid filled triangle pointing to 3-bar earth!
        b = "SYM_ARRESTER_R"
        self.add_dot(0.0, 0.0, r=0.48, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.0, 4.2, 0.0, layer="EQUIPMENT", block=b)
        self.add_rect(4.2, -1.10, 8.4, 1.10, layer="EQUIPMENT", block=b)
        self.add_solid_tri((5.65, 0.62), (5.65, -0.62), (7.10, 0.0), layer="EQUIPMENT", block=b)
        self.add_line(8.4, 0.0, 10.6, 0.0, layer="EQUIPMENT", block=b)
        self.add_line(10.6, -1.45, 10.6, 1.45, layer="EQUIPMENT", block=b)
        self.add_line(11.15, -0.95, 11.15, 0.95, layer="EQUIPMENT", block=b)
        self.add_line(11.70, -0.48, 11.70, 0.48, layer="EQUIPMENT", block=b)

        # GIS Gas-Tight Compartment Separation (exact reference: single crisp solid perpendicular bar across conductor)
        # Horizontal bar across a vertical conductor:
        b = "SYM_GAS_BARRIER_H"
        self.add_solid_tri((-2.1, -0.14), (2.1, -0.14), (2.1, 0.14), layer="EQUIPMENT", block=b)
        self.add_solid_tri((-2.1, -0.14), (2.1, 0.14), (-2.1, 0.14), layer="EQUIPMENT", block=b)

        # Vertical bar across a horizontal busbar / tee branch:
        b = "SYM_GAS_BARRIER_V"
        self.add_solid_tri((-0.14, -2.1), (0.14, -2.1), (0.14, 2.1), layer="EQUIPMENT", block=b)
        self.add_solid_tri((-0.14, -2.1), (0.14, 2.1), (-0.14, 2.1), layer="EQUIPMENT", block=b)

        # UHF Partial Discharge (PD) Sensor — exact reference symbol:
        # Solid dot on conductor + small capacitive gap + T-plate + stem + outer solid dot + 'PD' on top!
        # Branching UP from horizontal busbar:
        b = "SYM_PD_U"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.90, 0.95, 0.90, 0.95, layer="EQUIPMENT", block=b)
        self.add_line(0.0, 0.95, 0.0, 2.35, layer="EQUIPMENT", block=b)
        self.add_dot(0.0, 2.50, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(0.0, 3.80, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching DOWN from horizontal busbar (with 'PD' on top of symbol above busbar):
        b = "SYM_PD_D"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.90, -0.95, 0.90, -0.95, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -0.95, 0.0, -2.35, layer="EQUIPMENT", block=b)
        self.add_dot(0.0, -2.50, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(0.0, 1.35, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching RIGHT from vertical bay conductor (with 'PD' on top of symbol):
        b = "SYM_PD_R"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(0.95, -0.90, 0.95, 0.90, layer="EQUIPMENT", block=b)
        self.add_line(0.95, 0.0, 2.35, 0.0, layer="EQUIPMENT", block=b)
        self.add_dot(2.50, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(1.65, 1.75, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # Branching LEFT from vertical bay conductor (with 'PD' on top of symbol):
        b = "SYM_PD_L"
        self.add_dot(0.0, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_line(-0.95, -0.90, -0.95, 0.90, layer="EQUIPMENT", block=b)
        self.add_line(-0.95, 0.0, -2.35, 0.0, layer="EQUIPMENT", block=b)
        self.add_dot(-2.50, 0.0, r=0.45, layer="EQUIPMENT", block=b)
        self.add_text(-1.65, 1.75, "PD", height_mm=0.95, halign="center", valign="middle", layer="TEXT", block=b)

        # IEC 60617 Neutral Grounding Resistor (NGR) block — top terminal (0,0), bottom terminal (0,-4.0)
        b = "SYM_NGR"
        self.add_rect(-0.90, -4.0, 0.90, 0.0, layer="EQUIPMENT", block=b)

        # BIG Two-Winding Power Transformer (YNyn0+d, IEC 60617) — HV tap (0,0), LV exit (0,-19.8)
        # Neutral horizontal taps extend ALL THE WAY to the exact star apex (cx, cy) of both Y windings!
        # Stabilizing tertiary delta (+d) is enclosed in its own circle overlapping BOTH HV & LV winding circles!
        # External HV NGR + official 8. R-CT (1C) blocks attach cleanly at HV neutral exit (+4.2, -6.2).
        b = "SYM_TX_2W_YNyn0d"
        self.add_line(0.0, 0.0, 0.0, -2.0, layer="EQUIPMENT", block=b)
        # HV circle (center 0, -6.2, r=4.2) + internal Y + OLTC diagonal arrow (clear of +d circle!)
        self.add_circle(0.0, -6.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, 0.0, -4.3, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, -1.65, -7.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -6.2, 1.65, -7.15, layer="EQUIPMENT", block=b)
        # HV neutral horizontal line extending ALL THE WAY from Y star apex (0, -6.2) out to circle edge (+4.2, -6.2)!
        self.add_line(0.0, -6.2, 4.2, -6.2, layer="EQUIPMENT", block=b)
        self.add_line(-4.4, -6.5, 4.4, -3.3, layer="EQUIPMENT", block=b)
        self.add_solid_tri((4.78, -3.16), (3.55, -3.14), (3.92, -4.10), layer="EQUIPMENT", block=b)
        # LV circle (center 0, -13.2, r=4.2) + internal y + neutral earth line ALL THE WAY from y star apex (0, -13.2)!
        self.add_circle(0.0, -13.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, 0.0, -11.3, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, -1.65, -14.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, 1.65, -14.15, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -13.2, -6.2, -13.2, layer="EQUIPMENT", block=b)
        self.add_line(-6.2, -13.2, -6.2, -15.6, layer="EQUIPMENT", block=b)
        self.add_line(-7.25, -15.6, -5.15, -15.6, layer="EQUIPMENT", block=b)
        self.add_line(-6.88, -16.10, -5.52, -16.10, layer="EQUIPMENT", block=b)
        self.add_line(-6.52, -16.60, -5.88, -16.60, layer="EQUIPMENT", block=b)
        # Buried stabilizing tertiary delta (+d) circle overlapping BOTH HV & LV winding circles!
        # Center (-4.55, -9.7), r=2.85 -> dist to HV & LV centers = 5.74 < 4.2+2.85 = 7.05 (1.31 mm symmetric overlap!)
        self.add_circle(-4.55, -9.7, 2.85, layer="EQUIPMENT", block=b)
        self.add_polyline([(-4.95, -8.73), (-6.00, -10.55), (-3.90, -10.55)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(0.0, -17.4, 0.0, -19.8, layer="EQUIPMENT", block=b)

        # BIG Three-Winding Power Transformer (Dyn1yn1, IEC 60617) — HV tap (0,0), LV1 (-4.4,-20.5), LV2 (+4.4,-20.5)
        # LV1 & LV2 neutral horizontal lines extend ALL THE WAY to the exact star apex of each y winding!
        # External LV1/LV2 NGR + official 8. R-CT (1C) blocks attach cleanly at (-7.25, -12.7) and (+7.25, -12.7).
        b = "SYM_TX_3W_Dyn1yn1"
        self.add_line(0.0, 0.0, 0.0, -2.0, layer="EQUIPMENT", block=b)
        # HV circle (center 0, -6.2, r=4.2) + internal Delta (D) + OLTC diagonal arrow
        self.add_circle(0.0, -6.2, 4.2, layer="EQUIPMENT", block=b)
        self.add_polyline([(0.0, -4.3), (-1.75, -7.3), (1.75, -7.3)], closed=True, layer="EQUIPMENT", block=b)
        self.add_line(-4.6, -8.8, 4.3, -3.5, layer="EQUIPMENT", block=b)
        self.add_solid_tri((4.65, -3.28), (3.45, -3.45), (4.00, -4.35), layer="EQUIPMENT", block=b)
        # LV1 circle (bottom-left -3.45, -12.7, r=3.8) + internal y + neutral line ALL THE WAY from (-3.45, -12.7) left!
        self.add_circle(-3.45, -12.7, 3.8, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -3.45, -11.0, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -4.92, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -1.98, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(-3.45, -12.7, -7.25, -12.7, layer="EQUIPMENT", block=b)
        # LV2 circle (bottom-right +3.45, -12.7, r=3.8) + internal y + neutral line ALL THE WAY from (+3.45, -12.7) right!
        self.add_circle(3.45, -12.7, 3.8, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 3.45, -11.0, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 1.98, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 4.92, -13.55, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -12.7, 7.25, -12.7, layer="EQUIPMENT", block=b)
        # Straight vertical twin LV outgoing leads at x = -3.45 and x = +3.45 down to y = -20.5 (zero jogs!)
        self.add_line(-3.45, -16.5, -3.45, -20.5, layer="EQUIPMENT", block=b)
        self.add_line(3.45, -16.5, 3.45, -20.5, layer="EQUIPMENT", block=b)

    # ------------------------------------------------------------------
    # High-level SLD Helpers (CT Stack, Bay Box, White Flat Tables, Senoko Frame)
    # ------------------------------------------------------------------
    def draw_ct_stack(
        self,
        x: float,
        y_top: float,
        cores: Sequence[Tuple[str, str]],
        tag: str,
        ratio_lbl: str = "",
        p1_top: bool = True,
        tap_side: str = "right",
        r_mm: float = 1.38,
    ) -> float:
        """
        Exact Senoko CT Stack (0.00 mm):
          - Solid black P1 / P2 dots at top and bottom
          - Touching stacked open circles on vertical conductor
          - Horizontal secondary taps numbered 1..N with concise labels
        Returns y_bottom (mm) after bottom polarity dot.
        """
        step = 2.0 * r_mm + 0.12
        d = 1.0 if tap_side == "right" else -1.0

        y_dot_top = y_top
        y_first = y_dot_top - 2.1
        y_last = y_first - (len(cores) - 1) * step
        y_dot_bot = y_last - 2.1

        r_dot = max(0.28, min(0.45, r_mm * 0.30))
        self.add_dot(x, y_dot_top, r=r_dot, layer="EQUIPMENT")
        self.add_dot(x, y_dot_bot, r=r_dot, layer="EQUIPMENT")
        al_tap = "left" if d > 0 else "right"
        self.add_text(x + d * 1.4, y_dot_top, "P1" if p1_top else "P2", height_mm=1.35, bold=False, halign=al_tap, valign="middle")
        self.add_text(x + d * 1.4, y_dot_bot, "P2" if p1_top else "P1", height_mm=1.35, bold=False, halign=al_tap, valign="middle")

        for i, (cnum, cdesc) in enumerate(cores):
            yc = y_first - i * step
            self.add_circle(x, yc, r_mm, layer="EQUIPMENT")
            self.add_line(x + d * r_mm, yc, x + d * (r_mm + 1.6), yc, layer="EQUIPMENT")
            lbl = f"{cnum}  {cdesc}".strip() if cdesc else str(cnum)
            self.add_text(x + d * (r_mm + 2.1), yc, lbl, height_mm=1.22, halign=al_tap, valign="middle")

        ym = (y_first + y_last) / 2.0
        al_tag = "right" if d > 0 else "left"
        if tag:
            self.add_text(x - d * (r_mm + 1.4), ym + 0.9, tag, height_mm=1.45, bold=False, halign=al_tag, valign="middle")
        if ratio_lbl:
            self.add_text(x - d * (r_mm + 1.4), ym - 1.0, ratio_lbl, height_mm=1.2, bold=False, halign=al_tag, valign="middle")
        return y_dot_bot

    def draw_bay_box(self, cx: float, cy: float, tag: str, w_mm: float = 3.6, h_mm: float = 11.2) -> None:
        """Exact Senoko vertical rotated bay ID box (=D01.A / =E01), 0.00 mm border."""
        self.add_rect(cx - w_mm / 2.0, cy - h_mm / 2.0, cx + w_mm / 2.0, cy + h_mm / 2.0, layer="EQUIPMENT")
        self.add_text(cx, cy, tag, height_mm=2.1, bold=False, halign="center", valign="middle", rotation=90.0)

    def draw_flat_table(
        self,
        x0: float,
        y_top: float,
        col_widths: Sequence[float],
        title: Optional[str],
        headers: Optional[Sequence[str]],
        rows: Sequence[Sequence[str]],
        title_h: float = 4.0,
        hdr_h: float = 3.6,
        row_h: float = 3.4,
        title_sz: float = 1.65,
        hdr_sz: float = 1.35,
        cell_sz: float = 1.25,
        col_aligns: Optional[Sequence[str]] = None,
        pad_x: float = 1.1,
    ) -> float:
        """Pure white flat CAD table using 0.00 mm lines (layer TABLES) and Arial font. Returns y_bottom."""
        tw = sum(col_widths)
        x1 = x0 + tw
        y = y_top

        if title:
            self.add_rect(x0, y - title_h, x1, y, layer="TABLES")
            self.add_text(x0 + tw / 2.0, y - title_h / 2.0, title, height_mm=title_sz, bold=True, halign="center", valign="middle")
            y -= title_h

        if headers:
            self.add_rect(x0, y - hdr_h, x1, y, layer="TABLES")
            cx = x0
            for idx, (cw, h) in enumerate(zip(col_widths, headers)):
                if idx > 0:
                    self.add_line(cx, y, cx, y - hdr_h, layer="TABLES")
                al = col_aligns[idx] if col_aligns else "left"
                tx = cx + pad_x if al == "left" else (cx + cw / 2.0 if al == "center" else cx + cw - pad_x)
                hlines = str(h).split("\n")
                if len(hlines) == 1:
                    self.add_text(tx, y - hdr_h / 2.0, hlines[0], height_mm=hdr_sz, bold=False, halign=al, valign="middle")
                else:
                    step_hl = hdr_sz * 1.25
                    y_start = (y - hdr_h / 2.0) + (len(hlines) - 1) * step_hl / 2.0
                    for hi, hl in enumerate(hlines):
                        self.add_text(tx, y_start - hi * step_hl, hl, height_mm=hdr_sz, bold=False, halign=al, valign="middle")
                cx += cw
            y -= hdr_h

        for r in rows:
            self.add_rect(x0, y - row_h, x1, y, layer="TABLES")
            cx = x0
            for idx, (cw, val) in enumerate(zip(col_widths, r)):
                if idx > 0:
                    self.add_line(cx, y, cx, y - row_h, layer="TABLES")
                al = col_aligns[idx] if col_aligns else "left"
                tx = cx + pad_x if al == "left" else (cx + cw / 2.0 if al == "center" else cx + cw - pad_x)
                vlines = str(val).split("\n")
                if len(vlines) == 1:
                    self.add_text(tx, y - row_h / 2.0, vlines[0], height_mm=cell_sz, bold=False, halign=al, valign="middle")
                else:
                    step_vl = cell_sz * 1.28
                    y_start = (y - row_h / 2.0) + (len(vlines) - 1) * step_vl / 2.0
                    for vi, vl in enumerate(vlines):
                        self.add_text(tx, y_start - vi * step_vl, vl, height_mm=cell_sz, bold=False, halign=al, valign="middle")
                cx += cw
            y -= row_h

        return y

    def draw_senoko_template_frame(
        self,
        meta: Dict[str, str],
        ref_drawings: Sequence[Tuple[str, str]],
        notes: Sequence[str],
        revisions: Sequence[Tuple[str, str, str, str, str, str, str, str]],
        include_sidebar_legends: bool = True,
    ) -> Tuple[float, float, float, float]:
        """
        Draw the exact Senoko ISO A3 Landscape (420 x 297 mm) sheet frame, 1-8 / H-A zone grid,
        and right-hand vertical flat white Title Block & Sidebar.

        Lineweight discipline:
          - Outer sheet border + Outer title block frame: 0.25 mm (layer OUTER_TITLEBLOCK, lw=25)
          - All inner dividers, revision cells, legend symbols, zone ticks: 0.00 mm (lw=0)
        """
        # Exact Senoko reference coordinates converted from PDF pt to mm (Y-up!)
        bx0 = _pt_to_mm_x(9.2)          # 3.25 mm
        bx1 = _pt_to_mm_x(1178.8)       # 415.85 mm
        by_top = _pt_to_mm_y(15.8)      # 291.43 mm
        by_bot = _pt_to_mm_y(835.6)     # 2.22 mm
        sb_x = _pt_to_mm_x(1043.5)      # 368.12 mm

        # Outer sheet border & outer title block frame = 0.25 mm (LW_OUTER_TB)!
        self.add_rect(bx0, by_bot, bx1, by_top, layer="OUTER_TITLEBLOCK", lw=LW_OUTER_TB)
        self.add_rect(sb_x, by_bot, bx1, by_top, layer="OUTER_TITLEBLOCK", lw=LW_OUTER_TB)

        # Zone numbers 1..8 along top & bottom margins (0.00 mm ticks, Arial labels)
        col_w = (bx1 - bx0) / 8.0
        for i in range(8):
            zx0 = bx0 + i * col_w
            zm = zx0 + col_w / 2.0
            if i > 0:
                self.add_line(zx0, by_top, zx0, self.height_mm - 0.8, layer="INNER_TITLEBLOCK")
                self.add_line(zx0, by_bot, zx0, 0.3, layer="INNER_TITLEBLOCK")
            self.add_text(zm, by_top + 2.6, str(i + 1), height_mm=2.1, halign="center", valign="middle")
            self.add_text(zm, 1.1, str(i + 1), height_mm=1.8, halign="center", valign="middle")

        # Zone letters H down to A along left & right margins (exact Senoko order!)
        row_h = (by_top - by_bot) / 8.0
        for j, ltr in enumerate(["H", "G", "F", "E", "D", "C", "B", "A"]):
            zy_t = by_top - j * row_h
            zm = zy_t - row_h / 2.0
            if j > 0:
                self.add_line(0.4, zy_t, bx0, zy_t, layer="INNER_TITLEBLOCK")
                self.add_line(bx1, zy_t, self.width_mm - 0.4, zy_t, layer="INNER_TITLEBLOCK")
            self.add_text(bx0 / 2.0, zm, ltr, height_mm=2.1, halign="center", valign="middle")
            self.add_text(bx1 + (self.width_mm - bx1) / 2.0, zm, ltr, height_mm=2.1, halign="center", valign="middle")

        # --- RIGHT-HAND VERTICAL TITLE BLOCK & SIDEBAR (x = sb_x..bx1, width = 47.73 mm) ---
        rx0, rx1 = sb_x, bx1
        rw = rx1 - rx0

        # 1. REFERENCE DRAWING (pt 15.8..78.9)
        y_ref_hdr = _pt_to_mm_y(27.6)
        self.add_line(rx0, y_ref_hdr, rx1, y_ref_hdr, layer="INNER_TITLEBLOCK")
        self.add_text(rx0 + rw / 2.0, (by_top + y_ref_hdr) / 2.0, "REFERENCE DRAWING", height_mm=2.05, bold=False, halign="center", valign="middle")

        ref_pts = [36.1, 44.7, 53.2, 61.8, 70.3, 78.9]
        x_ref_split = rx0 + rw * 0.45
        self.add_line(x_ref_split, y_ref_hdr, x_ref_split, _pt_to_mm_y(78.9), layer="INNER_TITLEBLOCK")
        prev_y = y_ref_hdr
        for idx, pt_y in enumerate(ref_pts):
            yy = _pt_to_mm_y(pt_y)
            self.add_line(rx0, yy, rx1, yy, layer="INNER_TITLEBLOCK")
            if idx < len(ref_drawings):
                dno, dt = ref_drawings[idx]
                ym = (prev_y + yy) / 2.0
                self.add_text(rx0 + 0.9, ym, dno, height_mm=1.35, halign="left", valign="middle")
                self.add_text(x_ref_split + 0.9, ym, dt, height_mm=1.3, halign="left", valign="middle")
            prev_y = yy

        # 2. NOTES & LEGENDS (pt 78.9..400.0)
        y_notes_top = _pt_to_mm_y(78.9)
        y_notes_hdr = _pt_to_mm_y(87.1)
        y_notes_bot = _pt_to_mm_y(400.0)
        self.add_line(rx0, y_notes_hdr, rx1, y_notes_hdr, layer="INNER_TITLEBLOCK")
        self.add_text(rx0 + rw / 2.0, (y_notes_top + y_notes_hdr) / 2.0, "NOTES", height_mm=2.05, bold=False, halign="center", valign="middle")

        if include_sidebar_legends:
            self.add_text(rx0 + 1.1, _pt_to_mm_y(92.5), "Legends:", height_mm=1.5, bold=False, halign="left", valign="middle")

            # Draw 1-for-1 Official AutoCAD 2026 Insert Ribbon symbols inside Legends area!
            y_leg = _pt_to_mm_y(104.0)
            x_sym = rx0 + 11.2
            x_lbl = rx0 + 18.2
            use_official = "1. Circuit Breaker" in self.blocks

            if use_official:
                s_lg = 0.56
                self.add_insert("1. Circuit Breaker", x_sym + 1.0, y_leg + 2.2, sx=s_lg, sy=s_lg)
                self.add_text(x_lbl, y_leg + 0.5, "1. Circuit Breaker (-Q01)", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "Spring (+) + (M), 2xTC", height_mm=1.10, valign="middle")
                y_leg -= 6.2

                self.add_insert("2. Disconnecting Switch", x_sym + 1.0, y_leg + 2.0, sx=s_lg, sy=s_lg)
                self.add_text(x_lbl, y_leg + 0.5, "2. Disconnecting Switch", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "(-Q1/-Q2/-Q91) Motor (M)", height_mm=1.10, valign="middle")
                y_leg -= 5.8

                self.add_insert("3. ISOLATED EARTHING SWITCH", x_sym + 4.0, y_leg - 1.1, sx=s_lg * 0.82, sy=s_lg * 0.82)
                self.add_text(x_lbl, y_leg + 0.5, "3. Isolated Earthing Sw.", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "(-Q1.1/-Q61.1) Test Link", height_mm=1.10, valign="middle")
                y_leg -= 5.6

                self.add_insert("4. NON-ISOLATED EARTHING SWITCH", x_sym + 3.0, y_leg - 1.1, sx=s_lg * 0.82, sy=s_lg * 0.82)
                self.add_text(x_lbl, y_leg + 0.5, "4. Non-Isolated Earth Sw.", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "(-Q15) Direct Earth", height_mm=1.10, valign="middle")
                y_leg -= 5.6

                self.add_insert("5. HIGH-SPEED EARTHING SWITCH", x_sym + 4.4, y_leg - 1.1, sx=s_lg * 0.78, sy=s_lg * 0.78)
                self.add_text(x_lbl, y_leg + 0.5, "5. High-Speed Earth Sw.", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "(-Q81) Make-Proof (+)+(M)", height_mm=1.10, valign="middle")
                y_leg -= 5.8

                self.add_insert("6. CVT", x_sym - 4.4, y_leg, sx=s_lg * 0.78, sy=s_lg * 0.78)
                self.add_text(x_lbl, y_leg + 0.5, "6. CVT / VT (-T5/-T15)", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "3-Winding (Y) + Isolator", height_mm=1.10, valign="middle")
                y_leg -= 5.8

                self.add_insert("8. R-CT (2C)", x_sym, y_leg + 2.5, sx=s_lg * 0.86, sy=s_lg * 0.86)
                self.add_text(x_lbl, y_leg + 0.5, "8. CT / R-CT (2C..5C)", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "P1/P2 Polarity + Cores", height_mm=1.10, valign="middle")
                y_leg -= 6.2

                self.add_insert("SYM_GIS_CABLE_Z1", x_sym - 2.3, y_leg + 2.1, sx=0.45, sy=0.45)
                self.add_insert("SYM_GIS_OHL_Z1", x_sym + 2.3, y_leg + 2.1, sx=0.45, sy=0.45)
                self.add_text(x_lbl, y_leg + 0.4, "Cable Sealing End (-Z1) / OHL", height_mm=1.22, valign="middle")
                self.add_text(x_lbl, y_leg - 1.4, "GIS Termination + Arrester (-F1)", height_mm=1.08, valign="middle")
                y_leg -= 5.4

                self.add_line(x_sym, y_leg + 2.0, x_sym, y_leg - 2.0, layer="EQUIPMENT")
                self.add_insert("SYM_GAS_BARRIER_H", x_sym, y_leg, sx=1.0, sy=1.0)
                self.add_text(x_lbl, y_leg + 0.5, "Gas-Tight Bushing", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "SF6 Compartment Separation", height_mm=1.10, valign="middle")
                y_leg -= 5.6

                self.add_line(x_sym - 3.0, y_leg - 1.0, x_sym + 3.0, y_leg - 1.0, layer="EQUIPMENT")
                self.add_insert("SYM_PD_U", x_sym, y_leg - 1.0, sx=0.95, sy=0.95)
                self.add_text(x_lbl, y_leg + 0.5, "UHF PD Sensor (PD)", height_mm=1.30, valign="middle")
                self.add_text(x_lbl, y_leg - 1.3, "Partial Discharge Coupler", height_mm=1.10, valign="middle")
                y_leg -= 5.2
            else:
                leg_s = 0.62
                self.add_insert("SYM_CB_L", x_sym, y_leg, sx=leg_s, sy=leg_s)
                self.add_text(x_lbl, y_leg + 0.5, "SF6 Circuit Breaker (-Q01)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.5, "Spring + (M) Drive, 2xTC", height_mm=1.2, valign="middle")
                y_leg -= 7.2

                self.add_insert("SYM_DS_L", x_sym, y_leg, sx=leg_s, sy=leg_s)
                self.add_text(x_lbl, y_leg + 0.5, "Disconnector (-Q1/-Q2/-Q91)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.5, "Motor-Operated Isolator", height_mm=1.2, valign="middle")
                y_leg -= 6.4

                self.add_insert("SYM_ES_MAINT_L", x_sym + 3.2, y_leg + 0.6, sx=leg_s * 0.92, sy=leg_s * 0.92)
                self.add_text(x_lbl, y_leg + 0.5, "Maint. Earthing Switch", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.5, "(-Q1.1/-Q51/-Q52/-Q15)", height_mm=1.2, valign="middle")
                y_leg -= 6.8

                self.add_insert("SYM_ES_FES_L", x_sym + 3.2, y_leg + 0.8, sx=leg_s * 0.92, sy=leg_s * 0.92)
                self.add_text(x_lbl, y_leg + 0.5, "High-Speed FES (-Q81)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.5, "Make-Proof Spring + (M)", height_mm=1.2, valign="middle")
                y_leg -= 7.4

                self.add_line(x_sym, y_leg + 2.6, x_sym, y_leg - 3.6, layer="EQUIPMENT")
                self.draw_ct_stack(x_sym, y_leg + 2.0, [("1", ""), ("2", "")], tag="", p1_top=True, tap_side="right", r_mm=0.95)
                self.add_text(x_lbl, y_leg + 0.3, "Current Transformer (-CT)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.7, "P1/P2 Polarity + Cores", height_mm=1.2, valign="middle")
                y_leg -= 7.8

                self.add_insert("SYM_VT_CLOVER_L", x_sym + 4.0, y_leg, sx=leg_s * 0.95, sy=leg_s * 0.95)
                self.add_text(x_lbl, y_leg + 0.5, "Voltage Transformer (-T5/-T15)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.5, "3-Winding + Isolator (-Q65)", height_mm=1.2, valign="middle")
                y_leg -= 6.4

                self.add_insert("SYM_GIS_CABLE_Z1", x_sym - 2.4, y_leg + 2.4, sx=leg_s * 0.8, sy=leg_s * 0.8)
                self.add_insert("SYM_GIS_OHL_Z1", x_sym + 2.4, y_leg + 2.4, sx=leg_s * 0.8, sy=leg_s * 0.8)
                self.add_text(x_lbl, y_leg + 0.4, "Cable End (-Z1) / OHL Bush.", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.6, "GIS Flange Termination", height_mm=1.2, valign="middle")
                y_leg -= 7.2

                self.add_insert("SYM_ARRESTER_R", x_sym - 2.0, y_leg + 1.8, sx=leg_s * 0.85, sy=leg_s * 0.85)
                self.add_text(x_lbl, y_leg + 0.4, "Surge Arrester (-F1)", height_mm=1.4, valign="middle")
                self.add_text(x_lbl, y_leg - 1.6, "ZnO 144 kV / Uc 115 kV", height_mm=1.2, valign="middle")
                y_leg -= 5.8

            self.add_line(rx0, y_leg, rx1, y_leg, layer="INNER_TITLEBLOCK")
            ny = y_leg - 2.4
            self.add_text(rx0 + 1.1, ny, "General Notes:", height_mm=1.45, bold=False, valign="middle")
            ny -= 2.5
            n_sz = 1.25
            lh = 1.68
        else:
            ny = y_notes_hdr - 3.0
            self.add_text(rx0 + 1.1, ny, "General Notes:", height_mm=1.60, bold=False, valign="middle")
            ny -= 3.2
            n_sz = 1.42
            lh = 2.05

        max_w = rw - 2.4
        for note in notes:
            words = note.split()
            cur = ""
            for w in words:
                cand = f"{cur} {w}".strip()
                if self.text_width_mm(cand, n_sz) <= max_w:
                    cur = cand
                else:
                    if ny > y_notes_bot + 1.2:
                        self.add_text(rx0 + 1.1, ny, cur, height_mm=n_sz, valign="middle")
                    ny -= lh
                    cur = "  " + w
            if cur and ny > y_notes_bot + 1.2:
                self.add_text(rx0 + 1.1, ny, cur, height_mm=n_sz, valign="middle")
                ny -= lh + 0.6

        # 3. BOTTOM-UP REVISION TABLE (pt 400.0..432.6)
        rev_pts = [400.0, 408.2, 416.3, 424.5, 432.6]
        for pt_y in rev_pts:
            self.add_line(rx0, _pt_to_mm_y(pt_y), rx1, _pt_to_mm_y(pt_y), layer="INNER_TITLEBLOCK")
        rc = [rx0, rx0 + 5.0, rx0 + 27.6, rx0 + 34.3, rx0 + 41.0, rx1]
        for cx in rc[1:-1]:
            self.add_line(cx, _pt_to_mm_y(400.0), cx, _pt_to_mm_y(432.6), layer="INNER_TITLEBLOCK")

        y_rh_t, y_rh_b = _pt_to_mm_y(424.5), _pt_to_mm_y(432.6)
        for i, (ht, hb) in enumerate([("Rev", ""), ("Description", ""), ("Established", "Date"), ("Checked", "Date"), ("Approved", "Date")]):
            mx = (rc[i] + rc[i + 1]) / 2.0
            if hb:
                self.add_text(mx, y_rh_t - 1.0, ht, height_mm=1.05, halign="center", valign="middle")
                self.add_text(mx, y_rh_b + 0.9, hb, height_mm=1.05, halign="center", valign="middle")
            else:
                self.add_text(mx, (y_rh_t + y_rh_b) / 2.0, ht, height_mm=1.15, halign="center", valign="middle")

        for ridx, rev in enumerate(revisions[:3]):
            r_top = _pt_to_mm_y(rev_pts[2 - ridx])
            r_bot = _pt_to_mm_y(rev_pts[3 - ridx])
            rmid = (r_top + r_bot) / 2.0
            rno, desc, eby, edt, cby, cdt, aby, adt = rev
            self.add_text((rc[0] + rc[1]) / 2.0, rmid, rno, height_mm=1.15, halign="center", valign="middle")
            self.add_text(rc[1] + 0.7, rmid, desc, height_mm=1.05, halign="left", valign="middle")
            for ci, (nm, dt) in enumerate([(eby, edt), (cby, cdt), (aby, adt)], start=2):
                mx = (rc[ci] + rc[ci + 1]) / 2.0
                self.add_text(mx, r_top - 0.95, nm, height_mm=0.95, halign="center", valign="middle")
                self.add_text(mx, r_bot + 0.85, dt, height_mm=0.92, halign="center", valign="middle")

        # 4–9. STAKEHOLDER, PROJECT & DRAWING TITLE BLOCKS (pt 432.6..741.4)
        blocks = [
            (432.6, 500.8, "Client :", meta.get("client", ""), 2.1, False),
            (500.8, 548.1, "Project Management Consultant (PMC) :", meta.get("pmc", ""), 1.7, False),
            (548.1, 586.7, "Lead Consultant :", meta.get("lead_consultant", ""), 1.7, False),
            (586.7, 635.7, "Design and Build:", meta.get("originator", ""), 1.85, True),
            (635.7, 684.8, "Project :", meta.get("project", ""), 2.55, False),
            (684.8, 741.4, "Drawing Title :", meta.get("drawing_title", ""), 2.65, False),
        ]
        for pt_a, pt_b, lbl, val, h_mm, is_bold in blocks:
            ya, yb = _pt_to_mm_y(pt_a), _pt_to_mm_y(pt_b)
            self.add_line(rx0, yb, rx1, yb, layer="INNER_TITLEBLOCK")
            self.add_text(rx0 + 0.9, ya - 1.9, lbl, height_mm=1.42, bold=False, halign="left", valign="middle")
            if val:
                lines = [ln.strip() for ln in val.split("\n") if ln.strip()]
                total_h = len(lines) * (h_mm * 1.35)
                y_center = (ya - 3.2 + yb) / 2.0
                y_start = y_center + total_h / 2.0 - h_mm * 0.65
                for li, ln in enumerate(lines):
                    self.add_text(rx0 + rw / 2.0, y_start - li * (h_mm * 1.35), ln, height_mm=h_mm, bold=is_bold, halign="center", valign="middle")

        # 10. METADATA & APPROVAL GRID (pt 741.4..835.6)
        meta_pts = [741.4, 757.0, 772.6, 788.2, 803.8, 819.3, 835.6]
        x_half = _pt_to_mm_x(1111.5)
        x_rev = _pt_to_mm_x(1134.0)
        for pt_y in meta_pts[1:-1]:
            self.add_line(rx0, _pt_to_mm_y(pt_y), rx1, _pt_to_mm_y(pt_y), layer="INNER_TITLEBLOCK")
        self.add_line(x_half, _pt_to_mm_y(741.4), x_half, _pt_to_mm_y(788.2), layer="INNER_TITLEBLOCK")
        self.add_line(x_rev, _pt_to_mm_y(803.8), x_rev, _pt_to_mm_y(819.3), layer="INNER_TITLEBLOCK")
        self.add_line(x_half, _pt_to_mm_y(819.3), x_half, _pt_to_mm_y(835.6), layer="INNER_TITLEBLOCK")

        def _mcell(cx0: float, pt_t: float, cx1: float, pt_b: float, lbl: str, val: str, vsz: float = 1.65) -> None:
            yt, yb = _pt_to_mm_y(pt_t), _pt_to_mm_y(pt_b)
            self.add_text(cx0 + 0.8, yt - 1.35, lbl, height_mm=1.35, halign="left", valign="middle")
            self.add_text((cx0 + cx1) / 2.0, yb + 1.6, val, height_mm=vsz, halign="center", valign="middle")

        _mcell(rx0, 741.4, x_half, 757.0, "Designed By:", meta.get("designed_by", ""), 1.55)
        _mcell(x_half, 741.4, rx1, 757.0, "Drawn By:", meta.get("drawn_by", ""), 1.55)
        _mcell(rx0, 757.0, x_half, 772.6, "Date:", meta.get("date", ""), 1.6)
        _mcell(x_half, 757.0, rx1, 772.6, "Approved By:", meta.get("approved_by", ""), 1.55)
        _mcell(rx0, 772.6, x_half, 788.2, "Scale:", meta.get("scale", "NTS"), 1.65)
        _mcell(x_half, 772.6, rx1, 788.2, "Sheet:", meta.get("sheet", "1 of 1"), 1.65)
        _mcell(rx0, 788.2, rx1, 803.8, "Project Identifier:", meta.get("project_id", ""), 1.75)
        _mcell(rx0, 803.8, x_rev, 819.3, "Drawing Number:", meta.get("drawing_no", ""), 1.75)
        _mcell(x_rev, 803.8, rx1, 819.3, "Revision:", meta.get("revision", "0"), 2.3)
        _mcell(rx0, 819.3, x_half, 835.6, "Job No.:", meta.get("job_no", ""), 1.55)
        _mcell(x_half, 819.3, rx1, 835.6, "Drawing Status:", meta.get("status", ""), 1.4)

        return (bx0 + 2.0, by_bot + 2.0, sb_x - 2.0, by_top - 2.0)

    # ------------------------------------------------------------------
    # Serialize to valid AutoCAD AC1015 (R2000) DXF
    # ------------------------------------------------------------------
    def _emit_entity(self, out: List[str], e: Dict, owner_handle: str) -> None:
        t = e["type"]
        h = self._next_handle()
        layer = e.get("layer", "0")
        lw = e.get("lw", LW_HAIRLINE)
        ltype = e.get("ltype", "CONTINUOUS")

        if t == "LINE":
            out += [
                "0", "LINE", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "6", ltype, "370", str(lw),
                "100", "AcDbLine",
                "10", f"{e['x1']:.4f}", "20", f"{e['y1']:.4f}", "30", "0.0",
                "11", f"{e['x2']:.4f}", "21", f"{e['y2']:.4f}", "31", "0.0",
            ]
        elif t == "LWPOLYLINE":
            pts = e["pts"]
            out += [
                "0", "LWPOLYLINE", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "6", ltype, "370", str(lw),
                "100", "AcDbPolyline",
                "90", str(len(pts)), "70", "1" if e.get("closed") else "0",
            ]
            for px, py in pts:
                out += ["10", f"{px:.4f}", "20", f"{py:.4f}"]
        elif t == "CIRCLE":
            out += [
                "0", "CIRCLE", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "370", str(lw),
                "100", "AcDbCircle",
                "10", f"{e['cx']:.4f}", "20", f"{e['cy']:.4f}", "30", "0.0",
                "40", f"{e['r']:.4f}",
            ]
        elif t == "SOLID":
            pts = e["pts"]
            out += [
                "0", "SOLID", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "370", str(lw),
                "100", "AcDbTrace",
                "10", f"{pts[0][0]:.4f}", "20", f"{pts[0][1]:.4f}", "30", "0.0",
                "11", f"{pts[1][0]:.4f}", "21", f"{pts[1][1]:.4f}", "31", "0.0",
                "12", f"{pts[2][0]:.4f}", "22", f"{pts[2][1]:.4f}", "32", "0.0",
                "13", f"{pts[3][0]:.4f}", "23", f"{pts[3][1]:.4f}", "33", "0.0",
            ]
        elif t == "TEXT":
            hmap = {"left": 0, "center": 1, "right": 2}
            vmap = {"baseline": 0, "bottom": 1, "middle": 2, "top": 3}
            hc = hmap.get(e.get("halign", "left"), 0)
            vc = vmap.get(e.get("valign", "baseline"), 0)
            out += [
                "0", "TEXT", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "370", str(lw),
                "100", "AcDbText",
                "10", f"{e['x']:.4f}", "20", f"{e['y']:.4f}", "30", "0.0",
                "40", f"{e['height']:.4f}",
                "1", e["text"],
                "50", f"{e.get('rotation', 0.0):.2f}",
                "7", e.get("style", "ARIAL"),
                "72", str(hc),
                "11", f"{e['x']:.4f}", "21", f"{e['y']:.4f}", "31", "0.0",
                "100", "AcDbText",
                "73", str(vc),
            ]
        elif t == "INSERT":
            out += [
                "0", "INSERT", "5", h, "330", owner_handle, "100", "AcDbEntity",
                "8", layer, "370", str(lw),
                "100", "AcDbBlockReference",
                "2", e["name"],
                "10", f"{e['x']:.4f}", "20", f"{e['y']:.4f}", "30", "0.0",
                "41", f"{e.get('sx', 1.0):.4f}", "42", f"{e.get('sy', 1.0):.4f}", "43", "1.0",
                "50", f"{e.get('rotation', 0.0):.2f}",
            ]

    def save_dxf(self, path: Path) -> Path:
        out: List[str] = []
        h_ms_rec = "1F"
        h_ps_rec = "1B"

        # Pre-allocate block record handles for custom blocks
        blk_handles: Dict[str, str] = {bn: self._next_handle() for bn in self.blocks}

        # HEADER
        out += [
            "0", "SECTION", "2", "HEADER",
            "9", "$ACADVER", "1", "AC1015",
            "9", "$INSUNITS", "70", "4",          # Millimeters
            "9", "$MEASUREMENT", "70", "1",       # Metric
            "9", "$LWDISPLAY", "290", "1",        # Display AutoCAD lineweights
            "9", "$CELWEIGHT", "370", "0",        # Default 0.00 mm
            "9", "$TEXTSTYLE", "7", "ARIAL",
            "9", "$LIMMIN", "10", "0.0", "20", "0.0",
            "9", "$LIMMAX", "10", f"{self.width_mm:.2f}", "20", f"{self.height_mm:.2f}",
            "9", "$EXTMIN", "10", "0.0", "20", "0.0", "30", "0.0",
            "9", "$EXTMAX", "10", f"{self.width_mm:.2f}", "20", f"{self.height_mm:.2f}", "30", "0.0",
            "0", "ENDSEC",
        ]

        # TABLES
        out += ["0", "SECTION", "2", "TABLES"]
        # VPORT
        out += [
            "0", "TABLE", "2", "VPORT", "5", "8", "330", "0", "100", "AcDbSymbolTable", "70", "1",
            "0", "VPORT", "5", self._next_handle(), "330", "8", "100", "AcDbSymbolTableRecord",
            "100", "AcDbViewportTableRecord", "2", "*Active", "70", "0",
            "10", "0.0", "20", "0.0", "11", "1.0", "21", "1.0",
            "12", f"{self.width_mm/2:.2f}", "22", f"{self.height_mm/2:.2f}",
            "40", f"{self.height_mm:.2f}", "41", f"{self.width_mm/self.height_mm:.4f}",
            "0", "ENDTAB",
        ]
        # LTYPE
        out += [
            "0", "TABLE", "2", "LTYPE", "5", "5", "330", "0", "100", "AcDbSymbolTable", "70", "4",
            "0", "LTYPE", "5", "14", "330", "5", "100", "AcDbSymbolTableRecord", "100", "AcDbLinetypeTableRecord",
            "2", "ByBlock", "70", "0", "3", "", "72", "65", "73", "0", "40", "0.0",
            "0", "LTYPE", "5", "15", "330", "5", "100", "AcDbSymbolTableRecord", "100", "AcDbLinetypeTableRecord",
            "2", "ByLayer", "70", "0", "3", "", "72", "65", "73", "0", "40", "0.0",
            "0", "LTYPE", "5", "16", "330", "5", "100", "AcDbSymbolTableRecord", "100", "AcDbLinetypeTableRecord",
            "2", "CONTINUOUS", "70", "0", "3", "Solid line", "72", "65", "73", "0", "40", "0.0",
            "0", "LTYPE", "5", self._next_handle(), "330", "5", "100", "AcDbSymbolTableRecord", "100", "AcDbLinetypeTableRecord",
            "2", "DASHED", "70", "0", "3", "Dashed _ _ _", "72", "65", "73", "2", "40", "2.0",
            "49", "1.2", "74", "0", "49", "-0.8", "74", "0",
            "0", "ENDTAB",
        ]
        # LAYER
        out += ["0", "TABLE", "2", "LAYER", "5", "2", "330", "0", "100", "AcDbSymbolTable", "70", str(len(self.layers))]
        for lname, linfo in self.layers.items():
            out += [
                "0", "LAYER", "5", self._next_handle(), "330", "2",
                "100", "AcDbSymbolTableRecord", "100", "AcDbLayerTableRecord",
                "2", lname, "70", "0", "62", str(linfo["color"]), "6", linfo["ltype"],
                "290", "1", "370", str(linfo["lw"]), "390", "F",
            ]
        out += ["0", "ENDTAB"]
        # STYLE (100% Arial TrueType!)
        out += [
            "0", "TABLE", "2", "STYLE", "5", "3", "330", "0", "100", "AcDbSymbolTable", "70", "3",
            "0", "STYLE", "5", "11", "330", "3", "100", "AcDbSymbolTableRecord", "100", "AcDbTextStyleTableRecord",
            "2", "Standard", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0", "71", "0", "42", "2.5", "3", "arial.ttf", "4", "",
            "0", "STYLE", "5", self._next_handle(), "330", "3", "100", "AcDbSymbolTableRecord", "100", "AcDbTextStyleTableRecord",
            "2", "ARIAL", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0", "71", "0", "42", "2.0", "3", "arial.ttf", "4", "",
            "1001", "ACAD", "1000", "Arial", "1071", "34",
            "0", "STYLE", "5", self._next_handle(), "330", "3", "100", "AcDbSymbolTableRecord", "100", "AcDbTextStyleTableRecord",
            "2", "ARIAL_BOLD", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0", "71", "0", "42", "2.0", "3", "arialbd.ttf", "4", "",
            "1001", "ACAD", "1000", "Arial", "1071", "33554466",
            "0", "ENDTAB",
        ]
        # APPID
        out += [
            "0", "TABLE", "2", "APPID", "5", "9", "330", "0", "100", "AcDbSymbolTable", "70", "1",
            "0", "APPID", "5", "12", "330", "9", "100", "AcDbSymbolTableRecord", "100", "AcDbRegAppTableRecord",
            "2", "ACAD", "70", "0",
            "0", "ENDTAB",
        ]
        # BLOCK_RECORD
        out += ["0", "TABLE", "2", "BLOCK_RECORD", "5", "1", "330", "0", "100", "AcDbSymbolTable", "70", str(2 + len(self.blocks))]
        for bname, bh in [("*Model_Space", h_ms_rec), ("*Paper_Space", h_ps_rec)] + list(blk_handles.items()):
            out += [
                "0", "BLOCK_RECORD", "5", bh, "330", "1",
                "100", "AcDbSymbolTableRecord", "100", "AcDbBlockTableRecord", "2", bname,
            ]
        out += ["0", "ENDTAB", "0", "ENDSEC"]

        # BLOCKS
        out += ["0", "SECTION", "2", "BLOCKS"]
        for bname, bh in [("*Model_Space", h_ms_rec), ("*Paper_Space", h_ps_rec)]:
            out += [
                "0", "BLOCK", "5", self._next_handle(), "330", bh, "100", "AcDbEntity", "8", "0",
                "100", "AcDbBlockBegin", "2", bname, "70", "0", "10", "0.0", "20", "0.0", "30", "0.0", "3", bname, "1", "",
                "0", "ENDBLK", "5", self._next_handle(), "330", bh, "100", "AcDbEntity", "8", "0", "100", "AcDbBlockEnd",
            ]
        for bname, bents in self.blocks.items():
            bh = blk_handles[bname]
            out += [
                "0", "BLOCK", "5", self._next_handle(), "330", bh, "100", "AcDbEntity", "8", "0",
                "100", "AcDbBlockBegin", "2", bname, "70", "0", "10", "0.0", "20", "0.0", "30", "0.0", "3", bname, "1", "",
            ]
            for e in bents:
                self._emit_entity(out, e, bh)
            out += [
                "0", "ENDBLK", "5", self._next_handle(), "330", bh, "100", "AcDbEntity", "8", "0", "100", "AcDbBlockEnd",
            ]
        out += ["0", "ENDSEC"]

        # ENTITIES
        out += ["0", "SECTION", "2", "ENTITIES"]
        for e in self.entities:
            self._emit_entity(out, e, h_ms_rec)
        out += ["0", "ENDSEC"]

        # OBJECTS (minimal valid AC1015 root dictionary)
        out += [
            "0", "SECTION", "2", "OBJECTS",
            "0", "DICTIONARY", "5", "C", "330", "0", "100", "AcDbDictionary", "281", "1",
            "3", "ACAD_GROUP", "350", "D",
            "0", "DICTIONARY", "5", "D", "330", "C", "100", "AcDbDictionary", "281", "1",
            "0", "ENDSEC",
            "0", "EOF",
        ]

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(out) + "\n", encoding="utf-8")
        return path


# ----------------------------------------------------------------------
# Direct DXF -> PDF Publisher (parses the saved .dxf file directly!)
# ----------------------------------------------------------------------
def _parse_dxf_pairs(dxf_path: Path) -> List[Tuple[int, str]]:
    lines = dxf_path.read_text(encoding="utf-8").splitlines()
    pairs: List[Tuple[int, str]] = []
    i = 0
    while i + 1 < len(lines):
        code_s = lines[i].strip()
        val = lines[i + 1].rstrip("\r\n")
        if code_s:
            pairs.append((int(code_s), val.strip()))
        i += 2
    return pairs


def _parse_dxf_structure(dxf_path: Path) -> Dict:
    """Parse HEADER, LAYER table, BLOCKS, and ENTITIES from a saved AC1015 DXF."""
    pairs = _parse_dxf_pairs(dxf_path)
    layers: Dict[str, Dict] = {}
    blocks: Dict[str, List[Dict]] = {}
    entities: List[Dict] = []
    header = {"width_mm": A3_W_MM, "height_mm": A3_H_MM}

    sec = None
    in_table = None
    cur_blk = None
    i = 0
    n = len(pairs)

    def read_entity_block(start_i: int) -> Tuple[Dict, int]:
        etype = pairs[start_i][1]
        ent: Dict = {"type": etype, "layer": "0", "lw": None, "ltype": "CONTINUOUS", "pts": []}
        j = start_i + 1
        cur_pt_x = None
        while j < n and pairs[j][0] != 0:
            c, v = pairs[j]
            if c == 8:
                ent["layer"] = v
            elif c == 6:
                ent["ltype"] = v
            elif c == 370:
                ent["lw"] = int(v)
            elif etype == "LINE":
                if c == 10: ent["x1"] = float(v)
                elif c == 20: ent["y1"] = float(v)
                elif c == 11: ent["x2"] = float(v)
                elif c == 21: ent["y2"] = float(v)
            elif etype == "LWPOLYLINE":
                if c == 70: ent["closed"] = bool(int(v) & 1)
                elif c == 10: cur_pt_x = float(v)
                elif c == 20 and cur_pt_x is not None:
                    ent["pts"].append((cur_pt_x, float(v)))
                    cur_pt_x = None
            elif etype == "CIRCLE":
                if c == 10: ent["cx"] = float(v)
                elif c == 20: ent["cy"] = float(v)
                elif c == 40: ent["r"] = float(v)
            elif etype == "SOLID":
                if c in (10, 11, 12, 13):
                    ent.setdefault("_xs", {})[c] = float(v)
                elif c in (20, 21, 22, 23):
                    ent.setdefault("_ys", {})[c - 10] = float(v)
            elif etype == "TEXT":
                if c == 10: ent["x"] = float(v)
                elif c == 20: ent["y"] = float(v)
                elif c == 11: ent["x11"] = float(v)
                elif c == 21: ent["y21"] = float(v)
                elif c == 40: ent["height"] = float(v)
                elif c == 1: ent["text"] = v
                elif c == 50: ent["rotation"] = float(v)
                elif c == 7: ent["style"] = v
                elif c == 72: ent["hc"] = int(v)
                elif c == 73: ent["vc"] = int(v)
            elif etype == "INSERT":
                if c == 2: ent["name"] = v
                elif c == 10: ent["x"] = float(v)
                elif c == 20: ent["y"] = float(v)
                elif c == 41: ent["sx"] = float(v)
                elif c == 42: ent["sy"] = float(v)
                elif c == 50: ent["rotation"] = float(v)
            j += 1
        if etype == "SOLID":
            xs = ent.get("_xs", {})
            ys = ent.get("_ys", {})
            ent["pts"] = [(xs.get(k, 0.0), ys.get(k, 0.0)) for k in (10, 11, 12, 13)]
        return ent, j

    while i < n:
        c, v = pairs[i]
        if c == 0 and v == "SECTION":
            sec = pairs[i + 1][1]
            i += 2
            continue
        if c == 0 and v == "ENDSEC":
            sec = None
            i += 1
            continue

        if sec == "HEADER":
            if c == 9 and v == "$LIMMAX":
                # read 10 and 20
                j = i + 1
                while j < n and pairs[j][0] not in (0, 9):
                    if pairs[j][0] == 10: header["width_mm"] = float(pairs[j][1])
                    elif pairs[j][0] == 20: header["height_mm"] = float(pairs[j][1])
                    j += 1
                i = j
                continue
        elif sec == "TABLES":
            if c == 0 and v == "TABLE":
                in_table = pairs[i + 1][1]
                i += 2
                continue
            if c == 0 and v == "ENDTAB":
                in_table = None
                i += 1
                continue
            if in_table == "LAYER" and c == 0 and v == "LAYER":
                lname, lw = "0", 0
                j = i + 1
                while j < n and pairs[j][0] != 0:
                    if pairs[j][0] == 2: lname = pairs[j][1]
                    elif pairs[j][0] == 370: lw = int(pairs[j][1])
                    j += 1
                layers[lname] = {"lw": lw}
                i = j
                continue
        elif sec == "BLOCKS":
            if c == 0 and v == "BLOCK":
                j = i + 1
                bname = ""
                while j < n and pairs[j][0] != 0:
                    if pairs[j][0] == 2: bname = pairs[j][1]
                    j += 1
                cur_blk = bname
                blocks.setdefault(cur_blk, [])
                i = j
                continue
            if c == 0 and v == "ENDBLK":
                cur_blk = None
                i += 1
                continue
            if cur_blk and c == 0 and v in ("LINE", "LWPOLYLINE", "CIRCLE", "SOLID", "TEXT", "INSERT"):
                ent, i = read_entity_block(i)
                blocks[cur_blk].append(ent)
                continue
        elif sec == "ENTITIES":
            if c == 0 and v in ("LINE", "LWPOLYLINE", "CIRCLE", "SOLID", "TEXT", "INSERT"):
                ent, i = read_entity_block(i)
                entities.append(ent)
                continue
        i += 1

    return {"header": header, "layers": layers, "blocks": blocks, "entities": entities}


def publish_dxf_to_pdf(dxf_path: Path, pdf_path: Path, no_bold: bool = False) -> Dict:
    """
    Publish an AutoCAD `.dxf` file directly to a vector `.pdf` preserving:
      - Exact ISO A3 Landscape sheet size (420 x 297 mm)
      - Exact AutoCAD lineweights: 0.00 mm (hairline), 0.15 mm (busbar), 0.25 mm (outer title block)
      - 100% embedded TrueType Arial Regular (and Bold only when no_bold=False and used)
      - Pure white flat sheet & tables
    """
    parsed = _parse_dxf_structure(dxf_path)
    w_mm = parsed["header"]["width_mm"]
    h_mm = parsed["header"]["height_mm"]
    layers = parsed["layers"]
    blocks = parsed["blocks"]

    doc = pymupdf.open()
    page = doc.new_page(width=w_mm * MM_TO_PT, height=h_mm * MM_TO_PT)
    sh = page.new_shape()

    # Check whether bold is actually used in DXF (if no_bold=True or unused, embed Arial Regular ONLY!)
    def _has_bold() -> bool:
        if no_bold:
            return False
        for e in parsed["entities"]:
            if e.get("type") == "TEXT" and e.get("style") == "ARIAL_BOLD":
                return True
        for bents in blocks.values():
            for e in bents:
                if e.get("type") == "TEXT" and e.get("style") == "ARIAL_BOLD":
                    return True
        return False

    embed_bold = _has_bold()
    fname_reg, fname_bold = "ArialReg", "ArialBold"
    if ARIAL_REG_PATH.exists():
        font_reg = pymupdf.Font(fontfile=str(ARIAL_REG_PATH))
        page.insert_font(fontname=fname_reg, fontfile=str(ARIAL_REG_PATH))
        if embed_bold and ARIAL_BOLD_PATH.exists():
            font_bold = pymupdf.Font(fontfile=str(ARIAL_BOLD_PATH))
            page.insert_font(fontname=fname_bold, fontfile=str(ARIAL_BOLD_PATH))
        else:
            font_bold = font_reg
            fname_bold = fname_reg
    else:
        fname_reg, fname_bold = "helv", "hebo"
        font_reg, font_bold = pymupdf.Font("helv"), pymupdf.Font("hebo")

    def to_pdf(x_mm: float, y_mm: float) -> pymupdf.Point:
        return pymupdf.Point(x_mm * MM_TO_PT, (h_mm - y_mm) * MM_TO_PT)

    def resolve_lw_pt(ent: Dict) -> float:
        lw_code = ent.get("lw")
        if lw_code is None:
            lw_code = layers.get(ent.get("layer", "0"), {}).get("lw", 0)
        if lw_code in PDF_LW_MAP:
            return PDF_LW_MAP[lw_code]
        return max(0.15, (lw_code / 100.0) * MM_TO_PT)

    def xform(px: float, py: float, tx: float, ty: float, sx: float, sy: float, rot_deg: float) -> Tuple[float, float]:
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        x1, y1 = px * sx, py * sy
        return (tx + x1 * c - y1 * s, ty + x1 * s + y1 * c)

    pending_texts: List[Tuple] = []

    def render_entity(ent: Dict, tx: float = 0.0, ty: float = 0.0, sx: float = 1.0, sy: float = 1.0, rot: float = 0.0) -> None:
        t = ent["type"]
        lw_pt = resolve_lw_pt(ent)
        dashes = "[3.2 2.0] 0" if ent.get("ltype", "").upper() == "DASHED" else None

        if t == "INSERT":
            bname = ent.get("name", "")
            ix, iy = xform(ent["x"], ent["y"], tx, ty, sx, sy, rot)
            isx = sx * ent.get("sx", 1.0)
            isy = sy * ent.get("sy", 1.0)
            irot = rot + ent.get("rotation", 0.0)
            for be in blocks.get(bname, []):
                render_entity(be, ix, iy, isx, isy, irot)
            return

        if t == "LINE":
            p1 = to_pdf(*xform(ent["x1"], ent["y1"], tx, ty, sx, sy, rot))
            p2 = to_pdf(*xform(ent["x2"], ent["y2"], tx, ty, sx, sy, rot))
            sh.draw_line(p1, p2)
            sh.finish(color=(0, 0, 0), width=lw_pt, dashes=dashes, lineCap=1, lineJoin=1)
        elif t == "LWPOLYLINE":
            pts = [to_pdf(*xform(px, py, tx, ty, sx, sy, rot)) for px, py in ent["pts"]]
            if len(pts) >= 2:
                is_closed = bool(ent.get("closed"))
                if is_closed:
                    pts.append(pts[0])
                sh.draw_polyline(pts)
                sh.finish(color=(0, 0, 0), width=lw_pt, dashes=dashes, lineCap=1, lineJoin=1, closePath=is_closed)
        elif t == "CIRCLE":
            c_pt = to_pdf(*xform(ent["cx"], ent["cy"], tx, ty, sx, sy, rot))
            r_pt = ent["r"] * abs(sx) * MM_TO_PT
            sh.draw_circle(c_pt, r_pt)
            sh.finish(color=(0, 0, 0), width=lw_pt)
        elif t == "SOLID":
            pts = [to_pdf(*xform(px, py, tx, ty, sx, sy, rot)) for px, py in ent["pts"]]
            if len(pts) >= 3:
                pts.append(pts[0])
                sh.draw_polyline(pts)
                sh.finish(color=(0, 0, 0), fill=(0, 0, 0), width=0.1)
        elif t == "TEXT":
            gx, gy = xform(ent["x"], ent["y"], tx, ty, sx, sy, rot)
            p_pdf = to_pdf(gx, gy)
            fs_pt = ent["height"] * abs(sy) * MM_TO_PT
            is_bold = ent.get("style", "ARIAL") == "ARIAL_BOLD"
            pending_texts.append((
                p_pdf.x, p_pdf.y, ent["text"], fs_pt, is_bold,
                ent.get("hc", 0), ent.get("vc", 0), int(round(ent.get("rotation", 0.0) + rot)) % 360,
            ))

    for e in parsed["entities"]:
        render_entity(e)

    sh.commit(overlay=False)

    # Render all Arial text entities crisply on top
    for px, py, s, fs_pt, is_bold, hc, vc, rot_deg in pending_texts:
        fn = fname_bold if is_bold else fname_reg
        fobj = font_bold if is_bold else font_reg
        tw = fobj.text_length(s, fontsize=fs_pt)
        # Approximate cap height = 0.72 * fs_pt
        cap_h = 0.72 * fs_pt
        # Keep motor symbol letter 'M' upright & dead-centered even inside rotated blocks
        eff_rot = 0 if s.strip() == "M" else rot_deg
        if eff_rot == 0:
            x_draw = px - (tw / 2.0 if hc == 1 else (tw if hc == 2 else 0.0))
            y_draw = py + (cap_h / 2.0 if vc == 2 else (cap_h if vc == 3 else 0.0))
            page.insert_text((x_draw, y_draw), s, fontsize=fs_pt, fontname=fn, color=(0, 0, 0))
        elif eff_rot == 90:
            x_draw = px + (cap_h / 2.0 if vc == 2 else 0.0)
            y_draw = py + (tw / 2.0 if hc == 1 else (tw if hc == 2 else 0.0))
            page.insert_text((x_draw, y_draw), s, fontsize=fs_pt, fontname=fn, color=(0, 0, 0), rotate=90)
        else:
            page.insert_text((px, py), s, fontsize=fs_pt, fontname=fn, color=(0, 0, 0), rotate=eff_rot)

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(pdf_path), deflate=True, garbage=3)
    fonts = sorted(set(f[3] for f in doc[0].get_fonts()))
    doc.close()

    return {
        "dxf": str(dxf_path),
        "pdf": str(pdf_path),
        "width_mm": w_mm,
        "height_mm": h_mm,
        "entities_count": len(parsed["entities"]),
        "blocks_count": len(blocks),
        "fonts": fonts,
    }
