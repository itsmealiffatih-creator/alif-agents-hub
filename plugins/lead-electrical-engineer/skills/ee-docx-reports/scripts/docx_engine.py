#!/usr/bin/env python3
"""
OOXML (.docx) Engineering Document & Study Report Engine for `lead-electrical-engineer`.

Zero-external-dependency pure Python OOXML toolkit (stdlib only) paired with optional
Windows Microsoft Word COM automation for live TOC/TOF/TOT/SEQ/REF/PAGE field refresh
and PDF export.

Subcommands:
  inspect              Audit structure, styles, tables, figures, bookmarks, fields, placeholders
  validate             Validate ZIP, XML, _rels, media hygiene, bookmarks/REFs, leakage scan
  templatize-loadflow  Create a fresh branded Load Flow Study Report template from a prior report
  populate             Populate {{PLACEHOLDER}} tokens across body, tables, headers, footers, coreProps
  render-study         Populate a Load Flow template directly from `power_studies.py` JSON output
  update-fields        Use Microsoft Word COM (Windows) to update TOC/TOF/TOT/SEQ/REF/PAGE & export PDF
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
XML_NS = "http://www.w3.org/XML/1998/namespace"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

W = f"{{{W_NS}}}"
R = f"{{{R_NS}}}"
A = f"{{{A_NS}}}"
XML_SPACE = f"{{{XML_NS}}}space"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Namespace-preserving OOXML serialization
# ---------------------------------------------------------------------------

def _extract_root_namespaces(xml_bytes: bytes) -> dict[str, str]:
    """Extract all xmlns:prefix="uri" bindings from the opening root tag."""
    head = xml_bytes[:8192].decode("utf-8", errors="replace")
    # Locate the first non-PI opening tag
    m_tag = re.search(r"<([A-Za-z0-9_.:-]+)\s([^>]+)>", head)
    if not m_tag:
        return {}
    attrs = m_tag.group(2)
    ns_map: dict[str, str] = {}
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', attrs):
        ns_map[prefix] = uri
    return ns_map


def parse_xml_preserving_ns(xml_bytes: bytes) -> tuple[ET.Element, dict[str, str]]:
    ns_map = _extract_root_namespaces(xml_bytes)
    for prefix, uri in ns_map.items():
        ET.register_namespace(prefix, uri)
    root = ET.fromstring(xml_bytes)
    return root, ns_map


def serialize_xml_preserving_ns(root: ET.Element, ns_map: dict[str, str]) -> bytes:
    """Serialize ElementTree while restoring ALL original root xmlns:* declarations
    so Word's mc:Ignorable attribute never references an undeclared prefix."""
    for prefix, uri in ns_map.items():
        ET.register_namespace(prefix, uri)
    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True).decode("utf-8")
    # Inject any missing xmlns:prefix declarations from ns_map into the root open tag
    m_open = re.search(r"<([A-Za-z0-9_.:-]+)([^>]*)>", raw)
    if m_open and ns_map:
        tag_name = m_open.group(1)
        existing_attrs = m_open.group(2)
        missing = []
        for prefix, uri in ns_map.items():
            needle = f'xmlns:{prefix}="'
            if needle not in existing_attrs:
                missing.append(f' xmlns:{prefix}="{uri}"')
        if missing:
            patched = f"<{tag_name}{existing_attrs}{''.join(missing)}>"
            raw = raw[: m_open.start()] + patched + raw[m_open.end() :]
    # Word prefers standalone="yes" in XML declaration
    raw = re.sub(
        r"^<\?xml version=['\"]1\.0['\"] encoding=['\"]utf-8['\"]\?>",
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        raw,
        flags=re.IGNORECASE,
    )
    return raw.encode("utf-8")


# ---------------------------------------------------------------------------
# Low-level WordprocessingML helpers
# ---------------------------------------------------------------------------

def _w(tag: str, attrib: dict[str, str] | None = None, text: str | None = None) -> ET.Element:
    el = ET.Element(f"{W}{tag}", {f"{W}{k}": v for k, v in (attrib or {}).items()})
    if text is not None:
        el.text = text
    return el


def _set_text_preserve(t_el: ET.Element, text: str) -> None:
    t_el.text = text
    if text.startswith(" ") or text.endswith(" ") or "  " in text:
        t_el.set(XML_SPACE, "preserve")
    elif XML_SPACE in t_el.attrib:
        del t_el.attrib[XML_SPACE]


def make_run(
    text: str,
    *,
    bold: bool | None = None,
    italic: bool | None = None,
    color: str | None = None,
    sz_half_pt: int | None = None,
    font: str | None = None,
    rpr_template: ET.Element | None = None,
) -> ET.Element:
    r = _w("r")
    rpr = copy.deepcopy(rpr_template) if rpr_template is not None else None
    if any(v is not None for v in (bold, italic, color, sz_half_pt, font)):
        if rpr is None:
            rpr = _w("rPr")
        if font is not None:
            rf = rpr.find(f"{W}rFonts")
            if rf is None:
                rf = _w("rFonts")
                rpr.insert(0, rf)
            rf.set(f"{W}ascii", font)
            rf.set(f"{W}hAnsi", font)
            rf.set(f"{W}cs", font)
        if bold is not None:
            for tag in ("b", "bCs"):
                el = rpr.find(f"{W}{tag}")
                if bold:
                    if el is None:
                        rpr.append(_w(tag))
                    elif f"{W}val" in el.attrib:
                        del el.attrib[f"{W}val"]
                else:
                    if el is None:
                        rpr.append(_w(tag, {"val": "0"}))
                    else:
                        el.set(f"{W}val", "0")
        if italic is not None:
            for tag in ("i", "iCs"):
                el = rpr.find(f"{W}{tag}")
                if italic:
                    if el is None:
                        rpr.append(_w(tag))
                    elif f"{W}val" in el.attrib:
                        del el.attrib[f"{W}val"]
                else:
                    if el is None:
                        rpr.append(_w(tag, {"val": "0"}))
                    else:
                        el.set(f"{W}val", "0")
        if color is not None:
            cel = rpr.find(f"{W}color")
            if cel is None:
                cel = _w("color")
                rpr.append(cel)
            cel.attrib.clear()
            cel.set(f"{W}val", color)
        if sz_half_pt is not None:
            for tag in ("sz", "szCs"):
                el = rpr.find(f"{W}{tag}")
                if el is None:
                    el = _w(tag)
                    rpr.append(el)
                el.set(f"{W}val", str(sz_half_pt))
    if rpr is not None and len(rpr):
        r.append(rpr)
    t = _w("t")
    _set_text_preserve(t, text)
    r.append(t)
    return r


def make_ref_field_runs(bookmark_name: str, display_text: str, rpr_template: ET.Element | None = None) -> list[ET.Element]:
    """Create a dynamic Word REF cross-reference field: REF <bookmark> \\h."""
    runs: list[ET.Element] = []
    r1 = _w("r")
    r1.append(_w("fldChar", {"fldCharType": "begin"}))
    runs.append(r1)

    r2 = _w("r")
    instr = _w("instrText", text=f" REF {bookmark_name} \\h ")
    instr.set(XML_SPACE, "preserve")
    r2.append(instr)
    runs.append(r2)

    r3 = _w("r")
    r3.append(_w("fldChar", {"fldCharType": "separate"}))
    runs.append(r3)

    runs.append(make_run(display_text, rpr_template=rpr_template))

    r5 = _w("r")
    r5.append(_w("fldChar", {"fldCharType": "end"}))
    runs.append(r5)
    return runs


def set_paragraph_runs(
    p: ET.Element,
    runs: list[ET.Element],
    *,
    preserve_drawings: bool = False,
    preserve_bookmarks: bool = True,
) -> None:
    """Replace content inside a <w:p> while keeping <w:pPr>, optionally preserving drawings/bookmarks."""
    ppr = p.find(f"{W}pPr")
    kept_drawings: list[ET.Element] = []
    bm_starts: list[ET.Element] = []
    bm_ends: list[ET.Element] = []
    for ch in list(p):
        if ch is ppr:
            continue
        if preserve_drawings and ch.tag == f"{W}r" and ch.find(f"{W}drawing") is not None:
            # Keep only the drawing part of the run, drop any text in it
            dr = copy.deepcopy(ch)
            for sub in list(dr):
                if sub.tag == f"{W}t":
                    dr.remove(sub)
            kept_drawings.append(dr)
        elif preserve_bookmarks and ch.tag == f"{W}bookmarkStart":
            if not ch.attrib.get(f"{W}name", "").startswith("_GoBack"):
                bm_starts.append(ch)
        elif preserve_bookmarks and ch.tag == f"{W}bookmarkEnd":
            bm_ends.append(ch)
        p.remove(ch)
    for b in bm_starts:
        p.append(b)
    for d in kept_drawings:
        p.append(d)
    for r in runs:
        p.append(r)
    for b in bm_ends:
        p.append(b)


def set_paragraph_text_simple(
    p: ET.Element,
    text: str,
    *,
    preserve_drawings: bool = False,
    preserve_bookmarks: bool = True,
    strip_italic: bool = True,
) -> None:
    """Replace text of paragraph using the first text run's rPr as template."""
    rpr_tpl = None
    for r in p.findall(f"{W}r"):
        if r.find(f"{W}t") is not None:
            rpr = r.find(f"{W}rPr")
            if rpr is not None:
                rpr_tpl = copy.deepcopy(rpr)
            break
    if strip_italic and rpr_tpl is not None:
        for tag in ("i", "iCs"):
            el = rpr_tpl.find(f"{W}{tag}")
            if el is not None:
                rpr_tpl.remove(el)
    if strip_italic:
        ppr = p.find(f"{W}pPr")
        if ppr is not None:
            prpr = ppr.find(f"{W}rPr")
            if prpr is not None:
                for tag in ("i", "iCs"):
                    el = prpr.find(f"{W}{tag}")
                    if el is not None:
                        prpr.remove(el)
    runs = [make_run(text, rpr_template=rpr_tpl)] if text != "" else []
    set_paragraph_runs(
        p,
        runs,
        preserve_drawings=preserve_drawings,
        preserve_bookmarks=preserve_bookmarks,
    )


def set_cell_text(tc: ET.Element, text: str, *, strip_italic: bool = True, strip_list: bool = True, sz_half_pt: int | None = None) -> None:
    """Set text on a table cell while preserving its first paragraph style & run formatting."""
    ps = tc.findall(f"{W}p")
    if not ps:
        p = _w("p")
        tc.append(p)
        ps = [p]
    for extra_p in ps[1:]:
        tc.remove(extra_p)
    p = ps[0]
    ppr = p.find(f"{W}pPr")
    if ppr is not None:
        if strip_list:
            numpr = ppr.find(f"{W}numPr")
            if numpr is not None:
                ppr.remove(numpr)
            ind = ppr.find(f"{W}ind")
            if ind is not None:
                ppr.remove(ind)
        if strip_italic:
            prpr = ppr.find(f"{W}rPr")
            if prpr is not None:
                for tag in ("i", "iCs"):
                    el = prpr.find(f"{W}{tag}")
                    if el is not None:
                        prpr.remove(el)
    rpr_tpl = None
    for r in p.findall(f"{W}r"):
        rpr = r.find(f"{W}rPr")
        if rpr is not None:
            rpr_tpl = copy.deepcopy(rpr)
            break
    if rpr_tpl is None and ppr is not None:
        prpr = ppr.find(f"{W}rPr")
        if prpr is not None:
            rpr_tpl = copy.deepcopy(prpr)
    if strip_italic and rpr_tpl is not None:
        for tag in ("i", "iCs"):
            el = rpr_tpl.find(f"{W}{tag}")
            if el is not None:
                rpr_tpl.remove(el)
    runs = [make_run(text, rpr_template=rpr_tpl, sz_half_pt=sz_half_pt)] if text != "" else []
    set_paragraph_runs(p, runs, preserve_drawings=False, preserve_bookmarks=False)


def set_table_fixed_widths(tbl: ET.Element, col_widths_dxa: list[int]) -> None:
    """Enforce fixed A4 printable width (e.g. 9026 dxa) across tblPr, tblGrid, and every cell."""
    total_w = sum(col_widths_dxa)
    tblPr = tbl.find(f"{W}tblPr")
    if tblPr is None:
        tblPr = _w("tblPr")
        tbl.insert(0, tblPr)
    tblW = tblPr.find(f"{W}tblW")
    if tblW is None:
        tblW = _w("tblW")
        tblPr.insert(0, tblW)
    tblW.set(f"{W}w", str(total_w))
    tblW.set(f"{W}type", "dxa")
    tblLayout = tblPr.find(f"{W}tblLayout")
    if tblLayout is None:
        tblLayout = _w("tblLayout")
        tblPr.append(tblLayout)
    tblLayout.set(f"{W}type", "fixed")
    # Update tblGrid
    tblGrid = tbl.find(f"{W}tblGrid")
    if tblGrid is not None:
        tbl.remove(tblGrid)
    tblGrid = _w("tblGrid")
    for w in col_widths_dxa:
        tblGrid.append(_w("gridCol", {"w": str(w)}))
    tbl.insert(list(tbl).index(tblPr) + 1, tblGrid)
    # Update each cell's tcW accounting for gridSpan and remove noWrap
    for tr in tbl.findall(f"{W}tr"):
        col_pos = 0
        for tc in tr.findall(f"{W}tc"):
            tcPr = tc.find(f"{W}tcPr")
            if tcPr is None:
                tcPr = _w("tcPr")
                tc.insert(0, tcPr)
            gs_el = tcPr.find(f"{W}gridSpan")
            span = int(gs_el.attrib.get(f"{W}val", "1")) if gs_el is not None else 1
            cell_w = sum(col_widths_dxa[col_pos : col_pos + span]) if col_pos < len(col_widths_dxa) else 1000
            col_pos += span
            tcW = tcPr.find(f"{W}tcW")
            if tcW is None:
                tcW = _w("tcW")
                tcPr.insert(0, tcW)
            tcW.set(f"{W}w", str(cell_w))
            tcW.set(f"{W}type", "dxa")
            nw = tcPr.find(f"{W}noWrap")
            if nw is not None:
                tcPr.remove(nw)


def ensure_heading_keep_next(styles_root: ET.Element) -> None:
    """Prevent orphaned Heading1/Heading2 titles at the bottom of pages."""
    for st in styles_root.findall(f"{W}style"):
        sid = st.attrib.get(f"{W}styleId", "")
        if sid in ("Heading1", "Heading2", "Heading3"):
            ppr = st.find(f"{W}pPr")
            if ppr is None:
                ppr = _w("pPr")
                st.append(ppr)
            if ppr.find(f"{W}keepNext") is None:
                ppr.append(_w("keepNext"))
            if ppr.find(f"{W}keepLines") is None:
                ppr.append(_w("keepLines"))
        elif sid == "Caption":
            ppr = st.find(f"{W}pPr")
            if ppr is None:
                ppr = _w("pPr")
                st.append(ppr)
            sp = ppr.find(f"{W}spacing")
            if sp is None:
                sp = _w("spacing")
                ppr.append(sp)
            sp.set(f"{W}before", "120")


def replace_caption_tail(p: ET.Element, new_tail: str, ensure_ref_bookmark: str | None = None, next_bm_id: int = 900) -> None:
    """Keep the dynamic `Tabel/Gambar SEQ ...` field and bookmarks intact; replace only the caption text after it."""
    # Find the end of the SEQ field (fldChar end) and optional bookmarkEnd right after it
    children = list(p)
    last_fld_end_idx = -1
    for idx, ch in enumerate(children):
        if ch.tag == f"{W}r":
            fc = ch.find(f"{W}fldChar")
            if fc is not None and fc.attrib.get(f"{W}fldCharType") == "end":
                last_fld_end_idx = idx
    if last_fld_end_idx == -1:
        set_paragraph_text_simple(p, new_tail)
        return

    # Grab rPr from the first text run after the field (or before)
    rpr_tpl = None
    for ch in children[last_fld_end_idx + 1 :]:
        if ch.tag == f"{W}r":
            rpr = ch.find(f"{W}rPr")
            if rpr is not None:
                rpr_tpl = copy.deepcopy(rpr)
                break
    if rpr_tpl is None:
        for ch in children[:last_fld_end_idx]:
            if ch.tag == f"{W}r":
                rpr = ch.find(f"{W}rPr")
                if rpr is not None:
                    rpr_tpl = copy.deepcopy(rpr)
                    break

    # Preserve any bookmarkEnd elements that belong to _Ref / _Toc bookmarks
    ref_bm_ends: list[ET.Element] = []
    toc_bm_ends: list[ET.Element] = []
    start_id_to_name: dict[str, str] = {}
    for ch in children:
        if ch.tag == f"{W}bookmarkStart":
            start_id_to_name[ch.attrib.get(f"{W}id", "")] = ch.attrib.get(f"{W}name", "")

    # Remove all runs after last_fld_end_idx, keep bookmarkEnds ordered properly
    cut_start = last_fld_end_idx + 1
    for ch in children[cut_start:]:
        if ch.tag == f"{W}bookmarkEnd":
            bname = start_id_to_name.get(ch.attrib.get(f"{W}id", ""), "")
            if bname.startswith("_Ref"):
                ref_bm_ends.append(ch)
            elif bname.startswith("_Toc"):
                toc_bm_ends.append(ch)
        p.remove(ch)

    # Optionally ensure a _Ref bookmark wraps `Gambar 1.` if missing
    if ensure_ref_bookmark and not any(n == ensure_ref_bookmark for n in start_id_to_name.values()):
        bm_s = _w("bookmarkStart", {"id": str(next_bm_id), "name": ensure_ref_bookmark})
        bm_e = _w("bookmarkEnd", {"id": str(next_bm_id)})
        # Insert bookmarkStart right after pPr
        ppr = p.find(f"{W}pPr")
        insert_pos = 1 if ppr is not None else 0
        p.insert(insert_pos, bm_s)
        ref_bm_ends.append(bm_e)

    # Re-append dot/space, ref bookmarkEnd, new caption title, toc bookmarkEnd
    for b in ref_bm_ends:
        p.append(b)
    tail_str = new_tail if new_tail.startswith(".") else f". {new_tail.lstrip('. ')}"
    p.append(make_run(tail_str, rpr_template=rpr_tpl))
    for b in toc_bm_ends:
        p.append(b)


def make_figure_placeholder_table(title_line: str, guidance_line: str, height_twips: int = 3000) -> ET.Element:
    """Create a clean, branded 1x1 centered placeholder box matching the #015EEA report theme."""
    tbl = _w("tbl")
    tblPr = _w("tblPr")
    tblPr.append(_w("tblW", {"w": "8600", "type": "dxa"}))
    tblPr.append(_w("jc", {"val": "center"}))
    borders = _w("tblBorders")
    for side in ("top", "left", "bottom", "right"):
        borders.append(_w(side, {"val": "dashed", "sz": "12", "space": "0", "color": "015EEA"}))
    borders.append(_w("insideH", {"val": "none"}))
    borders.append(_w("insideV", {"val": "none"}))
    tblPr.append(borders)
    tblCellMar = _w("tblCellMar")
    for side, val in (("top", "180"), ("bottom", "180"), ("left", "240"), ("right", "240")):
        tblCellMar.append(_w(side, {"w": val, "type": "dxa"}))
    tblPr.append(tblCellMar)
    tbl.append(tblPr)

    tblGrid = _w("tblGrid")
    tblGrid.append(_w("gridCol", {"w": "8600"}))
    tbl.append(tblGrid)

    tr = _w("tr")
    trPr = _w("trPr")
    trPr.append(_w("trHeight", {"val": str(height_twips), "hRule": "atLeast"}))
    trPr.append(_w("cantSplit"))
    tr.append(trPr)

    tc = _w("tc")
    tcPr = _w("tcPr")
    tcPr.append(_w("tcW", {"w": "8600", "type": "dxa"}))
    tcPr.append(_w("shd", {"val": "clear", "color": "auto", "fill": "F0F6FF"}))
    tcPr.append(_w("vAlign", {"val": "center"}))
    tc.append(tcPr)

    p1 = _w("p")
    p1Pr = _w("pPr")
    p1Pr.append(_w("jc", {"val": "center"}))
    p1Pr.append(_w("spacing", {"before": "0", "after": "100", "line": "240", "lineRule": "auto"}))
    p1.append(p1Pr)
    p1.append(make_run(title_line, bold=True, color="015EEA", sz_half_pt=20, font="Arial"))
    tc.append(p1)

    p2 = _w("p")
    p2Pr = _w("pPr")
    p2Pr.append(_w("jc", {"val": "center"}))
    p2Pr.append(_w("spacing", {"before": "0", "after": "0", "line": "240", "lineRule": "auto"}))
    p2.append(p2Pr)
    p2.append(make_run(guidance_line, italic=True, color="4B5563", sz_half_pt=18, font="Arial"))
    tc.append(p2)

    tr.append(tc)
    tbl.append(tr)
    return tbl


def make_styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths_dxa: list[int],
    *,
    center_cols: set[int] | None = None,
) -> ET.Element:
    """Create a table styled identically to the report's #015EEA blue-header Arial tables."""
    center_cols = center_cols or {0}
    total_w = sum(col_widths_dxa)
    tbl = _w("tbl")
    tblPr = _w("tblPr")
    tblPr.append(_w("tblW", {"w": str(total_w), "type": "dxa"}))
    tblPr.append(_w("jc", {"val": "center"}))
    borders = _w("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_w(side, {"val": "single", "sz": "4", "space": "0", "color": "BFDBFE"}))
    tblPr.append(borders)
    cellMar = _w("tblCellMar")
    for side, val in (("top", "80"), ("bottom", "80"), ("left", "120"), ("right", "120")):
        cellMar.append(_w(side, {"w": val, "type": "dxa"}))
    tblPr.append(cellMar)
    tbl.append(tblPr)

    tblGrid = _w("tblGrid")
    for w in col_widths_dxa:
        tblGrid.append(_w("gridCol", {"w": str(w)}))
    tbl.append(tblGrid)

    # Header row
    tr_h = _w("tr")
    trPr_h = _w("trPr")
    trPr_h.append(_w("tblHeader"))
    trPr_h.append(_w("cantSplit"))
    trPr_h.append(_w("trHeight", {"val": "320", "hRule": "atLeast"}))
    tr_h.append(trPr_h)
    for h_txt, w in zip(headers, col_widths_dxa):
        tc = _w("tc")
        tcPr = _w("tcPr")
        tcPr.append(_w("tcW", {"w": str(w), "type": "dxa"}))
        tcPr.append(_w("shd", {"val": "clear", "color": "000000", "fill": "015EEA"}))
        tcPr.append(_w("vAlign", {"val": "center"}))
        tc.append(tcPr)
        p = _w("p")
        pPr = _w("pPr")
        pPr.append(_w("pStyle", {"val": "Table-MainHeader"}))
        p.append(pPr)
        p.append(make_run(h_txt, bold=True, color="FFFFFF", sz_half_pt=18, font="Arial"))
        tc.append(p)
        tr_h.append(tc)
    tbl.append(tr_h)

    # Data rows
    for r_idx, row in enumerate(rows):
        tr = _w("tr")
        trPr = _w("trPr")
        trPr.append(_w("cantSplit"))
        trPr.append(_w("trHeight", {"val": "280", "hRule": "atLeast"}))
        tr.append(trPr)
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, (val, w) in enumerate(zip(row, col_widths_dxa)):
            tc = _w("tc")
            tcPr = _w("tcPr")
            tcPr.append(_w("tcW", {"w": str(w), "type": "dxa"}))
            tcPr.append(_w("shd", {"val": "clear", "color": "auto", "fill": bg}))
            tcPr.append(_w("vAlign", {"val": "center"}))
            tc.append(tcPr)
            p = _w("p")
            pPr = _w("pPr")
            pPr.append(_w("spacing", {"before": "0", "after": "0", "line": "240", "lineRule": "auto"}))
            pPr.append(_w("jc", {"val": "center" if c_idx in center_cols else "left"}))
            p.append(pPr)
            is_label_col = (len(headers) == 2 and c_idx == 0)
            p.append(
                make_run(
                    val,
                    bold=is_label_col,
                    color="111827",
                    sz_half_pt=18,
                    font="Arial",
                )
            )
            tc.append(p)
            tr.append(tc)
        tbl.append(tr)
    return tbl


def make_page_break_p() -> ET.Element:
    p = _w("p")
    r = _w("r")
    r.append(_w("br", {"type": "page"}))
    p.append(r)
    return p


def make_heading_like_p(text: str, style_id: str = "TOCHeading") -> ET.Element:
    p = _w("p")
    pPr = _w("pPr")
    pPr.append(_w("pStyle", {"val": style_id}))
    pPr.append(_w("spacing", {"before": "160", "after": "120", "line": "240", "lineRule": "auto"}))
    p.append(pPr)
    p.append(make_run(text, bold=True, color="015EEA", sz_half_pt=26, font="Arial"))
    return p


def _trim_table_rows(tbl: ET.Element, keep_count: int) -> list[ET.Element]:
    rows = tbl.findall(f"{W}tr")
    for r in rows[keep_count:]:
        tbl.remove(r)
    return tbl.findall(f"{W}tr")


def _strip_w14_ids(el: ET.Element) -> None:
    """Remove Word w14:paraId / w14:textId attributes from cloned elements to prevent
    Microsoft Word from colliding or duplicating rows on save."""
    for node in el.iter():
        for attr in (f"{{{W14_NS}}}paraId", f"{{{W14_NS}}}textId"):
            if attr in node.attrib:
                del node.attrib[attr]


def _clone_and_append_row(tbl: ET.Element, template_row: ET.Element) -> ET.Element:
    new_row = copy.deepcopy(template_row)
    _strip_w14_ids(new_row)
    tbl.append(new_row)
    return new_row


def _set_row_cells(tr: ET.Element, values: list[str]) -> None:
    cells = tr.findall(f"{W}tc")
    for tc, val in zip(cells, values):
        set_cell_text(tc, val)


# ---------------------------------------------------------------------------
# Split-run safe {{PLACEHOLDER}} replacement
# ---------------------------------------------------------------------------

def _replace_placeholders_in_run_container(container: ET.Element, mapping: dict[str, str]) -> int:
    """Replace {{KEY}} tokens in any element holding <w:r> children (<w:p>, <w:hyperlink>, etc.),
    even if split across adjacent <w:r><w:t> runs, preserving <w:rPr> formatting."""
    count = 0
    children = list(container)
    segments: list[list[ET.Element]] = []
    cur: list[ET.Element] = []

    def _is_plain_text_run(el: ET.Element) -> bool:
        if el.tag != f"{W}r":
            return False
        t_els = el.findall(f"{W}t")
        if len(t_els) != 1:
            return False
        for sub in el:
            if sub.tag not in (f"{W}rPr", f"{W}t"):
                return False
        return True

    for ch in children:
        if _is_plain_text_run(ch):
            cur.append(ch)
        else:
            if cur:
                segments.append(cur)
                cur = []
            # Recurse into inline containers such as <w:hyperlink> or <w:smartTag>
            if ch.tag in (f"{W}hyperlink", f"{W}smartTag", f"{W}ins", f"{W}sdtContent"):
                count += _replace_placeholders_in_run_container(ch, mapping)
    if cur:
        segments.append(cur)

    for seg in segments:
        combined = "".join((r.find(f"{W}t").text or "") for r in seg)
        if "{{" not in combined:
            continue
        new_text = combined
        for k, v in mapping.items():
            token = f"{{{{{k}}}}}"
            if token in new_text:
                count += new_text.count(token)
                new_text = new_text.replace(token, str(v))
        if new_text != combined:
            first_t = seg[0].find(f"{W}t")
            _set_text_preserve(first_t, new_text)
            for extra_r in seg[1:]:
                container.remove(extra_r)
    return count


def replace_placeholders_in_paragraph(p: ET.Element, mapping: dict[str, str]) -> int:
    return _replace_placeholders_in_run_container(p, mapping)


def replace_placeholders_in_xml_root(root: ET.Element, mapping: dict[str, str]) -> int:
    total = 0
    for p in root.iter(f"{W}p"):
        total += replace_placeholders_in_paragraph(p, mapping)
    return total


# ---------------------------------------------------------------------------
# Subcommand: inspect
# ---------------------------------------------------------------------------

def cmd_inspect(docx_path: Path, as_json: bool = False) -> dict[str, Any]:
    with zipfile.ZipFile(docx_path, "r") as z:
        names = z.namelist()
        doc = ET.fromstring(z.read("word/document.xml"))
        body = doc.find(f"{W}body")
        headings: list[dict[str, str]] = []
        tables_info: list[dict[str, Any]] = []
        captions: list[str] = []
        placeholders: set[str] = set()
        bookmarks: list[str] = []
        refs: list[str] = []

        for idx, ch in enumerate(body):
            tag = ch.tag.split("}")[-1]
            if tag == "p":
                pPr = ch.find(f"{W}pPr")
                style = ""
                if pPr is not None:
                    ps = pPr.find(f"{W}pStyle")
                    if ps is not None:
                        style = ps.attrib.get(f"{W}val", "")
                txt = "".join(ch.itertext()).strip()
                if style in ("Heading1", "Heading2", "Heading3", "TOCHeading", "Cover-Title"):
                    if txt:
                        headings.append({"index": idx, "style": style, "text": txt[:120]})
                if style == "Caption" and txt:
                    captions.append(txt[:140])
            elif tag == "tbl":
                rows = ch.findall(f"{W}tr")
                r0 = []
                if rows:
                    r0 = ["".join(c.itertext()).strip().replace("\n", " ")[:35] for c in rows[0].findall(f"{W}tc")]
                tables_info.append({"index": idx, "rows": len(rows), "header": r0})

        for bm in doc.iter(f"{W}bookmarkStart"):
            bname = bm.attrib.get(f"{W}name", "")
            if bname and not bname.startswith("_GoBack"):
                bookmarks.append(bname)
        for instr in doc.iter(f"{W}instrText"):
            t = (instr.text or "").strip()
            if t.startswith("REF "):
                refs.append(t)

        # Scan placeholders across document, headers, footers
        for part in names:
            if re.match(r"word/(document|header\d+|footer\d+)\.xml$", part):
                part_root = ET.fromstring(z.read(part))
                for p in part_root.iter(f"{W}p"):
                    txt = "".join(t.text or "" for t in p.iter(f"{W}t"))
                    for m in PLACEHOLDER_RE.findall(txt):
                        placeholders.add(m.strip("{}"))

        media = sorted(n for n in names if n.startswith("word/media/"))
        result = {
            "file": str(docx_path),
            "size_bytes": docx_path.stat().st_size,
            "parts_count": len(names),
            "media_files": media,
            "headings_count": len(headings),
            "headings": headings,
            "tables_count": len(tables_info),
            "tables": tables_info,
            "captions_count": len(captions),
            "captions": captions,
            "bookmarks_count": len(bookmarks),
            "ref_fields_count": len(refs),
            "placeholders_count": len(placeholders),
            "placeholders": sorted(placeholders),
        }

    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"File: {result['file']} ({result['size_bytes']:,} bytes, {result['parts_count']} parts)")
        print(f"Media ({len(media)}): {', '.join(media) or '(none)'}")
        print(f"Headings: {len(headings)} | Tables: {len(tables_info)} | Captions: {len(captions)} | REFs: {len(refs)}")
        print(f"Placeholders ({len(placeholders)}): {', '.join(result['placeholders'][:30])}" + (" ..." if len(placeholders) > 30 else ""))
        for h in headings:
            print(f"  [{h['index']:03d}] {h['style']:14s} | {h['text']}")
    return result


# ---------------------------------------------------------------------------
# Subcommand: validate
# ---------------------------------------------------------------------------

def cmd_validate(docx_path: Path, forbid_regex: str | None = None, as_json: bool = False) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    leaks: list[dict[str, str]] = []

    if not docx_path.exists():
        errors.append(f"File does not exist: {docx_path}")
        res = {"status": "FAIL", "errors": errors, "warnings": warnings, "leaks": leaks}
        print(json.dumps(res, indent=2) if as_json else f"[FAIL] {errors[0]}")
        return res

    with zipfile.ZipFile(docx_path, "r") as z:
        bad = z.testzip()
        if bad is not None:
            errors.append(f"Corrupt ZIP entry: {bad}")
        names = set(z.namelist())

        # 1. XML well-formedness & mc:Ignorable prefix check
        parsed_parts: dict[str, ET.Element] = {}
        for name in sorted(names):
            if name.endswith(".xml") or name.endswith(".rels"):
                data = z.read(name)
                try:
                    root = ET.fromstring(data)
                    parsed_parts[name] = root
                except ET.ParseError as exc:
                    errors.append(f"XML parse error in {name}: {exc}")
                    continue
                # Verify mc:Ignorable prefixes are declared on root
                ign = root.attrib.get(f"{{{MC_NS}}}Ignorable", "")
                if ign:
                    ns_map = _extract_root_namespaces(data)
                    for pref in ign.split():
                        if pref not in ns_map:
                            errors.append(f"Unbound mc:Ignorable prefix '{pref}' in {name}")

        # 2. Verify all .rels targets exist (for internal non-External targets)
        referenced_media: set[str] = set()
        for name, root in parsed_parts.items():
            if not name.endswith(".rels"):
                continue
            # Determine source directory of the rels file
            # e.g., word/_rels/document.xml.rels -> base_dir = word/
            # _rels/.rels -> base_dir = ""
            parts_dir = name.rsplit("/_rels/", 1)[0] if "/_rels/" in name else ""
            for rel in root.findall(f"{{{REL_NS}}}Relationship"):
                if rel.attrib.get("TargetMode") == "External":
                    continue
                target = rel.attrib.get("Target", "")
                if not target or target.startswith("#"):
                    continue
                resolved = os.path.normpath(os.path.join(parts_dir, target)).replace("\\", "/").lstrip("/")
                if resolved not in names:
                    errors.append(f"Broken relationship in {name}: {rel.attrib.get('Id')} -> {target} (resolved: {resolved})")
                if resolved.startswith("word/media/"):
                    referenced_media.add(resolved)

        # 3. Check for orphaned media files
        all_media = {n for n in names if n.startswith("word/media/")}
        orphaned = sorted(all_media - referenced_media)
        for om in orphaned:
            warnings.append(f"Orphaned media file not referenced by any .rels: {om}")

        # 4. Bookmark / REF cross-reference integrity in document.xml
        if "word/document.xml" in parsed_parts:
            doc = parsed_parts["word/document.xml"]
            bms = {b.attrib.get(f"{W}name", "") for b in doc.iter(f"{W}bookmarkStart")}
            for instr in doc.iter(f"{W}instrText"):
                txt = (instr.text or "").strip()
                m = re.match(r"^REF\s+(\S+)", txt)
                if m and m.group(1) not in bms:
                    errors.append(f"Broken REF field target bookmark missing: {m.group(1)}")
            # Check for Word's "Error! Reference source not found"
            full_doc_text = "".join(t.text or "" for t in doc.iter(f"{W}t"))
            if "Error! Reference source not found" in full_doc_text:
                errors.append("Document contains rendered Word error: 'Error! Reference source not found'")

        # 5. Forbidden source-project leakage check
        if forbid_regex:
            pat = re.compile(forbid_regex, re.IGNORECASE)
            for name, root in parsed_parts.items():
                if name.startswith("word/") or name.startswith("docProps/"):
                    if name.endswith(".rels"):
                        continue
                    text_blobs = [t.text or "" for t in root.iter() if t.text]
                    joined = " ".join(text_blobs)
                    for m in pat.finditer(joined):
                        start = max(0, m.start() - 30)
                        end = min(len(joined), m.end() + 30)
                        leaks.append({"part": name, "match": m.group(0), "context": joined[start:end].strip()})
            if leaks:
                errors.append(f"Source-project data leakage detected ({len(leaks)} matches for /{forbid_regex}/)")

    status = "PASS" if not errors else "FAIL"
    res = {
        "status": status,
        "file": str(docx_path),
        "errors": errors,
        "warnings": warnings,
        "leaks": leaks[:20],
    }
    if as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"[{status}] {docx_path.name} — errors={len(errors)}, warnings={len(warnings)}, leaks={len(leaks)}")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
        for lk in leaks[:10]:
            print(f"  LEAK ({lk['part']}): '{lk['match']}' in '...{lk['context']}...'")
    return res


# ---------------------------------------------------------------------------
# Subcommand: populate
# ---------------------------------------------------------------------------

def cmd_populate(template_path: Path, data_path: Path, output_path: Path) -> dict[str, Any]:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    # Support nested {"fields": {...}} or flat {...}
    fields: dict[str, str] = {}
    raw_fields = data.get("fields", data) if isinstance(data, dict) else {}
    for k, v in raw_fields.items():
        if isinstance(v, (str, int, float)):
            fields[k] = str(v)

    replacements = 0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template_path, "r") as zin, zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            raw = zin.read(item.filename)
            if re.match(r"word/(document|header\d+|footer\d+)\.xml$", item.filename):
                root, ns_map = parse_xml_preserving_ns(raw)
                replacements += replace_placeholders_in_xml_root(root, fields)
                raw = serialize_xml_preserving_ns(root, ns_map)
            elif item.filename == "docProps/core.xml":
                txt = raw.decode("utf-8", errors="replace")
                for k, v in fields.items():
                    tok = f"{{{{{k}}}}}"
                    if tok in txt:
                        replacements += txt.count(tok)
                        txt = txt.replace(tok, str(v))
                raw = txt.encode("utf-8")
            zout.writestr(item, raw)

    # Report any remaining placeholders
    remaining: set[str] = set()
    with zipfile.ZipFile(output_path, "r") as z:
        for name in z.namelist():
            if re.match(r"word/(document|header\d+|footer\d+)\.xml$", name):
                root = ET.fromstring(z.read(name))
                for p in root.iter(f"{W}p"):
                    txt = "".join(t.text or "" for t in p.iter(f"{W}t"))
                    for m in PLACEHOLDER_RE.findall(txt):
                        remaining.add(m.strip("{}"))

    summary = {
        "output": str(output_path),
        "replacements_applied": replacements,
        "remaining_placeholders_count": len(remaining),
        "remaining_placeholders": sorted(remaining),
    }
    print(f"[OK] Populated {output_path.name}: {replacements} replacements applied, {len(remaining)} placeholders remaining.")
    return summary


# ---------------------------------------------------------------------------
# Subcommand: render-study (Bridge from power_studies.py --json)
# ---------------------------------------------------------------------------

def cmd_render_study(
    template_path: Path,
    study_json_path: Path,
    output_path: Path,
    meta_path: Path | None = None,
) -> dict[str, Any]:
    study = json.loads(study_json_path.read_text(encoding="utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path else {}
    fields: dict[str, str] = {}
    if isinstance(meta.get("fields"), dict):
        fields.update({k: str(v) for k, v in meta["fields"].items() if isinstance(v, (str, int, float))})
    else:
        fields.update({k: str(v) for k, v in meta.items() if isinstance(v, (str, int, float))})

    bc = study.get("base_case", study)
    buses = bc.get("buses", [])
    branches = bc.get("branches", [])
    n1 = study.get("n_minus_1", [])

    # Map top-level bus voltage & loading metrics into template placeholders
    for idx, b in enumerate(buses[:3], start=1):
        v_nom = b.get("v_nom_kv", "")
        v_pu = b.get("v_pu", 1.0)
        v_kv = float(v_nom) * float(v_pu) if v_nom != "" else 0.0
        fields.setdefault(f"BUS{idx}", f"{b.get('bus_id', f'Bus-{idx}')} ({v_nom} kV)")
        fields.setdefault(f"V{idx}_C1", f"{v_kv:.3f} kV / {float(v_pu) * 100.0:.2f}%")
        fields.setdefault(f"V{idx}_NOTE", str(b.get("status", "PASS")))

    tx_branches = [br for br in branches if br.get("type", "").lower() in ("transformer", "tx", "xfmr")]
    for idx, tx in enumerate(tx_branches[:2], start=1):
        fields.setdefault(f"TX_{idx}_ID", str(tx.get("id", f"TX-{idx:02d}")))
        fields.setdefault(f"TX{idx}_C1", f"{float(tx.get('loading_pct', 0.0)):.2f}%")
        fields.setdefault(f"TX{idx}_NOTE", str(tx.get("status", "PASS")))

    if n1:
        worst_n1 = min(n1, key=lambda c: c.get("min_v_pu", 1.0))
        fields.setdefault("C1", "LF-01")
        fields.setdefault("CASE_01_DESC", "Kondisi Operasi Normal (N-0 Peak Load)")
        fields.setdefault("C2", "LF-02")
        fields.setdefault(
            "CASE_02_DESC",
            f"Kontingensi Terburuk N-1 (Outage {worst_n1.get('outage_branch', 'Branch')})",
        )
        fields.setdefault(
            "CONCLUSION_SUMMARY",
            f"Studi aliran daya N-0 konvergen ({'PASS' if bc.get('converged') else 'FAIL'}) dengan "
            f"total rugi daya aktif {bc.get('summary', {}).get('total_p_loss_mw', 0.0):.3f} MW. "
            f"Evaluasi kontingensi N-1 ({len(n1)} kasus) menunjukkan tegangan terendah "
            f"{worst_n1.get('min_v_pu', 0.0) * 100.0:.2f}% pada outage {worst_n1.get('outage_branch', 'TBC')}.",
        )

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump({"fields": fields}, tf, indent=2, ensure_ascii=False)
        tmp_json = Path(tf.name)
    try:
        return cmd_populate(template_path, tmp_json, output_path)
    finally:
        tmp_json.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Subcommand: update-fields (Microsoft Word COM on Windows)
# ---------------------------------------------------------------------------

def cmd_update_fields(docx_path: Path, pdf_out: Path | None = None) -> dict[str, Any]:
    docx_abs = str(docx_path.resolve())
    pdf_abs = str(pdf_out.resolve()) if pdf_out else ""
    if pdf_out:
        pdf_out.parent.mkdir(parents=True, exist_ok=True)

    ps_script = r"""
param([string]$DocPath, [string]$PdfPath)
$ErrorActionPreference = 'Stop'
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($DocPath, $false, $false)
    # Update all main story fields
    $doc.Fields.Update() | Out-Null
    # Update every TableOfContents and TableOfFigures explicitly
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    # Update headers and footers across all sections
    foreach ($sec in $doc.Sections) {
        foreach ($hdr in $sec.Headers) { if ($hdr.Exists) { $hdr.Range.Fields.Update() | Out-Null } }
        foreach ($ftr in $sec.Footers) { if ($ftr.Exists) { $ftr.Range.Fields.Update() | Out-Null } }
    }
    # Second pass so page numbers stabilize after TOC pagination changes
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    $doc.Fields.Update() | Out-Null
    $pages = $doc.ComputeStatistics(2)
    $doc.Save()
    if ($PdfPath -ne '') {
        # 17 = wdExportFormatPDF
        $doc.ExportAsFixedFormat($PdfPath, 17)
    }
    Write-Output "WORD_OK PAGES=$pages"
} finally {
    if ($doc -ne $null) { $doc.Close($false) | Out-Null }
    if ($word -ne $null) { $word.Quit() | Out-Null }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
"""
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8") as sf:
        sf.write(ps_script)
        script_path = Path(sf.name)

    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script_path), docx_abs, pdf_abs],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Word COM failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
        m = re.search(r"PAGES=(\d+)", proc.stdout)
        pages = int(m.group(1)) if m else -1
        print(f"[OK] Microsoft Word updated all fields ({pages} pages)" + (f" and exported PDF: {pdf_abs}" if pdf_abs else ""))
        return {"status": "PASS", "docx": docx_abs, "pages": pages, "pdf": pdf_abs or None}
    finally:
        script_path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Subcommand: templatize-loadflow
# ---------------------------------------------------------------------------

def _default_loadflow_fields_schema() -> dict[str, Any]:
    """Canonical placeholder schema for the Load Flow Study Report Template."""
    return {
        "_template_info": {
            "name": "Load Flow Study Report Template",
            "version": "1.0.0",
            "plugin": "lead-electrical-engineer / ee-docx-reports",
            "usage": "Fill the values under 'fields' and run: python docx_engine.py populate --template Load_Flow_Study_Report_Template.docx --data <this_file.json> --output <New_Report.docx>",
        },
        "fields": {
            # Cover & Document Control
            "REPORT_TITLE": "Load Flow Study Report",
            "CLIENT_NAME": "{{CLIENT_NAME}}",
            "CLIENT_ABBR": "{{CLIENT_ABBR}}",
            "SUBSTATION_NAME": "{{SUBSTATION_NAME}}",
            "PROJECT_CODE": "{{PROJECT_CODE}}",
            "DOC_NUMBER": "{{PROJECT_CODE}}-E-STU-0001",
            "TASK_ID": "{{PROJECT_CODE}}-STU-001",
            "AUTHOR": "Muhammad Alif Fatih Rahman, S.T., M.T.",
            "CHECKER": "{{CHECKER}}",
            "APPROVER": "{{APPROVER}}",
            "REPORT_YEAR": "2026",
            "DATE": "YYYY-MM-DD",
            "REV": "A",
            "REV_DESC": "Issued for Review (IFR)",
            # System Overview
            "VOLTAGE_LEVELS": "{{HV_KV}} kV / {{MV_KV}} kV / {{LV_KV}} kV",
            "HV_KV": "{{HV_KV}}",
            "MV_KV": "{{MV_KV}}",
            "LV_KV": "{{LV_KV}}",
            "PCC_BUS": "{{HV_KV}} kV",
            "LOCATION": "{{LOCATION}}",
            "STUDY_SOFTWARE": "ETAP / DIgSILENT PowerFactory",
            "SLD_DOC_NO": "{{SLD_DOC_NO}}",
            "SLD_DOC_TITLE": "Overall Single Line Diagram",
            "LOAD_DOC_NO": "{{LOAD_DOC_NO}}",
            "LOAD_DOC_TITLE": "Electrical Load List & Load Data Calculation",
            "AUX_DOC_NO": "{{AUX_DOC_NO}}",
            "AUX_DOC_TITLE": "Substation Auxiliaries Power Consumer List (AC & DC)",
            "GOVERNING_STD_FAMILY": "IEC / IEEE & Grid Code",
            # Client & International Standards
            "CLIENT_STD_1_CODE": "{{CLIENT_STD_1_CODE}}",
            "CLIENT_STD_1_DESC": "{{CLIENT_STD_1_DESC}}",
            "CLIENT_STD_2_CODE": "{{CLIENT_STD_2_CODE}}",
            "CLIENT_STD_2_DESC": "{{CLIENT_STD_2_DESC}}",
            "CLIENT_STD_3_CODE": "{{CLIENT_STD_3_CODE}}",
            "CLIENT_STD_3_DESC": "{{CLIENT_STD_3_DESC}}",
            # Modelling Inputs
            "EXCLUDED_COMPONENTS": "Capacitor Coupling Device (CCPD), Fuse Cut-Out, Lightning Arrester (LA), dan mekanisme interlock pada NGR",
            "GRID_ID": "{{GRID_ID}}",
            "GRID_CONFIG": "Swing",
            "GRID_KV": "{{GRID_KV}}",
            "GRID_MVASC": "{{GRID_MVASC}}",
            "GRID_XR": "{{GRID_XR}}",
            "GRID_KASC": "{{GRID_KASC}}",
            "TX_1_ID": "{{TX_1_ID}}",
            "TX_2_ID": "{{TX_2_ID}}",
            "TX_1_CONN": "3 Phase",
            "TX_2_CONN": "3 Phase",
            "TX_1_VPRI": "{{TX_1_VPRI}}",
            "TX_2_VPRI": "{{TX_2_VPRI}}",
            "TX_1_VSEC": "{{TX_1_VSEC}}",
            "TX_2_VSEC": "{{TX_2_VSEC}}",
            "TX_1_CLASS": "ONAN / ONAF",
            "TX_2_CLASS": "ONAN",
            "TX_1_MVA_BASE": "{{TX_1_MVA_BASE}}",
            "TX_2_MVA_BASE": "{{TX_2_MVA_BASE}}",
            "TX_1_MVA_MAX": "{{TX_1_MVA_MAX}}",
            "TX_2_MVA_MAX": "{{TX_2_MVA_MAX}}",
            "TX_1_Z": "{{TX_1_Z}}",
            "TX_2_Z": "{{TX_2_Z}}",
            "TX_1_XR": "{{TX_1_XR}}",
            "TX_2_XR": "{{TX_2_XR}}",
            "TX_1_TAP_TYPE": "OLTC / DETC",
            "TX_2_TAP_TYPE": "DETC",
            "TX_1_TAP": "0%",
            "TX_2_TAP": "0%",
            "TX_1_GND_PRI": "Delta / Solidly Earthed",
            "TX_2_GND_PRI": "Delta / Solidly Earthed",
            "TX_1_GND_SEC": "Wye - Resistor / Solid",
            "TX_2_GND_SEC": "Solidly Earthed (TN-S)",
            "TX_1_R_OHM": "{{TX_1_R_OHM}}",
            "TX_2_R_OHM": "-",
            "NGR_RESISTANCE_OHM": "{{NGR_RESISTANCE_OHM}}",
            "NGR_SHORT_TIME_A": "{{NGR_SHORT_TIME_A}}",
            "NGR_SHORT_TIME_S": "{{NGR_SHORT_TIME_S}}",
            "NGR_CONT_A": "{{NGR_CONT_A}}",
            # Study Cases & Criteria
            "C1": "LF-01",
            "CASE_01_DESC": "{{CASE_01_DESC — misal: Kondisi Operasi Normal (N-0 Peak Load)}}",
            "C2": "LF-02",
            "CASE_02_DESC": "{{CASE_02_DESC — misal: Kondisi Kontingensi N-1 / Operasi Alternatif}}",
            "CRIT_V": "±5% (N-0)",
            "CRIT_PF": "> 85%",
            "CRIT_TX": "< 80%",
            "CRIT_EQ": "< 80%",
            # Results placeholders
            "BUS1": "{{HV_KV}} kV",
            "BUS2": "{{MV_KV}} kV",
            "BUS3": "{{LV_KV}} kV",
            "V1_C1": "{{V1_C1}}",
            "V1_C2": "{{V1_C2}}",
            "V1_NOTE": "{{PASS / FAIL}}",
            "V2_C1": "{{V2_C1}}",
            "V2_C2": "{{V2_C2}}",
            "V2_NOTE": "{{PASS / FAIL}}",
            "V3_C1": "{{V3_C1}}",
            "V3_C2": "{{V3_C2}}",
            "V3_NOTE": "{{PASS / FAIL}}",
            "PF_C1": "{{PF_C1}}",
            "PF_C2": "{{PF_C2}}",
            "PF_NOTE": "{{PASS / FAIL}}",
            "TX1_C1": "{{TX1_C1}}",
            "TX1_C2": "{{TX1_C2}}",
            "TX1_NOTE": "{{PASS / FAIL}}",
            "CONCLUSION_SUMMARY": "{{Ringkasan eksekutif hasil studi aliran daya dan status kepatuhan terhadap kriteria desain.}}",
        },
    }


def cmd_templatize_loadflow(input_path: Path, output_path: Path, fields_out: Path | None = None) -> dict[str, Any]:
    """Transform a previous Load Flow Study Report (.docx) matching the user's blue-wave template
    into a clean, zero-leakage reusable Load Flow Study Report .docx template."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    removed_media = {
        "word/media/image2.png",
        "word/media/image3.svg",
        "word/media/image4.png",
        "word/media/image5.png",
        "word/media/image6.svg",
        "word/media/image7.png",
        "word/media/image8.svg",
    }
    removed_rids = {"rId9", "rId10", "rId11", "rId12", "rId13", "rId14", "rId15"}

    with zipfile.ZipFile(input_path, "r") as zin:
        doc_root, doc_ns = parse_xml_preserving_ns(zin.read("word/document.xml"))
        hdr_root, hdr_ns = parse_xml_preserving_ns(zin.read("word/header1.xml"))
        styles_root, styles_ns = parse_xml_preserving_ns(zin.read("word/styles.xml"))
        rels_root, rels_ns = parse_xml_preserving_ns(zin.read("word/_rels/document.xml.rels"))
        settings_root, settings_ns = parse_xml_preserving_ns(zin.read("word/settings.xml"))
        core_root, core_ns = parse_xml_preserving_ns(zin.read("docProps/core.xml"))
        custom_root, custom_ns = parse_xml_preserving_ns(zin.read("docProps/custom.xml"))

        # Prevent orphaned headings & add breathing room above captions
        ensure_heading_keep_next(styles_root)

        # -------------------------------------------------------------------
        # 1. Clean Header (keep Header-Title style & brand color, parameterize year)
        # -------------------------------------------------------------------
        hdr_ps = hdr_root.findall(f"{W}p")
        if len(hdr_ps) >= 1:
            set_paragraph_text_simple(hdr_ps[0], "{{REPORT_TITLE}}")
        if len(hdr_ps) >= 2:
            set_paragraph_text_simple(hdr_ps[1], "{{REPORT_YEAR}}")

        # -------------------------------------------------------------------
        # 2. Clean Relationships (drop removed project figures rId9..rId15)
        # -------------------------------------------------------------------
        for rel in list(rels_root.findall(f"{{{REL_NS}}}Relationship")):
            if rel.attrib.get("Id") in removed_rids:
                rels_root.remove(rel)

        # -------------------------------------------------------------------
        # 3. Enable auto updateFields on open in word/settings.xml
        # -------------------------------------------------------------------
        if settings_root.find(f"{W}updateFields") is None:
            settings_root.append(_w("updateFields", {"val": "true"}))

        # -------------------------------------------------------------------
        # 4. Clean Core & Custom Metadata (strip GrammarlyDocumentId, set template metadata)
        # -------------------------------------------------------------------
        dc_title = core_root.find("{http://purl.org/dc/elements/1.1/}title")
        if dc_title is not None:
            dc_title.text = "Load Flow Study Report Template"
        dc_creator = core_root.find("{http://purl.org/dc/elements/1.1/}creator")
        if dc_creator is not None:
            dc_creator.text = "{{AUTHOR}}"
        cp_last = core_root.find("{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy")
        if cp_last is not None:
            cp_last.text = "Ir. Lead EE (lead-electrical-engineer)"
        for prop in list(custom_root):
            if prop.attrib.get("name") == "GrammarlyDocumentId":
                custom_root.remove(prop)

        # -------------------------------------------------------------------
        # 5. Transform word/document.xml body cleanly (preserving styles, cover art,
        #    section breaks, dynamic TOC/TOF/TOT/SEQ/REF fields & bookmarks!)
        # -------------------------------------------------------------------
        body = doc_root.find(f"{W}body")
        elems = list(body)  # Snapshot original indices [0..262]

        # Fix broken duplicate 4.3 numbering override on elems[106] (HVCB Heading2)
        ppr_106 = elems[106].find(f"{W}pPr")
        if ppr_106 is not None:
            for tag in ("numPr", "ind"):
                el = ppr_106.find(f"{W}{tag}")
                if el is not None:
                    ppr_106.remove(el)

        # Normalize all Heading1 / Heading2 paragraphs: strip accidental italic overrides
        for el in elems:
            if el.tag == f"{W}p":
                ppr = el.find(f"{W}pPr")
                ps = ppr.find(f"{W}pStyle") if ppr is not None else None
                sid = ps.attrib.get(f"{W}val", "") if ps is not None else ""
                if sid in ("Heading1", "Heading2"):
                    for itag in ("i", "iCs"):
                        for iel in list(el.iter(f"{W}{itag}")):
                            pass
                    # Strip italic from pPr/rPr and every run's rPr
                    if ppr is not None:
                        prpr = ppr.find(f"{W}rPr")
                        if prpr is not None:
                            for itag in ("i", "iCs"):
                                x = prpr.find(f"{W}{itag}")
                                if x is not None:
                                    prpr.remove(x)
                    for r in el.findall(f"{W}r"):
                        rrpr = r.find(f"{W}rPr")
                        if rrpr is not None:
                            for itag in ("i", "iCs"):
                                x = rrpr.find(f"{W}{itag}")
                                if x is not None:
                                    rrpr.remove(x)

        # --- Cover Page (preserve [001] anchored wave image1.png!) ---
        set_paragraph_text_simple(elems[1], "{{REPORT_TITLE}}", preserve_drawings=True)
        set_paragraph_text_simple(elems[2], "{{CLIENT_NAME}} – {{SUBSTATION_NAME}}")
        set_paragraph_text_simple(elems[22], "{{AUTHOR}}")
        set_paragraph_text_simple(elems[23], "{{REPORT_YEAR}}")

        # --- Section 1: Introduction ---
        set_paragraph_text_simple(
            elems[57],
            "Dokumen ini bertujuan untuk memberikan penjelasan mengenai Load Flow Study atau Studi Aliran Daya untuk {{SUBSTATION_NAME}} yang dioperasikan oleh {{CLIENT_NAME}}. Studi ini berfokus kepada analisis performa sistem kelistrikan {{SUBSTATION_NAME}} pada level tegangan {{VOLTAGE_LEVELS}} yang berlokasi di {{LOCATION}}.",
        )
        set_paragraph_text_simple(
            elems[58],
            "Tujuan utama dari studi aliran daya ini adalah untuk menghitung dan menganalisis berbagai parameter kelistrikan esensial pada kondisi operasi normal (N-0) maupun kontingensi (N-1). Hasil analisis menjelaskan kondisi sistem secara detail melalui parameter-parameter berikut.",
        )
        set_paragraph_text_simple(elems[59], "Aliran daya aktif (MW) dan daya reaktif (MVAR) pada seluruh cabang jaringan.")
        set_paragraph_text_simple(elems[60], "Profil tegangan pada masing-masing bus serta persentase jatuh tegangan (voltage drop).")
        set_paragraph_text_simple(elems[61], "Rugi-rugi daya aktif dan reaktif (power losses) pada sistem.")
        set_paragraph_text_simple(
            elems[62],
            "Pembebanan (loading) pada peralatan utama sistem, meliputi Power Transformer, Voltage Regulator / OLTC, Circuit Breaker ({{HV_KV}} kV & {{MV_KV}} kV), Switchgear / Busbar, Kabel / Penghantar, dan Neutral Grounding Resistor (NGR).",
        )
        set_paragraph_text_simple(
            elems[63],
            "Pengaruh pengaturan tap Transformer (OLTC/DETC) dan Voltage Regulator (VR) atau kompensasi daya reaktif terhadap performa tegangan sistem.",
        )
        set_paragraph_text_simple(
            elems[64],
            "Hasil studi ini digunakan untuk memverifikasi keandalan dan integritas operasional sistem, memastikan profil tegangan berada dalam batas yang diizinkan, serta memastikan seluruh peralatan beroperasi sesuai batas kapasitas desain.",
        )

        # --- Section 2: Reference ---
        set_paragraph_text_simple(
            elems[66],
            "Studi Load Flow pada sistem kelistrikan {{SUBSTATION_NAME}} mengacu pada dokumen proyek, standar teknikal {{CLIENT_NAME}}, serta kode dan standar internasional ({{GOVERNING_STD_FAMILY}}) untuk menjamin kesesuaian desain.",
        )

        # 2.1 Project Documents
        set_paragraph_runs(
            elems[68],
            [
                make_run("Studi Load Flow pada sistem kelistrikan {{SUBSTATION_NAME}} mengacu pada dokumen proyek terkait agar pemodelan jaringan sesuai dengan desain terkini. "),
                *make_ref_field_runs("_Ref214727362", "Tabel 1"),
                make_run(". berikut adalah daftar referensi dokumen proyek yang digunakan pada studi ini."),
            ],
        )
        replace_caption_tail(elems[69], "Daftar Referensi Dokumen Proyek")
        tbl_proj = elems[70]
        rows_proj = _trim_table_rows(tbl_proj, 3)
        _set_row_cells(rows_proj[1], ["1", "{{SLD_DOC_NO}}", "{{SLD_DOC_TITLE}}"])
        _set_row_cells(rows_proj[2], ["2", "{{LOAD_DOC_NO}}", "{{LOAD_DOC_TITLE}}"])
        r3_proj = _clone_and_append_row(tbl_proj, rows_proj[2])
        _set_row_cells(r3_proj, ["3", "{{AUX_DOC_NO}}", "{{AUX_DOC_TITLE}}"])

        # 2.2 Client / Utility Technical Standard (was PHR Technical Standard)
        set_paragraph_text_simple(elems[72], "Client / Utility Technical Standard")
        set_paragraph_runs(
            elems[73],
            [
                make_run("Selain dokumen proyek, studi Load Flow pada {{SUBSTATION_NAME}} juga mengacu pada standar teknikal {{CLIENT_NAME}} dan/atau aturan jaringan (Grid Code) setempat. "),
                *make_ref_field_runs("_Ref214727374", "Tabel 2"),
                make_run(". berikut adalah daftar referensi standar teknikal klien / utilitas yang digunakan pada studi ini."),
            ],
        )
        replace_caption_tail(elems[74], "Daftar Referensi Standar Teknikal Klien / Utilitas")
        tbl_cstd = elems[75]
        rows_cstd = _trim_table_rows(tbl_cstd, 4)
        _set_row_cells(rows_cstd[1], ["1", "{{CLIENT_STD_1_CODE}}", "{{CLIENT_STD_1_DESC}}"])
        _set_row_cells(rows_cstd[2], ["2", "{{CLIENT_STD_2_CODE}}", "{{CLIENT_STD_2_DESC}}"])
        _set_row_cells(rows_cstd[3], ["3", "{{CLIENT_STD_3_CODE}}", "{{CLIENT_STD_3_DESC}}"])

        # 2.3 International Code and Standard (7 rows -> fits cleanly on one page!)
        set_paragraph_runs(
            elems[78],
            [
                make_run("Referensi berikutnya yang digunakan pada studi Load Flow {{SUBSTATION_NAME}} adalah standar internasional yang berlaku ({{GOVERNING_STD_FAMILY}}). "),
                *make_ref_field_runs("_Ref214727383", "Tabel 3"),
                make_run(". berikut adalah daftar standar internasional yang diacu pada studi ini (sesuaikan baris IEC / IEEE sesuai basis desain proyek)."),
            ],
        )
        replace_caption_tail(elems[79], "Daftar Standar Internasional")
        tbl_istd = elems[80]
        std_rows_data = [
            ["1", "IEC 60038", "IEC Standard Voltages"],
            ["2", "IEC 60076 Series", "Power Transformers – General, Temperature Rise & Loading Guide (IEC 60076-7)"],
            ["3", "IEC 61936-1", "Power Installations Exceeding 1 kV AC – Common Rules"],
            ["4", "IEC 62271 Series", "High-Voltage Switchgear and Controlgear (CB, Disconnector, GIS)"],
            ["5", "IEEE Std 399 / 141", "Industrial & Commercial Power Systems Analysis (Brown / Red Book)"],
            ["6", "IEEE C57.12 / C57.95", "Liquid-Immersed Power Transformers & Step-Voltage Regulators (ANSI/IEEE)"],
            ["7", "{{ADD_STD_CODE}}", "{{ADD_STD_DESC}}"],
        ]
        rows_istd = _trim_table_rows(tbl_istd, len(std_rows_data) + 1)
        for i_r, rdata in enumerate(std_rows_data, start=1):
            _set_row_cells(rows_istd[i_r], rdata)

        # --- Section 3: Abbreviations ---
        set_paragraph_runs(
            elems[83],
            [
                *make_ref_field_runs("_Ref214727393", "Tabel 4"),
                make_run(". berikut adalah daftar singkatan beserta deskripsinya yang digunakan di dalam dokumen ini."),
            ],
        )
        replace_caption_tail(elems[84], "Daftar Singkatan dan Deskripsi pada Dokumen")
        abbr_rows = [
            ("AC", "Alternating Current"),
            ("ANSI", "American National Standards Institute"),
            ("BIL", "Basic Insulation Level"),
            ("BS", "Bypass Switch"),
            ("CB", "Circuit Breaker"),
            ("DC", "Direct Current"),
            ("DETC", "De-Energized Tap Changer (Off-Load Tap Changer)"),
            ("DS", "Disconnecting Switch"),
            ("FLA", "Full Load Ampere"),
            ("GCB", "Gas Circuit Breaker"),
            ("HV", "High Voltage"),
            ("IEC", "International Electrotechnical Commission"),
            ("IEEE", "Institute of Electrical and Electronics Engineers"),
            ("IS", "Isolating Switch"),
            ("kV", "Kilovolt"),
            ("kVA", "Kilovolt-Ampere"),
            ("kVAR", "Kilovolt-Ampere Reactive (Reactive Power)"),
            ("kW", "Kilowatt (Active Power)"),
            ("LA", "Lightning Arrester"),
            ("LBS", "Load Break Switch"),
            ("LF", "Load Flow"),
            ("LV", "Low Voltage"),
            ("MV", "Medium Voltage"),
            ("MVA", "Megavolt-Ampere"),
            ("MVAR", "Megavolt-Ampere Reactive"),
            ("MW", "Megawatt (Active Power)"),
            ("NGR / NER", "Neutral Grounding Resistor / Neutral Earthing Resistor"),
            ("OLTC", "On-Load Tap Changer"),
            ("P", "Active Power (Real Power)"),
            ("PCC", "Point of Common Coupling"),
            ("PF", "Power Factor"),
            ("Q", "Reactive Power"),
            ("S", "Apparent Power"),
            ("SC", "Short Circuit"),
            ("SLD", "Single Line Diagram"),
            ("VCB", "Vacuum Circuit Breaker"),
            ("VR", "Voltage Regulator"),
            ("{{CLIENT_ABBR}}", "{{CLIENT_NAME}}"),
        ]
        tbl_abbr = elems[85]
        cur_rows = tbl_abbr.findall(f"{W}tr")
        tpl_row = cur_rows[1]
        while len(cur_rows) < len(abbr_rows) + 1:
            _clone_and_append_row(tbl_abbr, tpl_row)
            cur_rows = tbl_abbr.findall(f"{W}tr")
        cur_rows = _trim_table_rows(tbl_abbr, len(abbr_rows) + 1)
        for idx_a, (ab, dfn) in enumerate(abbr_rows, start=1):
            _set_row_cells(cur_rows[idx_a], [str(idx_a), ab, dfn])

        # --- Section 4: Electrical System Modelling ---
        set_paragraph_text_simple(
            elems[88],
            "Pemodelan sistem jaringan listrik dilakukan dengan menggunakan perangkat lunak {{STUDY_SOFTWARE}} berdasarkan dokumen proyek \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". Terdapat beberapa komponen sistem yang tidak dimodelkan secara langsung pada simulasi aliran daya, antara lain {{EXCLUDED_COMPONENTS}}, karena komponen-komponen tersebut tidak memengaruhi hasil perhitungan steady-state Load Flow.",
        )
        set_paragraph_runs(
            elems[89],
            [
                make_run("Single Line Diagram (SLD) dari {{SUBSTATION_NAME}} pada model simulasi dapat dilihat pada "),
                *make_ref_field_runs("_RefFig01", "Gambar 1"),
                make_run(". berikut."),
            ],
        )
        replace_caption_tail(
            elems[92],
            "Single Line Diagram dari {{SUBSTATION_NAME}} pada Perangkat Lunak {{STUDY_SOFTWARE}}",
            ensure_ref_bookmark="_RefFig01",
            next_bm_id=901,
        )

        # 4.1 Power Grid
        set_paragraph_runs(
            elems[95],
            [
                make_run("Jaringan listrik {{SUBSTATION_NAME}} disuplai oleh sumber daya (Power Grid) sesuai konfigurasi operasi studi. Parameter pemodelan Power Grid yang digunakan pada simulasi disajikan pada "),
                *make_ref_field_runs("_Ref214727404", "Tabel 5"),
                make_run(". berikut."),
            ],
        )
        replace_caption_tail(elems[96], "Data Power Grid")
        tbl_grid = elems[97].findall(f"{W}tr")
        _set_row_cells(tbl_grid[2], ["1", "ID", "{{GRID_ID}}"])
        _set_row_cells(tbl_grid[3], ["2", "Configuration", "{{GRID_CONFIG}}"])
        _set_row_cells(tbl_grid[5], ["3", "Rated kV", "{{GRID_KV}}"])
        _set_row_cells(tbl_grid[8], ["4", "3-Phase MVAsc", "{{GRID_MVASC}}"])
        _set_row_cells(tbl_grid[9], ["5", "3-Phase X/R", "{{GRID_XR}}"])
        _set_row_cells(tbl_grid[10], ["6", "3-Phase kAsc", "{{GRID_KASC}}"])

        # 4.2 Transformer (unmerge row 17 so TX_1 & TX_2 each have their own Tap Type cell)
        set_paragraph_runs(
            elems[100],
            [
                make_run("Transformer pada jaringan listrik {{SUBSTATION_NAME}} dimodelkan menggunakan spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\" dan datasheet pabrikan. "),
                *make_ref_field_runs("_Ref214727412", "Tabel 6"),
                make_run(". berikut menyajikan ringkasan parameter transformer pada model simulasi."),
            ],
        )
        set_paragraph_text_simple(
            elems[101],
            "Catatan verifikasi data transformer: {{TX_DATA_NOTE — cantumkan status konfirmasi datasheet pabrikan atau asumsi perhitungan (ASSUMPTION A-xx / TBC) apabila data vendor belum tersedia}}.",
        )
        set_paragraph_text_simple(
            elems[102],
            "Asumsi tambahan (jika berlaku): No-Load Losses: {{TX_P0_W}} W | No-Load Current: {{TX_I0_PCT}}% | Short-Circuit Impedance: {{TX_UK_PCT}}% | X/R Ratio: {{TX_XR_RATIO}}.",
        )
        replace_caption_tail(elems[103], "Data Transformer")
        tbl_tx_el = elems[104]
        tbl_tx = tbl_tx_el.findall(f"{W}tr")
        # Replace merged row 17 with clean 4-cell copy of row 18
        new_r17 = copy.deepcopy(tbl_tx[18])
        _strip_w14_ids(new_r17)
        r17_idx = list(tbl_tx_el).index(tbl_tx[17])
        tbl_tx_el.remove(tbl_tx[17])
        tbl_tx_el.insert(r17_idx, new_r17)
        tbl_tx = tbl_tx_el.findall(f"{W}tr")
        _set_row_cells(tbl_tx[2], ["1", "ID", "{{TX_1_ID}}", "{{TX_2_ID}}"])
        _set_row_cells(tbl_tx[3], ["2", "Connection", "{{TX_1_CONN}}", "{{TX_2_CONN}}"])
        _set_row_cells(tbl_tx[6], ["3", "Prim. (kV)", "{{TX_1_VPRI}}", "{{TX_2_VPRI}}"])
        _set_row_cells(tbl_tx[7], ["4", "Sec. (kV)", "{{TX_1_VSEC}}", "{{TX_2_VSEC}}"])
        _set_row_cells(tbl_tx[9], ["5", "Cooling Class", "{{TX_1_CLASS}}", "{{TX_2_CLASS}}"])
        _set_row_cells(tbl_tx[11], ["6", "Rated Power (Base)", "{{TX_1_MVA_BASE}}", "{{TX_2_MVA_BASE}}"])
        _set_row_cells(tbl_tx[12], ["7", "Rated Power (Max)", "{{TX_1_MVA_MAX}}", "{{TX_2_MVA_MAX}}"])
        _set_row_cells(tbl_tx[14], ["8", "%Z", "{{TX_1_Z}}", "{{TX_2_Z}}"])
        _set_row_cells(tbl_tx[15], ["9", "X/R", "{{TX_1_XR}}", "{{TX_2_XR}}"])
        _set_row_cells(tbl_tx[17], ["10", "Tap Type (OLTC / DETC)", "{{TX_1_TAP_TYPE}}", "{{TX_2_TAP_TYPE}}"])
        _set_row_cells(tbl_tx[18], ["11", "Operating Tap (%)", "{{TX_1_TAP}}", "{{TX_2_TAP}}"])
        _set_row_cells(tbl_tx[20], ["12", "Primary", "{{TX_1_GND_PRI}}", "{{TX_2_GND_PRI}}"])
        _set_row_cells(tbl_tx[21], ["13", "Secondary", "{{TX_1_GND_SEC}}", "{{TX_2_GND_SEC}}"])
        _set_row_cells(tbl_tx[22], ["14", "Resistance (Ohm)", "{{TX_1_R_OHM}}", "{{TX_2_R_OHM}}"])

        # 4.3 HVCB
        set_paragraph_runs(
            elems[107],
            [
                make_run("High-Voltage Circuit Breaker (HVCB) pada {{SUBSTATION_NAME}} dimodelkan sesuai spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727419", "Tabel 7"),
                make_run(". berikut menyajikan ringkasan spesifikasi HVCB yang digunakan pada model simulasi."),
            ],
        )
        replace_caption_tail(elems[108], "Data High Voltage Circuit Breaker (HVCB)")
        tbl_cb = elems[109].findall(f"{W}tr")
        _set_row_cells(tbl_cb[2], ["1", "ID", "{{CB_1_ID}}", "{{CB_2_ID}}", "{{CB_3_ID}}", "{{CB_4_ID}}"])
        _set_row_cells(tbl_cb[4], ["2", "Standard", "{{STD}}", "{{STD}}", "{{STD}}", "{{STD}}"])
        _set_row_cells(tbl_cb[5], ["3", "Nominal kV (kV)", "{{CB_1_KV}}", "{{CB_2_KV}}", "{{CB_3_KV}}", "{{CB_4_KV}}"])
        _set_row_cells(tbl_cb[6], ["4", "Cont. Amp (A)", "{{CB_1_AMP}}", "{{CB_2_AMP}}", "{{CB_3_AMP}}", "{{CB_4_AMP}}"])
        _set_row_cells(tbl_cb[7], ["5", "Rated Interrupting (kA)", "{{CB_1_KA}}", "{{CB_2_KA}}", "{{CB_3_KA}}", "{{CB_4_KA}}"])

        # 4.4 Isolating Switch (trim duplicated 2nd block -> clean 8-row template)
        set_paragraph_runs(
            elems[113],
            [
                make_run("Isolating Switch (IS) pada {{SUBSTATION_NAME}} dimodelkan menggunakan spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727428", "Tabel 8"),
                make_run(". berikut menyajikan ringkasan spesifikasi IS yang digunakan pada model simulasi."),
            ],
        )
        replace_caption_tail(elems[114], "Data Isolating Switch (IS)")
        tbl_is = _trim_table_rows(elems[115], 8)
        _set_row_cells(tbl_is[2], ["1", "ID", "{{IS_1_ID}}", "{{IS_2_ID}}", "{{IS_3_ID}}", "{{IS_4_ID}}"])
        _set_row_cells(tbl_is[4], ["2", "Standard", "{{STD}}", "{{STD}}", "{{STD}}", "{{STD}}"])
        _set_row_cells(tbl_is[5], ["3", "Max. kV (kV)", "{{IS_1_KV}}", "{{IS_2_KV}}", "{{IS_3_KV}}", "{{IS_4_KV}}"])
        _set_row_cells(tbl_is[6], ["4", "Cont. Amp (A)", "{{IS_1_AMP}}", "{{IS_2_AMP}}", "{{IS_3_AMP}}", "{{IS_4_AMP}}"])
        _set_row_cells(tbl_is[7], ["5", "Short-Time / Rated (kA)", "{{IS_1_KA}}", "{{IS_2_KA}}", "{{IS_3_KA}}", "{{IS_4_KA}}"])

        # 4.5 Bypass Switch
        set_paragraph_runs(
            elems[118],
            [
                make_run("Bypass Switch (BS) pada {{SUBSTATION_NAME}} dimodelkan menggunakan spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727438", "Tabel 9"),
                make_run(". berikut menyajikan ringkasan spesifikasi BS pada model simulasi (hapus sub-bab ini apabila tidak terdapat BS pada sistem)."),
            ],
        )
        replace_caption_tail(elems[119], "Data Bypass Switch (BS)")
        tbl_bs = elems[120].findall(f"{W}tr")
        _set_row_cells(tbl_bs[2], ["1", "ID", "{{BS_1_ID}}", "{{BS_2_ID}}"])
        _set_row_cells(tbl_bs[4], ["2", "Standard", "{{STD}}", "{{STD}}"])
        _set_row_cells(tbl_bs[5], ["3", "Max. kV (kV)", "{{BS_1_KV}}", "{{BS_2_KV}}"])
        _set_row_cells(tbl_bs[6], ["4", "Cont. Amp (A)", "{{BS_1_AMP}}", "{{BS_2_AMP}}"])
        _set_row_cells(tbl_bs[7], ["5", "Short-Time / Rated (kA)", "{{BS_1_KA}}", "{{BS_2_KA}}"])

        # 4.6 Disconnect Switch
        set_paragraph_runs(
            elems[123],
            [
                make_run("Disconnect Switch (DS) pada {{SUBSTATION_NAME}} dimodelkan menggunakan spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727447", "Tabel 10"),
                make_run(". berikut menyajikan ringkasan spesifikasi DS pada model simulasi."),
            ],
        )
        replace_caption_tail(elems[124], "Data Disconnect Switch (DS)")
        tbl_ds = elems[125].findall(f"{W}tr")
        _set_row_cells(tbl_ds[2], ["1", "ID", "{{DS_1_ID}}", "{{DS_2_ID}}", "{{DS_3_ID}}", "{{DS_4_ID}}"])
        _set_row_cells(tbl_ds[4], ["2", "Standard", "{{STD}}", "{{STD}}", "{{STD}}", "{{STD}}"])
        _set_row_cells(tbl_ds[5], ["3", "Max. kV (kV)", "{{DS_1_KV}}", "{{DS_2_KV}}", "{{DS_3_KV}}", "{{DS_4_KV}}"])
        _set_row_cells(tbl_ds[6], ["4", "Cont. Amp (A)", "{{DS_1_AMP}}", "{{DS_2_AMP}}", "{{DS_3_AMP}}", "{{DS_4_AMP}}"])
        _set_row_cells(tbl_ds[7], ["5", "Short-Time / Rated (kA)", "{{DS_1_KA}}", "{{DS_2_KA}}", "{{DS_3_KA}}", "{{DS_4_KA}}"])

        # 4.7 Load Breaker Switch
        set_paragraph_runs(
            elems[128],
            [
                make_run("Load Break Switch (LBS) pada {{SUBSTATION_NAME}} dimodelkan menggunakan spesifikasi pada dokumen \"{{SLD_DOC_NO}} – {{SLD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727536", "Tabel 11"),
                make_run(". berikut menyajikan ringkasan spesifikasi LBS pada model simulasi."),
            ],
        )
        replace_caption_tail(elems[129], "Data Load Break Switch (LBS)")
        tbl_lbs = elems[130].findall(f"{W}tr")
        _set_row_cells(tbl_lbs[2], ["1", "ID", "{{LBS_1_ID}}", "{{LBS_2_ID}}"])
        _set_row_cells(tbl_lbs[4], ["2", "Standard", "{{STD}}", "{{STD}}"])
        _set_row_cells(tbl_lbs[5], ["3", "Max. kV (kV)", "{{LBS_1_KV}}", "{{LBS_2_KV}}"])
        _set_row_cells(tbl_lbs[6], ["4", "Cont. Amp (A)", "{{LBS_1_AMP}}", "{{LBS_2_AMP}}"])
        _set_row_cells(tbl_lbs[7], ["5", "Short-Time / Rated (kA)", "{{LBS_1_KA}}", "{{LBS_2_KA}}"])

        # 4.8 Voltage Regulator
        set_paragraph_runs(
            elems[133],
            [
                make_run("Voltage Regulator (VR) atau pengatur tegangan otomatis (jika terpasang pada sistem {{SUBSTATION_NAME}}) dimodelkan sesuai spesifikasi dokumen proyek. "),
                *make_ref_field_runs("_Ref214727546", "Tabel 12"),
                make_run(". berikut menyajikan ringkasan parameter VR pada model simulasi (hapus atau tandai N/A jika sistem hanya menggunakan OLTC Transformer)."),
            ],
        )
        replace_caption_tail(elems[134], "Data Voltage Regulator")
        tbl_vr = elems[135].findall(f"{W}tr")
        _set_row_cells(tbl_vr[2], ["1", "ID", "{{VR_ID}}"])
        _set_row_cells(tbl_vr[4], ["2", "Rating (MVA)", "{{VR_MVA}}"])
        _set_row_cells(tbl_vr[5], ["3", "Rated kV (kV)", "{{VR_KV}}"])
        _set_row_cells(tbl_vr[7], ["4", "Include Impedance in Calculation", "{{VR_INC_IMP}}"])
        _set_row_cells(tbl_vr[9], ["", "%Z", "{{VR_Z_PCT}}"])
        _set_row_cells(tbl_vr[10], ["", "X/R", "{{VR_XR}}"])
        _set_row_cells(tbl_vr[13], ["5", "VR1 (Operating %Tap)", "{{VR_TAP_1}}"])
        _set_row_cells(tbl_vr[14], ["6", "VR2 (Operating %Tap)", "{{VR_TAP_2}}"])
        _set_row_cells(tbl_vr[15], ["7", "VR3 (Operating %Tap)", "{{VR_TAP_3}}"])
        _set_row_cells(tbl_vr[17], ["8", "Control Mode", "{{VR_CTRL_MODE}}"])
        _set_row_cells(tbl_vr[19], ["9", "Controlled Bus", "{{VR_CTRL_BUS}}"])
        _set_row_cells(tbl_vr[21], ["10", "Band Centre (%)", "{{VR_BAND_CENTER}}"])
        _set_row_cells(tbl_vr[22], ["11", "Upper Band (%)", "{{VR_BAND_UPPER}}"])
        _set_row_cells(tbl_vr[23], ["12", "Lower Band (%)", "{{VR_BAND_LOWER}}"])

        # 4.9 Load List
        set_paragraph_runs(
            elems[138],
            [
                make_run("Data beban (Load) pada studi Load Flow mengacu pada dokumen \"{{LOAD_DOC_NO}} – {{LOAD_DOC_TITLE}}\". "),
                *make_ref_field_runs("_Ref214727569", "Tabel 13"),
                make_run(". berikut menyajikan ringkasan beban utama yang dimodelkan pada simulasi."),
            ],
        )
        replace_caption_tail(elems[139], "Data Load")
        tbl_ld = elems[140].findall(f"{W}tr")
        _set_row_cells(tbl_ld[2], ["1", "ID", "{{LOAD_1_ID}}", "{{LOAD_2_ID}}"])
        _set_row_cells(tbl_ld[4], ["2", "Rated kV (kV)", "{{LOAD_1_KV}}", "{{LOAD_2_KV}}"])
        _set_row_cells(tbl_ld[5], ["3", "Bus / Feeder", "{{LOAD_1_BUS}}", "{{LOAD_2_BUS}}"])
        _set_row_cells(tbl_ld[6], ["4", "kVA", "{{LOAD_1_KVA}}", "{{LOAD_2_KVA}}"])
        _set_row_cells(tbl_ld[7], ["5", "kW", "{{LOAD_1_KW}}", "{{LOAD_2_KW}}"])
        _set_row_cells(tbl_ld[8], ["6", "kVAR", "{{LOAD_1_KVAR}}", "{{LOAD_2_KVAR}}"])
        _set_row_cells(tbl_ld[9], ["7", "%PF", "{{LOAD_1_PF}}", "{{LOAD_2_PF}}"])
        _set_row_cells(tbl_ld[10], ["8", "Amp (A)", "{{LOAD_1_AMP}}", "{{LOAD_2_AMP}}"])
        _set_row_cells(tbl_ld[11], ["9", "Load Type (%)", "{{LOAD_1_TYPE}}", "{{LOAD_2_TYPE}}"])

        # 4.10 NGR
        set_paragraph_text_simple(
            elems[143],
            "Transformer {{TX_1_ID}} ({{TX_1_VPRI}} kV / {{TX_1_VSEC}} kV) dilengkapi dengan perangkat Neutral Grounding Resistor (NGR) / Neutral Earthing Resistor (NER) dengan spesifikasi sebagai berikut (tandai N/A apabila sistem dibumikan langsung / solidly earthed).",
        )
        set_paragraph_text_simple(elems[144], "Resistance: {{NGR_RESISTANCE_OHM}} Ohms")
        set_paragraph_text_simple(elems[145], "Short-Time Rating: {{NGR_SHORT_TIME_A}} A selama {{NGR_SHORT_TIME_S}} detik")
        set_paragraph_text_simple(elems[146], "Continuous Rating: {{NGR_CONT_A}} A")

        # --- Section 5: Study Assumptions ---
        set_paragraph_runs(
            elems[149],
            [
                make_run("Studi aliran daya dilakukan dengan beberapa studi kasus (operating scenarios) untuk mengevaluasi performa sistem kelistrikan {{SUBSTATION_NAME}} pada kondisi operasi normal maupun kontingensi. "),
                *make_ref_field_runs("_Ref214727586", "Tabel 14"),
                make_run(". berikut menyajikan daftar studi kasus beserta deskripsinya."),
            ],
        )
        replace_caption_tail(elems[150], "Studi Kasus yang Dilakukan pada Simulasi")
        tbl_sc = elems[151].findall(f"{W}tr")
        _set_row_cells(tbl_sc[1], ["1.", "{{C1}}", "{{CASE_01_DESC}}"])
        _set_row_cells(tbl_sc[2], ["2.", "{{C2}}", "{{CASE_02_DESC}}"])
        set_paragraph_text_simple(
            elems[152],
            "Tujuan dari skenario studi kasus di atas adalah untuk mengevaluasi kecukupan kapasitas peralatan, stabilitas profil tegangan bus, faktor daya sistem, serta margin operasi pada skenario normal dan kontingensi.",
        )

        # 5.2 Study Criteria
        set_paragraph_runs(
            elems[154],
            [
                make_run("Studi aliran daya pada jaringan kelistrikan {{SUBSTATION_NAME}} mengacu pada kriteria penerimaan (acceptance criteria) guna memastikan operasi sistem yang andal dan efisien. "),
                *make_ref_field_runs("_Ref214727596", "Tabel 15"),
                make_run(". berikut menyajikan kriteria penerimaan yang digunakan pada studi ini."),
            ],
        )
        replace_caption_tail(elems[155], "Study Criteria pada Simulasi")
        set_table_fixed_widths(elems[156], [620, 6206, 2200])
        tbl_cr = elems[156].findall(f"{W}tr")
        _set_row_cells(tbl_cr[1], ["1.", "Tegangan pada Bus ({{VOLTAGE_LEVELS}})", "{{CRIT_V}}"])
        _set_row_cells(tbl_cr[2], ["2.", "Power Factor di Bus {{PCC_BUS}}", "{{CRIT_PF}}"])
        _set_row_cells(tbl_cr[3], ["3.", "Loading Transformer", "{{CRIT_TX}}"])
        _set_row_cells(tbl_cr[4], ["4.", "Loading Switchboard, Busbar, dan Feeder", "{{CRIT_EQ}}"])

        # --- Section 6: Study Results ---
        # 6.1 Bus Voltage
        set_paragraph_text_simple(
            elems[160],
            "Sistem kelistrikan {{SUBSTATION_NAME}} dilengkapi dengan pengaturan tegangan melalui {{VOLTAGE_REGULATION_METHOD — misal: On-Load Tap Changer (OLTC) / Off-Load Tap Changer (DETC) dan/atau Voltage Regulator (VR)}} untuk menjaga tegangan bus hilir tetap berada dalam batas kriteria studi.",
        )
        set_paragraph_text_simple(
            elems[161],
            "Rentang pengaturan tap yang tersedia pada peralatan pengatur tegangan adalah {{TAP_RANGE_DESC — misal: ±10% dalam langkah 1.25%}}. Evaluasi dilakukan terhadap seluruh level tegangan bus pada setiap studi kasus.",
        )
        set_paragraph_runs(
            elems[162],
            [
                make_run("Berdasarkan hasil simulasi pada "),
                *make_ref_field_runs("_Ref214727617", "Tabel 16"),
                make_run(". di bawah ini, profil tegangan pada seluruh bus untuk studi kasus {{C1}} dan {{C2}} dievaluasi terhadap batas kriteria {{CRIT_V}}."),
            ],
        )
        set_paragraph_text_simple(
            elems[163],
            "{{BUS_VOLTAGE_ANALYSIS — Uraikan temuan tegangan tertinggi/terendah, apakah seluruh bus memenuhi kriteria (PASS/FAIL), dan penyebab apabila terdapat pelanggaran tegangan.}}",
        )
        replace_caption_tail(elems[164], "Tegangan pada Bus {{VOLTAGE_LEVELS}}")
        set_table_fixed_widths(elems[165], [620, 1500, 1950, 1950, 3006])
        tbl_bv = elems[165].findall(f"{W}tr")
        _set_row_cells(tbl_bv[1], ["", "", "{{C1}}", "{{C2}}", ""])
        _set_row_cells(tbl_bv[2], ["1.", "{{BUS1}}", "{{V1_C1}}", "{{V1_C2}}", "{{V1_NOTE}}"])
        _set_row_cells(tbl_bv[3], ["2.", "{{BUS2}}", "{{V2_C1}}", "{{V2_C2}}", "{{V2_NOTE}}"])
        _set_row_cells(tbl_bv[4], ["3.", "{{BUS3}}", "{{V3_C1}}", "{{V3_C2}}", "{{V3_NOTE}}"])

        set_paragraph_runs(
            elems[167],
            [
                make_run("Ilustrasi hasil simulasi aliran daya atau catatan konvergensi algoritma Newton-Raphson pada studi kasus terkait ditampilkan pada "),
                *make_ref_field_runs("_Ref224327250", "Gambar 2"),
                make_run(". berikut."),
            ],
        )
        replace_caption_tail(elems[169], "{{FIG_2_CAPTION — Screenshot Hasil Simulasi Aliran Daya / Profil Tegangan (Studi Kasus {{C2}})}}")
        set_paragraph_text_simple(
            elems[170],
            "{{BUS_VOLTAGE_CONTINGENCY_NOTE — Uraikan dampak kondisi kontingensi / skenario {{C2}} terhadap stabilitas tegangan dan rekomendasi mitigasi apabila diperlukan.}}",
        )

        # 6.2 Power Factor (Tabel 17)
        set_paragraph_text_simple(elems[171], "Power Factor (PF) pada Bus {{PCC_BUS}}")
        set_paragraph_runs(
            elems[172],
            [
                make_run("Nilai Power Factor (PF) pada bus {{PCC_BUS}} untuk studi kasus {{C1}} dan {{C2}} dibandingkan terhadap kriteria studi ({{CRIT_PF}}) sebagaimana disajikan pada "),
                *make_ref_field_runs("_Ref214727635", "Tabel 17"),
                make_run(". berikut."),
            ],
        )
        replace_caption_tail(elems[173], "Nilai Power Factor (PF) Hasil Simulasi")
        set_table_fixed_widths(elems[174], [620, 1550, 1450, 1250, 1250, 2906])
        tbl_pf = elems[174].findall(f"{W}tr")
        _set_row_cells(tbl_pf[1], ["", "", "", "{{C1}}", "{{C2}}", ""])
        _set_row_cells(tbl_pf[2], ["1.", "{{PCC_BUS}}", "{{CRIT_PF}}", "{{PF_C1}}", "{{PF_C2}}", "{{PF_NOTE}}"])
        set_paragraph_text_simple(
            elems[177],
            "{{PF_ANALYSIS_1 — Jelaskan faktor utama yang memengaruhi nilai Power Factor pada titik PCC (komposisi beban induktif, rugi reaktif transformer/kabel, dan status kapasitor bank).}}",
        )
        set_paragraph_text_simple(
            elems[178],
            "{{PF_MITIGATION — Apabila nilai PF belum memenuhi kriteria, uraikan opsi perbaikan (misal: pemasangan capacitor bank atau perbaikan PF pada sisi beban utama).}}",
        )
        set_paragraph_runs(
            elems[179],
            [
                make_run("Sensitivitas atau ilustrasi perbaikan Power Factor pada jaringan ditampilkan pada "),
                *make_ref_field_runs("_Ref214727676", "Gambar 3"),
                make_run(". di bawah ini."),
            ],
        )
        replace_caption_tail(elems[181], "{{FIG_3_CAPTION — Hasil Simulasi Sensitivitas / Perbaikan Power Factor Sistem}}")

        # 6.3 Loading Transformer (Tabel 18 — fixed width 9026 dxa, zero overflow!)
        set_paragraph_text_simple(
            elems[184],
            "Berdasarkan hasil simulasi pada studi kasus {{C1}}, pembebanan transformer {{TX_1_ID}} dievaluasi terhadap batas kriteria desain ({{CRIT_TX}}) untuk memastikan tidak terjadi overload pada kondisi operasi normal.",
        )
        set_paragraph_runs(
            elems[185],
            [
                make_run("Ringkasan persentase pembebanan seluruh transformer untuk studi kasus {{C1}} dan {{C2}} disajikan pada "),
                *make_ref_field_runs("_Ref214727648", "Tabel 18"),
                make_run(". berikut. {{TX_LOADING_NOTE — Tambahkan catatan terkait kondisi N-1, margin kapasitas cadangan, atau potensi overload.}}"),
            ],
        )
        replace_caption_tail(elems[186], "Nilai Loading dari Transformer Hasil Simulasi")
        set_table_fixed_widths(elems[187], [620, 1550, 1450, 1250, 1250, 2906])
        tbl_txl = elems[187].findall(f"{W}tr")
        _set_row_cells(tbl_txl[0], ["No.", "Transformer", "Study Criteria", "Transformer Loading (%)", "Note"])
        _set_row_cells(tbl_txl[1], ["", "", "", "{{C1}}", "{{C2}}", ""])
        _set_row_cells(tbl_txl[2], ["1.", "{{TX_1_ID}}", "{{CRIT_TX}}", "{{TX1_C1}}", "{{TX1_C2}}", "{{TX1_NOTE}}"])

        # 6.4 Loading Busbar (Tabel 19)
        set_paragraph_runs(
            elems[190],
            [
                make_run("Berdasarkan hasil simulasi aliran daya, nilai arus pembebanan pada masing-masing busbar untuk studi kasus {{C1}} dan {{C2}} disajikan pada "),
                *make_ref_field_runs("_Ref214727728", "Tabel 19"),
                make_run(". berikut."),
            ],
        )
        set_paragraph_text_simple(
            elems[191],
            "{{BUSBAR_LOADING_NOTE — Verifikasi arus pembebanan terhadap rating kontinu busbar (A) dan konfirmasi status kepatuhan PASS/FAIL pada setiap level tegangan.}}",
        )
        replace_caption_tail(elems[192], "Nilai Loading Busbar pada Setiap Level Tegangan")
        set_table_fixed_widths(elems[193], [620, 1400, 1450, 1250, 1250, 3056])
        tbl_bl = elems[193].findall(f"{W}tr")
        _set_row_cells(tbl_bl[1], ["", "", "", "{{C1}}", "{{C2}}", ""])
        _set_row_cells(tbl_bl[2], ["1.", "{{BUS1}}", "{{CRIT_EQ}}", "{{B1_A1}}", "{{B1_A2}}", "{{B1_NOTE}}"])
        _set_row_cells(tbl_bl[3], ["2.", "{{BUS2}}", "{{CRIT_EQ}}", "{{B2_A1}}", "{{B2_A2}}", "{{B2_NOTE}}"])
        _set_row_cells(tbl_bl[4], ["3.", "{{BUS3}}", "{{CRIT_EQ}}", "{{B3_A1}}", "{{B3_A2}}", "{{B3_NOTE}}"])

        # 6.5 Loading HVCB (Tabel 20 — fixed widths, zero bullets, sequential 1..4)
        set_paragraph_runs(
            elems[196],
            [
                make_run("Hasil evaluasi pembebanan arus pada seluruh High Voltage Circuit Breaker (HVCB) untuk studi kasus {{C1}} dan {{C2}} disajikan pada "),
                *make_ref_field_runs("_Ref214727740", "Tabel 20"),
                make_run(". berikut."),
            ],
        )
        set_paragraph_text_simple(
            elems[197],
            "{{HVCB_LOADING_NOTE — Uraikan persentase pembebanan maksimum HVCB dibandingkan rating kontinu serta status kepatuhan terhadap kriteria studi.}}",
        )
        replace_caption_tail(elems[198], "Nilai Loading Seluruh HVCB Hasil Simulasi")
        set_table_fixed_widths(elems[199], [620, 1650, 1400, 1250, 1250, 2856])
        tbl_cbl = elems[199].findall(f"{W}tr")
        _set_row_cells(tbl_cbl[1], ["", "", "", "{{C1}}", "{{C2}}", ""])
        _set_row_cells(tbl_cbl[2], ["1.", "{{CB_1_ID}}", "{{CRIT_EQ}}", "{{CB1_C1}}", "{{CB1_C2}}", "{{CB1_NOTE}}"])
        _set_row_cells(tbl_cbl[3], ["2.", "{{CB_2_ID}}", "{{CRIT_EQ}}", "{{CB2_C1}}", "{{CB2_C2}}", "{{CB2_NOTE}}"])
        _set_row_cells(tbl_cbl[4], ["3.", "{{CB_3_ID}}", "{{CRIT_EQ}}", "{{CB3_C1}}", "{{CB3_C2}}", "{{CB3_NOTE}}"])
        _set_row_cells(tbl_cbl[5], ["4.", "{{CB_4_ID}}", "{{CRIT_EQ}}", "{{CB4_C1}}", "{{CB4_C2}}", "{{CB4_NOTE}}"])

        # 6.6 Loading Switch (Tabel 21 — fixed widths, 4 clean rows + footnote)
        set_paragraph_runs(
            elems[202],
            [
                make_run("Hasil evaluasi pembebanan arus pada seluruh peralatan switch (IS, BS, DS, dan LBS) disajikan pada "),
                *make_ref_field_runs("_Ref214727765", "Tabel 21"),
                make_run(". berikut."),
            ],
        )
        set_paragraph_text_simple(
            elems[203],
            "{{SWITCH_LOADING_NOTE — Uraikan pembebanan maksimum switch pada sisi HV dan MV dibandingkan rating kontinu masing-masing peralatan.}}",
        )
        set_paragraph_text_simple(
            elems[204],
            "{{SWITCH_CONTINGENCY_NOTE — Tambahkan catatan khusus untuk switch yang berada dalam posisi Normally Open (NO) atau catatan konvergensi simulasi.}}",
        )
        replace_caption_tail(elems[205], "Nilai Loading Seluruh Switch Hasil Simulasi")
        tbl_sw_el = elems[206]
        all_sw_rows = tbl_sw_el.findall(f"{W}tr")
        footnote_row = copy.deepcopy(all_sw_rows[-1])
        _strip_w14_ids(footnote_row)
        kept_sw = _trim_table_rows(tbl_sw_el, 6)
        _set_row_cells(kept_sw[1], ["", "", "", "", "{{C1}}", "{{C2}}", ""])
        for row_el, vals in zip(
            kept_sw[2:6],
            [
                ["1.", "{{IS_1_ID}}", "{{CRIT_EQ}}", "{{HV_KV}}", "{{SW1_C1}}", "{{SW1_C2}}", "{{SW1_NOTE}}"],
                ["2.", "{{BS_1_ID}}", "{{CRIT_EQ}}", "{{MV_KV}}", "{{SW2_C1}}", "{{SW2_C2}}", "{{SW2_NOTE}}"],
                ["3.", "{{DS_1_ID}}", "{{CRIT_EQ}}", "{{MV_KV}}", "{{SW3_C1}}", "{{SW3_C2}}", "{{SW3_NOTE}}"],
                ["4.", "{{LBS_1_ID}}", "{{CRIT_EQ}}", "{{MV_KV}}", "{{SW4_C1}}", "{{SW4_C2}}", "{{SW4_NOTE}}"],
            ],
        ):
            for tc, val in zip(row_el.findall(f"{W}tc"), vals):
                set_cell_text(tc, val, sz_half_pt=16)
        _set_row_cells(footnote_row, ["*) Catatan: {{SWITCH_TABLE_FOOTNOTE — tambahkan catatan kondisi khusus atau hasil simulasi}}"])
        tbl_sw_el.append(footnote_row)
        set_table_fixed_widths(tbl_sw_el, [540, 1380, 1320, 1140, 1240, 1240, 2166])

        # --- Section 7: Conclusion ---
        set_paragraph_text_simple(elems[210], "{{CONCLUSION_SUMMARY}}")
        set_paragraph_text_simple(
            elems[211],
            "{{CONCLUSION_VOLTAGE_PF — Ringkasan kepatuhan tegangan bus dan Power Factor serta tindakan korektif yang direkomendasikan.}}",
        )
        set_paragraph_runs(
            elems[212],
            [
                make_run("Ringkasan pembebanan dan aliran daya pada transformer utama {{TX_1_ID}} dapat dilihat pada "),
                *make_ref_field_runs("_Ref224333900", "Gambar 4"),
                make_run(". berikut."),
            ],
        )
        replace_caption_tail(elems[214], "Ringkasan Loading Transformer {{TX_1_ID}}")
        set_paragraph_text_simple(
            elems[215],
            "{{CONCLUSION_EQUIPMENT — Ringkasan kepatuhan pembebanan busbar, circuit breaker, switch, dan kabel terhadap batas kriteria desain.}}",
        )
        set_paragraph_text_simple(
            elems[216],
            "Catatan Verifikasi & Tanggung Jawab Teknis: Hasil studi ini didasarkan pada data desain dan asumsi yang tercatat pada dokumen ini. Untuk submisi resmi ke utilitas / Grid Code serta pelaksanaan konstruksi, seluruh model dan hasil wajib diverifikasi menggunakan perangkat lunak studi sistem tenaga tersertifikasi ({{STUDY_SOFTWARE}}) dan disahkan oleh insinyur berlisensi.",
        )
        set_paragraph_text_simple(elems[217], "Poin-poin utama dari kesimpulan dan rekomendasi studi aliran daya ini adalah sebagai berikut.")
        set_paragraph_text_simple(elems[218], "{{KEY_FINDING_1 — Profil tegangan dan pengaturan tap / VR.}}")
        set_paragraph_text_simple(elems[219], "{{KEY_FINDING_2 — Kapasitas & pembebanan transformer serta busbar.}}")
        set_paragraph_text_simple(elems[220], "{{KEY_FINDING_3 — Pembebanan HVCB, switch, dan peralatan switchgear.}}")
        set_paragraph_text_simple(elems[221], "{{KEY_FINDING_4 — Rekomendasi perbaikan tegangan / kompensasi daya reaktif.}}")
        set_paragraph_text_simple(elems[222], "{{KEY_FINDING_5 — Tindak lanjut data vendor / verifikasi lapangan (TBC / RFI).}}")
        # Remove redundant empty paragraphs before the Attachment page break (prevents blank page 22)
        for empty_idx in (223, 224):
            if elems[empty_idx] in list(body):
                body.remove(elems[empty_idx])

        # --- Section 8: Attachment & Appendix Divider Pages ---
        set_paragraph_text_simple(
            elems[227],
            "Hasil detail simulasi aliran daya untuk seluruh studi kasus ({{C1}} dan {{C2}}) disajikan pada lampiran berikut.",
        )
        set_paragraph_text_simple(elems[228], "Appendix-1: Hasil simulasi studi load flow untuk studi kasus {{C1}}")
        set_paragraph_text_simple(elems[229], "Appendix-2: Hasil simulasi studi load flow untuk studi kasus {{C2}}")
        set_paragraph_text_simple(elems[249], "APPENDIX-1")
        set_paragraph_text_simple(elems[250], "Load Flow Study Result for {{C1}}")
        set_paragraph_text_simple(elems[259], "APPENDIX-2")
        set_paragraph_text_simple(elems[260], "Load Flow Study Result for {{C2}}")

        # -------------------------------------------------------------------
        # 6. Replace the 4 project figure paragraphs with clean styled placeholder boxes
        # -------------------------------------------------------------------
        fig_replacements = [
            (
                elems[91],
                make_figure_placeholder_table(
                    "[INSERT GAMBAR 1 — SINGLE LINE DIAGRAM ({{SUBSTATION_NAME}})]",
                    "Tempelkan gambar Single Line Diagram dari {{STUDY_SOFTWARE}} (resolusi tinggi / SVG / PNG) di sini, lalu hapus kotak placeholder ini.",
                    height_twips=4200,
                ),
            ),
            (
                elems[168],
                make_figure_placeholder_table(
                    "[INSERT GAMBAR 2 — HASIL SIMULASI ALIRAN DAYA ({{C2}})]",
                    "Tempelkan screenshot hasil simulasi / profil tegangan / status konvergensi studi kasus {{C2}} dari {{STUDY_SOFTWARE}} di sini.",
                    height_twips=2600,
                ),
            ),
            (
                elems[180],
                make_figure_placeholder_table(
                    "[INSERT GAMBAR 3 — ANALISIS / PERBAIKAN POWER FACTOR]",
                    "Tempelkan diagram hasil simulasi sensitivitas Power Factor atau kompensasi kapasitor bank dari {{STUDY_SOFTWARE}} di sini.",
                    height_twips=3000,
                ),
            ),
            (
                elems[213],
                make_figure_placeholder_table(
                    "[INSERT GAMBAR 4 — RINGKASAN LOADING TRANSFORMER {{TX_1_ID}}]",
                    "Tempelkan diagram ringkasan pembebanan (MVA, MW, MVAR, Amps, PF) untuk transformer {{TX_1_ID}} di sini.",
                    height_twips=1150,
                ),
            ),
        ]
        for old_p, box_tbl in fig_replacements:
            idx_in_body = list(body).index(old_p)
            body.remove(old_p)
            body.insert(idx_in_body, box_tbl)

        # -------------------------------------------------------------------
        # 7. Insert Document Control & Revision History page right before TABLE OF CONTENTS
        #    (aligned with lead-electrical-engineer Section 4.3 deliverable standard)
        # -------------------------------------------------------------------
        toc_heading_idx = list(body).index(elems[25])
        doc_ctrl_elements = [
            make_heading_like_p("DOCUMENT INFORMATION & REVISION HISTORY", style_id="TOCHeading"),
            make_styled_table(
                headers=["Document Information", "Details"],
                rows=[
                    ["Document Number", "{{DOC_NUMBER}}"],
                    ["Task ID (Ir. Lead EE)", "{{TASK_ID}}"],
                    ["Project / Substation", "{{SUBSTATION_NAME}}"],
                    ["Client / End-User", "{{CLIENT_NAME}}"],
                    ["Voltage Levels", "{{VOLTAGE_LEVELS}}"],
                    ["Location", "{{LOCATION}}"],
                    ["Simulation Software", "{{STUDY_SOFTWARE}}"],
                    ["Governing Standards", "{{GOVERNING_STD_FAMILY}}"],
                    ["Current Revision / Date", "Rev {{REV}} — {{DATE}}"],
                ],
                col_widths_dxa=[3026, 6000],
                center_cols=set(),
            ),
            _w("p"),
            make_styled_table(
                headers=["Rev", "Date", "Description", "Prepared By", "Checked By", "Approved By"],
                rows=[
                    ["{{REV}}", "{{DATE}}", "{{REV_DESC}}", "{{AUTHOR}}", "{{CHECKER}}", "{{APPROVER}}"],
                    ["", "", "", "", "", ""],
                    ["", "", "", "", "", ""],
                ],
                col_widths_dxa=[926, 1300, 2500, 1500, 1400, 1400],
                center_cols={0, 1},
            ),
            make_page_break_p(),
        ]
        for offset, el in enumerate(doc_ctrl_elements):
            body.insert(toc_heading_idx + offset, el)

        # -------------------------------------------------------------------
        # 8. Write clean output .docx archive
        # -------------------------------------------------------------------
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename in removed_media:
                    continue
                if item.filename == "word/document.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(doc_root, doc_ns))
                elif item.filename == "word/header1.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(hdr_root, hdr_ns))
                elif item.filename == "word/styles.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(styles_root, styles_ns))
                elif item.filename == "word/_rels/document.xml.rels":
                    zout.writestr(item, serialize_xml_preserving_ns(rels_root, rels_ns))
                elif item.filename == "word/settings.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(settings_root, settings_ns))
                elif item.filename == "docProps/core.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(core_root, core_ns))
                elif item.filename == "docProps/custom.xml":
                    zout.writestr(item, serialize_xml_preserving_ns(custom_root, custom_ns))
                else:
                    zout.writestr(item, zin.read(item.filename))

    # Optionally emit companion JSON fields schema (including every discovered placeholder)
    if fields_out:
        schema = _default_loadflow_fields_schema()
        insp = cmd_inspect(output_path, as_json=False)
        for ph in insp["placeholders"]:
            schema["fields"].setdefault(ph, f"{{{{{ph}}}}}")
        fields_out.parent.mkdir(parents=True, exist_ok=True)
        fields_out.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] Wrote companion placeholder schema: {fields_out} ({len(schema['fields'])} fields)")

    return {"output": str(output_path), "fields_out": str(fields_out) if fields_out else None}


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="OOXML (.docx) Engineering Report Engine for lead-electrical-engineer")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect .docx structure, styles, tables, figures, placeholders")
    p_ins.add_argument("input", type=Path)
    p_ins.add_argument("--json", action="store_true")

    p_val = sub.add_parser("validate", help="Validate OOXML integrity, relationships, bookmarks, and data leakage")
    p_val.add_argument("input", type=Path)
    p_val.add_argument("--forbid", default=None, help="Case-insensitive regex of forbidden source-project terms")
    p_val.add_argument("--json", action="store_true")

    p_tpl = sub.add_parser("templatize-loadflow", help="Create a fresh branded Load Flow template from a prior report")
    p_tpl.add_argument("--input", required=True, type=Path)
    p_tpl.add_argument("--output", required=True, type=Path)
    p_tpl.add_argument("--fields-out", default=None, type=Path)

    p_pop = sub.add_parser("populate", help="Populate {{PLACEHOLDER}} tokens in a .docx template from JSON")
    p_pop.add_argument("--template", required=True, type=Path)
    p_pop.add_argument("--data", required=True, type=Path)
    p_pop.add_argument("--output", required=True, type=Path)

    p_ren = sub.add_parser("render-study", help="Populate Load Flow .docx template from power_studies.py JSON")
    p_ren.add_argument("--template", required=True, type=Path)
    p_ren.add_argument("--study-json", required=True, type=Path)
    p_ren.add_argument("--meta", default=None, type=Path)
    p_ren.add_argument("--output", required=True, type=Path)

    p_upd = sub.add_parser("update-fields", help="Refresh TOC/TOF/TOT/SEQ/REF/PAGE via Microsoft Word COM (Windows)")
    p_upd.add_argument("input", type=Path)
    p_upd.add_argument("--pdf", default=None, type=Path)

    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    args = build_parser().parse_args(argv)
    if args.cmd == "inspect":
        cmd_inspect(args.input, as_json=args.json)
        return 0
    if args.cmd == "validate":
        res = cmd_validate(args.input, forbid_regex=args.forbid, as_json=args.json)
        return 0 if res["status"] == "PASS" else 1
    if args.cmd == "templatize-loadflow":
        cmd_templatize_loadflow(args.input, args.output, fields_out=args.fields_out)
        return 0
    if args.cmd == "populate":
        cmd_populate(args.template, args.data, args.output)
        return 0
    if args.cmd == "render-study":
        cmd_render_study(args.template, args.study_json, args.output, meta_path=args.meta)
        return 0
    if args.cmd == "update-fields":
        cmd_update_fields(args.input, pdf_out=args.pdf)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
