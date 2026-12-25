#!/usr/bin/env python3
"""
Electrical Engineering PDF Review & Redline Markup Engine (`pdf_markup_engine.py`).

Part of the `ee-pdf-review-markup` skill for Ir. Lead EE (`lead-electrical-engineer`).
Adds native, editable, Adobe Acrobat / Bluebeam Revu / Microsoft Edge compatible PDF
comment markups (callout boxes with leader arrows, standalone arrows, textboxes,
revision clouds, rectangles/ellipses, text highlights/underlines/strikeouts, sticky
notes, and EPC review disposition stamps) directly onto engineering PDFs so reviewers
and engineers can see every comment in place without switching documents.

Dependencies:
    PyMuPDF (`import pymupdf` or fallback `import fitz`). Zero other external deps.

Subcommands:
    inspect          Inspect PDF dimensions, text availability, existing annots, and optionally render coordinate-gridded PNGs
    find-text        Find exact bounding boxes of text/regex matches across pages
    annotate         Apply structured JSON review markups to produce `<name>_REVIEWED.pdf`
    verify           Audit an annotated PDF for bounds, overlaps, and annotation counts
    render-qa        Render annotated pages to PNG for visual QA inspection
    crop-comment     Render a high-DPI cropped screenshot directly from the real PDF (optionally with inline comment markups — never redraws symbols)
    extract-comments Extract existing PDF annotations into JSON or Markdown RCS table
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

try:
    import pymupdf  # PyMuPDF >= 1.24+
except ImportError:
    import fitz as pymupdf  # type: ignore[no-redef]


# ---------------------------------------------------------------------------
# EPC Severity Palette (aligned 1:1 with Ir. Lead EE `/review` severities)
# ---------------------------------------------------------------------------

SEVERITY_ALIASES: dict[str, str] = {
    "HOLD": "HOLD",
    "SAFETY": "HOLD",
    "SAFETY/HOLD": "HOLD",
    "CRITICAL": "HOLD",
    "RED": "HOLD",
    "MAJOR": "MAJOR",
    "MAJOR TECHNICAL": "MAJOR",
    "ORANGE": "MAJOR",
    "MINOR": "MINOR",
    "CLARIFICATION": "MINOR",
    "MINOR/CLARIFICATION": "MINOR",
    "YELLOW": "MINOR",
    "AMBER": "MINOR",
    "REC": "REC",
    "RECOMMENDATION": "REC",
    "EDITORIAL": "REC",
    "GREEN": "REC",
    "INFO": "INFO",
    "VERIFIED": "INFO",
    "QUERY": "INFO",
    "BLUE": "INFO",
}

SEVERITY_STYLES: dict[str, dict[str, Any]] = {
    "HOLD": {
        "label": "HOLD / SAFETY",
        "stroke": (0.76, 0.11, 0.11),      # #C21C1C Deep EPC Red
        "text": (0.62, 0.05, 0.05),        # #9E0D0D Dark Red
        "fill": (1.00, 0.92, 0.93),        # #FFEBEE Soft Red Tint
        "highlight": (1.00, 0.72, 0.75),   # Soft Red Highlight
        "stamp_fill": (0.99, 0.87, 0.88),
    },
    "MAJOR": {
        "label": "MAJOR",
        "stroke": (0.85, 0.28, 0.02),      # #D94705 Vivid Orange
        "text": (0.65, 0.20, 0.00),        # #A63300 Dark Burnt Orange
        "fill": (1.00, 0.95, 0.88),        # #FFF3E0 Soft Orange Tint
        "highlight": (1.00, 0.84, 0.62),   # Soft Orange Highlight
        "stamp_fill": (1.00, 0.92, 0.80),
    },
    "MINOR": {
        "label": "MINOR",
        "stroke": (0.64, 0.48, 0.00),      # #A37A00 Dark Gold/Amber
        "text": (0.48, 0.35, 0.00),        # #7A5900 Readable Dark Amber
        "fill": (1.00, 0.99, 0.89),        # #FFFDE3 Soft Yellow Tint
        "highlight": (1.00, 0.95, 0.55),   # Classic Yellow Highlight
        "stamp_fill": (1.00, 0.97, 0.82),
    },
    "REC": {
        "label": "REC",
        "stroke": (0.13, 0.48, 0.18),      # #217A2E Engineering Green
        "text": (0.09, 0.36, 0.13),        # #175C21 Dark Green
        "fill": (0.91, 0.97, 0.91),        # #E8F7E8 Soft Green Tint
        "highlight": (0.76, 0.93, 0.77),   # Soft Green Highlight
        "stamp_fill": (0.87, 0.95, 0.88),
    },
    "INFO": {
        "label": "INFO",
        "stroke": (0.08, 0.36, 0.72),      # #145CB8 Siemens/EPC Blue
        "text": (0.05, 0.25, 0.55),        # #0D408C Deep Blue
        "fill": (0.89, 0.95, 0.99),        # #E3F2FD Soft Blue Tint
        "highlight": (0.73, 0.87, 0.99),   # Soft Blue Highlight
        "stamp_fill": (0.85, 0.93, 0.99),
    },
}

DISPOSITION_SEVERITY: dict[str, str] = {
    "APPROVED": "REC",
    "CODE 1 - APPROVED": "REC",
    "APPROVED WITH COMMENTS": "MAJOR",
    "CODE 2 - APPROVED WITH COMMENTS": "MAJOR",
    "REVISE & RESUBMIT": "HOLD",
    "REVISE AND RESUBMIT": "HOLD",
    "CODE 3 - REVISE & RESUBMIT": "HOLD",
    "REJECTED": "HOLD",
    "REJECTED - HOLD": "HOLD",
    "HOLD": "HOLD",
    "FOR INFORMATION": "INFO",
}

PAPER_SIZES_MM = [
    ("A0", 841, 1189),
    ("A1", 594, 841),
    ("A2", 420, 594),
    ("A3", 297, 420),
    ("A4", 210, 297),
    ("Letter", 216, 279),
    ("Tabloid/ANSI-B", 279, 432),
    ("ANSI-D", 559, 864),
]


def _norm_severity(sev: str | None) -> str:
    if not sev:
        return "MAJOR"
    key = sev.strip().upper()
    return SEVERITY_ALIASES.get(key, "MAJOR")


def _parse_hex_color(hex_str: str) -> tuple[float, float, float]:
    s = hex_str.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def _get_colors(item: dict[str, Any]) -> dict[str, tuple[float, float, float]]:
    sev = _norm_severity(item.get("severity"))
    base = SEVERITY_STYLES[sev]
    stroke = _parse_hex_color(item["color"]) if item.get("color") else base["stroke"]
    text = _parse_hex_color(item["text_color"]) if item.get("text_color") else (
        _parse_hex_color(item["color"]) if item.get("color") else base["text"]
    )
    fill = _parse_hex_color(item["fill_color"]) if item.get("fill_color") else base["fill"]
    hl = _parse_hex_color(item["highlight_color"]) if item.get("highlight_color") else base["highlight"]
    return {"stroke": stroke, "text": text, "fill": fill, "highlight": hl}


def _guess_paper_size(w_pt: float, h_pt: float) -> str:
    w_mm = w_pt * 25.4 / 72.0
    h_mm = h_pt * 25.4 / 72.0
    orient = "Landscape" if w_mm > h_mm else "Portrait"
    short_s, long_s = min(w_mm, h_mm), max(w_mm, h_mm)
    for name, s, l in PAPER_SIZES_MM:
        if abs(short_s - s) <= 12 and abs(long_s - l) <= 15:
            return f"{name} {orient}"
    return f"Custom {w_mm:.0f}x{h_mm:.0f} mm ({orient})"


def _parse_page_selection(pages_arg: str | None, total_pages: int) -> list[int]:
    """Parse 1-based page spec like '1-3,5' into sorted unique 0-based indices."""
    if not pages_arg or pages_arg.strip().lower() == "all":
        return list(range(total_pages))
    indices: set[int] = set()
    for part in pages_arg.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_str, b_str = part.split("-", 1)
            a, b = int(a_str), int(b_str)
            for p in range(max(1, a), min(total_pages, b) + 1):
                indices.add(p - 1)
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                indices.add(p - 1)
    return sorted(indices)


def _to_pt_point(pt: list[float] | tuple[float, float], page_rect: pymupdf.Rect, coords: str) -> pymupdf.Point:
    x, y = float(pt[0]), float(pt[1])
    if coords == "pct":
        return pymupdf.Point(page_rect.x0 + page_rect.width * x / 100.0, page_rect.y0 + page_rect.height * y / 100.0)
    return pymupdf.Point(x, y)


def _to_pt_rect(r: list[float] | tuple[float, float, float, float], page_rect: pymupdf.Rect, coords: str) -> pymupdf.Rect:
    x0, y0, x1, y1 = float(r[0]), float(r[1]), float(r[2]), float(r[3])
    if coords == "pct":
        return pymupdf.Rect(
            page_rect.x0 + page_rect.width * x0 / 100.0,
            page_rect.y0 + page_rect.height * y0 / 100.0,
            page_rect.x0 + page_rect.width * x1 / 100.0,
            page_rect.y0 + page_rect.height * y1 / 100.0,
        ).normalize()
    return pymupdf.Rect(x0, y0, x1, y1).normalize()


def _wrap_text_lines(text: str, max_width_pt: float, fontsize: float, fontname: str = "helv") -> list[str]:
    """Word-wrap text using actual PyMuPDF glyph metrics so FreeText never clips."""
    usable_w = max(40.0, max_width_pt - 10.0)
    lines: list[str] = []
    for raw_para in text.splitlines():
        para = raw_para.strip()
        if not para:
            lines.append("")
            continue
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = w if not cur else f"{cur} {w}"
            if pymupdf.get_text_length(cand, fontname=fontname, fontsize=fontsize) <= usable_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                # Handle very long single token (e.g. document number or URL)
                if pymupdf.get_text_length(w, fontname=fontname, fontsize=fontsize) > usable_w:
                    chunk = ""
                    for ch in w:
                        if pymupdf.get_text_length(chunk + ch, fontname=fontname, fontsize=fontsize) <= usable_w:
                            chunk += ch
                        else:
                            if chunk:
                                lines.append(chunk)
                            chunk = ch
                    cur = chunk
                else:
                    cur = w
        if cur:
            lines.append(cur)
    return lines or [""]


def _estimate_box_height(text: str, box_width_pt: float, fontsize: float, fontname: str = "helv") -> float:
    lines = _wrap_text_lines(text, box_width_pt, fontsize, fontname=fontname)
    line_h = fontsize * 1.32
    return max(26.0, len(lines) * line_h + 12.0)


def _format_comment_body(item: dict[str, Any]) -> str:
    """Build concise, self-contained inline text for the PDF markup box."""
    if item.get("raw_text"):
        return str(item["raw_text"]).strip()

    cid = str(item.get("id", "")).strip()
    sev = _norm_severity(item.get("severity"))
    sev_label = SEVERITY_STYLES[sev]["label"]
    title = str(item.get("title", "")).strip()
    comment = str(item.get("comment", item.get("text", ""))).strip()
    action = str(item.get("action", item.get("recommendation", ""))).strip()
    ref = str(item.get("ref", item.get("standard", ""))).strip()

    header_parts = []
    if cid:
        header_parts.append(cid)
    header_parts.append(sev_label)
    header = f"[{' | '.join(header_parts)}]"
    if title:
        header = f"{header} {title}"

    lines = [header]
    if comment:
        lines.append(comment)
    if ref:
        lines.append(f"Ref: {ref}")
    if action:
        lines.append(f"Action: {action}")
    return "\n".join(lines)


def _clamp_rect(r: pymupdf.Rect, bounds: pymupdf.Rect, margin: float = 8.0) -> pymupdf.Rect:
    w = min(r.width, bounds.width - 2 * margin)
    h = min(r.height, bounds.height - 2 * margin)
    x0 = min(max(r.x0, bounds.x0 + margin), bounds.x1 - margin - w)
    y0 = min(max(r.y0, bounds.y0 + margin), bounds.y1 - margin - h)
    return pymupdf.Rect(x0, y0, x0 + w, y0 + h)


def _resolve_target(page: pymupdf.Page, item: dict[str, Any], default_coords: str) -> tuple[pymupdf.Rect | None, pymupdf.Point | None, str]:
    """Resolve target_rect and/or target_point from anchor_text, target_rect, or target_point."""
    coords = str(item.get("coords", default_coords)).lower()
    prect = page.rect

    # 1. Text anchor search
    if item.get("anchor_text"):
        query = str(item["anchor_text"])
        occ = int(item.get("occurrence", 1))
        use_regex = bool(item.get("regex", False))
        hits: list[pymupdf.Rect] = []
        if use_regex:
            flags = 0 if item.get("case_sensitive", False) else re.IGNORECASE
            pat = re.compile(query, flags)
            words = page.get_text("words")
            # Group words by (block, line)
            line_map: dict[tuple[int, int], list[tuple]] = {}
            for w in words:
                line_map.setdefault((w[5], w[6]), []).append(w)
            for _, wlist in sorted(line_map.items()):
                wlist.sort(key=lambda w: w[7])
                line_text = " ".join(w[4] for w in wlist)
                if pat.search(line_text):
                    # Try exact sub-span search first, else whole line rect
                    m = pat.search(line_text)
                    sub_hits = page.search_for(m.group(0)) if m else []
                    if sub_hits:
                        hits.extend(sub_hits)
                    else:
                        hits.append(pymupdf.Rect(
                            min(w[0] for w in wlist),
                            min(w[1] for w in wlist),
                            max(w[2] for w in wlist),
                            max(w[3] for w in wlist),
                        ))
        else:
            hits = page.search_for(query)
        if not hits:
            raise ValueError(f"anchor_text '{query}' not found on page {page.number + 1}")
        idx = max(0, min(occ - 1, len(hits) - 1))
        trect = hits[idx]
        tpt = pymupdf.Point((trect.x0 + trect.x1) / 2.0, (trect.y0 + trect.y1) / 2.0)
        return trect, tpt, f"anchor_text:{query}"

    # 2. Explicit target_rect
    if item.get("target_rect"):
        trect = _to_pt_rect(item["target_rect"], prect, coords)
        tpt = _to_pt_point(item["target_point"], prect, coords) if item.get("target_point") else pymupdf.Point(
            (trect.x0 + trect.x1) / 2.0, (trect.y0 + trect.y1) / 2.0
        )
        return trect, tpt, "target_rect"

    # 3. Explicit target_point
    if item.get("target_point"):
        tpt = _to_pt_point(item["target_point"], prect, coords)
        return None, tpt, "target_point"

    return None, None, "none"


def _compute_auto_box_rect(
    page_rect: pymupdf.Rect,
    target_rect: pymupdf.Rect | None,
    target_pt: pymupdf.Point,
    text: str,
    fontsize: float,
    box_width: float,
    box_side: str,
    placed_boxes: list[pymupdf.Rect],
    gap: float = 28.0,
) -> tuple[pymupdf.Rect, str]:
    """Place a callout textbox near the target while avoiding collisions with prior boxes."""
    margin = 10.0
    box_w = min(box_width, page_rect.width * 0.42)
    box_h = _estimate_box_height(text, box_w, fontsize)

    ref_rect = target_rect if target_rect is not None else pymupdf.Rect(target_pt.x - 2, target_pt.y - 2, target_pt.x + 2, target_pt.y + 2)

    space_right = page_rect.x1 - ref_rect.x1 - margin
    space_left = ref_rect.x0 - page_rect.x0 - margin
    space_top = ref_rect.y0 - page_rect.y0 - margin
    space_bottom = page_rect.y1 - ref_rect.y1 - margin

    side = box_side.lower().strip()
    if side == "auto":
        if space_right >= box_w + gap * 0.6:
            side = "right"
        elif space_left >= box_w + gap * 0.6:
            side = "left"
        elif space_top >= box_h + gap * 0.6:
            side = "top"
        elif space_bottom >= box_h + gap * 0.6:
            side = "bottom"
        else:
            # Pick the side with maximum room
            best = max(
                [("right", space_right), ("left", space_left), ("bottom", space_bottom), ("top", space_top)],
                key=lambda kv: kv[1],
            )
            side = best[0]

    if side == "right":
        margin_x0 = page_rect.x1 - margin - box_w
        # Snap cleanly toward right margin (up to 150 pt reach) so mid-line text to the right of anchor_text stays uncovered
        x0 = min(margin_x0, max(ref_rect.x1 + gap, min(margin_x0, ref_rect.x1 + 150.0)))
        y0 = ref_rect.y0 + (ref_rect.height - box_h) / 2.0
    elif side == "left":
        margin_x0 = page_rect.x0 + margin
        x0 = max(margin_x0, min(ref_rect.x0 - gap - box_w, max(margin_x0, ref_rect.x0 - 150.0 - box_w)))
        y0 = ref_rect.y0 + (ref_rect.height - box_h) / 2.0
    elif side == "top":
        x0 = ref_rect.x0 + (ref_rect.width - box_w) / 2.0
        y0 = max(ref_rect.y0 - gap - box_h, page_rect.y0 + margin)
    else:  # bottom
        x0 = ref_rect.x0 + (ref_rect.width - box_w) / 2.0
        y0 = min(ref_rect.y1 + gap, page_rect.y1 - margin - box_h)

    cand = _clamp_rect(pymupdf.Rect(x0, y0, x0 + box_w, y0 + box_h), page_rect, margin=margin)

    # Collision avoidance against previously placed boxes on the same page
    pad = 6.0
    for _ in range(24):
        hit = None
        for existing in placed_boxes:
            expanded = pymupdf.Rect(existing.x0 - pad, existing.y0 - pad, existing.x1 + pad, existing.y1 + pad)
            if cand.intersects(expanded):
                hit = existing
                break
        if hit is None:
            break
        if side in ("right", "left"):
            # Try shifting downward first, then upward if near bottom
            next_y0 = hit.y1 + pad
            if next_y0 + box_h <= page_rect.y1 - margin:
                cand = pymupdf.Rect(cand.x0, next_y0, cand.x0 + box_w, next_y0 + box_h)
            else:
                alt_y0 = hit.y0 - pad - box_h
                if alt_y0 >= page_rect.y0 + margin:
                    cand = pymupdf.Rect(cand.x0, alt_y0, cand.x0 + box_w, alt_y0 + box_h)
                else:
                    break
        else:
            next_x0 = hit.x1 + pad
            if next_x0 + box_w <= page_rect.x1 - margin:
                cand = pymupdf.Rect(next_x0, cand.y0, next_x0 + box_w, cand.y0 + box_h)
            else:
                alt_x0 = hit.x0 - pad - box_w
                if alt_x0 >= page_rect.x0 + margin:
                    cand = pymupdf.Rect(alt_x0, cand.y0, alt_x0 + box_w, cand.y0 + box_h)
                else:
                    break

    return _clamp_rect(cand, page_rect, margin=margin), side


def _compute_callout_points(
    box_rect: pymupdf.Rect,
    target_rect: pymupdf.Rect | None,
    target_pt: pymupdf.Point,
) -> list[tuple[float, float]]:
    """Compute a crisp 3-point callout leader [tip, knee, box_edge_anchor]."""
    bx_mid = (box_rect.x0 + box_rect.x1) / 2.0
    by_mid = (box_rect.y0 + box_rect.y1) / 2.0

    # Determine nearest side of box relative to target
    if box_rect.x0 >= target_pt.x:
        # Box is to the right of target
        tip = (
            pymupdf.Point(target_rect.x1 + 2.0, (target_rect.y0 + target_rect.y1) / 2.0)
            if target_rect is not None and target_rect.x1 < box_rect.x0 - 4.0
            else target_pt
        )
        anchor = pymupdf.Point(box_rect.x0, min(max(tip.y, box_rect.y0 + 10.0), box_rect.y1 - 10.0))
        knee_x = box_rect.x0 - min(18.0, max(6.0, (box_rect.x0 - tip.x) * 0.35))
        knee = pymupdf.Point(knee_x, anchor.y)
    elif box_rect.x1 <= target_pt.x:
        # Box is to the left of target
        tip = (
            pymupdf.Point(target_rect.x0 - 2.0, (target_rect.y0 + target_rect.y1) / 2.0)
            if target_rect is not None and target_rect.x0 > box_rect.x1 + 4.0
            else target_pt
        )
        anchor = pymupdf.Point(box_rect.x1, min(max(tip.y, box_rect.y0 + 10.0), box_rect.y1 - 10.0))
        knee_x = box_rect.x1 + min(18.0, max(6.0, (tip.x - box_rect.x1) * 0.35))
        knee = pymupdf.Point(knee_x, anchor.y)
    elif box_rect.y1 <= target_pt.y:
        # Box is above target
        tip = (
            pymupdf.Point((target_rect.x0 + target_rect.x1) / 2.0, target_rect.y0 - 2.0)
            if target_rect is not None and target_rect.y0 > box_rect.y1 + 4.0
            else target_pt
        )
        anchor = pymupdf.Point(min(max(tip.x, box_rect.x0 + 14.0), box_rect.x1 - 14.0), box_rect.y1)
        knee_y = box_rect.y1 + min(14.0, max(6.0, (tip.y - box_rect.y1) * 0.35))
        knee = pymupdf.Point(anchor.x, knee_y)
    else:
        # Box is below target
        tip = (
            pymupdf.Point((target_rect.x0 + target_rect.x1) / 2.0, target_rect.y1 + 2.0)
            if target_rect is not None and target_rect.y1 < box_rect.y0 - 4.0
            else target_pt
        )
        anchor = pymupdf.Point(min(max(tip.x, box_rect.x0 + 14.0), box_rect.x1 - 14.0), box_rect.y0)
        knee_y = box_rect.y0 - min(14.0, max(6.0, (box_rect.y0 - tip.y) * 0.35))
        knee = pymupdf.Point(anchor.x, knee_y)

    return [(tip.x, tip.y), (knee.x, knee.y), (anchor.x, anchor.y)]


def _set_annot_meta(annot: pymupdf.Annot, author: str, subject: str, content: str | None = None) -> None:
    info: dict[str, str] = {"title": author, "subject": subject}
    if content is not None:
        info["content"] = content
    annot.set_info(info)


def _add_callout_box(
    page: pymupdf.Page,
    box_rect: pymupdf.Rect,
    body_text: str,
    colors: dict[str, tuple[float, float, float]],
    fontsize: float,
    border_width: float,
    author: str,
    subject: str,
    callout_pts: list[tuple[float, float]] | None = None,
) -> pymupdf.Annot:
    """Create a crisp native FreeText (optionally with callout leader arrow)."""
    kwargs: dict[str, Any] = {
        "fontsize": fontsize,
        "fontname": "helv",
        "text_color": colors["stroke"],
        "fill_color": colors["fill"],
        "border_width": border_width,
        "align": pymupdf.TEXT_ALIGN_LEFT,
    }
    if callout_pts is not None:
        kwargs["callout"] = callout_pts
        kwargs["line_end"] = pymupdf.PDF_ANNOT_LE_CLOSED_ARROW
    annot = page.add_freetext_annot(box_rect, body_text, **kwargs)
    _set_annot_meta(annot, author=author, subject=subject)
    return annot


# ---------------------------------------------------------------------------
# Subcommand 1: inspect
# ---------------------------------------------------------------------------

def _render_grid_page(page: pymupdf.Page, out_png: Path, dpi: int = 150, grid_step_pct: int = 10) -> None:
    """Render a copy of `page` with a subtle percentage & point coordinate overlay for precise markup placement."""
    tmp_doc = pymupdf.open()
    tmp_doc.insert_pdf(page.parent, from_page=page.number, to_page=page.number)
    gpage = tmp_doc[0]
    r = gpage.rect
    grid_color = (0.12, 0.45, 0.85)
    label_bg = (1.0, 1.0, 1.0)
    shape = gpage.new_shape()

    for pct in range(grid_step_pct, 100, grid_step_pct):
        x = r.x0 + r.width * pct / 100.0
        y = r.y0 + r.height * pct / 100.0
        shape.draw_line((x, r.y0), (x, r.y1))
        shape.draw_line((r.x0, y), (r.x1, y))
    shape.finish(color=grid_color, width=0.45, dashes="[3 3]", stroke_opacity=0.55)
    shape.commit()

    fs = max(6.5, min(11.0, min(r.width, r.height) * 0.013))
    for pct in range(0, 101, grid_step_pct):
        x = r.x0 + r.width * pct / 100.0
        y = r.y0 + r.height * pct / 100.0
        # Top X label
        lx = min(max(x - 10, r.x0 + 2), r.x1 - 32)
        gpage.draw_rect(pymupdf.Rect(lx - 1, r.y0 + 1, lx + 30, r.y0 + fs + 4), color=None, fill=label_bg, fill_opacity=0.82)
        gpage.insert_text((lx, r.y0 + fs + 1.5), f"{pct}%", fontsize=fs, fontname="helv", color=grid_color)
        # Left Y label
        ly = min(max(y + 3, r.y0 + fs + 4), r.y1 - 4)
        gpage.draw_rect(pymupdf.Rect(r.x0 + 1, ly - fs, r.x0 + 30, ly + 2), color=None, fill=label_bg, fill_opacity=0.82)
        gpage.insert_text((r.x0 + 2, ly), f"{pct}%", fontsize=fs, fontname="helv", color=grid_color)

    # Bottom-right page info tag
    tag = f"P{page.number + 1} | {r.width:.0f}x{r.height:.0f} pt ({_guess_paper_size(r.width, r.height)})"
    tw = pymupdf.get_text_length(tag, fontname="helv", fontsize=fs) + 8
    gpage.draw_rect(pymupdf.Rect(r.x1 - tw - 4, r.y1 - fs - 8, r.x1 - 2, r.y1 - 2), color=grid_color, fill=label_bg, fill_opacity=0.9, width=0.6)
    gpage.insert_text((r.x1 - tw, r.y1 - 5), tag, fontsize=fs, fontname="helv", color=grid_color)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    gpage.get_pixmap(dpi=dpi).save(str(out_png))
    tmp_doc.close()


def cmd_inspect(args: argparse.Namespace) -> int:
    pdf_path = Path(args.input).resolve()
    if not pdf_path.exists():
        print(f"ERROR: File not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = pymupdf.open(str(pdf_path))
    sel = _parse_page_selection(args.pages, len(doc))
    grid_dir = Path(args.render_grid).resolve() if args.render_grid else None

    pages_info: list[dict[str, Any]] = []
    for idx in sel:
        page = doc[idx]
        r = page.rect
        text = page.get_text("text") or ""
        words = page.get_text("words")
        annots = list(page.annots() or [])
        preview_lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:8]

        pinfo: dict[str, Any] = {
            "page": idx + 1,
            "width_pt": round(r.width, 1),
            "height_pt": round(r.height, 1),
            "paper_size": _guess_paper_size(r.width, r.height),
            "rotation": page.rotation,
            "word_count": len(words),
            "is_scanned_or_vector_only": len(words) < 5,
            "existing_annots_count": len(annots),
            "text_preview": preview_lines,
        }
        if grid_dir is not None:
            png_path = grid_dir / f"{pdf_path.stem}_p{idx + 1:02d}_grid.png"
            _render_grid_page(page, png_path, dpi=args.dpi, grid_step_pct=args.grid_step)
            pinfo["grid_png"] = str(png_path)
        pages_info.append(pinfo)

    result = {
        "file": str(pdf_path),
        "page_count": len(doc),
        "inspected_pages": len(pages_info),
        "pages": pages_info,
    }
    doc.close()

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"PDF: {result['file']} ({result['page_count']} pages)")
        for p in pages_info:
            mode = "VECTOR/SCANNED (use grid coords)" if p["is_scanned_or_vector_only"] else f"TEXT ({p['word_count']} words)"
            print(
                f"  Page {p['page']:>2}: {p['width_pt']}x{p['height_pt']} pt | {p['paper_size']} | "
                f"rot={p['rotation']} | {mode} | existing_annots={p['existing_annots_count']}"
            )
            if p.get("grid_png"):
                print(f"           Grid PNG: {p['grid_png']}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 2: find-text
# ---------------------------------------------------------------------------

def cmd_find_text(args: argparse.Namespace) -> int:
    pdf_path = Path(args.input).resolve()
    if not pdf_path.exists():
        print(f"ERROR: File not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = pymupdf.open(str(pdf_path))
    sel = _parse_page_selection(args.pages, len(doc))
    matches: list[dict[str, Any]] = []

    for idx in sel:
        page = doc[idx]
        r = page.rect
        rects: list[pymupdf.Rect] = []
        if args.regex:
            flags = re.IGNORECASE if args.ignore_case else 0
            pat = re.compile(args.query, flags)
            words = page.get_text("words")
            line_map: dict[tuple[int, int], list[tuple]] = {}
            for w in words:
                line_map.setdefault((w[5], w[6]), []).append(w)
            for _, wlist in sorted(line_map.items()):
                wlist.sort(key=lambda w: w[7])
                line_str = " ".join(w[4] for w in wlist)
                for m in pat.finditer(line_str):
                    sub = page.search_for(m.group(0))
                    if sub:
                        rects.extend(sub)
                    else:
                        rects.append(pymupdf.Rect(
                            min(w[0] for w in wlist),
                            min(w[1] for w in wlist),
                            max(w[2] for w in wlist),
                            max(w[3] for w in wlist),
                        ))
        else:
            rects = page.search_for(args.query)

        # Deduplicate near-identical rects
        uniq: list[pymupdf.Rect] = []
        for rc in rects:
            if not any(abs(rc.x0 - u.x0) < 1 and abs(rc.y0 - u.y0) < 1 and abs(rc.x1 - u.x1) < 1 and abs(rc.y1 - u.y1) < 1 for u in uniq):
                uniq.append(rc)

        for occ_i, rc in enumerate(uniq, start=1):
            ctx_rect = pymupdf.Rect(max(r.x0, rc.x0 - 60), max(r.y0, rc.y0 - 6), min(r.x1, rc.x1 + 120), min(r.y1, rc.y1 + 6))
            ctx = " ".join((page.get_text("text", clip=ctx_rect) or "").split())
            matches.append({
                "page": idx + 1,
                "occurrence": occ_i,
                "rect_pt": [round(rc.x0, 1), round(rc.y0, 1), round(rc.x1, 1), round(rc.y1, 1)],
                "rect_pct": [
                    round((rc.x0 - r.x0) / r.width * 100.0, 2),
                    round((rc.y0 - r.y0) / r.height * 100.0, 2),
                    round((rc.x1 - r.x0) / r.width * 100.0, 2),
                    round((rc.y1 - r.y0) / r.height * 100.0, 2),
                ],
                "context": ctx[:160],
            })

    doc.close()
    payload = {"file": str(pdf_path), "query": args.query, "match_count": len(matches), "matches": matches}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Found {len(matches)} match(es) for '{args.query}':")
        for m in matches:
            print(f"  Page {m['page']} (#{m['occurrence']}): pt={m['rect_pt']} | pct={m['rect_pct']} | \"{m['context']}\"")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 3: annotate
# ---------------------------------------------------------------------------

def _append_rcs_summary_page(
    doc: pymupdf.Document,
    meta: dict[str, Any],
    rcs_rows: list[dict[str, Any]],
) -> None:
    """Optionally append a clean A4 Review Comment Sheet index page to the end of the PDF."""
    page = doc.new_page(width=595, height=842)
    y = 42.0
    page.insert_text((36, y), "ELECTRICAL ENGINEERING REVIEW COMMENT SHEET (RCS)", fontsize=12, fontname="hebo", color=(0.05, 0.25, 0.55))
    y += 16
    subtitle = (
        f"Reviewer: {meta.get('reviewer', 'Ir. Lead EE')}  |  Date: {meta.get('review_date', '')}  |  "
        f"Doc/Task: {meta.get('doc_ref', 'N/A')}  |  Disposition: {meta.get('disposition', 'N/A')}"
    )
    page.insert_text((36, y), subtitle, fontsize=8.5, fontname="helv", color=(0.2, 0.2, 0.2))
    y += 14
    page.draw_line((36, y), (559, y), color=(0.05, 0.25, 0.55), width=1.2)
    y += 14

    cols = [36, 80, 112, 168, 395, 559]
    headers = ["ID", "Pg", "Severity", "Review Comment & Standard Ref", "Recommended Action"]
    page.draw_rect(pymupdf.Rect(36, y - 10, 559, y + 6), color=(0.05, 0.25, 0.55), fill=(0.89, 0.95, 0.99), width=0.6)
    for i, h in enumerate(headers):
        page.insert_text((cols[i] + 3, y + 2), h, fontsize=8, fontname="hebo", color=(0.05, 0.25, 0.55))
    y += 12

    for row in rcs_rows:
        sev = _norm_severity(row.get("severity"))
        st = SEVERITY_STYLES[sev]
        c_lines = _wrap_text_lines(row.get("comment", ""), cols[4] - cols[3] - 6, 7.5)
        a_lines = _wrap_text_lines(row.get("action", ""), cols[5] - cols[4] - 6, 7.5)
        n_lines = max(1, len(c_lines), len(a_lines))
        row_h = n_lines * 10.0 + 8.0
        if y + row_h > 806:
            page = doc.new_page(width=595, height=842)
            y = 42.0
        page.draw_rect(pymupdf.Rect(36, y - 2, 559, y + row_h - 2), color=(0.75, 0.75, 0.75), fill=st["fill"], width=0.4)
        page.insert_text((cols[0] + 3, y + 8), str(row.get("id", "")), fontsize=7.5, fontname="hebo", color=st["text"])
        page.insert_text((cols[1] + 3, y + 8), str(row.get("page", "")), fontsize=7.5, fontname="helv", color=(0.15, 0.15, 0.15))
        page.insert_text((cols[2] + 3, y + 8), st["label"], fontsize=7.0, fontname="hebo", color=st["text"])
        for li, ln in enumerate(c_lines):
            page.insert_text((cols[3] + 3, y + 8 + li * 10.0), ln, fontsize=7.5, fontname="helv", color=(0.1, 0.1, 0.1))
        for li, ln in enumerate(a_lines):
            page.insert_text((cols[4] + 3, y + 8 + li * 10.0), ln, fontsize=7.5, fontname="helv", color=(0.1, 0.1, 0.1))
        y += row_h


def cmd_annotate(args: argparse.Namespace) -> int:
    in_path = Path(args.input).resolve()
    spec_path = Path(args.spec).resolve()
    out_path = Path(args.output).resolve()

    if not in_path.exists():
        print(f"ERROR: Input PDF not found: {in_path}", file=sys.stderr)
        return 1
    if not spec_path.exists():
        print(f"ERROR: Spec JSON not found: {spec_path}", file=sys.stderr)
        return 1
    if in_path == out_path and not args.allow_overwrite:
        print("ERROR: Refusing to overwrite original PDF in place. Use a distinct --output path (e.g. <name>_REVIEWED.pdf).", file=sys.stderr)
        return 1

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    reviewer = str(spec.get("reviewer", "Ir. Lead EE"))
    review_date = str(spec.get("review_date", datetime.date.today().isoformat()))
    doc_ref = str(spec.get("doc_ref", spec.get("task_id", "")))
    default_coords = str(spec.get("coords", "pt")).lower()
    default_fontsize = float(spec.get("default_fontsize", 8.5))
    default_box_width = float(spec.get("default_box_width", 215.0))
    markups: list[dict[str, Any]] = list(spec.get("markups", []))

    doc = pymupdf.open(str(in_path))
    placed_boxes_by_page: dict[int, list[pymupdf.Rect]] = {}
    severity_counts = {"HOLD": 0, "MAJOR": 0, "MINOR": 0, "REC": 0, "INFO": 0}
    applied_log: list[dict[str, Any]] = []
    rcs_rows: list[dict[str, Any]] = []

    # Pre-count review comment severities (excluding stamp items)
    for item in markups:
        if str(item.get("type", "callout")).lower() == "stamp":
            continue
        sev = _norm_severity(item.get("severity"))
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    # Add optional top-level disposition stamp if configured in spec["stamp"]
    if isinstance(spec.get("stamp"), dict) and spec["stamp"].get("enabled", True):
        st_item = dict(spec["stamp"])
        st_item.setdefault("type", "stamp")
        st_item.setdefault("page", 1)
        markups = [st_item] + markups

    auto_cid = 1
    for item in markups:
        mtype = str(item.get("type", "callout")).lower().strip()
        pno = int(item.get("page", 1))
        if pno < 1 or pno > len(doc):
            raise ValueError(f"Invalid page {pno} (PDF has {len(doc)} pages) in item {item.get('id', mtype)}")
        page = doc[pno - 1]
        prect = page.rect
        placed = placed_boxes_by_page.setdefault(pno, [])
        coords = str(item.get("coords", default_coords)).lower()

        # Assign ID if non-stamp
        cid = str(item.get("id", "")).strip()
        if not cid and mtype != "stamp":
            cid = f"C-{auto_cid:02d}"
            auto_cid += 1
        elif cid and mtype != "stamp":
            auto_cid += 1

        sev = _norm_severity(item.get("severity"))
        colors = _get_colors(item)
        fs = float(item.get("fontsize", default_fontsize))
        bw = float(item.get("border_width", 1.35))
        title_short = str(item.get("title", "")).strip()
        subject = f"[{cid}] {sev}" + (f" - {title_short}" if title_short else "")
        body_text = _format_comment_body({**item, "id": cid})

        # ------------------------------------------------------------------
        # 1. STAMP (EPC Review Disposition Banner)
        # ------------------------------------------------------------------
        if mtype == "stamp":
            disp = str(item.get("disposition", spec.get("disposition", "APPROVED WITH COMMENTS"))).strip().upper()
            disp_sev = _norm_severity(item.get("severity") or DISPOSITION_SEVERITY.get(disp, "MAJOR"))
            st_style = SEVERITY_STYLES[disp_sev]
            st_colors = {
                "stroke": _parse_hex_color(item["color"]) if item.get("color") else st_style["stroke"],
                "text": st_style["text"],
                "fill": _parse_hex_color(item["fill_color"]) if item.get("fill_color") else st_style["stamp_fill"],
            }
            counts_line = (
                f"HOLD: {severity_counts['HOLD']} | MAJOR: {severity_counts['MAJOR']} | "
                f"MINOR: {severity_counts['MINOR']} | REC: {severity_counts['REC']}"
            )
            if severity_counts["INFO"]:
                counts_line += f" | INFO: {severity_counts['INFO']}"
            lines = [
                f"ENGINEERING REVIEW: {disp}",
                f"Reviewer: {reviewer}   |   Date: {review_date}",
            ]
            if doc_ref:
                lines.append(f"Ref / Task: {doc_ref}")
            lines.append(counts_line)
            if item.get("note"):
                lines.append(str(item["note"]))
            stamp_text = "\n".join(lines)

            st_fs = float(item.get("fontsize", 8.5))
            if item.get("rect"):
                srect = _to_pt_rect(item["rect"], prect, coords)
            else:
                sw = min(285.0, prect.width * 0.48)
                sh = _estimate_box_height(stamp_text, sw, st_fs) + 4.0
                pos = str(item.get("position", "top-right")).lower()
                margin = 12.0
                if pos == "top-left":
                    srect = pymupdf.Rect(prect.x0 + margin, prect.y0 + margin, prect.x0 + margin + sw, prect.y0 + margin + sh)
                elif pos == "bottom-right":
                    srect = pymupdf.Rect(prect.x1 - margin - sw, prect.y1 - margin - sh, prect.x1 - margin, prect.y1 - margin)
                elif pos == "bottom-left":
                    srect = pymupdf.Rect(prect.x0 + margin, prect.y1 - margin - sh, prect.x0 + margin + sw, prect.y1 - margin)
                else:  # top-right
                    srect = pymupdf.Rect(prect.x1 - margin - sw, prect.y0 + margin, prect.x1 - margin, prect.y0 + margin + sh)
            srect = _clamp_rect(srect, prect, margin=8.0)
            annot = page.add_freetext_annot(
                srect,
                stamp_text,
                fontsize=st_fs,
                fontname="hebo",
                text_color=st_colors["stroke"],
                fill_color=st_colors["fill"],
                border_width=2.0,
                align=pymupdf.TEXT_ALIGN_LEFT,
            )
            _set_annot_meta(annot, author=reviewer, subject=f"[REVIEW STAMP] {disp}")
            placed.append(srect)
            applied_log.append({"type": "stamp", "page": pno, "disposition": disp, "rect": [round(v, 1) for v in srect]})
            continue

        # ------------------------------------------------------------------
        # 2. CALLOUT (Textbox + Leader Arrow + optional Highlight/Cloud/Rect)
        # ------------------------------------------------------------------
        if mtype == "callout":
            trect, tpt, src = _resolve_target(page, item, default_coords)
            if tpt is None:
                raise ValueError(f"Callout '{cid}' requires anchor_text, target_rect, or target_point.")

            # Optional target visual emphasis (highlight / cloud / rect)
            if trect is not None:
                if item.get("target_highlight"):
                    hl = page.add_highlight_annot(trect)
                    hl.set_colors(stroke=colors["highlight"])
                    hl.set_opacity(0.45)
                    _set_annot_meta(hl, author=reviewer, subject=subject, content=body_text)
                    hl.update()
                if item.get("target_cloud"):
                    cr = page.add_rect_annot(pymupdf.Rect(trect.x0 - 4, trect.y0 - 4, trect.x1 + 4, trect.y1 + 4))
                    cr.set_colors(stroke=colors["stroke"])
                    cr.set_border(width=1.5, clouds=2)
                    _set_annot_meta(cr, author=reviewer, subject=subject, content=body_text)
                    cr.update()
                elif item.get("target_rect_outline"):
                    rr = page.add_rect_annot(pymupdf.Rect(trect.x0 - 2, trect.y0 - 2, trect.x1 + 2, trect.y1 + 2))
                    rr.set_colors(stroke=colors["stroke"])
                    rr.set_border(width=1.4)
                    _set_annot_meta(rr, author=reviewer, subject=subject, content=body_text)
                    rr.update()

            if item.get("box_rect"):
                brect = _to_pt_rect(item["box_rect"], prect, coords)
                min_h = _estimate_box_height(body_text, brect.width, fs)
                if brect.height < min_h:
                    brect = pymupdf.Rect(brect.x0, brect.y0, brect.x1, brect.y0 + min_h)
                brect = _clamp_rect(brect, prect, margin=8.0)
            else:
                box_w = float(item.get("box_width", default_box_width))
                box_side = str(item.get("box_side", "auto"))
                brect, _ = _compute_auto_box_rect(prect, trect, tpt, body_text, fs, box_w, box_side, placed)

            callout_pts = _compute_callout_points(brect, trect, tpt)
            _add_callout_box(page, brect, body_text, colors, fs, bw, reviewer, subject, callout_pts=callout_pts)
            placed.append(brect)
            applied_log.append({"id": cid, "type": "callout", "page": pno, "severity": sev, "anchor": src, "box_rect": [round(v, 1) for v in brect]})

        # ------------------------------------------------------------------
        # 3. TEXTBOX (Standalone FreeText Box)
        # ------------------------------------------------------------------
        elif mtype == "textbox":
            if item.get("box_rect") or item.get("rect"):
                raw_r = item.get("box_rect") or item.get("rect")
                brect = _to_pt_rect(raw_r, prect, coords)
                min_h = _estimate_box_height(body_text, brect.width, fs)
                if brect.height < min_h:
                    brect = pymupdf.Rect(brect.x0, brect.y0, brect.x1, brect.y0 + min_h)
                brect = _clamp_rect(brect, prect, margin=8.0)
            elif item.get("origin"):
                pt = _to_pt_point(item["origin"], prect, coords)
                box_w = float(item.get("box_width", default_box_width))
                box_h = _estimate_box_height(body_text, box_w, fs)
                brect = _clamp_rect(pymupdf.Rect(pt.x, pt.y, pt.x + box_w, pt.y + box_h), prect, margin=8.0)
            else:
                raise ValueError(f"Textbox '{cid}' requires rect/box_rect or origin.")

            _add_callout_box(page, brect, body_text, colors, fs, bw, reviewer, subject, callout_pts=None)
            placed.append(brect)
            applied_log.append({"id": cid, "type": "textbox", "page": pno, "severity": sev, "box_rect": [round(v, 1) for v in brect]})

        # ------------------------------------------------------------------
        # 4. ARROW (Standalone Colored Arrow Line + optional Label Box)
        # ------------------------------------------------------------------
        elif mtype == "arrow":
            if not (item.get("start") and item.get("end")):
                raise ValueError(f"Arrow '{cid}' requires 'start' and 'end' points.")
            p_start = _to_pt_point(item["start"], prect, coords)
            p_end = _to_pt_point(item["end"], prect, coords)
            ln = page.add_line_annot(p_start, p_end)
            ln.set_line_ends(pymupdf.PDF_ANNOT_LE_NONE, pymupdf.PDF_ANNOT_LE_CLOSED_ARROW)
            ln.set_colors(stroke=colors["stroke"], fill=colors["stroke"])
            ln.set_border(width=float(item.get("line_width", 1.8)))
            _set_annot_meta(ln, author=reviewer, subject=subject, content=body_text)
            ln.update()
            if item.get("comment") or item.get("text") or item.get("title"):
                if item.get("box_rect"):
                    brect = _to_pt_rect(item["box_rect"], prect, coords)
                else:
                    box_w = float(item.get("box_width", min(default_box_width, 195.0)))
                    box_h = _estimate_box_height(body_text, box_w, fs)
                    # Place box near arrow tail (start)
                    dx = p_start.x - p_end.x
                    bx0 = p_start.x if dx >= 0 else p_start.x - box_w
                    by0 = p_start.y - box_h / 2.0
                    brect = _clamp_rect(pymupdf.Rect(bx0, by0, bx0 + box_w, by0 + box_h), prect, margin=8.0)
                _add_callout_box(page, brect, body_text, colors, fs, bw, reviewer, subject, callout_pts=None)
                placed.append(brect)
            applied_log.append({"id": cid, "type": "arrow", "page": pno, "severity": sev})

        # ------------------------------------------------------------------
        # 5. CLOUD / RECT / ELLIPSE (Drawing Area Markup + Optional Paired Callout)
        # ------------------------------------------------------------------
        elif mtype in ("cloud", "rect", "ellipse"):
            if item.get("points") and mtype == "cloud":
                pts = [_to_pt_point(p, prect, coords) for p in item["points"]]
                an = page.add_polygon_annot(pts)
                an.set_border(width=float(item.get("line_width", 1.6)), clouds=2)
                trect = pymupdf.Rect(min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
                tpt = pymupdf.Point((trect.x0 + trect.x1) / 2.0, (trect.y0 + trect.y1) / 2.0)
            else:
                trect, tpt, _ = _resolve_target(page, item, default_coords)
                if trect is None and item.get("rect"):
                    trect = _to_pt_rect(item["rect"], prect, coords)
                    tpt = pymupdf.Point((trect.x0 + trect.x1) / 2.0, (trect.y0 + trect.y1) / 2.0)
                if trect is None:
                    raise ValueError(f"{mtype} '{cid}' requires rect, target_rect, or anchor_text.")
                pad_r = float(item.get("pad", 4.0))
                shape_rect = pymupdf.Rect(trect.x0 - pad_r, trect.y0 - pad_r, trect.x1 + pad_r, trect.y1 + pad_r)
                if mtype == "ellipse":
                    an = page.add_circle_annot(shape_rect)
                    an.set_border(width=float(item.get("line_width", 1.6)))
                else:
                    an = page.add_rect_annot(shape_rect)
                    if mtype == "cloud":
                        an.set_border(width=float(item.get("line_width", 1.6)), clouds=2)
                    else:
                        an.set_border(width=float(item.get("line_width", 1.6)))
                trect = shape_rect

            an.set_colors(stroke=colors["stroke"])
            if item.get("fill_opacity"):
                an.set_colors(stroke=colors["stroke"], fill=colors["fill"])
                an.set_opacity(float(item["fill_opacity"]))
            _set_annot_meta(an, author=reviewer, subject=subject, content=body_text)
            an.update()

            # Pair with inline callout box + arrow by default when comment text exists
            with_callout = item.get("with_callout", bool(item.get("comment") or item.get("text")))
            if with_callout and tpt is not None:
                if item.get("box_rect"):
                    brect = _to_pt_rect(item["box_rect"], prect, coords)
                    min_h = _estimate_box_height(body_text, brect.width, fs)
                    if brect.height < min_h:
                        brect = pymupdf.Rect(brect.x0, brect.y0, brect.x1, brect.y0 + min_h)
                    brect = _clamp_rect(brect, prect, margin=8.0)
                else:
                    box_w = float(item.get("box_width", default_box_width))
                    box_side = str(item.get("box_side", "auto"))
                    brect, _ = _compute_auto_box_rect(prect, trect, tpt, body_text, fs, box_w, box_side, placed)
                callout_pts = _compute_callout_points(brect, trect, tpt)
                _add_callout_box(page, brect, body_text, colors, fs, bw, reviewer, subject, callout_pts=callout_pts)
                placed.append(brect)
            applied_log.append({"id": cid, "type": mtype, "page": pno, "severity": sev, "with_callout": bool(with_callout)})

        # ------------------------------------------------------------------
        # 6. HIGHLIGHT / UNDERLINE / STRIKEOUT (Text Markup + Optional Callout)
        # ------------------------------------------------------------------
        elif mtype in ("highlight", "underline", "strikeout"):
            trect, tpt, src = _resolve_target(page, item, default_coords)
            if trect is None and item.get("rect"):
                trect = _to_pt_rect(item["rect"], prect, coords)
                tpt = pymupdf.Point((trect.x0 + trect.x1) / 2.0, (trect.y0 + trect.y1) / 2.0)
            if trect is None:
                raise ValueError(f"{mtype} '{cid}' requires anchor_text, target_rect, or rect.")

            if mtype == "highlight":
                tm = page.add_highlight_annot(trect)
                tm.set_colors(stroke=colors["highlight"])
                tm.set_opacity(0.45)
            elif mtype == "underline":
                tm = page.add_underline_annot(trect)
                tm.set_colors(stroke=colors["stroke"])
            else:
                tm = page.add_strikeout_annot(trect)
                tm.set_colors(stroke=colors["stroke"])
            _set_annot_meta(tm, author=reviewer, subject=subject, content=body_text)
            tm.update()

            # By default, add visible margin callout if comment text is supplied so user sees it without clicking!
            with_callout = item.get("with_callout", bool(item.get("comment") or item.get("text")))
            if with_callout and tpt is not None:
                if item.get("box_rect"):
                    brect = _to_pt_rect(item["box_rect"], prect, coords)
                    min_h = _estimate_box_height(body_text, brect.width, fs)
                    if brect.height < min_h:
                        brect = pymupdf.Rect(brect.x0, brect.y0, brect.x1, brect.y0 + min_h)
                    brect = _clamp_rect(brect, prect, margin=8.0)
                else:
                    box_w = float(item.get("box_width", default_box_width))
                    box_side = str(item.get("box_side", "auto"))
                    brect, _ = _compute_auto_box_rect(prect, trect, tpt, body_text, fs, box_w, box_side, placed)
                callout_pts = _compute_callout_points(brect, trect, tpt)
                _add_callout_box(page, brect, body_text, colors, fs, bw, reviewer, subject, callout_pts=callout_pts)
                placed.append(brect)
            applied_log.append({"id": cid, "type": mtype, "page": pno, "severity": sev, "with_callout": bool(with_callout)})

        # ------------------------------------------------------------------
        # 7. NOTE (Sticky Note Icon)
        # ------------------------------------------------------------------
        elif mtype == "note":
            trect, tpt, _ = _resolve_target(page, item, default_coords)
            if tpt is None and item.get("point"):
                tpt = _to_pt_point(item["point"], prect, coords)
            if tpt is None:
                raise ValueError(f"Note '{cid}' requires point, target_point, or anchor_text.")
            nt = page.add_text_annot(tpt, body_text, icon=str(item.get("icon", "Comment")))
            nt.set_colors(stroke=colors["stroke"])
            _set_annot_meta(nt, author=reviewer, subject=subject, content=body_text)
            nt.update()
            applied_log.append({"id": cid, "type": "note", "page": pno, "severity": sev})

        else:
            raise ValueError(f"Unsupported markup type '{mtype}' in item '{cid}'.")

        # Track for optional RCS page
        rcs_rows.append({
            "id": cid,
            "page": pno,
            "severity": sev,
            "comment": (f"{title_short}: " if title_short else "") + str(item.get("comment", item.get("text", ""))) + (f" [Ref: {item['ref']}]" if item.get("ref") else ""),
            "action": str(item.get("action", item.get("recommendation", ""))),
        })

    if args.append_rcs and rcs_rows:
        _append_rcs_summary_page(
            doc,
            {
                "reviewer": reviewer,
                "review_date": review_date,
                "doc_ref": doc_ref,
                "disposition": spec.get("disposition", "APPROVED WITH COMMENTS"),
            },
            rcs_rows,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if args.flatten:
        doc.bake(annots=True, widgets=False)
    doc.save(str(out_path), garbage=3, deflate=True)
    doc.close()

    summary = {
        "status": "OK",
        "input": str(in_path),
        "output": str(out_path),
        "flattened": bool(args.flatten),
        "append_rcs": bool(args.append_rcs),
        "markups_applied": len(applied_log),
        "severity_counts": severity_counts,
        "items": applied_log,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Annotated PDF saved: {out_path}")
        print(
            f"  Applied {len(applied_log)} markup item(s) | "
            f"HOLD={severity_counts['HOLD']} MAJOR={severity_counts['MAJOR']} "
            f"MINOR={severity_counts['MINOR']} REC={severity_counts['REC']} INFO={severity_counts['INFO']}"
        )
    return 0


# ---------------------------------------------------------------------------
# Subcommand 4: verify
# ---------------------------------------------------------------------------

def cmd_verify(args: argparse.Namespace) -> int:
    pdf_path = Path(args.input).resolve()
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = pymupdf.open(str(pdf_path))
    total_annots = 0
    by_type: dict[str, int] = {}
    out_of_bounds: list[dict[str, Any]] = []
    overlaps: list[dict[str, Any]] = []
    pages_with_annots: list[int] = []

    for idx, page in enumerate(doc):
        prect = page.rect
        annots = list(page.annots() or [])
        if annots:
            pages_with_annots.append(idx + 1)
        ft_boxes: list[tuple[str, pymupdf.Rect]] = []
        for an in annots:
            total_annots += 1
            tname = an.type[1]
            by_type[tname] = by_type.get(tname, 0) + 1
            ar = an.rect
            tol = 4.0
            if ar.x0 < prect.x0 - tol or ar.y0 < prect.y0 - tol or ar.x1 > prect.x1 + tol or ar.y1 > prect.y1 + tol:
                out_of_bounds.append({
                    "page": idx + 1,
                    "type": tname,
                    "subject": an.info.get("subject", ""),
                    "rect": [round(v, 1) for v in ar],
                    "page_rect": [round(v, 1) for v in prect],
                })
            if tname == "FreeText":
                ft_boxes.append((an.info.get("subject", "FreeText"), ar))

        # Check pairwise FreeText overlaps (note: callout rect includes arrow, so check significant intersection area)
        for i in range(len(ft_boxes)):
            for j in range(i + 1, len(ft_boxes)):
                s1, r1 = ft_boxes[i]
                s2, r2 = ft_boxes[j]
                inter = r1 & r2
                if not inter.is_empty and inter.width > 12.0 and inter.height > 12.0:
                    overlaps.append({
                        "page": idx + 1,
                        "annot_a": s1,
                        "annot_b": s2,
                        "overlap_pt": [round(inter.width, 1), round(inter.height, 1)],
                    })

    page_count = len(doc)
    doc.close()

    status = "PASS"
    if total_annots == 0 or out_of_bounds:
        status = "FAIL"
    elif overlaps:
        status = "WARN"

    report = {
        "status": status,
        "file": str(pdf_path),
        "page_count": page_count,
        "total_annotations": total_annots,
        "pages_with_annotations": pages_with_annots,
        "annotations_by_type": by_type,
        "out_of_bounds": out_of_bounds,
        "freetext_overlaps": overlaps,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Verify [{status}]: {pdf_path.name} | {total_annots} native annotation(s) on page(s) {pages_with_annots}")
        print(f"  Types: {by_type}")
        if out_of_bounds:
            print(f"  OUT OF BOUNDS ({len(out_of_bounds)}): {out_of_bounds}")
        if overlaps:
            print(f"  OVERLAP WARNINGS ({len(overlaps)}): {overlaps}")
    return 0 if status in ("PASS", "WARN") else 2


# ---------------------------------------------------------------------------
# Subcommand 5: render-qa
# ---------------------------------------------------------------------------

def cmd_render_qa(args: argparse.Namespace) -> int:
    pdf_path = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = pymupdf.open(str(pdf_path))
    if args.pages.strip().lower() == "annotated":
        sel = [i for i, p in enumerate(doc) if list(p.annots() or [])]
        if not sel:
            sel = [0]
    else:
        sel = _parse_page_selection(args.pages, len(doc))

    out_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[dict[str, Any]] = []
    for idx in sel:
        page = doc[idx]
        png = out_dir / f"{pdf_path.stem}_p{idx + 1:02d}_qa.png"
        page.get_pixmap(dpi=args.dpi, annots=True).save(str(png))
        rendered.append({"page": idx + 1, "png": str(png), "annot_count": len(list(page.annots() or []))})
    doc.close()

    payload = {"file": str(pdf_path), "rendered_count": len(rendered), "pages": rendered}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Rendered {len(rendered)} QA image(s) to {out_dir}:")
        for r in rendered:
            print(f"  Page {r['page']} ({r['annot_count']} annots): {r['png']}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 5b: crop-comment (Real-PDF Screenshot / Crop with Optional Markups)
# ---------------------------------------------------------------------------

def cmd_crop_comment(args: argparse.Namespace) -> int:
    """
    Render a crisp, high-DPI screenshot or cropped excerpt directly from the real PDF.
    Optionally applies a markups JSON spec on an in-memory copy first so arrows, callouts,
    clouds, and highlights sit directly on the genuine PDF graphics (zero invented symbols).
    """
    in_path = Path(args.input).resolve()
    out_png = Path(args.output).resolve()
    if not in_path.exists():
        print(f"ERROR: PDF not found: {in_path}", file=sys.stderr)
        return 1

    # Optionally apply markups in memory via a temp file so source PDF is untouched
    work_doc: pymupdf.Document
    annot_rects_on_page: list[pymupdf.Rect] = []
    if args.spec:
        import tempfile
        with tempfile.TemporaryDirectory(prefix="ee_crop_") as tmp:
            tmp_pdf = Path(tmp) / "annotated_tmp.pdf"
            ns = argparse.Namespace(
                input=str(in_path),
                spec=str(Path(args.spec).resolve()),
                output=str(tmp_pdf),
                flatten=False,
                append_rcs=False,
                allow_overwrite=True,
                json=True,
            )
            # Suppress stdout from inner cmd_annotate unless needed
            import io, contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cmd_annotate(ns)
            if rc != 0:
                return rc
            work_doc = pymupdf.open(str(tmp_pdf))
            # Load into memory so temp dir can close cleanly
            pdf_bytes = work_doc.tobytes()
            work_doc.close()
            work_doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    else:
        work_doc = pymupdf.open(str(in_path))

    pno = int(args.page)
    if pno < 1 or pno > len(work_doc):
        work_doc.close()
        print(f"ERROR: Invalid page {pno} (PDF has {len(work_doc)} pages).", file=sys.stderr)
        return 1

    page = work_doc[pno - 1]
    prect = page.rect
    for an in (page.annots() or []):
        annot_rects_on_page.append(an.rect)

    coords = str(args.coords).lower().strip()
    pad_x = float(args.pad_x)
    pad_y = float(args.pad_y)
    clip: pymupdf.Rect

    if args.region:
        parts = [float(v.strip()) for v in args.region.split(",")]
        if len(parts) != 4:
            work_doc.close()
            raise ValueError("--region must have 4 comma-separated numbers: x0,y0,x1,y1")
        clip = _to_pt_rect(parts, prect, coords)
        if args.expand_to_annots and annot_rects_on_page:
            # Include any annotation intersecting or near the chosen region
            for ar in annot_rects_on_page:
                if ar.intersects(pymupdf.Rect(clip.x0 - 40, clip.y0 - 40, clip.x1 + 40, clip.y1 + 40)):
                    clip |= ar
            clip = pymupdf.Rect(clip.x0 - 10, clip.y0 - 10, clip.x1 + 10, clip.y1 + 10)
    elif args.anchor_text:
        hits = page.search_for(args.anchor_text)
        if not hits:
            work_doc.close()
            raise ValueError(f"--anchor-text '{args.anchor_text}' not found on page {pno}")
        occ = max(0, min(int(args.occurrence) - 1, len(hits) - 1))
        base = hits[occ]
        clip = pymupdf.Rect(base.x0 - pad_x, base.y0 - pad_y, base.x1 + pad_x, base.y1 + pad_y)
        if args.expand_to_annots and annot_rects_on_page:
            for ar in annot_rects_on_page:
                if ar.intersects(pymupdf.Rect(clip.x0 - 20, clip.y0 - 20, clip.x1 + 20, clip.y1 + 20)):
                    clip |= ar
            clip = pymupdf.Rect(clip.x0 - 12, clip.y0 - 12, clip.x1 + 12, clip.y1 + 12)
    elif args.auto_fit and annot_rects_on_page:
        union = pymupdf.Rect(annot_rects_on_page[0])
        for ar in annot_rects_on_page[1:]:
            union |= ar
        clip = pymupdf.Rect(union.x0 - pad_x, union.y0 - pad_y, union.x1 + pad_x, union.y1 + pad_y)
    else:
        # Full-page screenshot directly from the real PDF
        clip = pymupdf.Rect(prect)

    # Clamp strictly within page rect
    clip = clip & prect
    if clip.is_empty or clip.width < 10 or clip.height < 10:
        clip = pymupdf.Rect(prect)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    pix = page.get_pixmap(clip=clip, dpi=int(args.dpi), annots=True)
    pix.save(str(out_png))
    annot_count = len(annot_rects_on_page)
    work_doc.close()

    payload = {
        "status": "OK",
        "source_pdf": str(in_path),
        "page": pno,
        "output_png": str(out_png),
        "dpi": int(args.dpi),
        "clip_rect_pt": [round(v, 1) for v in clip],
        "image_px": [pix.width, pix.height],
        "annotations_rendered": annot_count,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Cropped PDF screenshot saved: {out_png} "
            f"(P{pno}, {pix.width}x{pix.height} px @ {args.dpi} dpi, {annot_count} annot(s))"
        )
    return 0


# ---------------------------------------------------------------------------
# Subcommand 6: extract-comments
# ---------------------------------------------------------------------------

def cmd_extract_comments(args: argparse.Namespace) -> int:
    pdf_path = Path(args.input).resolve()
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = pymupdf.open(str(pdf_path))
    rows: list[dict[str, Any]] = []
    for idx, page in enumerate(doc):
        for an in (page.annots() or []):
            info = an.info or {}
            rows.append({
                "page": idx + 1,
                "type": an.type[1],
                "author": info.get("title", ""),
                "subject": info.get("subject", ""),
                "content": (info.get("content", "") or "").strip(),
                "rect_pt": [round(v, 1) for v in an.rect],
            })
    doc.close()

    if args.json:
        print(json.dumps({"file": str(pdf_path), "count": len(rows), "annotations": rows}, indent=2))
    elif args.markdown:
        print(f"# Extracted PDF Comments — `{pdf_path.name}`\n")
        print("| # | Page | Type | Author | Subject | Comment |")
        print("|---|---|---|---|---|---|")
        for i, r in enumerate(rows, start=1):
            c = r["content"].replace("\n", "<br>").replace("|", "\\|")
            s = r["subject"].replace("|", "\\|")
            print(f"| {i} | {r['page']} | {r['type']} | {r['author']} | {s} | {c} |")
    else:
        print(f"Extracted {len(rows)} annotation(s) from {pdf_path.name}:")
        for i, r in enumerate(rows, start=1):
            first_line = r["content"].splitlines()[0] if r["content"] else "(no text)"
            print(f"  {i:>2}. P{r['page']} [{r['type']}] {r['subject']} ({r['author']}): {first_line}")
    return 0


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pdf_markup_engine.py",
        description="Electrical Engineering PDF Review & Redline Markup Engine (PyMuPDF).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    # inspect
    p_ins = sub.add_parser("inspect", help="Inspect PDF structure and optionally render coordinate-gridded PNGs")
    p_ins.add_argument("input", help="Path to source PDF")
    p_ins.add_argument("--pages", default="all", help="1-based page selection (e.g. '1-3,5' or 'all')")
    p_ins.add_argument("--render-grid", default=None, help="Directory to output percentage-gridded PNG previews")
    p_ins.add_argument("--dpi", type=int, default=150, help="DPI for grid preview PNGs (default: 150)")
    p_ins.add_argument("--grid-step", type=int, default=10, help="Grid line spacing in percent (default: 10)")
    p_ins.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_ins.set_defaults(func=cmd_inspect)

    # find-text
    p_ft = sub.add_parser("find-text", help="Locate text/regex bounding boxes on PDF pages")
    p_ft.add_argument("input", help="Path to source PDF")
    p_ft.add_argument("--query", required=True, help="Text or regex pattern to locate")
    p_ft.add_argument("--regex", action="store_true", help="Treat --query as regular expression")
    p_ft.add_argument("--ignore-case", action="store_true", help="Case-insensitive regex search")
    p_ft.add_argument("--pages", default="all", help="1-based page selection (default: all)")
    p_ft.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_ft.set_defaults(func=cmd_find_text)

    # annotate
    p_an = sub.add_parser("annotate", help="Apply structured JSON review markups to produce a reviewed PDF")
    p_an.add_argument("--input", required=True, help="Path to source PDF (left untouched)")
    p_an.add_argument("--spec", required=True, help="Path to markups JSON specification")
    p_an.add_argument("--output", required=True, help="Path to output reviewed PDF (e.g. <stem>_REVIEWED.pdf)")
    p_an.add_argument("--flatten", action="store_true", help="Bake/flatten annotations into static PDF graphics (default: native editable annotations)")
    p_an.add_argument("--append-rcs", action="store_true", help="Append a formatted Review Comment Sheet summary page at end of PDF")
    p_an.add_argument("--allow-overwrite", action="store_true", help="Allow overwriting input file in place (NOT recommended)")
    p_an.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_an.set_defaults(func=cmd_annotate)

    # verify
    p_ver = sub.add_parser("verify", help="Validate output PDF annotations, bounds, and overlap checks")
    p_ver.add_argument("input", help="Path to annotated PDF")
    p_ver.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_ver.set_defaults(func=cmd_verify)

    # render-qa
    p_qa = sub.add_parser("render-qa", help="Render annotated PDF pages to PNG for visual QA")
    p_qa.add_argument("input", help="Path to annotated PDF")
    p_qa.add_argument("--out-dir", required=True, help="Directory for QA PNG images")
    p_qa.add_argument("--pages", default="annotated", help="'annotated', 'all', or '1-3,5' (default: annotated)")
    p_qa.add_argument("--dpi", type=int, default=150, help="DPI for QA PNGs (default: 150)")
    p_qa.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_qa.set_defaults(func=cmd_render_qa)

    # crop-comment
    p_cc = sub.add_parser("crop-comment", help="Screenshot or crop a region directly from the real PDF with optional inline comment markups")
    p_cc.add_argument("--input", required=True, help="Path to source (or already-reviewed) PDF")
    p_cc.add_argument("--output", required=True, help="Path to output PNG screenshot")
    p_cc.add_argument("--page", type=int, default=1, help="1-based page number (default: 1)")
    p_cc.add_argument("--spec", default=None, help="Optional markups JSON spec to overlay before cropping (leaves source PDF untouched)")
    p_cc.add_argument("--region", default=None, help="Crop box 'x0,y0,x1,y1' in --coords units (pt or pct)")
    p_cc.add_argument("--coords", default="pct", choices=["pct", "pt"], help="Units for --region (default: pct)")
    p_cc.add_argument("--anchor-text", default=None, help="Crop centered around a text match on the page")
    p_cc.add_argument("--occurrence", type=int, default=1, help="1-based occurrence for --anchor-text (default: 1)")
    p_cc.add_argument("--auto-fit", action="store_true", help="Auto-crop tightly around all annotations on the page + padding")
    p_cc.add_argument("--expand-to-annots", action="store_true", default=True, help="Expand --region/--anchor-text crop to include nearby callout boxes (default: True)")
    p_cc.add_argument("--no-expand-to-annots", dest="expand_to_annots", action="store_false", help="Do not auto-expand crop box to nearby annotations")
    p_cc.add_argument("--pad-x", type=float, default=60.0, help="Horizontal padding in PDF points around anchor/auto-fit (default: 60)")
    p_cc.add_argument("--pad-y", type=float, default=45.0, help="Vertical padding in PDF points around anchor/auto-fit (default: 45)")
    p_cc.add_argument("--dpi", type=int, default=200, help="Output PNG resolution in DPI (default: 200)")
    p_cc.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_cc.set_defaults(func=cmd_crop_comment)

    # extract-comments
    p_ex = sub.add_parser("extract-comments", help="Extract all PDF annotations to JSON or Markdown RCS")
    p_ex.add_argument("input", help="Path to PDF")
    p_ex.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_ex.add_argument("--markdown", action="store_true", help="Output Markdown Review Comment Sheet table")
    p_ex.set_defaults(func=cmd_extract_comments)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
