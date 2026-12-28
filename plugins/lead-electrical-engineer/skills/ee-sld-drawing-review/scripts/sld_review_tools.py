#!/usr/bin/env python3
"""
Reusable Protection SLD & Engineering Drawing Review Toolkit (`ee-sld-drawing-review`).

Subcommands:
  inspect       Extract PDF text blocks + coordinates to JSON and render high-DPI visual QA crops.
  audit-ct      Compute bay-by-bay 3-phase feeder currents (1.0 pu & min pu) vs CT primary ratings.
  build-crs     Build a 3-tab Corporate Excel Comments Review Sheet (.xlsx) with live formulas & dropdowns.
  annotate-pdf  Build a non-destructive redline-annotated markup PDF (- MARKUP.pdf) + PNG previews.

Dependencies: pymupdf (fitz), openpyxl (standard installed packages).
"""

from __future__ import annotations

import argparse
import html as _html
import json
import math
import os
import re
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Color Palettes (Corporate Navy & Slate + CRS Severity Coding)
# ---------------------------------------------------------------------------
XLSX_COLORS = {
    "NAVY": "1B365D",
    "TEAL": "007A87",
    "SLATE_LIGHT": "EDF2F7",
    "WHITE": "FFFFFF",
    "BORDER_GRAY": "CBD5E0",
    "INPUT_BG": "FFFDE7",
    "PASS_BG": "E8F5E9",
    "PASS_FG": "1E8449",
    "WARN_BG": "FDEBD0",
    "WARN_FG": "9C4221",
    "FAIL_BG": "FFEBEE",
    "FAIL_FG": "922B21",
    "HOLD": ("FADBD8", "922B21"),
    "MAJOR": ("FDEBD0", "9C4221"),
    "MINOR": ("FEF9E7", "7D6608"),
    "REC": ("D4EFDF", "1E8449"),
    "INFO": ("E3F2FD", "0D408C"),
}

PDF_COLORS = {
    "HOLD": {
        "stroke": (0.76, 0.14, 0.14),
        "fill": (0.98, 0.86, 0.85),
        "text": (0.57, 0.17, 0.13),
        "hex_text": "#922B21",
        "hex_border": "#C22424",
        "hex_fill": "#FADBD8",
    },
    "MAJOR": {
        "stroke": (0.85, 0.36, 0.00),
        "fill": (0.99, 0.92, 0.82),
        "text": (0.61, 0.26, 0.13),
        "hex_text": "#9C4221",
        "hex_border": "#D95C00",
        "hex_fill": "#FDEBD0",
    },
    "MINOR": {
        "stroke": (0.62, 0.50, 0.04),
        "fill": (1.00, 0.98, 0.91),
        "text": (0.49, 0.40, 0.03),
        "hex_text": "#7D6608",
        "hex_border": "#9E800A",
        "hex_fill": "#FEF9E7",
    },
    "REC": {
        "stroke": (0.12, 0.52, 0.29),
        "fill": (0.83, 0.94, 0.87),
        "text": (0.12, 0.52, 0.29),
        "hex_text": "#1E8449",
        "hex_border": "#1E8449",
        "hex_fill": "#D4EFDF",
    },
    "INFO": {
        "stroke": (0.08, 0.36, 0.72),
        "fill": (0.89, 0.95, 0.99),
        "text": (0.05, 0.25, 0.55),
        "hex_text": "#0D408C",
        "hex_border": "#145CB8",
        "hex_fill": "#E3F2FD",
    },
}


# ---------------------------------------------------------------------------
# Subcommand 1: inspect
# ---------------------------------------------------------------------------
def cmd_inspect(args: argparse.Namespace) -> int:
    import pymupdf

    pdf_path = Path(args.pdf)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(pdf_path))
    summary: Dict[str, Any] = {
        "source_pdf": str(pdf_path),
        "total_pages": len(doc),
        "metadata": doc.metadata,
        "pages": {},
    }

    target_pages: Optional[set] = None
    if args.pages:
        target_pages = {int(p.strip()) for p in args.pages.split(",") if p.strip()}

    for i, page in enumerate(doc):
        pno = i + 1
        rect = page.rect
        blocks = page.get_text("blocks")
        texts = []
        for b in blocks:
            x0, y0, x1, y1, txt, _bno, btype = b
            if btype == 0:
                clean = " | ".join(line.strip() for line in txt.splitlines() if line.strip())
                if clean:
                    texts.append({
                        "x0": round(x0, 1),
                        "y0": round(y0, 1),
                        "x1": round(x1, 1),
                        "y1": round(y1, 1),
                        "text": clean,
                    })
        texts.sort(key=lambda t: (t["y0"], t["x0"]))
        summary["pages"][f"page_{pno}"] = {
            "width": round(rect.width, 1),
            "height": round(rect.height, 1),
            "blocks": texts,
        }

        if args.render and (target_pages is None or pno in target_pages):
            pix = page.get_pixmap(dpi=args.dpi)
            pix.save(str(out_dir / f"page_{pno:02d}_full.png"))
            if args.quadrants:
                quads = {
                    "top_left": (0.0, 0.0, 0.52, 0.52),
                    "bottom_left": (0.0, 0.48, 0.52, 1.0),
                    "top_right": (0.48, 0.0, 1.0, 0.52),
                    "bottom_right": (0.48, 0.48, 1.0, 1.0),
                }
                for qname, (fx0, fy0, fx1, fy1) in quads.items():
                    clip = pymupdf.Rect(
                        rect.x0 + fx0 * rect.width,
                        rect.y0 + fy0 * rect.height,
                        rect.x0 + fx1 * rect.width,
                        rect.y0 + fy1 * rect.height,
                    )
                    qpix = page.get_pixmap(clip=clip, dpi=args.dpi)
                    qpix.save(str(out_dir / f"page_{pno:02d}_{qname}.png"))

    out_json = out_dir / "all_text_blocks.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Inspected {len(doc)} page(s) -> {out_json}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 2: audit-ct
# ---------------------------------------------------------------------------
def compute_ct_audit(feeders: List[Dict[str, Any]], v_nom_kv: float, pf_default: float, v_min_pu: float) -> List[Dict[str, Any]]:
    rows = []
    for f in feeders:
        bay = f["bay"]
        name = f["feeder"]
        val = float(f["rating"])
        unit = f.get("unit", "MVA").upper()
        ct_pri = float(f["ct_primary_a"])
        v_kv = float(f.get("voltage_kv", v_nom_kv))
        pf = float(f.get("pf", pf_default))

        i_1pu_pf1 = (val / (math.sqrt(3.0) * v_kv)) * 1000.0
        i_1pu = i_1pu_pf1 / pf if unit == "MW" else i_1pu_pf1
        i_vmin = i_1pu / v_min_pu
        load_1pu_pct = (i_1pu / ct_pri) * 100.0 if ct_pri > 0 else 0.0
        load_vmin_pct = (i_vmin / ct_pri) * 100.0 if ct_pri > 0 else 0.0

        if load_1pu_pct > 100.0 or load_vmin_pct > 120.0:
            status = "FAIL — OVERLOAD"
        elif load_1pu_pct < 15.0:
            status = "FAIL — UNDERLOAD"
        elif load_1pu_pct > 80.0:
            status = "WARN — HIGH LOADING"
        else:
            status = "PASS"

        rows.append({
            "bay": bay,
            "feeder": name,
            "rating": val,
            "unit": unit,
            "voltage_kv": v_kv,
            "pf": pf if unit == "MW" else 1.0,
            "ct_primary_a": ct_pri,
            "i_1pu_a": round(i_1pu, 1),
            "i_vmin_a": round(i_vmin, 1),
            "load_1pu_pct": round(load_1pu_pct, 1),
            "load_vmin_pct": round(load_vmin_pct, 1),
            "status": status,
        })
    return rows


def cmd_audit_ct(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    v_nom = float(data.get("voltage_kv", args.voltage_kv))
    pf = float(data.get("pf", args.pf))
    v_min = float(data.get("v_min_pu", args.v_min_pu))
    feeders = data.get("feeders", data if isinstance(data, list) else [])

    rows = compute_ct_audit(feeders, v_nom, pf, v_min)
    if args.json:
        print(json.dumps({"voltage_kv": v_nom, "pf": pf, "v_min_pu": v_min, "results": rows}, indent=2))
        return 0

    print(f"{'Bay':<10} {'Feeder':<28} {'Rating':<10} {'I@1.0pu':>9} {'I@minpu':>9} {'CT Pri':>8} {'Load%':>7}  Status")
    print("-" * 102)
    for r in rows:
        print(
            f"{r['bay']:<10} {r['feeder'][:28]:<28} {str(r['rating'])+r['unit']:<10} "
            f"{r['i_1pu_a']:>8.1f}A {r['i_vmin_a']:>8.1f}A {r['ct_primary_a']:>7.0f}A "
            f"{r['load_1pu_pct']:>6.1f}%  {r['status']}"
        )
    return 0


# ---------------------------------------------------------------------------
# Subcommand 3: build-crs
# ---------------------------------------------------------------------------
def _set_safe_text(cell, value: Any) -> None:
    """Write a non-formula string cleanly, forcing string type if it starts with '=' (IEC 81346 tags)."""
    cell.value = value
    if isinstance(value, str) and value.startswith("="):
        cell.data_type = "s"


def _load_xl_image(img_path: Path):
    """Load an openpyxl Image from disk; falls back to Pillow-free PNG/PyMuPDF loader if Pillow is absent."""
    from openpyxl.drawing.image import Image as XLImage

    try:
        return XLImage(str(img_path))
    except ImportError:
        pass

    class _StandaloneXLImage(XLImage):
        def __init__(self, path: Path):
            raw = path.read_bytes()
            self.ref = str(path)
            self._raw = raw
            if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
                self.format = "png"
                self.width, self.height = struct.unpack(">II", raw[16:24])
            else:
                import pymupdf
                pix = pymupdf.Pixmap(raw)
                self.format = "png"
                self._raw = pix.tobytes("png")
                self.width, self.height = pix.width, pix.height

        def _data(self):
            return self._raw

    return _StandaloneXLImage(img_path)


def _build_rich_issues_value(item: Dict[str, Any], field_key: str, plain_key: str) -> Tuple[Any, str]:
    """
    Build openpyxl CellRichText with bolded issue titles + blank-line whitespace between multiple issues.
    Supports:
      1) Structured `issues: [{"title": "...", "comment": "...", "resolution": "..."}]`
      2) Inline `**bold**` markers in plain text
      3) Numbered `1) Title: explanation` lines (auto-bolds `1) Title:` prefix)
      4) Plain text fallback (100% backward compatible)
    Returns `(cell_value, plain_text_for_height_estimation)`.
    """
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont

    f_b = InlineFont(rFont="Calibri", sz=10, b=True, color="111827")
    f_r = InlineFont(rFont="Calibri", sz=10, b=False, color="111827")

    issues = item.get("issues")
    if isinstance(issues, list) and issues:
        blocks: List[Any] = []
        plain_parts: List[str] = []
        valid_idx = 0
        for iss in issues:
            body = str(iss.get(field_key, "")).strip()
            title = str(iss.get("title", "")).strip()
            if not body and not title:
                continue
            valid_idx += 1
            if valid_idx > 1:
                blocks.append(TextBlock(f_r, "\n\n"))
                plain_parts.append("\n\n")
            if title:
                prefix = f"{valid_idx}) {title}:"
                sep = "\n" if body.startswith("-") else " "
                blocks.append(TextBlock(f_b, prefix))
                plain_parts.append(prefix)
                if body:
                    blocks.append(TextBlock(f_r, f"{sep}{body}"))
                    plain_parts.append(f"{sep}{body}")
            else:
                blocks.append(TextBlock(f_r, f"{valid_idx}) {body}"))
                plain_parts.append(f"{valid_idx}) {body}")
        if blocks:
            return CellRichText(*blocks), "".join(plain_parts)

    raw = str(item.get(plain_key, "") or "")
    if not raw:
        return "", ""

    # Support explicit **bold** markdown markers
    if "**" in raw:
        parts = re.split(r"(\*\*.*?\*\*)", raw, flags=re.DOTALL)
        blocks = []
        plain_parts = []
        for p in parts:
            if not p:
                continue
            if p.startswith("**") and p.endswith("**") and len(p) > 4:
                inner = p[2:-2]
                blocks.append(TextBlock(f_b, inner))
                plain_parts.append(inner)
            else:
                blocks.append(TextBlock(f_r, p))
                plain_parts.append(p)
        if blocks:
            return CellRichText(*blocks), "".join(plain_parts)

    # Auto-detect numbered "1) Title: body" blocks separated by blank lines or newlines
    num_pat = re.compile(r"(^|\n\n?)(\d+\)\s+[^:\n]{2,90}:)", re.MULTILINE)
    matches = list(num_pat.finditer(raw))
    if matches:
        blocks = []
        pos = 0
        for m in matches:
            lead_start = m.start()
            sep_text = m.group(1)
            title_text = m.group(2)
            if lead_start > pos:
                blocks.append(TextBlock(f_r, raw[pos:lead_start]))
            if sep_text:
                # Ensure blank line separation between multiple issues
                blocks.append(TextBlock(f_r, "\n\n"))
            blocks.append(TextBlock(f_b, title_text))
            pos = m.end()
        if pos < len(raw):
            blocks.append(TextBlock(f_r, raw[pos:]))
        return CellRichText(*blocks), raw

    return raw, raw


def _estimate_wrapped_lines(text: str, chars_per_line: int) -> int:
    if not text:
        return 1
    total = 0
    for para in text.split("\n"):
        if not para.strip():
            total += 1
        else:
            total += max(1, math.ceil(len(para) / float(chars_per_line)))
    return total


def cmd_build_crs(args: argparse.Namespace) -> int:
    import openpyxl
    from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
    from openpyxl.drawing.xdr import XDRPositiveSize2D
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.utils.units import pixels_to_EMU
    from openpyxl.worksheet.datavalidation import DataValidation

    spec_path = Path(args.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    meta = spec.get("metadata", {})
    comments = spec.get("comments", [])
    feeders = spec.get("feeders", [])
    v_nom = float(meta.get("voltage_kv", 230.0))
    pf_default = float(meta.get("pf", 0.85))
    v_min_pu = float(meta.get("v_min_pu", 0.90))

    wb = openpyxl.Workbook()

    thin = Side(style="thin", color=XLSX_COLORS["BORDER_GRAY"])
    med_navy = Side(style="medium", color=XLSX_COLORS["NAVY"])
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_hdr = Border(left=thin, right=thin, top=med_navy, bottom=med_navy)

    f_title = Font(name="Calibri", size=14, bold=True, color=XLSX_COLORS["WHITE"])
    f_sub = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    f_sec = Font(name="Calibri", size=11, bold=True, color=XLSX_COLORS["NAVY"])
    f_hdr = Font(name="Calibri", size=10, bold=True, color=XLSX_COLORS["WHITE"])
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_input = Font(name="Calibri", size=10, color="0000FF")

    fill_navy = PatternFill("solid", fgColor=XLSX_COLORS["NAVY"])
    fill_teal = PatternFill("solid", fgColor=XLSX_COLORS["TEAL"])
    fill_slate = PatternFill("solid", fgColor=XLSX_COLORS["SLATE_LIGHT"])
    fill_input = PatternFill("solid", fgColor=XLSX_COLORS["INPUT_BG"])

    sev_styles = {
        k: (
            PatternFill("solid", fgColor=XLSX_COLORS[k][0]),
            Font(name="Calibri", size=10, bold=True, color=XLSX_COLORS[k][1]),
        )
        for k in ("HOLD", "MAJOR", "MINOR", "REC", "INFO")
    }

    # --- TAB 1: Summary & Dashboard ---
    ws1 = wb.active
    ws1.title = "Summary & Dashboard"
    ws1.views.sheetView[0].showGridLines = True

    ws1.merge_cells("A1:F1")
    _set_safe_text(ws1["A1"], meta.get("title", "COMMENTS REVIEW SHEET (CRS) — ENGINEERING DRAWING REVIEW"))
    ws1["A1"].font = f_title
    ws1["A1"].fill = fill_navy
    ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.row_dimensions[1].height = 30

    ws1.merge_cells("A2:F2")
    _set_safe_text(ws1["A2"], meta.get("subtitle", "Lead Electrical Engineer & EPC Document Control Audit"))
    ws1["A2"].font = f_sub
    ws1["A2"].fill = fill_teal
    ws1["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.row_dimensions[2].height = 20

    meta_pairs = [
        ("Project", meta.get("project", "TBC"), "Document / Drawing No.", meta.get("doc_no", "TBC")),
        ("Facility / System", meta.get("facility", "TBC"), "Revision / Date", f"{meta.get('revision', 'TBC')} / {meta.get('date', 'TBC')}"),
        ("Governing Standards", meta.get("standards", "IEC / Utility Grid Code"), "Reviewer", meta.get("reviewer", "Ir. Lead EE")),
        ("Originator", meta.get("originator", "TBC"), "Overall Disposition", meta.get("disposition", "REJECTED — HOLD / REVISE & RESUBMIT (Code 3)")),
    ]
    row = 4
    ws1.cell(row, 1, "1. DOCUMENT & REVIEW METADATA").font = f_sec
    row += 1
    for k1, v1, k2, v2 in meta_pairs:
        ws1.cell(row, 1, k1).font = f_bold
        ws1.cell(row, 1).fill = fill_slate
        ws1.merge_cells(start_row=row, start_column=2, end_row=row, end_column=3)
        _set_safe_text(ws1.cell(row, 2), v1)
        ws1.cell(row, 2).font = f_body
        ws1.cell(row, 4, k2).font = f_bold
        ws1.cell(row, 4).fill = fill_slate
        ws1.merge_cells(start_row=row, start_column=5, end_row=row, end_column=6)
        _set_safe_text(ws1.cell(row, 5), v2)
        ws1.cell(row, 5).font = f_bold if k2 == "Overall Disposition" else f_body
        if k2 == "Overall Disposition" and "REJECTED" in str(v2).upper():
            ws1.cell(row, 5).fill = sev_styles["HOLD"][0]
            ws1.cell(row, 5).font = sev_styles["HOLD"][1]
        for c in range(1, 7):
            ws1.cell(row, c).border = b_cell
            ws1.cell(row, c).alignment = Alignment(vertical="center", wrap_text=True)
        meta_lines = max(
            _estimate_wrapped_lines(str(v1), 54),
            _estimate_wrapped_lines(str(v2), 24),
            _estimate_wrapped_lines(str(k2), 12),
            1,
        )
        ws1.row_dimensions[row].height = max(24.0, meta_lines * 15.0 + 6.0)
        row += 1

    last_crs_row = max(4, 3 + len(comments))
    row += 1
    ws1.cell(row, 1, "2. LIVE REVIEW SEVERITY & STATUS SUMMARY").font = f_sec
    row += 1
    dash_headers = ["Severity", "Meaning", "Total", "Open", "Closed", "% Closed"]
    for idx, h in enumerate(dash_headers, 1):
        c = ws1.cell(row, idx, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = b_hdr
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[row].height = 22
    row += 1

    dash_start = row
    sev_desc = [
        ("HOLD", "Critical / Safety / Guaranteed Maloperation — Do NOT release"),
        ("MAJOR", "Major Technical, Grid-Code Compliance, or Doc Control Failure"),
        ("MINOR", "Drafting, Legend, or Cross-Sheet Reference Inconsistency"),
        ("REC", "Editorial Cleanup or Best-Practice Engineering Note"),
    ]
    # Tab 2 Severity is Col E ($E) and Status is Col J ($J) after inserting Col C (PDF Markup Screenshot)
    for sev, desc in sev_desc:
        c1 = ws1.cell(row, 1, sev)
        c1.fill, c1.font = sev_styles[sev]
        c1.alignment = Alignment(horizontal="center", vertical="center")
        ws1.cell(row, 2, desc).font = f_body
        ws1.cell(row, 3, f"=COUNTIF('Comments Review Sheet'!$E$4:$E${last_crs_row}, A{row})").font = f_bold
        ws1.cell(row, 4, f"=COUNTIFS('Comments Review Sheet'!$E$4:$E${last_crs_row}, A{row}, 'Comments Review Sheet'!$J$4:$J${last_crs_row}, \"<>Closed\")").font = f_body
        ws1.cell(row, 5, f"=COUNTIFS('Comments Review Sheet'!$E$4:$E${last_crs_row}, A{row}, 'Comments Review Sheet'!$J$4:$J${last_crs_row}, \"Closed\")").font = f_body
        ws1.cell(row, 6, f"=IF(C{row}=0, 1, E{row}/C{row})").number_format = "0.0%"
        for c in range(1, 7):
            ws1.cell(row, c).border = b_cell
            if c >= 3:
                ws1.cell(row, c).alignment = Alignment(horizontal="center", vertical="center")
        ws1.row_dimensions[row].height = 20
        row += 1

    dash_end = row - 1
    ws1.cell(row, 1, "TOTAL").font = f_bold
    ws1.cell(row, 2, "All Review Comments").font = f_bold
    ws1.cell(row, 3, f"=SUM(C{dash_start}:C{dash_end})").font = f_bold
    ws1.cell(row, 4, f"=SUM(D{dash_start}:D{dash_end})").font = f_bold
    ws1.cell(row, 5, f"=SUM(E{dash_start}:E{dash_end})").font = f_bold
    ws1.cell(row, 6, f"=IF(C{row}=0, 1, E{row}/C{row})")
    ws1.cell(row, 6).font = f_bold
    ws1.cell(row, 6).number_format = "0.0%"
    for c in range(1, 7):
        ws1.cell(row, c).fill = fill_slate
        ws1.cell(row, c).border = b_hdr
        if c >= 3:
            ws1.cell(row, c).alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[row].height = 22

    for col_idx, width in enumerate([18, 48, 12, 16, 16, 16], 1):
        ws1.column_dimensions[get_column_letter(col_idx)].width = width

    # --- TAB 2: Comments Review Sheet (11 Columns: Col C = PDF Markup Screenshot) ---
    ws2 = wb.create_sheet("Comments Review Sheet")
    ws2.views.sheetView[0].showGridLines = True
    ws2.freeze_panes = "A4"

    ws2.merge_cells("A1:K1")
    _set_safe_text(ws2["A1"], f"COMMENTS REVIEW SHEET — {meta.get('project', 'Project')} ({meta.get('revision', 'Rev 0')})")
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_navy
    ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 28

    ws2.merge_cells("A2:K2")
    _set_safe_text(ws2["A2"], "Col C embeds real-PDF markup screenshots. Yellow columns (I–K) are contractor/originator editable response and status fields.")
    ws2["A2"].font = f_sub
    ws2["A2"].fill = fill_teal
    ws2["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[2].height = 18

    crs_headers = [
        "CRS ID",
        "Sheet / Ref",
        "PDF Markup Screenshot",
        "Category",
        "Severity",
        "Reviewer Comment",
        "Standard / Basis",
        "Recommended Resolution",
        "Originator Response",
        "Status",
        "Reviewer Back-Check",
    ]
    for idx, h in enumerate(crs_headers, 1):
        c = ws2.cell(3, idx, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = b_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws2.row_dimensions[3].height = 26

    # Column C target display box inside ~40-char column (~286 px)
    img_col_max_w_px = 270.0
    img_col_max_h_px = 215.0
    img_pad_px = 6

    for r_idx, item in enumerate(comments, 4):
        sev = str(item.get("severity", "MAJOR")).upper()
        comment_val, comment_plain = _build_rich_issues_value(item, "comment", "comment")
        res_val, res_plain = _build_rich_issues_value(item, "resolution", "resolution")

        vals = [
            item.get("id", f"CRS-{r_idx - 3:03d}"),
            item.get("sheet", ""),
            "",  # Col C: PDF Markup Screenshot (embedded image anchored inside cell)
            item.get("category", ""),
            sev,
            comment_val,
            item.get("standard", ""),
            res_val,
            item.get("response", ""),
            item.get("status", "Open"),
            item.get("backcheck", ""),
        ]
        for c_idx, val in enumerate(vals, 1):
            cell = ws2.cell(r_idx, c_idx)
            if isinstance(val, str):
                _set_safe_text(cell, val)
            else:
                cell.value = val
            cell.border = b_cell
            if c_idx == 1:
                cell.font = f_bold
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif c_idx == 3:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            elif c_idx == 5 and sev in sev_styles:
                cell.fill, cell.font = sev_styles[sev]
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif c_idx >= 9:
                cell.fill = fill_input
                cell.font = f_input
                cell.alignment = Alignment(horizontal="center" if c_idx == 10 else "left", vertical="top", wrap_text=True)
            else:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # Embed real-PDF cropped markup screenshot cleanly inside Col C if provided
        img_req_h_pt = 0.0
        shot_spec = item.get("screenshot")
        if shot_spec:
            shot_p = Path(shot_spec)
            if not shot_p.is_absolute():
                cand = (spec_path.parent / shot_p).resolve()
                shot_p = cand if cand.exists() else shot_p.resolve()
            if shot_p.exists():
                xl_img = _load_xl_image(shot_p)
                nat_w = max(1.0, float(xl_img.width))
                nat_h = max(1.0, float(xl_img.height))
                scale = min(img_col_max_w_px / nat_w, img_col_max_h_px / nat_h)
                disp_w = int(round(nat_w * scale))
                disp_h = int(round(nat_h * scale))
                xl_img.width = disp_w
                xl_img.height = disp_h
                col_c_px = img_col_max_w_px + 2 * img_pad_px
                h_off_px = max(img_pad_px, int(round((col_c_px - disp_w) / 2.0)))
                marker = AnchorMarker(
                    col=2,  # 0-based Col C
                    colOff=pixels_to_EMU(h_off_px),
                    row=r_idx - 1,
                    rowOff=pixels_to_EMU(img_pad_px),
                )
                size = XDRPositiveSize2D(cx=pixels_to_EMU(disp_w), cy=pixels_to_EMU(disp_h))
                xl_img.anchor = OneCellAnchor(_from=marker, ext=size)
                ws2.add_image(xl_img)
                # Convert pixels -> Excel row height points (1 px = 0.75 pt) + top/bottom padding
                img_req_h_pt = disp_h * 0.75 + 14.0

        # Estimate row height from longest wrapped field + embedded screenshot height
        c_lines = _estimate_wrapped_lines(comment_plain, 54)
        r_lines = _estimate_wrapped_lines(res_plain, 46)
        s_lines = _estimate_wrapped_lines(str(vals[6]), 24)
        text_req_h_pt = max(c_lines, r_lines, s_lines, 2) * 14.2 + 12.0
        ws2.row_dimensions[r_idx].height = min(max(text_req_h_pt, img_req_h_pt, 32.0), 409.0)

    if comments:
        dv = DataValidation(type="list", formula1='"Open,Accepted,Agreed - Revised,Clarified,Rejected,Closed"', allow_blank=False)
        ws2.add_data_validation(dv)
        dv.add(f"J4:J{last_crs_row}")

    for col_idx, width in enumerate([11, 20, 40, 22, 11, 58, 26, 50, 28, 14, 24], 1):
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    # --- TAB 3: Feeder & CT Audit ---
    ws3 = wb.create_sheet("Feeder & CT Audit")
    ws3.views.sheetView[0].showGridLines = True
    ws3.freeze_panes = "A6"

    ws3.merge_cells("A1:K1")
    _set_safe_text(ws3["A1"], f"BAY-BY-BAY FEEDER CURRENT & CT RATIO AUDIT ({v_nom:.0f} kV)")
    ws3["A1"].font = f_title
    ws3["A1"].fill = fill_navy
    ws3["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws3.row_dimensions[1].height = 28

    ws3.cell(3, 1, "Nominal Voltage (kV)").font = f_bold
    ws3.cell(3, 2, v_nom).font = f_input
    ws3.cell(3, 2).fill = fill_input
    ws3.cell(3, 3, "Min Voltage (pu)").font = f_bold
    ws3.cell(3, 4, v_min_pu).font = f_input
    ws3.cell(3, 4).fill = fill_input
    ws3.cell(3, 5, "Default PF (MW bays)").font = f_bold
    ws3.cell(3, 6, pf_default).font = f_input
    ws3.cell(3, 6).fill = fill_input
    for c in range(1, 7):
        ws3.cell(3, c).border = b_cell
        ws3.cell(3, c).alignment = Alignment(horizontal="center" if c in (2, 4, 6) else "left", vertical="center", wrap_text=True)
    ws3.row_dimensions[3].height = 28

    ct_headers = [
        "Bay", "Feeder / Circuit", "Rating", "Unit", "CT Primary (A)",
        "I @ 1.0 pu (A)", "I @ Min pu (A)", "CT Load @ 1.0 pu", "CT Load @ Min pu",
        "Audit Status", "Notes / Findings",
    ]
    for idx, h in enumerate(ct_headers, 1):
        c = ws3.cell(5, idx, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = b_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws3.row_dimensions[5].height = 24

    for idx, f in enumerate(feeders, 6):
        _set_safe_text(ws3.cell(idx, 1), str(f.get("bay", "")))
        ws3.cell(idx, 1).font = f_bold
        _set_safe_text(ws3.cell(idx, 2), str(f.get("feeder", "")))
        ws3.cell(idx, 2).font = f_body
        ws3.cell(idx, 3, float(f.get("rating", 0))).font = f_body
        _set_safe_text(ws3.cell(idx, 4), str(f.get("unit", "MVA")).upper())
        ws3.cell(idx, 4).font = f_body
        ws3.cell(idx, 5, float(f.get("ct_primary_a", 0))).font = f_body
        # Live Excel formulas referencing parameters in row 3
        ws3.cell(idx, 6, f'=IF(D{idx}="MW", C{idx}*1000/(SQRT(3)*$B$3*$F$3), C{idx}*1000/(SQRT(3)*$B$3))').number_format = "#,##0.0"
        ws3.cell(idx, 7, f"=F{idx}/$D$3").number_format = "#,##0.0"
        ws3.cell(idx, 8, f"=IF(E{idx}>0, F{idx}/E{idx}, 0)").number_format = "0.0%"
        ws3.cell(idx, 9, f"=IF(E{idx}>0, G{idx}/E{idx}, 0)").number_format = "0.0%"
        ws3.cell(idx, 10, f'=IF(OR(H{idx}>1, I{idx}>1.2), "FAIL - OVERLOAD", IF(H{idx}<0.15, "FAIL - UNDERLOAD", IF(H{idx}>0.8, "WARN - HIGH", "PASS")))').font = f_bold
        _set_safe_text(ws3.cell(idx, 11), str(f.get("notes", "")))
        ws3.cell(idx, 11).font = f_body
        for c in range(1, 12):
            ws3.cell(idx, c).border = b_cell
            ws3.cell(idx, c).alignment = Alignment(
                horizontal="center" if c in (1, 3, 4, 5, 6, 7, 8, 9, 10) else "left",
                vertical="center",
                wrap_text=True,
            )
        ws3.row_dimensions[idx].height = 24

    for col_idx, width in enumerate([14, 28, 10, 8, 14, 14, 15, 16, 16, 18, 42], 1):
        ws3.column_dimensions[get_column_letter(col_idx)].width = width

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    print(f"Wrote 3-tab Excel CRS ({len(comments)} comments, {len(feeders)} feeders) -> {out_path}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 4: annotate-pdf
# ---------------------------------------------------------------------------
def _auto_arrow_points(callout_rect, target_rect, pymupdf):
    cx = (callout_rect.x0 + callout_rect.x1) / 2.0
    cy = (callout_rect.y0 + callout_rect.y1) / 2.0
    tx = (target_rect.x0 + target_rect.x1) / 2.0
    ty = (target_rect.y0 + target_rect.y1) / 2.0
    if callout_rect.x1 < target_rect.x0:
        return pymupdf.Point(callout_rect.x1, cy), pymupdf.Point(target_rect.x0, ty)
    if callout_rect.x0 > target_rect.x1:
        return pymupdf.Point(callout_rect.x0, cy), pymupdf.Point(target_rect.x1, ty)
    if callout_rect.y1 < target_rect.y0:
        return pymupdf.Point(cx, callout_rect.y1), pymupdf.Point(tx, target_rect.y0)
    return pymupdf.Point(cx, callout_rect.y0), pymupdf.Point(tx, target_rect.y1)


def _xml_escape_ascii(text: str) -> str:
    """Escape HTML entities and encode non-ASCII characters as numeric XML entities for clean PDF /RC."""
    return _html.escape(str(text), quote=True).encode("ascii", "xmlcharrefreplace").decode("ascii")


def _pdf_literal_string(text: str) -> str:
    """Format a PDF string object: pure ASCII literal `(...)` or UTF-16BE BOM hex `<FEFF...>`."""
    if all(ord(c) < 128 for c in text):
        escaped = (
            text.replace("\\", "\\\\")
            .replace("(", "\\(")
            .replace(")", "\\)")
            .replace("\r", "\\r")
            .replace("\n", "\\n")
        )
        return f"({escaped})"
    hex_bytes = (b"\xfe\xff" + text.encode("utf-16-be")).hex().upper()
    return f"<{hex_bytes}>"


def _build_rich_callout_html(
    crs_id: str,
    sev: str,
    topic: str,
    subtopics: List[Dict[str, Any]],
    hex_text: str,
    fontsize: float,
    top_ref: str = "",
) -> Tuple[str, str]:
    """
    Build exact structured XHTML + plain-text mirror for a native rich FreeText comment card:
      [CRS-XXX SEVERITY] - TOPIC  (BOLD)
      1. SUBTOPIC-TITLE           (BOLD)
         1a. WHAT: ...            (BOLD label + regular text)
         1b. WHY: ...             (BOLD label + regular text)
         1c. TO-DO: ...           (BOLD label + regular text)
         Ref: ...                 (ENTIRE line ITALIC)
    """
    indent_pt = round(max(5.5, fontsize * 1.45), 2)
    sub_gap_pt = round(max(1.5, fontsize * 0.36), 2)
    pad_v = round(max(1.5, fontsize * 0.35), 2)
    pad_h = round(max(2.5, fontsize * 0.52), 2)

    header_plain = f"[{crs_id} {sev}] - {topic}" if topic else f"[{crs_id} {sev}]"
    html_parts = [
        f'<div style="font-family: Helvetica, Arial, sans-serif; font-size: {fontsize:.2f}pt; '
        f'line-height: 1.23; color: {hex_text}; margin: 0; padding: {pad_v}pt {pad_h}pt;">',
        f"<div><b>{_xml_escape_ascii(header_plain)}</b></div>",
    ]
    plain_lines = [header_plain]

    any_sub_ref = False
    for idx, st in enumerate(subtopics, 1):
        st_title = str(st.get("title", "")).strip()
        st_what = str(st.get("what", "")).strip()
        st_why = str(st.get("why", "")).strip()
        st_todo = str(st.get("todo", "")).strip()
        st_ref = str(st.get("ref", "")).strip()

        if st_title:
            html_parts.append(
                f'<div style="margin-top: {sub_gap_pt}pt;"><b>{idx}. {_xml_escape_ascii(st_title)}</b></div>'
            )
            plain_lines.append(f"{idx}. {st_title}")
        if st_what:
            html_parts.append(
                f'<div style="margin-left: {indent_pt}pt;"><b>{idx}a. WHAT:</b> {_xml_escape_ascii(st_what)}</div>'
            )
            plain_lines.append(f"   {idx}a. WHAT: {st_what}")
        if st_why:
            html_parts.append(
                f'<div style="margin-left: {indent_pt}pt;"><b>{idx}b. WHY:</b> {_xml_escape_ascii(st_why)}</div>'
            )
            plain_lines.append(f"   {idx}b. WHY: {st_why}")
        if st_todo:
            html_parts.append(
                f'<div style="margin-left: {indent_pt}pt;"><b>{idx}c. TO-DO:</b> {_xml_escape_ascii(st_todo)}</div>'
            )
            plain_lines.append(f"   {idx}c. TO-DO: {st_todo}")
        if st_ref:
            any_sub_ref = True
            html_parts.append(
                f'<div style="margin-left: {indent_pt}pt;"><i>Ref: {_xml_escape_ascii(st_ref)}</i></div>'
            )
            plain_lines.append(f"   Ref: {st_ref}")

    if top_ref and not any_sub_ref:
        html_parts.append(
            f'<div style="margin-left: {indent_pt}pt; margin-top: {sub_gap_pt}pt;">'
            f'<i>Ref: {_xml_escape_ascii(top_ref)}</i></div>'
        )
        plain_lines.append(f"   Ref: {top_ref}")

    html_parts.append("</div>")
    return "".join(html_parts), "\n".join(plain_lines)


def _measure_story_height(html: str, box_width_pt: float, pymupdf) -> Tuple[float, int]:
    """Measure exact rendered height of rich HTML inside box_width_pt using PyMuPDF Story."""
    usable_w = max(24.0, box_width_pt - 5.0)
    story = pymupdf.Story(html=html, user_css="body { margin: 0; padding: 0; }")
    more, filled = story.place(pymupdf.Rect(0, 0, usable_w, 4000.0))
    return float(filled[3]), int(more)


def _rect_is_clear(
    cand,
    page_rect,
    obstacles: List[Any],
    placed_boxes: List[Any],
    target_rects: List[Any],
    pymupdf,
    margin: float = 8.0,
) -> bool:
    if (
        cand.x0 < page_rect.x0 + margin
        or cand.y0 < page_rect.y0 + margin
        or cand.x1 > page_rect.x1 - margin
        or cand.y1 > page_rect.y1 - margin
    ):
        return False
    for r in placed_boxes:
        if cand.intersects(pymupdf.Rect(r.x0 - 2.0, r.y0 - 2.0, r.x1 + 2.0, r.y1 + 2.0)):
            return False
    for r in target_rects:
        if cand.intersects(pymupdf.Rect(r.x0 - 2.0, r.y0 - 2.0, r.x1 + 2.0, r.y1 + 2.0)):
            return False
    for obs in obstacles:
        if cand.intersects(obs):
            return False
    return True


def _fit_rich_callout(
    page,
    base_rect,
    crs_id: str,
    sev: str,
    topic: str,
    subtopics: List[Dict[str, Any]],
    hex_text: str,
    top_ref: str,
    start_fs: float,
    min_fs: float,
    auto_shrink: bool,
    obstacles: List[Any],
    placed_boxes: List[Any],
    target_rects: List[Any],
    pymupdf,
) -> Tuple[Any, str, str, float]:
    """
    Dynamically scale fontsize (from start_fs down to min_fs) using exact PyMuPDF Story layout
    measurement so ALL rich text fits cleanly inside base_rect with ZERO truncation.
    If needed at min_fs, gently expands height ONLY into verified obstacle-free open whitespace.
    """
    best_html = ""
    best_plain = ""
    best_fs = min_fs
    best_req_h = base_rect.height

    steps = max(1, int(round((start_fs - min_fs) / 0.15))) + 1
    for i in range(steps):
        fs = max(min_fs, round(start_fs - i * 0.15, 2))
        html, plain = _build_rich_callout_html(crs_id, sev, topic, subtopics, hex_text, fs, top_ref)
        measured_h, more = _measure_story_height(html, base_rect.width, pymupdf)
        req_h = measured_h + 7.5
        best_html, best_plain, best_fs, best_req_h = html, plain, fs, req_h
        if more == 0 and req_h <= base_rect.height:
            fitted = pymupdf.Rect(base_rect)
            if auto_shrink and req_h < base_rect.height - 2.0:
                fitted.y1 = fitted.y0 + req_h
            return fitted, html, plain, fs

    # If still taller than base_rect at min_fs, try gentle expansion into verified open whitespace
    if best_req_h > base_rect.height:
        extra = best_req_h - base_rect.height
        cands = [
            pymupdf.Rect(base_rect.x0, base_rect.y0, base_rect.x1, base_rect.y0 + best_req_h),
            pymupdf.Rect(base_rect.x0, base_rect.y1 - best_req_h, base_rect.x1, base_rect.y1),
            pymupdf.Rect(base_rect.x0, base_rect.y0 - extra / 2.0, base_rect.x1, base_rect.y1 + extra / 2.0),
        ]
        for cand in cands:
            if _rect_is_clear(cand, page.rect, obstacles, placed_boxes, target_rects, pymupdf):
                return cand, best_html, best_plain, best_fs
        # Last resort: shrink fontsize further down to 3.0 pt so zero text is ever clipped
        for fs_x in (3.4, 3.2, 3.0):
            html, plain = _build_rich_callout_html(crs_id, sev, topic, subtopics, hex_text, fs_x, top_ref)
            measured_h, more = _measure_story_height(html, base_rect.width, pymupdf)
            req_h = measured_h + 7.5
            if more == 0 and req_h <= base_rect.height:
                return pymupdf.Rect(base_rect), html, plain, fs_x

    return pymupdf.Rect(base_rect), best_html, best_plain, best_fs


def _add_rich_freetext_annot(
    page,
    doc,
    rect,
    html: str,
    plain_text: str,
    stroke_col: Tuple[float, float, float],
    fill_col: Tuple[float, float, float],
    author: str,
    subject: str,
    fontsize: float,
    border_width: float = 1.0,
):
    """Create a native editable rich-text FreeText annotation with clean XHTML /RC and colored border."""
    ft = page.add_freetext_annot(
        rect,
        html,
        fontsize=fontsize,
        text_color=stroke_col,
        border_color=stroke_col,
        fill_color=fill_col,
        border_width=border_width,
        richtext=True,
    )
    # Remove PyMuPDF's hardcoded leading spaces inside <body> so zero phantom top blank line renders
    clean_rc = (
        '<?xml version="1.0"?>'
        '<body xmlns="http://www.w3.org/1999/xhtml" '
        'xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/" '
        'xfa:contentType="text/html" xfa:APIVersion="Acrobat:8.0.0" xfa:spec="2.4">'
        f"{html}</body>"
    )
    doc.xref_set_key(ft.xref, "RC", _pdf_literal_string(clean_rc))
    ft.set_info(title=author, subject=subject)
    ft.update(text_color=stroke_col, fill_color=fill_col, border_color=stroke_col)
    if plain_text:
        doc.xref_set_key(ft.xref, "Contents", _pdf_literal_string(plain_text))
    return ft


def cmd_annotate_pdf(args: argparse.Namespace) -> int:
    import pymupdf

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    author = spec.get("author", "Ir. Lead EE")
    crs_dict = spec.get("crs_lookup", {})
    banners = spec.get("banners", {})
    markups = spec.get("markups", [])

    doc = pymupdf.open(str(args.pdf))
    total_annots = 0

    # Precompute page obstacle rects (text words + small/medium drawing primitives) for safe auto-fit
    page_obstacles: Dict[int, List[Any]] = {}
    placed_boxes_by_page: Dict[int, List[Any]] = {}
    all_targets_by_page: Dict[int, List[Any]] = {}
    for m in markups:
        pidx = int(m["page"]) - 1
        if 0 <= pidx < len(doc):
            all_targets_by_page.setdefault(pidx, []).append(pymupdf.Rect(*m["target_rect"]))

    # Optional status banners per page
    for pno_str, binfo in banners.items():
        pidx = int(pno_str) - 1
        if 0 <= pidx < len(doc):
            page = doc[pidx]
            rect = pymupdf.Rect(*binfo.get("rect", [16, 15, 588, 34]))
            sev = binfo.get("severity", "HOLD").upper()
            col = PDF_COLORS.get(sev, PDF_COLORS["HOLD"])
            ft = page.add_freetext_annot(
                rect,
                binfo.get("text", "REVIEWED — REJECTED / HOLD"),
                fontsize=float(binfo.get("fontsize", 7.2)),
                fontname="hebo",
                text_color=col["text"],
                fill_color=col["fill"],
                align=pymupdf.TEXT_ALIGN_LEFT,
            )
            ft.set_border(width=1.2)
            ft.set_info(title=author, subject="Review Status Stamp")
            ft.update(fill_color=col["fill"], text_color=col["text"])
            placed_boxes_by_page.setdefault(pidx, []).append(rect)

    crop_records: List[Dict[str, Any]] = []

    for m in markups:
        pidx = int(m["page"]) - 1
        if not (0 <= pidx < len(doc)):
            continue
        page = doc[pidx]
        if pidx not in page_obstacles:
            obs = [pymupdf.Rect(w[:4]) for w in page.get_text("words")]
            for d in page.get_drawings():
                dr = d.get("rect")
                if dr and dr.width < page.rect.width * 0.6 and dr.height < page.rect.height * 0.6:
                    obs.append(dr)
            page_obstacles[pidx] = obs

        crs_id = m["crs_id"]
        entry = crs_dict.get(crs_id, {})
        sev = str(m.get("severity", entry.get("severity", "MAJOR"))).upper()
        col = PDF_COLORS.get(sev, PDF_COLORS["MAJOR"])

        t_rect = pymupdf.Rect(*m["target_rect"])
        c_rect = pymupdf.Rect(*m["callout_rect"])
        subtopics = m.get("subtopics") or entry.get("subtopics")

        if subtopics:
            topic = str(m.get("topic") or entry.get("topic") or m.get("label") or crs_id).strip()
            top_ref = str(m.get("ref") or entry.get("ref") or "").strip()
            start_fs = float(m.get("fontsize", 5.5))
            min_fs = float(m.get("min_fontsize", 3.6))
            auto_shrink = bool(m.get("auto_shrink", True))
            c_rect, html_body, plain_body, used_fs = _fit_rich_callout(
                page=page,
                base_rect=c_rect,
                crs_id=crs_id,
                sev=sev,
                topic=topic,
                subtopics=subtopics,
                hex_text=col["hex_text"],
                top_ref=top_ref,
                start_fs=start_fs,
                min_fs=min_fs,
                auto_shrink=auto_shrink,
                obstacles=page_obstacles[pidx],
                placed_boxes=placed_boxes_by_page.get(pidx, []),
                target_rects=all_targets_by_page.get(pidx, []),
                pymupdf=pymupdf,
            )
            full_body = m.get("popup_text") or entry.get("popup_text") or plain_body
            popup_text = full_body if full_body.startswith(f"[{crs_id}") else f"[{crs_id} — {sev}]\n{full_body}"
        else:
            html_body = ""
            plain_body = ""
            used_fs = float(m.get("fontsize", 5.8))
            full_body = m.get("popup_text") or entry.get("popup_text") or m.get("label", crs_id)
            popup_text = f"[{crs_id} — {sev}]\n{full_body}"

        r_annot = page.add_rect_annot(t_rect)
        r_annot.set_colors(stroke=col["stroke"], fill=col["fill"])
        r_annot.set_opacity(float(m.get("opacity", 0.28)))
        if m.get("dashed"):
            r_annot.set_border(width=1.4, dashes=[4, 2])
        else:
            r_annot.set_border(width=1.6)
        r_annot.set_info(title=author, subject=f"{crs_id} [{sev}]", content=popup_text)
        r_annot.update()

        if m.get("arrow_from") and m.get("arrow_to"):
            p1 = pymupdf.Point(*m["arrow_from"])
            p2 = pymupdf.Point(*m["arrow_to"])
        else:
            p1, p2 = _auto_arrow_points(c_rect, t_rect, pymupdf)

        l_annot = page.add_line_annot(p1, p2)
        l_annot.set_colors(stroke=col["stroke"], fill=col["stroke"])
        l_annot.set_border(width=1.1)
        l_annot.set_line_ends(pymupdf.PDF_ANNOT_LE_NONE, pymupdf.PDF_ANNOT_LE_CLOSED_ARROW)
        l_annot.set_info(title=author, subject=f"{crs_id} [{sev}]", content=popup_text)
        l_annot.update()

        if subtopics:
            _add_rich_freetext_annot(
                page=page,
                doc=doc,
                rect=c_rect,
                html=html_body,
                plain_text=plain_body,
                stroke_col=col["stroke"],
                fill_col=col["fill"],
                author=author,
                subject=f"{crs_id} [{sev}]",
                fontsize=used_fs,
                border_width=float(m.get("border_width", 1.0)),
            )
        else:
            ft = page.add_freetext_annot(
                c_rect,
                m.get("label", f"[{crs_id} {sev}]"),
                fontsize=used_fs,
                fontname="hebo",
                text_color=col["text"],
                fill_color=col["fill"],
                align=pymupdf.TEXT_ALIGN_LEFT,
            )
            ft.set_border(width=1.0)
            ft.set_info(title=author, subject=f"{crs_id} [{sev}]")
            ft.update(fill_color=col["fill"], text_color=col["text"])

        placed_boxes_by_page.setdefault(pidx, []).append(c_rect)
        crop_records.append({
            "page_idx": pidx,
            "crs_id": crs_id,
            "target_rect": t_rect,
            "callout_rect": c_rect,
            "crop_pad": float(m.get("crop_pad", 24.0)),
            "crop_rect": m.get("crop_rect"),
        })
        total_annots += 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path), garbage=3, deflate=True)

    if args.preview_dir:
        pdir = Path(args.preview_dir)
        pdir.mkdir(parents=True, exist_ok=True)
        prev_pages = (
            [int(p.strip()) for p in args.preview_pages.split(",") if p.strip()]
            if args.preview_pages
            else list(range(1, len(doc) + 1))
        )
        for pno in prev_pages:
            if 1 <= pno <= len(doc):
                pix = doc[pno - 1].get_pixmap(dpi=args.preview_dpi, annots=True)
                pix.save(str(pdir / f"markup_page_{pno:02d}.png"))

    crop_dir_arg = getattr(args, "crop_dir", "")
    if crop_dir_arg:
        cdir = Path(crop_dir_arg)
        cdir.mkdir(parents=True, exist_ok=True)
        crop_dpi = int(getattr(args, "crop_dpi", 220))
        for rec in crop_records:
            pg = doc[rec["page_idx"]]
            if rec.get("crop_rect"):
                clip = pymupdf.Rect(*rec["crop_rect"]) & pg.rect
            else:
                union = pymupdf.Rect(rec["target_rect"]) | pymupdf.Rect(rec["callout_rect"])
                pad = rec["crop_pad"]
                clip = pymupdf.Rect(
                    max(pg.rect.x0, union.x0 - pad),
                    max(pg.rect.y0, union.y0 - pad),
                    min(pg.rect.x1, union.x1 + pad),
                    min(pg.rect.y1, union.y1 + pad),
                )
            cpix = pg.get_pixmap(clip=clip, dpi=crop_dpi, annots=True)
            cpix.save(str(cdir / f"crop_{rec['crs_id']}.png"))

    doc.close()
    print(f"Annotated {total_annots} markup callout(s) -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Protection SLD & Drawing Checker Review Toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Extract PDF text blocks + coords to JSON and optional PNG crops")
    p_ins.add_argument("--pdf", required=True)
    p_ins.add_argument("--out-dir", required=True)
    p_ins.add_argument("--dpi", type=int, default=200)
    p_ins.add_argument("--pages", default="", help="Comma-separated 1-based page numbers to render")
    p_ins.add_argument("--render", action="store_true", help="Render PNG previews")
    p_ins.add_argument("--quadrants", action="store_true", help="Also render 4 high-DPI quadrant crops")
    p_ins.set_defaults(func=cmd_inspect)

    p_ct = sub.add_parser("audit-ct", help="Audit bay feeder currents vs CT primary ratings")
    p_ct.add_argument("--input", required=True, help="JSON file with feeder definitions")
    p_ct.add_argument("--voltage-kv", type=float, default=230.0)
    p_ct.add_argument("--pf", type=float, default=0.85)
    p_ct.add_argument("--v-min-pu", type=float, default=0.90)
    p_ct.add_argument("--json", action="store_true")
    p_ct.set_defaults(func=cmd_audit_ct)

    p_crs = sub.add_parser("build-crs", help="Generate 3-tab Corporate Excel CRS (.xlsx)")
    p_crs.add_argument("--spec", required=True, help="JSON CRS spec")
    p_crs.add_argument("--output", required=True, help="Output .xlsx path")
    p_crs.set_defaults(func=cmd_build_crs)

    p_ann = sub.add_parser("annotate-pdf", help="Generate native redline-annotated markup PDF")
    p_ann.add_argument("--pdf", required=True, help="Source PDF (never modified)")
    p_ann.add_argument("--spec", required=True, help="JSON markup spec")
    p_ann.add_argument("--output", required=True, help="Output markup PDF path")
    p_ann.add_argument("--preview-dir", default="", help="Optional folder for rendered QA PNGs")
    p_ann.add_argument("--preview-pages", default="", help="Comma-separated 1-based pages for previews")
    p_ann.add_argument("--preview-dpi", type=int, default=160)
    p_ann.add_argument("--crop-dir", default="", help="Optional folder to auto-crop high-DPI PNG around every comment")
    p_ann.add_argument("--crop-dpi", type=int, default=220)
    p_ann.set_defaults(func=cmd_annotate_pdf)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
