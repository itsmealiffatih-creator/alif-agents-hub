# PDF Redline Markup Standards & JSON Schema (`ee-pdf-review-markup`)

This reference documents the EPC electrical engineering redlining standard and the exact JSON schema accepted by `scripts/pdf_markup_engine.py annotate`.

---

## 1. EPC Color & Severity Convention

All review markups follow `Ir. Lead EE` Checker Review severity tiers so engineers recognize urgency at a glance on any drawing or report:

| Severity Key | Aliases | Border / Arrow / Text | Box Fill Tint | Highlight Tint | Usage |
|---|---|---|---|---|---|
| `HOLD` | `SAFETY`, `CRITICAL`, `RED` | `#C21C1C` (Deep Red) | `#FFEBEE` | `#FFB8BF` | Safety hazard (CT open-circuit, back-feed, Ex non-compliance, arc flash), statutory/grid-code breach, fatal design error |
| `MAJOR` | `ORANGE` | `#D94705` (Vivid Orange) | `#FFF3E0` | `#FFD69E` | Equipment rating mismatch, protection stability/grading error, constructability conflict, client spec non-compliance |
| `MINOR` | `CLARIFICATION`, `YELLOW`, `AMBER` | `#A37A00` (Dark Amber) | `#FFFDE3` | `#FFF28C` | Missing assumption, TBC placeholder, cross-reference mismatch, typo in tag/rating |
| `REC` | `EDITORIAL`, `GREEN` | `#217A2E` (Engineering Green) | `#E8F7E8` | `#C2EDC4` | Best-practice recommendation, optimization, editorial improvement, verified/accepted closure |
| `INFO` | `VERIFIED`, `QUERY`, `BLUE` | `#145CB8` (EPC Blue) | `#E3F2FD` | `#BADEFD` | Information note, back-check verification, clarification query |

Custom colors can override severity defaults on any item using `"color": "#RRGGBB"` and `"fill_color": "#RRGGBB"`.

---

## 2. Top-Level `markups.json` Schema

```json
{
  "reviewer": "Ir. Lead EE",
  "review_date": "2026-12-09",
  "doc_ref": "JKT03-E-SLD-0001 Rev A",
  "disposition": "REVISE & RESUBMIT",
  "coords": "pct",
  "default_fontsize": 8.5,
  "default_box_width": 215,
  "stamp": {
    "enabled": true,
    "page": 1,
    "position": "top-right",
    "disposition": "REVISE & RESUBMIT",
    "note": "Resolve HOLD items C-01 before IFC issue."
  },
  "markups": [ ... ]
}
```

### Top-Level Fields
- `reviewer` *(string, default `"Ir. Lead EE"`)*: Written to PDF annotation author (`title`) and stamp.
- `review_date` *(string, default today ISO)*: Shown on the disposition stamp.
- `doc_ref` *(string, optional)*: Document number / Task ID shown on the stamp & optional RCS page.
- `disposition` *(string)*: One of `APPROVED`, `APPROVED WITH COMMENTS`, `REVISE & RESUBMIT`, `REJECTED - HOLD`, `FOR INFORMATION`.
- `coords` *(`"pt"` | `"pct"`, default `"pt"`)*:
  - `"pt"`: PDF points from top-left `(0, 0)` (A4 portrait = `595 x 842 pt`; A3 landscape = `1191 x 842 pt`).
  - `"pct"`: Percentage `0..100` of page width/height — **strongly recommended for CAD drawings, SLDs, and scanned PDFs** after reading the `--render-grid` preview!
- `default_fontsize` *(float, default `8.5`)*: Font size in points (`7.5–9.0` for A4 reports; `9.0–12.0` for large A1/A0 drawings).
- `default_box_width` *(float, default `215`)*: Default callout box width in PDF points.
- `stamp` *(object, optional)*: Adds a Page-1 Review Disposition Banner (`position`: `"top-right"`, `"top-left"`, `"bottom-right"`, `"bottom-left"`, or explicit `"rect": [x0, y0, x1, y1]`).

---

## 3. Markup Item Types & Fields

Common fields supported on every markup item:
- `id`: Comment tag, e.g. `"C-01"` (auto-numbered if omitted)
- `type`: `"callout"` | `"cloud"` | `"rect"` | `"ellipse"` | `"arrow"` | `"textbox"` | `"highlight"` | `"underline"` | `"strikeout"` | `"note"` | `"stamp"`
- `page`: 1-based page number (default `1`)
- `severity`: `"HOLD"` | `"MAJOR"` | `"MINOR"` | `"REC"` | `"INFO"`
- `title`: Short headline appended to header `[C-01 | HOLD] <title>`
- `comment` *(or `text`)*: Concise, self-contained technical finding
- `ref` *(or `standard`)*: Verified standard clause or project spec reference
- `action` *(or `recommendation`)*: Clear required corrective action
- `coords`: Optional per-item override (`"pt"` or `"pct"`)
- `fontsize`, `border_width`, `box_width`, `color`, `fill_color`

### Target Anchoring (Choose One)
1. **Text Anchor (best for reports, specs, datasheets, calculation sheets)**:
   ```json
   "anchor_text": "BIL 650 kV",
   "occurrence": 1,
   "regex": false
   ```
2. **Target Rectangle (best for symbols, title blocks, table cells, CAD areas)**:
   ```json
   "target_rect": [12.0, 28.0, 26.0, 36.0]
   ```
3. **Target Point (exact arrow tip on a line, terminal, or breaker symbol)**:
   ```json
   "target_point": [42.5, 51.0]
   ```

### Box Placement (Optional)
- Omit `box_rect` to let the engine auto-place the box in clear space with automatic vertical collision avoidance, guided by `"box_side": "auto" | "right" | "left" | "top" | "bottom"`.
- Or specify exact `"box_rect": [x0, y0, x1, y1]` (height auto-expands if text needs more vertical space so text never clips).

### Type-Specific Options
- **`callout`**:
  - `"target_highlight": true` — also highlights `anchor_text` / `target_rect`
  - `"target_cloud": true` — also draws a redline revision cloud around `target_rect`
  - `"target_rect_outline": true` — also draws a crisp rectangle around `target_rect`
- **`cloud` / `rect` / `ellipse`**:
  - Accepts `target_rect`, `rect`, `anchor_text`, or (for `cloud`) custom polygon `"points": [[x1,y1], [x2,y2], ...]`
  - `"with_callout": true` *(default `true` when `comment` is present)* — pairs the shape with a visible callout box + leader arrow!
  - `"pad": 4.0` — extra padding (pt) around target rect
- **`arrow`**:
  - `"start": [x, y]` (tail), `"end": [x, y]` (arrowhead tip), `"line_width": 1.8`
  - If `comment`/`title` is supplied, also places a labeled textbox at the arrow tail (`start`) or explicit `box_rect`.
- **`textbox`**:
  - `"rect"` / `"box_rect": [x0, y0, x1, y1]` OR `"origin": [x, y]` + `"box_width"`
- **`highlight` / `underline` / `strikeout`**:
  - Anchored by `anchor_text` or `target_rect`.
  - `"with_callout": true` *(default `true` when `comment` is present)* — adds a visible callout box pointing to the highlighted text so the reader sees the comment immediately without clicking!
- **`note`**:
  - `"point"` / `"target_point"` or `"anchor_text"`, `"icon": "Comment" | "Note" | "Help" | "Insert"`

---

## 4. Layout Best Practices by Engineering Document Type

1. **A4 Reports, Specifications, Datasheets & Calculation Sheets**:
   - Prefer `"anchor_text"` + `"type": "callout"` (with `"target_highlight": true`) or `"type": "highlight"` (`with_callout: true`).
   - Keep `box_width` around `190–225 pt` and `fontsize` `8.0–8.5 pt`.
   - Use `"box_side": "right"` or `"auto"` to keep callouts neatly stacked along the right margin without covering body text.
2. **A3 / A1 / A0 CAD Drawings, SLDs, Schematics & Panel Layouts**:
   - Run `inspect --render-grid` first and inspect the gridded PNGs visually.
   - Set `"coords": "pct"` and use `"type": "cloud"` (around bays, busbars, CT/VT circuits, or title blocks) or `"type": "callout"` pointing directly to equipment tags (`CB-150-01`, `CT-1`, `87B`).
   - Place callout boxes in open whitespace margins (top/bottom/right corridors) rather than on top of busbars or wiring lines!
   - On large A1/A0 sheets (width > 1400 pt), scale `default_fontsize` up to `11–14 pt` and `default_box_width` to `280–360 pt` so comments are readable when viewing the full sheet.
3. **PDF Viewer Compatibility**:
   - All annotations created by `pdf_markup_engine.py` are standard ISO 32000 PDF native annotations (`FreeText`, `Line`, `Square`, `Circle`, `Polygon`, `Highlight`, `Underline`, `StrikeOut`, `Text`) with appearance streams generated by PyMuPDF.
   - They display immediately and remain fully selectable, movable, filterable by Author (`Ir. Lead EE`) / Subject (`[C-01] HOLD`), and reply-enabled in **Adobe Acrobat**, **Bluebeam Revu**, **Foxit PDF Editor**, **PDF-XChange**, **Microsoft Edge**, and **Google Chrome**.
