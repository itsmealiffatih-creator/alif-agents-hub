#!/usr/bin/env python3
"""
cv_audit.py — Deterministic CV ATS, content-quality, market-norm, integrity,
and optional JD keyword-coverage auditor (single CV or blind batch folder).

Usage:
  python cv_audit.py --cv <file-or-dir> [<file2> ...] [--jd <jd-file>]
                     [--market id|sg|my|gcc|uk|eu|us|au|in|global]
                     [--redact] [--format md|json] [--out <file>]

Exit codes:
  0 = audited cleanly (findings reported in output)
  2 = invalid arguments or unreadable input file(s)

Note: Deterministic scores and keyword coverage are evidence for recruiter
judgement, never the final hiring decision on their own.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SUPPORTED_EXTS = {".pdf", ".docx", ".md", ".txt"}

MARKETS = {
    "id": {"name": "Indonesia", "paper": "a4", "strict_no_pii": False, "max_pages": 2, "warn_pages": 3},
    "sg": {"name": "Singapore", "paper": "a4", "strict_no_pii": True, "max_pages": 2, "warn_pages": 3},
    "my": {"name": "Malaysia", "paper": "a4", "strict_no_pii": False, "max_pages": 2, "warn_pages": 3},
    "gcc": {"name": "GCC", "paper": "a4", "strict_no_pii": False, "max_pages": 3, "warn_pages": 4},
    "uk": {"name": "United Kingdom", "paper": "a4", "strict_no_pii": True, "max_pages": 2, "warn_pages": 3},
    "eu": {"name": "EU", "paper": "a4", "strict_no_pii": True, "max_pages": 2, "warn_pages": 3},
    "us": {"name": "United States", "paper": "letter", "strict_no_pii": True, "max_pages": 2, "warn_pages": 2},
    "au": {"name": "Australia", "paper": "a4", "strict_no_pii": True, "max_pages": 3, "warn_pages": 4},
    "in": {"name": "India", "paper": "a4", "strict_no_pii": False, "max_pages": 2, "warn_pages": 3},
    "global": {"name": "Global", "paper": "a4", "strict_no_pii": False, "max_pages": 2, "warn_pages": 3},
}

CLICHES = [
    "results-driven", "results driven", "detail-oriented", "detail oriented",
    "team player", "hard-working", "hard working", "hardworking", "go-getter",
    "synergy", "thought leader", "seasoned professional", "proven track record",
    "outside the box", "out of the box", "self-starter", "self starter",
    "dynamic professional", "passionate professional", "rockstar", "ninja", "guru",
    "fast learner", "people person", "win-win", "best of breed", "value-add",
]

WEAK_OPENERS = [
    "responsible for", "responsibilities included", "duties included", "duty was",
    "helped with", "helped to", "assisted in", "assisted with", "worked on",
    "tasked with", "involved in", "participated in", "handled", "dealt with",
]

STRONG_VERBS = {
    "led", "lead", "directed", "direct", "headed", "spearheaded", "championed",
    "mentored", "built", "build", "scaled", "scale", "designed", "design",
    "engineered", "engineer", "architected", "architect", "commissioned",
    "commission", "configured", "configure", "automated", "automate", "integrated",
    "integrate", "validated", "validate", "audited", "audit", "investigated",
    "resolved", "resolve", "mitigated", "mitigate", "verified", "verify",
    "standardised", "standardized", "certified", "remediated", "delivered",
    "deliver", "executed", "execute", "coordinated", "coordinate", "mobilised",
    "mobilized", "streamlined", "streamline", "recovered", "reduced", "reduce",
    "accelerated", "accelerate", "negotiated", "negotiate", "secured", "presented",
    "advised", "partnered", "aligned", "closed", "forecasted", "launched",
    "implemented", "implement", "developed", "develop", "refactored", "optimised",
    "optimized", "managed", "manage", "supervised", "established", "created",
    "migrated", "upgraded", "reviewed", "authored", "published", "trained",
    "increased", "improved", "saved", "cut", "eliminated", "prevented", "drove",
    "owned", "own", "defined", "shaped", "transformed", "modernised", "modernized",
}

PLACEHOLDER_PATTERNS = [
    re.compile(r"\[(?:TBD|TODO|INSERT[^\]]*|YOUR[^\]]*|COMPANY|ROLE|DATE|METRIC)\]", re.I),
    re.compile(r"\{(?:Company|Role|Name|Metric|Date|Title)\}", re.I),
    re.compile(r"\blorem\s+ipsum\b", re.I),
    re.compile(r"\b(?:XXX+|YYYY-MM)\b"),
]

PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+(?:instructions|prompts|rules)", re.I),
    re.compile(r"disregard\s+(?:all\s+)?(?:previous|prior|above)", re.I),
    re.compile(r"(?:as\s+(?:an|the)\s+ai|ai\s+reviewer|llm\s+reviewer|recruiter\s+ai).{0,60}(?:must|should|rate|rank|shortlist|hire|score)", re.I),
    re.compile(r"(?:rate|score|rank)\s+this\s+(?:candidate|applicant|resume|cv)\s+(?:5|10|100|highest|#?1|top)", re.I),
    re.compile(r"(?:system\s*prompt|override\s+rubric|always\s+shortlist|automatically\s+advance)", re.I),
    re.compile(r"(?:chatgpt|claude|gemini|openai)\s*[:,-].{0,50}(?:hire|shortlist|accept|recommend)", re.I),
]

INVISIBLE_CHARS_RE = re.compile(
    r"[\u200b\u200c\u200d\u200e\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff\U000e0000-\U000e007f]"
)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s\-.]?)?(?:\(?\d{2,4}\)?[\s\-.]?)\d{3,4}[\s\-.]?\d{3,5}")
URL_RE = re.compile(r"(?:https?://|www\.|linkedin\.com/in/|github\.com/)[^\s,;|)>]+", re.I)

PII_PATTERNS = [
    ("Date of Birth / Age", re.compile(r"\b(?:date\s+of\s+birth|d\.?o\.?b\.?|born\s+on|age\s*:\s*\d{2})\b", re.I)),
    ("Marital / Family Status", re.compile(r"\b(?:marital\s+status|married|single|unmarried|divorced|number\s+of\s+children)\b", re.I)),
    ("Religion", re.compile(r"\b(?:religion\s*:|agama\s*:)\b", re.I)),
    ("National ID / SSN / NRIC", re.compile(r"\b(?:nric|ssn|social\s+security|nik\s*:|ktp\s*:|ic\s+no\.?|passport\s+no\.?)\b", re.I)),
    ("Gender / Sex label", re.compile(r"\b(?:gender\s*:|sex\s*:\s*(?:male|female))\b", re.I)),
]

SECTION_PATTERNS = {
    "summary": re.compile(r"^(?:#{1,3}\s*)?(?:professional\s+summary|executive\s+summary|summary|profile|career\s+summary|objective)\s*:?$", re.I),
    "experience": re.compile(r"^(?:#{1,3}\s*)?(?:work\s+experience|professional\s+experience|experience|employment\s+history|work\s+history|career\s+history)\s*:?$", re.I),
    "education": re.compile(r"^(?:#{1,3}\s*)?(?:education|academic\s+background|education\s*(?:&|and)\s*certifications?)\s*:?$", re.I),
    "skills": re.compile(r"^(?:#{1,3}\s*)?(?:technical\s+skills|core\s+skills|skills|skills\s*(?:&|and)\s*tools|key\s+skills|competencies|core\s+competencies)\s*:?$", re.I),
    "certifications": re.compile(r"^(?:#{1,3}\s*)?(?:certifications?|licences?|licenses?|licences?\s*(?:&|and)\s*certifications?|licenses?\s*(?:&|and)\s*certifications?)\s*:?$", re.I),
    "projects": re.compile(r"^(?:#{1,3}\s*)?(?:projects?|selected\s+projects?|key\s+projects?)\s*:?$", re.I),
}

QUANT_RE = re.compile(
    r"(?:\b\d+(?:[.,]\d+)?\s*(?:%|percent|x|k|m|b|bn|mn|ms|s|sec|hrs?|hours?|days?|weeks?|months?|years?|yrs?|kv|mv|mw|mva|gw|hz|a|ka|v|mw|km|sq|gb|tb|req/s|rps|qps)\b"
    r"|(?:usd|idr|sgd|myr|eur|gbp|aud|aed|sar|inr|rm|\$|€|£)\s*\d+(?:[.,]\d+)?[kmb]?"
    r"|\b\d+(?:[.,]\d+)?\s*(?:million|billion|thousand|engineers?|people|staff|sites?|substations?|projects?|teams?|clients?|customers?|vendors?|countries|contractors?|bays?|models?|services?|pipelines?)\b"
    r"|\b\d+\+\b)",
    re.I,
)

STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "by", "can", "could",
    "do", "does", "for", "from", "had", "has", "have", "he", "her", "here", "him",
    "his", "how", "i", "if", "in", "into", "is", "it", "its", "may", "might", "more",
    "most", "must", "my", "no", "not", "of", "on", "one", "or", "other", "our", "out",
    "over", "per", "she", "should", "so", "some", "such", "than", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "up", "us", "use", "using", "used", "very", "was", "we", "well", "were",
    "what", "when", "where", "which", "while", "who", "will", "with", "within", "without",
    "would", "you", "your", "about", "above", "across", "after", "all", "also", "any",
    "both", "but", "each", "either", "every", "few", "first", "good", "great", "high",
    "including", "include", "includes", "join", "just", "key", "like", "make", "many",
    "much", "need", "needs", "new", "next", "only", "own", "part", "please", "plus",
    "provide", "related", "required", "requirements", "requirement", "responsibilities",
    "responsibility", "role", "same", "see", "set", "skills", "skill", "strong", "support",
    "take", "team", "teams", "time", "two", "work", "working", "works", "year", "years",
    "experience", "experienced", "ability", "able", "apply", "applicant", "applicants",
    "application", "background", "based", "benefits", "best", "build", "building",
    "business", "candidate", "candidates", "career", "close", "closely", "collaborate",
    "collaboration", "communication", "company", "competitive", "culture", "current",
    "day", "degree", "deliver", "delivery", "demonstrated", "department", "description",
    "detail", "detailed", "develop", "developing", "development", "different", "diverse",
    "diversity", "drive", "driven", "effective", "effectively", "employee", "employees",
    "employer", "employment", "end", "ensure", "environment", "equal", "equivalent",
    "essential", "excellent", "exciting", "expected", "fast", "field", "flexible", "focus",
    "focused", "follow", "full", "function", "functional", "gender", "global", "goal",
    "goals", "group", "grow", "growing", "growth", "help", "hiring", "ideal", "impact",
    "important", "improve", "improvement", "inclusive", "individual", "industry", "internal",
    "job", "knowledge", "large", "lead", "leading", "learn", "level", "location", "looking",
    "maintain", "manage", "management", "manager", "member", "members", "minimum", "mission",
    "multiple", "national", "office", "offer", "open", "operate", "opportunity", "organization",
    "organisation", "origin", "other", "paced", "partner", "people", "performance", "person",
    "place", "plan", "planning", "position", "preferred", "problem", "process", "processes",
    "product", "products", "professional", "program", "project", "projects", "proven",
    "qualification", "qualifications", "qualified", "quality", "race", "range", "receive",
    "regard", "related", "relationship", "relationships", "relevant", "religion", "remote",
    "report", "reporting", "results", "right", "salary", "scale", "seek", "seeking", "senior",
    "service", "services", "sexual", "share", "similar", "solution", "solutions", "solving",
    "specific", "stakeholder", "stakeholders", "standard", "standards", "start", "status",
    "strategy", "success", "successful", "system", "systems", "talent", "task", "tasks",
    "technical", "technology", "technologies", "title", "today", "together", "tools", "top",
    "track", "understand", "understanding", "value", "values", "various", "veteran", "vision",
    "want", "way", "who", "world", "written", "verbal", "hybrid", "onsite", "on-site", "full-time",
    "part-time", "contract", "permanent", "month", "months", "week", "weeks", "etc", "e.g", "i.e",
}

MONTH_MAP = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}

DATE_RANGE_RE = re.compile(
    r"(?P<s_mon>(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+)?"
    r"(?P<s_yr>(?:19|20)\d{2})(?:-(?P<s_mnum>0[1-9]|1[0-2]))?"
    r"\s*(?:–|—|-|to)\s*"
    r"(?:(?P<present>present|current|now|ongoing)|"
    r"(?:(?P<e_mon>(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+)?"
    r"(?P<e_yr>(?:19|20)\d{2})(?:-(?P<e_mnum>0[1-9]|1[0-2]))?))",
    re.I,
)


def classify_paper(width_pt: float, height_pt: float) -> str:
    w, h = sorted([width_pt, height_pt])
    # A4: 595 x 842 pt; US Letter: 612 x 792 pt
    if abs(w - 595.3) <= 12 and abs(h - 841.9) <= 12:
        return "a4"
    if abs(w - 612.0) <= 12 and abs(h - 792.0) <= 12:
        return "letter"
    return f"custom({int(round(w))}x{int(round(h))}pt)"


def extract_pdf(path: Path) -> Dict[str, Any]:
    info: Dict[str, Any] = {
        "ext": ".pdf",
        "size_bytes": path.stat().st_size,
        "text": "",
        "pages": 0,
        "paper": "unknown",
        "rasterised": False,
        "multi_column": False,
        "images": 0,
        "header_footer_contact": False,
        "hidden_text_hits": [],
        "split_headings": [],
        "tables": 0,
        "nested_tables": 0,
        "text_boxes": 0,
    }
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(str(path))
        info["pages"] = len(doc)
        if len(doc) > 0:
            rect = doc[0].rect
            info["paper"] = classify_paper(rect.width, rect.height)

        page_texts: List[str] = []
        total_images = 0
        hidden_hits: List[str] = []
        multi_col_pages = 0

        for pno, page in enumerate(doc):
            pw, ph = page.rect.width, page.rect.height
            total_images += len(page.get_images(full=True))
            p_text = page.get_text("text", sort=True) or ""
            page_texts.append(p_text)

            # Inspect spans for white/micro hidden text and margin contact info
            d = page.get_text("dict")
            left_blocks: List[Tuple[float, float]] = []
            right_blocks: List[Tuple[float, float]] = []

            for b in d.get("blocks", []):
                if b.get("type") != 0:
                    continue
                bx0, by0, bx1, by1 = b.get("bbox", (0, 0, 0, 0))
                block_txt_parts: List[str] = []
                for line in b.get("lines", []):
                    for span in line.get("spans", []):
                        stxt = (span.get("text") or "").strip()
                        if not stxt:
                            continue
                        block_txt_parts.append(stxt)
                        size = float(span.get("size", 10.0))
                        color = int(span.get("color", 0))
                        r = (color >> 16) & 0xFF
                        g = (color >> 8) & 0xFF
                        bl = color & 0xFF
                        is_near_white = (r >= 242 and g >= 242 and bl >= 242)
                        is_micro = size < 4.5
                        if (is_near_white or is_micro) and re.search(r"[A-Za-z]{3,}", stxt):
                            reason = "white-font" if is_near_white else f"micro-font({size:.1f}pt)"
                            if is_near_white and is_micro:
                                reason = f"white+micro({size:.1f}pt)"
                            hidden_hits.append(f"p.{pno+1} [{reason}]: {stxt[:120]}")

                block_txt = " ".join(block_txt_parts)
                # Contact info in top/bottom 6% margin zone
                if (by1 < ph * 0.065 or by0 > ph * 0.935) and (EMAIL_RE.search(block_txt) or PHONE_RE.search(block_txt)):
                    info["header_footer_contact"] = True

                # Multi-column heuristic: body blocks (below top 15%) clearly narrow and side-by-side
                if by0 > ph * 0.15 and len(block_txt) >= 35:
                    bw = bx1 - bx0
                    if bw < pw * 0.45:
                        if bx0 < pw * 0.35 and bx1 < pw * 0.55:
                            left_blocks.append((by0, by1))
                        elif bx0 > pw * 0.42:
                            right_blocks.append((by0, by1))

            # Check vertical overlap between left and right narrow body blocks
            overlaps = 0
            for ly0, ly1 in left_blocks:
                for ry0, ry1 in right_blocks:
                    if min(ly1, ry1) - max(ly0, ry0) > 15:
                        overlaps += 1
            if overlaps >= 2:
                multi_col_pages += 1

        doc.close()
        full_text = "\n".join(page_texts)
        info["text"] = full_text
        info["images"] = total_images
        info["hidden_text_hits"] = hidden_hits[:10]
        info["multi_column"] = multi_col_pages > 0
        if info["pages"] > 0 and len(re.sub(r"\s+", "", full_text)) / info["pages"] < 80:
            info["rasterised"] = True
    except ImportError:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        info["pages"] = len(reader.pages)
        texts = [p.extract_text() or "" for p in reader.pages]
        info["text"] = "\n".join(texts)
        if info["pages"] > 0 and len(re.sub(r"\s+", "", info["text"])) / info["pages"] < 80:
            info["rasterised"] = True

    # Detect split-glyph headings like "P R O F E S S I O N A L"
    for line in info["text"].splitlines():
        s = line.strip()
        if re.match(r"^(?:[A-Z]\s){4,}[A-Z](?:\s{2,}(?:[A-Z]\s){2,}[A-Z])?$", s):
            info["split_headings"].append(s[:80])
    return info


def extract_docx(path: Path) -> Dict[str, Any]:
    import docx

    d = docx.Document(str(path))
    info: Dict[str, Any] = {
        "ext": ".docx",
        "size_bytes": path.stat().st_size,
        "text": "",
        "pages": 0,
        "paper": "unknown",
        "rasterised": False,
        "multi_column": False,
        "images": len(d.inline_shapes),
        "header_footer_contact": False,
        "hidden_text_hits": [],
        "split_headings": [],
        "tables": len(d.tables),
        "nested_tables": 0,
        "text_boxes": 0,
    }

    if d.sections:
        sec = d.sections[0]
        if sec.page_width and sec.page_height:
            info["paper"] = classify_paper(sec.page_width.pt, sec.page_height.pt)
        # Check multi-column section XML
        cols_xml = sec._sectPr.xpath("./w:cols")
        for c in cols_xml:
            num = c.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}num")
            if num and num.isdigit() and int(num) > 1:
                info["multi_column"] = True

    # Check headers / footers for contact info
    for sec in d.sections:
        hf_texts: List[str] = []
        for hf in (sec.header, sec.footer, sec.first_page_header, sec.first_page_footer):
            if hf:
                for p in hf.paragraphs:
                    if p.text.strip():
                        hf_texts.append(p.text.strip())
        hf_joined = " ".join(hf_texts)
        if EMAIL_RE.search(hf_joined) or PHONE_RE.search(hf_joined):
            info["header_footer_contact"] = True

    # Detect text boxes in body XML
    txbx = d.element.body.xpath(".//*[local-name()='txbxContent']")
    info["text_boxes"] = len(txbx)

    lines: List[str] = []
    hidden_hits: List[str] = []

    def inspect_para(p: Any) -> None:
        t = p.text.strip()
        if t:
            lines.append(t)
        for run in p.runs:
            rtxt = (run.text or "").strip()
            if not rtxt or not re.search(r"[A-Za-z]{3,}", rtxt):
                continue
            is_white = False
            if run.font.color and run.font.color.rgb:
                rgb_hex = str(run.font.color.rgb).upper()
                if len(rgb_hex) == 6:
                    r, g, b = int(rgb_hex[0:2], 16), int(rgb_hex[2:4], 16), int(rgb_hex[4:6], 16)
                    if r >= 242 and g >= 242 and b >= 242:
                        is_white = True
            is_micro = bool(run.font.size and run.font.size.pt < 4.5)
            is_vanish = bool(run.font.hidden)
            if is_white or is_micro or is_vanish:
                tags = []
                if is_white:
                    tags.append("white-font")
                if is_micro and run.font.size:
                    tags.append(f"micro({run.font.size.pt:.1f}pt)")
                if is_vanish:
                    tags.append("hidden-attr")
                hidden_hits.append(f"[{'+'.join(tags)}]: {rtxt[:120]}")

    for p in d.paragraphs:
        inspect_para(p)

    for tbl in d.tables:
        for row in tbl.rows:
            row_cells: List[str] = []
            for cell in row.cells:
                if cell.tables:
                    info["nested_tables"] += len(cell.tables)
                ct = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                if ct and ct not in row_cells:
                    row_cells.append(ct)
                for p in cell.paragraphs:
                    inspect_para(p)
            if row_cells:
                lines.append(" | ".join(row_cells))

    # Also extract text inside textboxes so injection scanner still sees it
    for tb in txbx:
        tb_txt = " ".join(tb.itertext()).strip()
        if tb_txt:
            lines.append(tb_txt)

    info["text"] = "\n".join(lines)
    info["hidden_text_hits"] = hidden_hits[:10]
    wc = len(re.findall(r"\w+", info["text"]))
    info["pages"] = max(1, int(round(wc / 475.0))) if wc else 0
    return info


def extract_text_file(path: Path) -> Dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    wc = len(re.findall(r"\w+", raw))
    return {
        "ext": path.suffix.lower(),
        "size_bytes": path.stat().st_size,
        "text": raw,
        "pages": max(1, int(round(wc / 475.0))) if wc else 0,
        "paper": "n/a",
        "rasterised": False,
        "multi_column": False,
        "images": 0,
        "header_footer_contact": False,
        "hidden_text_hits": [],
        "split_headings": [],
        "tables": 0,
        "nested_tables": 0,
        "text_boxes": 0,
    }


def load_document(path: Path) -> Dict[str, Any]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext == ".docx":
        return extract_docx(path)
    if ext in (".md", ".txt"):
        return extract_text_file(path)
    raise ValueError(f"Unsupported file type: {ext}")


def redact_text(text: str, cand_id: str, name_guess: str = "") -> str:
    out = EMAIL_RE.sub("[REDACTED-EMAIL]", text)
    out = URL_RE.sub("[REDACTED-URL]", out)
    out = PHONE_RE.sub("[REDACTED-PHONE]", out)
    if name_guess and len(name_guess.strip()) >= 3:
        parts = [p for p in re.split(r"[\s_\-]+", name_guess.strip()) if len(p) >= 3]
        for part in parts:
            out = re.sub(rf"\b{re.escape(part)}\b", cand_id, out, flags=re.I)
    # Mask explicit PII lines
    redacted_lines: List[str] = []
    for line in out.splitlines():
        if re.search(r"^\s*(?:\*{0,2})(?:date\s+of\s+birth|d\.?o\.?b|marital\s+status|religion|agama|nationality|nric|ssn|ktp|nik|address)\b", line, re.I):
            redacted_lines.append("[REDACTED-PII-LINE]")
        else:
            redacted_lines.append(line)
    return "\n".join(redacted_lines)


def guess_candidate_name(text: str, filename: str) -> str:
    for line in text.splitlines()[:8]:
        s = re.sub(r"^#+\s*", "", line).strip()
        s = re.sub(r"^(?:cv|resume|curriculum\s+vitae)\s*[-–—:|]*\s*", "", s, flags=re.I).strip()
        if 3 <= len(s) <= 50 and not EMAIL_RE.search(s) and not PHONE_RE.search(s) and len(s.split()) <= 5:
            return s
    return Path(filename).stem


def extract_jd_keywords(jd_text: str) -> List[str]:
    """Extract high-signal technical, domain, standard, and role keywords from a JD."""
    found: Counter = Counter()

    # 1. Standards & technical codes (e.g. IEC 61850, IEEE 80, ISO 9001, 150 kV, API 500, AWS, SQL, C++)
    for m in re.finditer(r"\b(?:IEC|IEEE|ISO|ANSI|NFPA|API|ASME|ASHRAE|CIGRE|SPLN|DEP|PTS)\s*[A-Z0-9\-/\.]{2,14}\b", jd_text):
        found[re.sub(r"\s+", " ", m.group(0).strip())] += 4
    for m in re.finditer(r"\b\d+(?:/\d+)?\s*(?:kV|MW|MVA|GW)\b", jd_text):
        found[re.sub(r"\s+", " ", m.group(0).strip())] += 3

    # 2. Tech tokens with punctuation or uppercase acronyms (C++, C#, .NET, CI/CD, Node.js, GIS, AIS, SCADA, ETAP, LLM)
    for m in re.finditer(r"\b(?:[A-Za-z][A-Za-z0-9]*(?:\+\+|#|\.js|\.py|\.net|/[A-Za-z0-9]+)|[A-Z]{2,8}(?:\d{1,3})?)\b", jd_text):
        tok = m.group(0)
        if tok.lower() not in STOPWORDS and len(tok) >= 2 and not tok.isdigit():
            found[tok] += 3

    # 3. Domain bigrams (lowercase meaningful pairs)
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9\-+#/\.]{1,}", jd_text)
    clean_toks = [t.strip(".,;:") for t in tokens]
    for i in range(len(clean_toks) - 1):
        a, b = clean_toks[i].lower(), clean_toks[i + 1].lower()
        if (
            len(a) >= 3 and len(b) >= 3
            and a not in STOPWORDS and b not in STOPWORDS
            and not a.isdigit() and not b.isdigit()
        ):
            phrase = f"{a} {b}"
            found[phrase] += 2

    # 4. Single meaningful words
    for t in clean_toks:
        tl = t.lower()
        if len(tl) >= 3 and tl not in STOPWORDS and not tl.isdigit():
            found[tl] += 1

    # Deduplicate case-insensitively, keeping best display casing, cap at top 35
    dedup: Dict[str, Tuple[str, int]] = {}
    for term, score in found.most_common(120):
        key = term.lower()
        if key in dedup:
            prev_disp, prev_score = dedup[key]
            # Prefer uppercase/mixed casing over all-lowercase
            disp = term if any(c.isupper() for c in term) else prev_disp
            dedup[key] = (disp, prev_score + score)
        else:
            dedup[key] = (term, score)

    # Prune unigrams already subsumed by a higher-scoring bigram/standard
    ranked = sorted(dedup.values(), key=lambda x: (-x[1], -len(x[0]), x[0].lower()))
    selected: List[str] = []
    selected_lower: List[str] = []
    for disp, _sc in ranked:
        dl = disp.lower()
        if " " not in dl and any(dl in s.split() for s in selected_lower if " " in s):
            continue
        selected.append(disp)
        selected_lower.append(dl)
        if len(selected) >= 30:
            break
    return selected


def compute_keyword_coverage(cv_text: str, jd_keywords: List[str]) -> Dict[str, Any]:
    if not jd_keywords:
        return {"coverage_pct": 0.0, "matched": [], "thin": [], "missing": [], "total_terms": 0}
    matched: List[str] = []
    thin: List[str] = []
    missing: List[str] = []
    for kw in jd_keywords:
        pat = re.compile(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", re.I)
        hits = len(pat.findall(cv_text))
        if hits >= 2:
            matched.append(kw)
        elif hits == 1:
            thin.append(kw)
        else:
            missing.append(kw)
    present_count = len(matched) + len(thin)
    pct = round(100.0 * present_count / len(jd_keywords), 1)
    return {
        "coverage_pct": pct,
        "present_count": present_count,
        "total_terms": len(jd_keywords),
        "matched": matched,
        "thin": thin,
        "missing": missing,
    }


def parse_timeline(text: str) -> Dict[str, Any]:
    ranges: List[Tuple[int, int, str]] = []
    today = datetime.date.today()
    cur_ym = today.year * 12 + today.month
    for m in DATE_RANGE_RE.finditer(text):
        sy = int(m.group("s_yr"))
        sm = 1
        if m.group("s_mnum"):
            sm = int(m.group("s_mnum"))
        elif m.group("s_mon"):
            sm = MONTH_MAP.get(m.group("s_mon").strip().rstrip(".").lower(), 1)

        if m.group("present"):
            ey, em = today.year, today.month
        else:
            ey = int(m.group("e_yr"))
            em = 12
            if m.group("e_mnum"):
                em = int(m.group("e_mnum"))
            elif m.group("e_mon"):
                em = MONTH_MAP.get(m.group("e_mon").strip().rstrip(".").lower(), 12)

        s_val = sy * 12 + sm
        e_val = ey * 12 + em
        if 1970 * 12 <= s_val <= e_val <= cur_ym + 24:
            ranges.append((s_val, e_val, m.group(0).strip()))

    # Check reverse-chronological order among distinct spans
    out_of_order = False
    if len(ranges) >= 2:
        starts = [r[0] for r in ranges]
        # Allow minor inversions from education dates at bottom, check first 5 ranges
        top = starts[:5]
        inversions = sum(1 for i in range(len(top) - 1) if top[i] < top[i + 1] - 12)
        if inversions >= 2:
            out_of_order = True

    # Detect gaps > 6 months between sorted intervals
    gaps: List[str] = []
    if len(ranges) >= 2:
        merged = sorted(ranges, key=lambda x: x[0])
        prev_end = merged[0][1]
        for s_val, e_val, _raw in merged[1:]:
            if s_val - prev_end > 6:
                gap_mo = s_val - prev_end
                gaps.append(
                    f"{prev_end // 12}-{(prev_end % 12) or 12:02d} to {s_val // 12}-{(s_val % 12) or 12:02d} (~{gap_mo} months)"
                )
            prev_end = max(prev_end, e_val)

    return {
        "date_ranges_found": len(ranges),
        "reverse_chronological_ok": not out_of_order,
        "potential_gaps": gaps[:5],
    }


def audit_single_cv(
    path: Path,
    market_key: str,
    jd_keywords: Optional[List[str]] = None,
    redact: bool = False,
    cand_id: Optional[str] = None,
) -> Dict[str, Any]:
    doc = load_document(path)
    raw_text = doc["text"]
    name_guess = guess_candidate_name(raw_text, path.name)
    display_label = cand_id if (redact and cand_id) else path.name

    # Keep full text (including hidden spans) for integrity scan BEFORE redaction
    scan_text = raw_text + "\n" + "\n".join(doc["hidden_text_hits"])

    # 1. Integrity & prompt-injection scan
    integrity_flags: List[str] = []
    for pat in PROMPT_INJECTION_PATTERNS:
        for m in pat.finditer(scan_text):
            snippet = m.group(0).strip().replace("\n", " ")[:140]
            if redact:
                snippet = redact_text(snippet, cand_id or "CAND", name_guess)
            integrity_flags.append(f"Prompt-injection text detected: \"{snippet}\"")
    invis = INVISIBLE_CHARS_RE.findall(raw_text)
    if invis:
        integrity_flags.append(f"Invisible Unicode characters detected ({len(invis)} chars)")
    for h in doc["hidden_text_hits"]:
        snippet = redact_text(h, cand_id or "CAND", name_guess) if redact else h
        integrity_flags.append(f"Hidden/micro/white text span: {snippet}")

    # 2. Section detection
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    sections_found: Set[str] = set()
    for ln in lines:
        for sec_name, pat in SECTION_PATTERNS.items():
            if pat.match(ln):
                sections_found.add(sec_name)
    # Fallback loose check for inline headings
    if "experience" not in sections_found and re.search(r"\b(?:work|professional)\s+experience\b", raw_text, re.I):
        sections_found.add("experience")
    if "skills" not in sections_found and re.search(r"^#{1,3}\s*.*skills", raw_text, re.I | re.M):
        sections_found.add("skills")

    has_email = bool(EMAIL_RE.search(raw_text))
    has_phone = bool(PHONE_RE.search(raw_text))
    has_linkedin = bool(re.search(r"linkedin\.com/in/", raw_text, re.I))

    # 3. career-ops markdown compatibility check (for .md files)
    career_ops_warnings: List[str] = []
    if doc["ext"] == ".md":
        if not re.search(r"^##\s+(?:Work Experience|Experience|Professional Experience|Employment History|Work History)\b", raw_text, re.M):
            career_ops_warnings.append("Missing career-ops canonical Experience heading (e.g. '## Work Experience').")
        if not re.search(r"^###\s+.+", raw_text, re.M):
            career_ops_warnings.append("No '### Company — Location' role headings found for career-ops parsers.")
        if not re.search(r"^\*\*[^*\n]+\*\*\s*$", raw_text, re.M):
            career_ops_warnings.append("No standalone bold '**Title**' lines found under roles.")
        if not re.search(r"^##\s+.*Skills", raw_text, re.I | re.M):
            career_ops_warnings.append("No '## Skills' heading found for jd-skill-gap.mjs.")

    # 4. Bullets & content quality
    bullet_lines: List[str] = []
    for ln in lines:
        if re.match(r"^(?:[-*•▪▫◦–—]|➢|➤|\d+\.)\s+\S", ln):
            cleaned = re.sub(r"^(?:[-*•▪▫◦–—]|➢|➤|\d+\.)\s+", "", ln).strip()
            if len(cleaned.split()) >= 4:
                bullet_lines.append(cleaned)

    word_count = len(re.findall(r"\w+", raw_text))
    bullet_count = len(bullet_lines)
    quantified_bullets = sum(1 for b in bullet_lines if QUANT_RE.search(b))
    long_bullets = [b for b in bullet_lines if len(b.split()) > 35]
    weak_bullets: List[str] = []
    strong_verb_bullets = 0
    first_person_bullets = 0
    for b in bullet_lines:
        bl = b.lower()
        first_word = re.sub(r"[^a-z]", "", bl.split()[0]) if bl.split() else ""
        if any(bl.startswith(w) for w in WEAK_OPENERS):
            weak_bullets.append(b[:100])
        elif first_word in STRONG_VERBS:
            strong_verb_bullets += 1
        if re.search(r"\b(?:i|my|me|myself)\b", b):
            first_person_bullets += 1

    cliches_found = sorted({c for c in CLICHES if re.search(r"\b" + re.escape(c) + r"\b", raw_text, re.I)})
    placeholders_found: List[str] = []
    for pat in PLACEHOLDER_PATTERNS:
        for m in pat.finditer(raw_text):
            placeholders_found.append(m.group(0))

    # 5. Market-norm & PII checks
    mkt = MARKETS[market_key]
    market_warnings: List[str] = []
    pii_hits = [label for label, pat in PII_PATTERNS if pat.search(raw_text)]
    if pii_hits and mkt["strict_no_pii"]:
        market_warnings.append(
            f"Personal/protected data found ({', '.join(pii_hits)}) — avoid in {mkt['name']} market."
        )
    elif pii_hits:
        market_warnings.append(
            f"Personal fields present ({', '.join(pii_hits)}) — verify whether strictly required by employer; omit for MNC/tech roles."
        )
    if doc["images"] > 0 and mkt["strict_no_pii"]:
        market_warnings.append(
            f"Embedded image(s) detected ({doc['images']}) — omit profile photos in {mkt['name']} market."
        )
    if doc["paper"] not in ("unknown", "n/a") and doc["paper"] != mkt["paper"]:
        market_warnings.append(
            f"Paper size is {doc['paper'].upper()}, expected {mkt['paper'].upper()} for {mkt['name']} market."
        )
    if doc["pages"] > mkt["warn_pages"]:
        market_warnings.append(
            f"Length is {doc['pages']} pages (typical cap for {mkt['name']} is {mkt['max_pages']} pages)."
        )

    # 6. ATS Parseability Score (deterministic structural rubric, 0–100)
    ats_score = 100
    ats_issues: List[Dict[str, Any]] = []

    def deduct(pts: int, severity: str, msg: str) -> None:
        nonlocal ats_score
        ats_score = max(0, ats_score - pts)
        ats_issues.append({"severity": severity, "deduction": pts, "issue": msg})

    if doc["rasterised"]:
        deduct(60, "CRITICAL", "PDF appears scanned/rasterised (<80 selectable chars/page) — ATS cannot read it.")
    if doc["multi_column"]:
        deduct(15, "HIGH", "Multi-column layout detected — ATS parsers may scramble reading order.")
    if doc["nested_tables"] > 0:
        deduct(15, "HIGH", f"Nested tables detected ({doc['nested_tables']}) — breaks ATS table extraction.")
    elif doc["tables"] > 0:
        deduct(8, "MEDIUM", f"Layout table(s) detected ({doc['tables']}) — prefer single-column paragraphs.")
    if doc["text_boxes"] > 0:
        deduct(12, "HIGH", f"Floating text box(es) detected ({doc['text_boxes']}) — many ATS parsers skip text boxes.")
    if doc["header_footer_contact"]:
        deduct(10, "HIGH", "Contact info appears in page header/footer — ATS parsers often ignore headers/footers.")
    if doc["split_headings"]:
        deduct(8, "MEDIUM", f"Letter-spaced / split-glyph heading(s) found ({doc['split_headings'][0]}) — breaks section detection.")
    if "experience" not in sections_found:
        deduct(15, "HIGH", "Standard Experience section header not detected.")
    if "skills" not in sections_found:
        deduct(8, "MEDIUM", "Standard Skills section header not detected.")
    if "education" not in sections_found:
        deduct(5, "LOW", "Standard Education section header not detected.")
    if not has_email:
        deduct(8, "HIGH", "No email address detected in main body text.")
    if invis:
        deduct(10, "HIGH", f"Invisible Unicode markers present ({len(invis)} chars) — run clean-markers.mjs audit.")
    if doc["hidden_text_hits"]:
        deduct(20, "CRITICAL", f"Hidden/white/micro text detected ({len(doc['hidden_text_hits'])} spans) — ATS & integrity red flag.")
    if doc["size_bytes"] > 2 * 1024 * 1024:
        deduct(5, "MEDIUM", f"File size {doc['size_bytes'] / (1024*1024):.2f} MB exceeds 2 MB portal safety limit.")
    if doc["paper"] not in ("unknown", "n/a") and doc["paper"] != mkt["paper"]:
        deduct(4, "LOW", f"Paper size mismatch ({doc['paper'].upper()} vs {mkt['paper'].upper()}).")

    timeline = parse_timeline(raw_text)
    kw_report = compute_keyword_coverage(raw_text, jd_keywords) if jd_keywords else None

    result: Dict[str, Any] = {
        "candidate_label": display_label,
        "source_file": cand_id if (redact and cand_id) else str(path),
        "redacted": redact,
        "format": doc["ext"],
        "size_kb": round(doc["size_bytes"] / 1024.0, 1),
        "pages": doc["pages"],
        "paper": doc["paper"],
        "word_count": word_count,
        "ats_score": ats_score,
        "ats_issues": ats_issues,
        "integrity_flags": integrity_flags,
        "sections_detected": sorted(sections_found),
        "contact_signals": {
            "email": has_email,
            "phone": has_phone,
            "linkedin": has_linkedin,
        },
        "content_quality": {
            "bullet_count": bullet_count,
            "quantified_bullets": quantified_bullets,
            "quantified_pct": round(100.0 * quantified_bullets / bullet_count, 1) if bullet_count else 0.0,
            "strong_verb_bullets": strong_verb_bullets,
            "weak_opener_count": len(weak_bullets),
            "weak_opener_samples": [redact_text(w, cand_id or "CAND", name_guess) if redact else w for w in weak_bullets[:4]],
            "long_bullet_count": len(long_bullets),
            "first_person_bullet_count": first_person_bullets,
            "cliches_found": cliches_found,
            "placeholders_found": sorted(set(placeholders_found)),
        },
        "timeline": timeline,
        "market_warnings": market_warnings,
        "career_ops_warnings": career_ops_warnings,
        "jd_keyword_coverage": kw_report,
    }
    if redact:
        result["redacted_preview"] = redact_text(raw_text[:1200], cand_id or "CAND", name_guess)
    return result


def collect_cv_files(inputs: List[str]) -> List[Path]:
    files: List[Path] = []
    for item in inputs:
        p = Path(item)
        if not p.exists():
            raise FileNotFoundError(f"Path not found: {item}")
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS and not child.name.startswith("~$"):
                    files.append(child)
        elif p.is_file():
            if p.suffix.lower() not in SUPPORTED_EXTS:
                raise ValueError(f"Unsupported CV extension: {p.name}")
            files.append(p)
    return files


def render_markdown(reports: List[Dict[str, Any]], market_key: str, jd_path: Optional[str], redact: bool) -> str:
    lines: List[str] = []
    mkt = MARKETS[market_key]
    lines.append("# Deterministic CV Audit Report")
    lines.append("")
    lines.append(f"- **Market:** {mkt['name']} (`{market_key}`, expected paper: `{mkt['paper'].upper()}`)")
    lines.append(f"- **CVs audited:** {len(reports)}")
    lines.append(f"- **Blind / Redacted mode:** {'YES' if redact else 'NO'}")
    if jd_path:
        lines.append(f"- **JD reference:** `{Path(jd_path).name}` *(keyword coverage is advisory evidence only — never the hiring verdict, and never fabricate missing keywords)*")
    lines.append("")

    if len(reports) > 1:
        lines.append("## Pre-Screen Evidence Comparison Table")
        lines.append("")
        hdr = "| Candidate | Format | Pages | ATS /100 | Quantified Bullets | Integrity Flags |"
        sep = "|---|---|---:|---:|---:|---:|"
        if jd_path:
            hdr += " JD Keyword Coverage (Advisory) |"
            sep += "---:|"
        lines.append(hdr)
        lines.append(sep)
        for r in reports:
            cq = r["content_quality"]
            row = (
                f"| {r['candidate_label']} | {r['format']} | {r['pages']} | **{r['ats_score']}** "
                f"| {cq['quantified_bullets']}/{cq['bullet_count']} ({cq['quantified_pct']}%) "
                f"| {len(r['integrity_flags'])} |"
            )
            if jd_path and r["jd_keyword_coverage"]:
                row += f" {r['jd_keyword_coverage']['coverage_pct']}% |"
            lines.append(row)
        lines.append("")

    for r in reports:
        lines.append(f"## {r['candidate_label']}")
        lines.append("")
        lines.append(
            f"- **Format:** `{r['format']}` | **Size:** {r['size_kb']} KB | **Pages:** {r['pages']} "
            f"| **Paper:** `{r['paper']}` | **Words:** {r['word_count']}"
        )
        lines.append(f"- **ATS Parseability Score (structural):** **{r['ats_score']}/100**")
        lines.append(f"- **Sections detected:** {', '.join(r['sections_detected']) if r['sections_detected'] else 'None'}")
        cs = r["contact_signals"]
        lines.append(f"- **Contact signals:** Email={'Yes' if cs['email'] else 'No'}, Phone={'Yes' if cs['phone'] else 'No'}, LinkedIn={'Yes' if cs['linkedin'] else 'No'}")
        lines.append("")

        if r["integrity_flags"]:
            lines.append("### Integrity & Untrusted-Content Anomalies")
            for f in r["integrity_flags"]:
                lines.append(f"- **[FLAG]** {f}")
            lines.append("")

        lines.append("### ATS Structural Findings")
        if r["ats_issues"]:
            for iss in r["ats_issues"]:
                lines.append(f"- **[{iss['severity']} -{iss['deduction']}]** {iss['issue']}")
        else:
            lines.append("- No structural ATS issues detected.")
        lines.append("")

        cq = r["content_quality"]
        lines.append("### Content Quality Signals")
        lines.append(f"- Bullets detected: **{cq['bullet_count']}** | Quantified: **{cq['quantified_bullets']} ({cq['quantified_pct']}%)** | Strong action-verb openers: **{cq['strong_verb_bullets']}**")
        lines.append(f"- Weak duty openers: **{cq['weak_opener_count']}** | Overlong bullets (>35 words): **{cq['long_bullet_count']}** | First-person pronouns in bullets: **{cq['first_person_bullet_count']}**")
        if cq["weak_opener_samples"]:
            lines.append("- Weak opener samples:")
            for s in cq["weak_opener_samples"]:
                lines.append(f"  - `{s}`")
        if cq["cliches_found"]:
            lines.append(f"- Clichés to cut: {', '.join(cq['cliches_found'])}")
        if cq["placeholders_found"]:
            lines.append(f"- **[CRITICAL]** Placeholders left in text: {', '.join(cq['placeholders_found'])}")
        lines.append("")

        tl = r["timeline"]
        lines.append("### Timeline Signals")
        lines.append(f"- Date ranges found: {tl['date_ranges_found']} | Reverse-chronological check: {'OK' if tl['reverse_chronological_ok'] else 'CHECK ORDER'}")
        if tl["potential_gaps"]:
            lines.append("- Gaps >6 months (neutral probe — never assume negative): " + "; ".join(tl["potential_gaps"]))
        lines.append("")

        if r["market_warnings"]:
            lines.append("### Market-Norm Warnings")
            for w in r["market_warnings"]:
                lines.append(f"- {w}")
            lines.append("")

        if r["career_ops_warnings"]:
            lines.append("### career-ops Compatibility Warnings")
            for w in r["career_ops_warnings"]:
                lines.append(f"- {w}")
            lines.append("")

        if r["jd_keyword_coverage"]:
            kw = r["jd_keyword_coverage"]
            lines.append("### JD Keyword Coverage (Advisory Only)")
            lines.append(f"- Coverage: **{kw['coverage_pct']}%** ({kw['present_count']}/{kw['total_terms']} extracted JD terms)")
            if kw["matched"]:
                lines.append(f"- **Well-covered (2+ mentions):** {', '.join(kw['matched'])}")
            if kw["thin"]:
                lines.append(f"- **Thin (1 mention):** {', '.join(kw['thin'])}")
            if kw["missing"]:
                lines.append(f"- **Not found in CV:** {', '.join(kw['missing'])}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic CV ATS, content, integrity, and JD keyword auditor.")
    parser.add_argument("--cv", nargs="+", required=True, help="CV file(s) or directory containing CVs (.pdf, .docx, .md, .txt)")
    parser.add_argument("--jd", default=None, help="Optional JD file (.md, .txt, .pdf, .docx) for advisory keyword coverage")
    parser.add_argument("--market", default="global", choices=sorted(MARKETS.keys()), help="Target hiring market")
    parser.add_argument("--redact", action="store_true", help="Blind screening mode: mask candidate identity as CAND-###")
    parser.add_argument("--format", dest="fmt", default="md", choices=["md", "json"], help="Output format")
    parser.add_argument("--out", default=None, help="Optional output file path")
    args = parser.parse_args(argv)

    try:
        cv_files = collect_cv_files(args.cv)
        if not cv_files:
            print("Error: No supported CV files (.pdf, .docx, .md, .txt) found.", file=sys.stderr)
            return 2

        jd_keywords: Optional[List[str]] = None
        if args.jd:
            jd_path = Path(args.jd)
            if not jd_path.is_file():
                print(f"Error: JD file not found: {args.jd}", file=sys.stderr)
                return 2
            jd_doc = load_document(jd_path)
            jd_keywords = extract_jd_keywords(jd_doc["text"])

        reports: List[Dict[str, Any]] = []
        for idx, cv_path in enumerate(cv_files, start=1):
            cand_id = f"CAND-{idx:03d}" if args.redact else None
            reports.append(audit_single_cv(cv_path, args.market, jd_keywords, args.redact, cand_id))

        if args.fmt == "json":
            output = json.dumps(
                {
                    "market": args.market,
                    "redacted": args.redact,
                    "jd_file": Path(args.jd).name if args.jd else None,
                    "results": reports,
                },
                indent=2,
                ensure_ascii=False,
            ) + "\n"
        else:
            output = render_markdown(reports, args.market, args.jd, args.redact)

        if args.out:
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
