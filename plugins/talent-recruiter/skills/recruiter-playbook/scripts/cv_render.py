#!/usr/bin/env python3
"""
cv_render.py — Two-way CV utility for the recruiter-playbook skill:
  1. Extract .docx / .pdf / .txt into clean Markdown (ready for career-ops intake).
  2. Render canonical cv.md (career-ops format) into ATS-safe .docx and/or .html.

Usage:
  python cv_render.py --extract <file.docx|.pdf|.txt> [--out <out.md>]
  python cv_render.py --cv <cv.md> [--docx <out.docx>] [--html <out.html>]
                      [--paper a4|letter] [--accent "#1B365D"]
"""

from __future__ import annotations

import argparse
import html as html_lib
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 1. Extraction (.docx / .pdf / .txt -> Markdown)
# ---------------------------------------------------------------------------

def extract_to_markdown(src: Path) -> str:
    ext = src.suffix.lower()
    if ext == ".docx":
        import docx

        d = docx.Document(str(src))
        out_lines: List[str] = []
        for p in d.paragraphs:
            txt = p.text.strip()
            if not txt:
                continue
            style_name = (p.style.name or "").lower() if p.style else ""
            if style_name.startswith("heading 1") or style_name == "title":
                out_lines.append(f"# {txt}")
                out_lines.append("")
            elif style_name.startswith("heading 2"):
                out_lines.append("")
                out_lines.append(f"## {txt}")
                out_lines.append("")
            elif style_name.startswith("heading 3"):
                out_lines.append("")
                out_lines.append(f"### {txt}")
            elif "list" in style_name or re.match(r"^[•▪▫◦–—\-*]\s+", txt):
                cleaned = re.sub(r"^[•▪▫◦–—\-*]\s+", "", txt)
                out_lines.append(f"- {cleaned}")
            else:
                out_lines.append(txt)

        if d.tables:
            for tbl in d.tables:
                out_lines.append("")
                for row in tbl.rows:
                    cells: List[str] = []
                    for c in row.cells:
                        ct = " ".join(p.text.strip() for p in c.paragraphs if p.text.strip())
                        if ct and (not cells or cells[-1] != ct):
                            cells.append(ct)
                    if cells:
                        out_lines.append(" | ".join(cells))
        return "\n".join(out_lines).strip() + "\n"

    if ext == ".pdf":
        import fitz

        doc = fitz.open(str(src))
        out_lines = []
        for page in doc:
            raw = page.get_text("text", sort=True) or ""
            for ln in raw.splitlines():
                s = ln.strip()
                if not s:
                    if out_lines and out_lines[-1] != "":
                        out_lines.append("")
                    continue
                if re.match(r"^[•▪▫◦➢➤]\s*", s):
                    s = "- " + re.sub(r"^[•▪▫◦➢➤]\s*", "", s)
                out_lines.append(s)
        doc.close()
        return "\n".join(out_lines).strip() + "\n"

    if ext in (".txt", ".md"):
        return src.read_text(encoding="utf-8", errors="replace").strip() + "\n"

    raise ValueError(f"Unsupported input extension for --extract: {ext}")


# ---------------------------------------------------------------------------
# 2. Canonical cv.md Parser
# ---------------------------------------------------------------------------

def parse_cv_markdown(md_text: str) -> Dict[str, Any]:
    """Parse career-ops canonical cv.md into a structured model."""
    lines = md_text.splitlines()
    name = ""
    contacts: List[Tuple[str, str]] = []
    sections: List[Dict[str, Any]] = []
    current_sec: Optional[Dict[str, Any]] = None
    current_entry: Optional[Dict[str, Any]] = None
    current_role: Optional[Dict[str, Any]] = None

    date_line_re = re.compile(
        r"^(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+)?(?:19|20)\d{2}",
        re.I,
    )

    for raw_ln in lines:
        ln = raw_ln.strip()
        if not ln:
            continue

        # Top-level name
        if ln.startswith("# ") and not name:
            cand = ln[2:].strip()
            cand = re.sub(r"^(?:CV|Resume|Curriculum\s+Vitae)\s*(?:--|—|–|:|\|)\s*", "", cand, flags=re.I).strip()
            name = cand
            continue

        # Section heading (## ...)
        if ln.startswith("## "):
            sec_title = ln[3:].strip()
            current_sec = {
                "title": sec_title,
                "kind": "experience" if re.search(r"\b(?:experience|employment|work\s+history|career\s+history)\b", sec_title, re.I) else "general",
                "entries": [],
                "items": [],
            }
            sections.append(current_sec)
            current_entry = None
            current_role = None
            continue

        # Header / contact lines before first ## section
        if current_sec is None:
            m_kv = re.match(r"^\*\*([^*:]+):\*\*\s*(.+)$", ln)
            if m_kv:
                contacts.append((m_kv.group(1).strip(), m_kv.group(2).strip()))
            else:
                # Pipe-separated or plain contact line
                for chunk in re.split(r"\s*\|\s*", ln):
                    c = chunk.strip()
                    if c:
                        contacts.append(("", c))
            continue

        # Experience section parsing
        if current_sec["kind"] == "experience":
            if ln.startswith("### "):
                raw_hdr = ln[4:].strip()
                parts = re.split(r"\s+(?:—|–|--|\|)\s+", raw_hdr, maxsplit=1)
                company = parts[0].strip()
                location = parts[1].strip() if len(parts) > 1 else ""
                current_entry = {"company": company, "location": location, "roles": []}
                current_sec["entries"].append(current_entry)
                current_role = None
                continue

            # Bold job title line: **Senior Engineer** (optionally followed by | dates)
            m_title = re.match(r"^\*\*([^*\n]+)\*\*(?:\s*(?:—|–|--|\|)\s*(.+))?$", ln)
            if m_title and current_entry is not None:
                title = m_title.group(1).strip()
                dates = (m_title.group(2) or "").strip()
                current_role = {"title": title, "dates": dates, "bullets": [], "notes": []}
                current_entry["roles"].append(current_role)
                continue

            # Bullet under role
            m_bul = re.match(r"^[-*•]\s+(.+)$", ln)
            if m_bul:
                if current_entry is None:
                    current_entry = {"company": "", "location": "", "roles": []}
                    current_sec["entries"].append(current_entry)
                if current_role is None:
                    current_role = {"title": "", "dates": "", "bullets": [], "notes": []}
                    current_entry["roles"].append(current_role)
                current_role["bullets"].append(m_bul.group(1).strip())
                continue

            # Date line right after title
            if current_role is not None and not current_role["dates"] and (date_line_re.match(ln) or re.search(r"(?:19|20)\d{2}\s*(?:–|—|-|to)\s*(?:(?:19|20)\d{2}|present|current)", ln, re.I)):
                current_role["dates"] = ln
                continue

            # Fallback narrative note inside experience
            if current_role is not None:
                current_role["notes"].append(ln)
            else:
                current_sec["items"].append({"type": "paragraph", "text": ln})
            continue

        # General sections (Summary, Core Competencies, Projects, Education, Certifications, Skills, etc.)
        if ln.startswith("### "):
            current_sec["items"].append({"type": "subheading", "text": ln[4:].strip()})
        elif re.match(r"^[-*•]\s+(.+)$", ln):
            current_sec["items"].append({"type": "bullet", "text": re.sub(r"^[-*•]\s+", "", ln).strip()})
        else:
            current_sec["items"].append({"type": "paragraph", "text": ln})

    return {"name": name or "Candidate", "contacts": contacts, "sections": sections}


def split_bold_spans(text: str) -> List[Tuple[str, bool]]:
    """Split markdown **bold** spans into (segment, is_bold) tuples."""
    parts: List[Tuple[str, bool]] = []
    pos = 0
    for m in re.finditer(r"\*\*([^*\n]+)\*\*", text):
        if m.start() > pos:
            parts.append((text[pos:m.start()], False))
        parts.append((m.group(1), True))
        pos = m.end()
    if pos < len(text):
        parts.append((text[pos:], False))
    return parts or [(text, False)]


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) != 6 or not re.match(r"^[0-9a-fA-F]{6}$", h):
        return (27, 54, 93)  # #1B365D executive navy default
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------------------
# 3. ATS-Safe DOCX Renderer (zero tables, zero textboxes, zero header PII)
# ---------------------------------------------------------------------------

def render_docx(model: Dict[str, Any], out_path: Path, paper: str = "a4", accent: str = "#1B365D") -> None:
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Mm, Pt, RGBColor

    r_c, g_c, b_c = hex_to_rgb(accent)
    accent_rgb = RGBColor(r_c, g_c, b_c)
    ink_rgb = RGBColor(30, 35, 42)
    muted_rgb = RGBColor(90, 98, 110)
    accent_hex = f"{r_c:02X}{g_c:02X}{b_c:02X}"

    doc = docx.Document()

    # Configure page setup (A4 or US Letter)
    sec = doc.sections[0]
    if paper == "letter":
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11.0)
    else:
        sec.page_width = Mm(210)
        sec.page_height = Mm(297)
    sec.top_margin = Inches(0.6)
    sec.bottom_margin = Inches(0.6)
    sec.left_margin = Inches(0.68)
    sec.right_margin = Inches(0.68)

    # Normal style defaults
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = ink_rgb

    def add_bottom_border(paragraph: Any, color_hex: str, sz: str = "8") -> None:
        pPr = paragraph._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), sz)
        bottom.set(qn("w:space"), "3")
        bottom.set(qn("w:color"), color_hex)
        pBdr.append(bottom)
        pPr.append(pBdr)

    def add_rich_runs(paragraph: Any, text: str, size_pt: float = 10.0, color: Any = ink_rgb) -> None:
        for seg, is_bold in split_bold_spans(text):
            run = paragraph.add_run(seg)
            run.bold = is_bold
            run.font.name = "Calibri"
            run.font.size = Pt(size_pt)
            run.font.color.rgb = color

    # Candidate Name (body top — never in Word header so ATS always parses it)
    p_name = doc.add_paragraph()
    p_name.paragraph_format.space_before = Pt(0)
    p_name.paragraph_format.space_after = Pt(2)
    p_name.paragraph_format.keep_with_next = True
    r_name = p_name.add_run(model["name"])
    r_name.bold = True
    r_name.font.name = "Calibri"
    r_name.font.size = Pt(20)
    r_name.font.color.rgb = accent_rgb

    # Contact line
    if model["contacts"]:
        contact_vals = [val for _k, val in model["contacts"] if val]
        p_c = doc.add_paragraph()
        p_c.paragraph_format.space_before = Pt(0)
        p_c.paragraph_format.space_after = Pt(8)
        r_c_run = p_c.add_run("  |  ".join(contact_vals))
        r_c_run.font.name = "Calibri"
        r_c_run.font.size = Pt(9.5)
        r_c_run.font.color.rgb = muted_rgb
        add_bottom_border(p_c, accent_hex, sz="12")

    # Sections
    for sec_data in model["sections"]:
        p_h = doc.add_paragraph()
        p_h.paragraph_format.space_before = Pt(9)
        p_h.paragraph_format.space_after = Pt(4)
        p_h.paragraph_format.keep_with_next = True
        r_h = p_h.add_run(sec_data["title"].upper())
        r_h.bold = True
        r_h.font.name = "Calibri"
        r_h.font.size = Pt(11)
        r_h.font.color.rgb = accent_rgb
        add_bottom_border(p_h, "CBD5E1", sz="6")

        if sec_data["kind"] == "experience":
            for idx, entry in enumerate(sec_data["entries"]):
                if entry["company"]:
                    p_co = doc.add_paragraph()
                    p_co.paragraph_format.space_before = Pt(4 if idx > 0 else 1)
                    p_co.paragraph_format.space_after = Pt(1)
                    p_co.paragraph_format.keep_with_next = True
                    r_co = p_co.add_run(entry["company"])
                    r_co.bold = True
                    r_co.font.name = "Calibri"
                    r_co.font.size = Pt(10.5)
                    r_co.font.color.rgb = ink_rgb
                    if entry["location"]:
                        r_loc = p_co.add_run(f"  —  {entry['location']}")
                        r_loc.font.name = "Calibri"
                        r_loc.font.size = Pt(9.5)
                        r_loc.font.color.rgb = muted_rgb

                for r_idx, role in enumerate(entry["roles"]):
                    if role["title"] or role["dates"]:
                        p_role = doc.add_paragraph()
                        p_role.paragraph_format.space_before = Pt(2 if r_idx > 0 else 0)
                        p_role.paragraph_format.space_after = Pt(2)
                        p_role.paragraph_format.keep_with_next = True
                        if role["title"]:
                            rt = p_role.add_run(role["title"])
                            rt.bold = True
                            rt.italic = True
                            rt.font.name = "Calibri"
                            rt.font.size = Pt(10)
                            rt.font.color.rgb = accent_rgb
                        if role["dates"]:
                            sep = "   |   " if role["title"] else ""
                            rd = p_role.add_run(f"{sep}{role['dates']}")
                            rd.font.name = "Calibri"
                            rd.font.size = Pt(9.5)
                            rd.font.color.rgb = muted_rgb

                    for note in role["notes"]:
                        p_n = doc.add_paragraph()
                        p_n.paragraph_format.space_before = Pt(0)
                        p_n.paragraph_format.space_after = Pt(2)
                        p_n.paragraph_format.line_spacing = 1.15
                        add_rich_runs(p_n, note, 10.0, ink_rgb)

                    for bul in role["bullets"]:
                        p_b = doc.add_paragraph(style="List Bullet")
                        p_b.paragraph_format.space_before = Pt(0)
                        p_b.paragraph_format.space_after = Pt(2)
                        p_b.paragraph_format.line_spacing = 1.15
                        add_rich_runs(p_b, bul, 10.0, ink_rgb)

        for item in sec_data["items"]:
            if item["type"] == "subheading":
                p_sub = doc.add_paragraph()
                p_sub.paragraph_format.space_before = Pt(4)
                p_sub.paragraph_format.space_after = Pt(1)
                p_sub.paragraph_format.keep_with_next = True
                rs = p_sub.add_run(item["text"])
                rs.bold = True
                rs.font.name = "Calibri"
                rs.font.size = Pt(10)
                rs.font.color.rgb = ink_rgb
            elif item["type"] == "bullet":
                p_b = doc.add_paragraph(style="List Bullet")
                p_b.paragraph_format.space_before = Pt(0)
                p_b.paragraph_format.space_after = Pt(2)
                p_b.paragraph_format.line_spacing = 1.15
                add_rich_runs(p_b, item["text"], 10.0, ink_rgb)
            else:
                p_p = doc.add_paragraph()
                p_p.paragraph_format.space_before = Pt(0)
                p_p.paragraph_format.space_after = Pt(3)
                p_p.paragraph_format.line_spacing = 1.18
                add_rich_runs(p_p, item["text"], 10.0, ink_rgb)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))


# ---------------------------------------------------------------------------
# 4. ATS-Safe HTML Renderer (single column, zero glyph-splitting letter-spacing)
# ---------------------------------------------------------------------------

def render_inline_html(text: str) -> str:
    chunks: List[str] = []
    for seg, is_bold in split_bold_spans(text):
        esc = html_lib.escape(seg)
        chunks.append(f"<strong>{esc}</strong>" if is_bold else esc)
    return "".join(chunks)


def render_html(model: Dict[str, Any], out_path: Path, paper: str = "a4", accent: str = "#1B365D") -> None:
    r_c, g_c, b_c = hex_to_rgb(accent)
    accent_hex = f"#{r_c:02X}{g_c:02X}{b_c:02X}"
    page_css = "letter" if paper == "letter" else "A4"

    contact_vals = [html_lib.escape(val) for _k, val in model["contacts"] if val]
    contact_html = " &nbsp;|&nbsp; ".join(contact_vals)

    sec_blocks: List[str] = []
    for sec in model["sections"]:
        parts: List[str] = [f"<section><h2>{html_lib.escape(sec['title'])}</h2>"]
        if sec["kind"] == "experience":
            for entry in sec["entries"]:
                parts.append('<article class="role-group">')
                if entry["company"]:
                    loc_span = f'<span class="muted"> — {html_lib.escape(entry["location"])}</span>' if entry["location"] else ""
                    parts.append(f'<div class="company-line"><strong>{html_lib.escape(entry["company"])}</strong>{loc_span}</div>')
                for role in entry["roles"]:
                    if role["title"] or role["dates"]:
                        parts.append('<div class="role-line">')
                        parts.append(f'<span class="role-title">{html_lib.escape(role["title"])}</span>')
                        if role["dates"]:
                            parts.append(f'<span class="role-dates">{html_lib.escape(role["dates"])}</span>')
                        parts.append("</div>")
                    for note in role["notes"]:
                        parts.append(f"<p>{render_inline_html(note)}</p>")
                    if role["bullets"]:
                        parts.append("<ul>")
                        for b in role["bullets"]:
                            parts.append(f"<li>{render_inline_html(b)}</li>")
                        parts.append("</ul>")
                parts.append("</article>")

        in_list = False
        for item in sec["items"]:
            if item["type"] == "bullet":
                if not in_list:
                    parts.append("<ul>")
                    in_list = True
                parts.append(f"<li>{render_inline_html(item['text'])}</li>")
            else:
                if in_list:
                    parts.append("</ul>")
                    in_list = False
                if item["type"] == "subheading":
                    parts.append(f"<h3>{html_lib.escape(item['text'])}</h3>")
                else:
                    parts.append(f"<p>{render_inline_html(item['text'])}</p>")
        if in_list:
            parts.append("</ul>")
        parts.append("</section>")
        sec_blocks.append("\n".join(parts))

    doc_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{html_lib.escape(model['name'])} — CV</title>
<style>
  @page {{
    size: {page_css};
    margin: 0.58in 0.65in;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #1e232a;
    font-family: "Liberation Sans", "Helvetica Neue", Arial, "Segoe UI", sans-serif;
    font-size: 10.2pt;
    line-height: 1.42;
  }}
  header {{
    border-bottom: 2px solid {accent_hex};
    padding-bottom: 7pt;
    margin-bottom: 10pt;
  }}
  h1 {{
    margin: 0 0 3pt 0;
    font-size: 20pt;
    line-height: 1.15;
    color: {accent_hex};
    font-weight: 700;
  }}
  .contact {{
    font-size: 9.2pt;
    color: #525c6a;
  }}
  section {{
    margin-top: 10pt;
  }}
  h2 {{
    margin: 0 0 5pt 0;
    padding-bottom: 2pt;
    border-bottom: 1px solid #cbd5e1;
    font-size: 11pt;
    font-weight: 700;
    text-transform: uppercase;
    color: {accent_hex};
    break-after: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    margin: 5pt 0 2pt 0;
    font-size: 10.2pt;
    font-weight: 700;
    break-after: avoid;
  }}
  p {{
    margin: 0 0 4pt 0;
  }}
  .role-group {{
    margin-bottom: 7pt;
  }}
  .company-line {{
    font-size: 10.4pt;
    margin-top: 3pt;
    break-after: avoid;
    page-break-after: avoid;
  }}
  .muted {{
    color: #525c6a;
    font-weight: 400;
    font-size: 9.5pt;
  }}
  .role-line {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8pt;
    margin: 1pt 0 3pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  .role-title {{
    font-weight: 700;
    font-style: italic;
    color: {accent_hex};
  }}
  .role-dates {{
    font-size: 9.4pt;
    color: #525c6a;
    white-space: nowrap;
  }}
  ul {{
    margin: 2pt 0 5pt 0;
    padding-left: 15pt;
  }}
  li {{
    margin-bottom: 2.2pt;
  }}
</style>
</head>
<body>
  <header>
    <h1>{html_lib.escape(model['name'])}</h1>
    <div class="contact">{contact_html}</div>
  </header>
  {"".join(sec_blocks)}
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc_html, encoding="utf-8")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Extract CV files to Markdown or render cv.md to ATS-safe DOCX/HTML.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--extract", help="Extract .docx / .pdf / .txt to Markdown")
    mode.add_argument("--cv", help="Render canonical cv.md to --docx and/or --html")
    parser.add_argument("--out", help="Output .md path for --extract")
    parser.add_argument("--docx", help="Output .docx path for --cv")
    parser.add_argument("--html", help="Output .html path for --cv")
    parser.add_argument("--paper", default="a4", choices=["a4", "letter"], help="Page size (default: a4)")
    parser.add_argument("--accent", default="#1B365D", help="Accent hex color (default: #1B365D)")
    args = parser.parse_args(argv)

    try:
        if args.extract:
            src = Path(args.extract)
            if not src.is_file():
                print(f"Error: Input file not found: {src}", file=sys.stderr)
                return 2
            md = extract_to_markdown(src)
            if args.out:
                out_p = Path(args.out)
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_text(md, encoding="utf-8")
                print(f"Extracted {src.name} -> {out_p} ({len(md)} chars)")
            else:
                sys.stdout.write(md)
            return 0

        cv_path = Path(args.cv)
        if not cv_path.is_file():
            print(f"Error: CV markdown file not found: {cv_path}", file=sys.stderr)
            return 2
        if not args.docx and not args.html:
            print("Error: Specify at least one of --docx or --html with --cv.", file=sys.stderr)
            return 2

        model = parse_cv_markdown(cv_path.read_text(encoding="utf-8-sig", errors="replace"))
        if args.docx:
            out_docx = Path(args.docx)
            render_docx(model, out_docx, paper=args.paper, accent=args.accent)
            print(f"Rendered DOCX: {out_docx} ({out_docx.stat().st_size} bytes)")
        if args.html:
            out_html = Path(args.html)
            render_html(model, out_html, paper=args.paper, accent=args.accent)
            print(f"Rendered HTML: {out_html} ({out_html.stat().st_size} bytes)")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
