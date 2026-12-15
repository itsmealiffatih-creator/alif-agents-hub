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
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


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
    "MINOR": ("FCF3CF", "7D6608"),
    "REC": ("D4EFDF", "1E8449"),
}

PDF_COLORS = {
    "HOLD":  {"stroke": (0.78, 0.12, 0.12), "fill": (1.00, 0.90, 0.90), "text": (0.58, 0.06, 0.06)},
    "MAJOR": {"stroke": (0.85, 0.36, 0.00), "fill": (1.00, 0.94, 0.85), "text": (0.60, 0.24, 0.00)},
    "MINOR": {"stroke": (0.72, 0.56, 0.00), "fill": (1.00, 0.98, 0.84), "text": (0.48, 0.37, 0.00)},
    "REC":   {"stroke": (0.11, 0.52, 0.28), "fill": (0.90, 0.98, 0.92), "text": (0.07, 0.36, 0.19)},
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
def cmd_build_crs(args: argparse.Namespace) -> int:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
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

    f_title = Font(name="Arial", size=14, bold=True, color=XLSX_COLORS["WHITE"])
    f_sub = Font(name="Arial", size=10, italic=True, color="E2E8F0")
    f_sec = Font(name="Arial", size=11, bold=True, color=XLSX_COLORS["NAVY"])
    f_hdr = Font(name="Arial", size=10, bold=True, color=XLSX_COLORS["WHITE"])
    f_bold = Font(name="Arial", size=9.5, bold=True, color="1A202C")
    f_body = Font(name="Arial", size=9.5, color="1A202C")
    f_input = Font(name="Arial", size=9.5, color="0000FF")

    fill_navy = PatternFill("solid", fgColor=XLSX_COLORS["NAVY"])
    fill_teal = PatternFill("solid", fgColor=XLSX_COLORS["TEAL"])
    fill_slate = PatternFill("solid", fgColor=XLSX_COLORS["SLATE_LIGHT"])
    fill_white = PatternFill("solid", fgColor=XLSX_COLORS["WHITE"])
    fill_input = PatternFill("solid", fgColor=XLSX_COLORS["INPUT_BG"])

    sev_styles = {
        k: (
            PatternFill("solid", fgColor=XLSX_COLORS[k][0]),
            Font(name="Arial", size=9.5, bold=True, color=XLSX_COLORS[k][1]),
        )
        for k in ("HOLD", "MAJOR", "MINOR", "REC")
    }

    # --- TAB 1: Summary & Dashboard ---
    ws1 = wb.active
    ws1.title = "Summary & Dashboard"
    ws1.views.sheetView[0].showGridLines = True

    ws1.merge_cells("A1:F1")
    ws1["A1"] = meta.get("title", "COMMENTS REVIEW SHEET (CRS) — ENGINEERING DRAWING REVIEW")
    ws1["A1"].font = f_title
    ws1["A1"].fill = fill_navy
    ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.row_dimensions[1].height = 30

    ws1.merge_cells("A2:F2")
    ws1["A2"] = meta.get("subtitle", "Lead Electrical Engineer & EPC Document Control Audit")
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
        ws1.cell(row, 2, v1).font = f_body
        ws1.cell(row, 4, k2).font = f_bold
        ws1.cell(row, 4).fill = fill_slate
        ws1.merge_cells(start_row=row, start_column=5, end_row=row, end_column=6)
        ws1.cell(row, 5, v2).font = f_bold if k2 == "Overall Disposition" else f_body
        if k2 == "Overall Disposition" and "REJECTED" in str(v2).upper():
            ws1.cell(row, 5).fill = sev_styles["HOLD"][0]
            ws1.cell(row, 5).font = sev_styles["HOLD"][1]
        for c in range(1, 7):
            ws1.cell(row, c).border = b_cell
            ws1.cell(row, c).alignment = Alignment(vertical="center", wrap_text=True)
        ws1.row_dimensions[row].height = 22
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
    for sev, desc in sev_desc:
        c1 = ws1.cell(row, 1, sev)
        c1.fill, c1.font = sev_styles[sev]
        c1.alignment = Alignment(horizontal="center", vertical="center")
        ws1.cell(row, 2, desc).font = f_body
        ws1.cell(row, 3, f"=COUNTIF('Comments Review Sheet'!$D$4:$D${last_crs_row}, A{row})").font = f_bold
        ws1.cell(row, 4, f"=COUNTIFS('Comments Review Sheet'!$D$4:$D${last_crs_row}, A{row}, 'Comments Review Sheet'!$I$4:$I${last_crs_row}, \"<>Closed\")").font = f_body
        ws1.cell(row, 5, f"=COUNTIFS('Comments Review Sheet'!$D$4:$D${last_crs_row}, A{row}, 'Comments Review Sheet'!$I$4:$I${last_crs_row}, \"Closed\")").font = f_body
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

    for col_idx, width in enumerate([16, 48, 12, 12, 12, 14], 1):
        ws1.column_dimensions[get_column_letter(col_idx)].width = width

    # --- TAB 2: Comments Review Sheet ---
    ws2 = wb.create_sheet("Comments Review Sheet")
    ws2.views.sheetView[0].showGridLines = True
    ws2.freeze_panes = "A4"

    ws2.merge_cells("A1:J1")
    ws2["A1"] = f"COMMENTS REVIEW SHEET — {meta.get('project', 'Project')} ({meta.get('revision', 'Rev 0')})"
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_navy
    ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 28

    ws2.merge_cells("A2:J2")
    ws2["A2"] = "Yellow columns (H–J) are contractor/originator editable response and status fields."
    ws2["A2"].font = f_sub
    ws2["A2"].fill = fill_teal
    ws2["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[2].height = 18

    crs_headers = [
        "CRS ID", "Sheet / Ref", "Category", "Severity",
        "Reviewer Comment", "Standard / Basis", "Recommended Resolution",
        "Originator Response", "Status", "Reviewer Back-Check",
    ]
    for idx, h in enumerate(crs_headers, 1):
        c = ws2.cell(3, idx, h)
        c.font = f_hdr
        c.fill = fill_navy
        c.border = b_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws2.row_dimensions[3].height = 26

    for r_idx, item in enumerate(comments, 4):
        sev = str(item.get("severity", "MAJOR")).upper()
        vals = [
            item.get("id", f"CRS-{r_idx - 3:03d}"),
            item.get("sheet", ""),
            item.get("category", ""),
            sev,
            item.get("comment", ""),
            item.get("standard", ""),
            item.get("resolution", ""),
            item.get("response", ""),
            item.get("status", "Open"),
            item.get("backcheck", ""),
        ]
        for c_idx, val in enumerate(vals, 1):
            cell = ws2.cell(r_idx, c_idx, val)
            cell.border = b_cell
            if c_idx == 1:
                cell.font = f_bold
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif c_idx == 4 and sev in sev_styles:
                cell.fill, cell.font = sev_styles[sev]
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif c_idx >= 8:
                cell.fill = fill_input
                cell.font = f_input
                cell.alignment = Alignment(horizontal="center" if c_idx == 9 else "left", vertical="top", wrap_text=True)
            else:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        # Estimate row height from longest wrapped field
        max_lines = max(
            len(str(vals[4])) // 55 + str(vals[4]).count("\n") + 1,
            len(str(vals[6])) // 42 + str(vals[6]).count("\n") + 1,
            2,
        )
        ws2.row_dimensions[r_idx].height = min(max(max_lines * 14.5, 28), 160)

    if comments:
        dv = DataValidation(type="list", formula1='"Open,Accepted,Agreed - Revised,Clarified,Rejected,Closed"', allow_blank=False)
        ws2.add_data_validation(dv)
        dv.add(f"I4:I{last_crs_row}")

    for col_idx, width in enumerate([11, 20, 20, 10, 56, 26, 44, 30, 14, 24], 1):
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    # --- TAB 3: Feeder & CT Audit ---
    ws3 = wb.create_sheet("Feeder & CT Audit")
    ws3.views.sheetView[0].showGridLines = True
    ws3.freeze_panes = "A6"

    ws3.merge_cells("A1:K1")
    ws3["A1"] = f"BAY-BY-BAY FEEDER CURRENT & CT RATIO AUDIT ({v_nom:.0f} kV)"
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
        ws3.cell(idx, 1, f.get("bay", "")).font = f_bold
        ws3.cell(idx, 2, f.get("feeder", "")).font = f_body
        ws3.cell(idx, 3, float(f.get("rating", 0))).font = f_body
        ws3.cell(idx, 4, f.get("unit", "MVA").upper()).font = f_body
        ws3.cell(idx, 5, float(f.get("ct_primary_a", 0))).font = f_body
        # Live Excel formulas referencing parameters in row 3
        ws3.cell(idx, 6, f'=IF(D{idx}="MW", C{idx}*1000/(SQRT(3)*$B$3*$F$3), C{idx}*1000/(SQRT(3)*$B$3))').number_format = "#,##0.0"
        ws3.cell(idx, 7, f"=F{idx}/$D$3").number_format = "#,##0.0"
        ws3.cell(idx, 8, f"=IF(E{idx}>0, F{idx}/E{idx}, 0)").number_format = "0.0%"
        ws3.cell(idx, 9, f"=IF(E{idx}>0, G{idx}/E{idx}, 0)").number_format = "0.0%"
        ws3.cell(idx, 10, f'=IF(OR(H{idx}>1, I{idx}>1.2), "FAIL - OVERLOAD", IF(H{idx}<0.15, "FAIL - UNDERLOAD", IF(H{idx}>0.8, "WARN - HIGH", "PASS")))').font = f_bold
        ws3.cell(idx, 11, f.get("notes", "")).font = f_body
        for c in range(1, 12):
            ws3.cell(idx, c).border = b_cell
            ws3.cell(idx, c).alignment = Alignment(
                horizontal="center" if c in (1, 3, 4, 5, 6, 7, 8, 9, 10) else "left",
                vertical="center",
                wrap_text=True,
            )
        ws3.row_dimensions[idx].height = 22

    for col_idx, width in enumerate([12, 28, 10, 8, 14, 14, 15, 16, 16, 18, 36], 1):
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


def cmd_annotate_pdf(args: argparse.Namespace) -> int:
    import pymupdf

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    author = spec.get("author", "Ir. Lead EE")
    crs_dict = spec.get("crs_lookup", {})
    banners = spec.get("banners", {})
    markups = spec.get("markups", [])

    doc = pymupdf.open(str(args.pdf))
    total_annots = 0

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

    for m in markups:
        pidx = int(m["page"]) - 1
        if not (0 <= pidx < len(doc)):
            continue
        page = doc[pidx]
        crs_id = m["crs_id"]
        entry = crs_dict.get(crs_id, {})
        sev = str(m.get("severity", entry.get("severity", "MAJOR"))).upper()
        col = PDF_COLORS.get(sev, PDF_COLORS["MAJOR"])
        full_body = m.get("popup_text") or entry.get("popup_text") or m.get("label", crs_id)
        popup_text = f"[{crs_id} — {sev}]\n{full_body}"

        t_rect = pymupdf.Rect(*m["target_rect"])
        c_rect = pymupdf.Rect(*m["callout_rect"])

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

        ft = page.add_freetext_annot(
            c_rect,
            m.get("label", f"[{crs_id} {sev}]"),
            fontsize=float(m.get("fontsize", 5.8)),
            fontname="hebo",
            text_color=col["text"],
            fill_color=col["fill"],
            align=pymupdf.TEXT_ALIGN_LEFT,
        )
        ft.set_border(width=1.0)
        ft.set_info(title=author, subject=f"{crs_id} [{sev}]")
        ft.update(fill_color=col["fill"], text_color=col["text"])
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
    p_ann.set_defaults(func=cmd_annotate_pdf)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
