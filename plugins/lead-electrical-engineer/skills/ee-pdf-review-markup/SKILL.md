---
name: ee-pdf-review-markup
description: >-
  Review electrical engineering PDF deliverables (SLDs, schematics, datasheets,
  specifications, calculations, study reports, layouts, vendor documents) and
  revert a redlined copy (`<name>_REVIEWED.pdf`) containing native, editable PDF
  comment markups — callout boxes with leader arrows, standalone arrows, textboxes,
  revision clouds, rectangles/ellipses, text highlights/strikeouts, sticky notes,
  and an EPC Review Disposition Stamp — plus pixel-exact cropped screenshots with
  live comments rendered directly from the real PDF (never redrawing or inventing
  symbols). Activate whenever reviewing, auditing, redlining, commenting on,
  cropping/screenshotting, or back-checking any `.pdf` engineering document or
  executing `/review` on a PDF.
---

# Electrical Engineering PDF Review & Redline Markup (`ee-pdf-review-markup`)

When reviewing any `.pdf` electrical engineering document or drawing, **never return comments ONLY in chat or a separate file**. Always **review and revert a redlined copy of the `.pdf`** (`<original_stem>_REVIEWED.pdf`, preserving the original untouched) with **self-contained, native PDF comment markups** (arrows, callout textboxes, revision clouds, highlights, and a Page-1 disposition stamp) placed directly at the exact issue location on the relevant pages.

---

## Bundled Assets

- **PDF Markup Engine**: [pdf_markup_engine.py](./scripts/pdf_markup_engine.py) — PyMuPDF (`pymupdf` / `fitz`) CLI supporting `inspect`, `find-text`, `annotate`, `verify`, `render-qa`, `crop-comment`, and `extract-comments`.
- **Schema & EPC Redline Standards**: [pdf_markup_standards_and_schema.md](./references/pdf_markup_standards_and_schema.md) — Complete `markups.json` schema, color-coding, layout rules for CAD SLDs vs A4 reports, and viewer compatibility.
- **Worked Example Spec**: [sample_markups.json](./resources/sample_markups.json) — Example JSON covering `stamp`, `callout`, `cloud`, `arrow`, `textbox`, `highlight`, `rect`, `ellipse`, and `note`.

---

## Mandatory 6-Step PDF Review & Revert Workflow

### Step 1 — Inspect the Source PDF & Build Coordinate Map
Run `inspect` (with `--render-grid` for drawings, SLDs, schematics, layouts, or scanned PDFs):
```bash
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" inspect "<source.pdf>" --render-grid "<tmp_dir>/grid" --dpi 150
```
- For **text-based reports, datasheets, specifications, and calculations**, use `find-text` to get exact bounding boxes and anchor comments automatically via `"anchor_text"`:
  ```bash
  python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" find-text "<source.pdf>" --query "BIL" --json
  ```
- For **CAD drawings, SLDs, schematics, panel GAs, or scanned PDFs** (`is_scanned_or_vector_only: true`), inspect the rendered percentage-gridded PNGs (`*_grid.png`) visually to read exact `(x%, y%)` coordinates (`"coords": "pct"`).

### Step 2 — Execute Technical Engineering Review
Audit the PDF against:
- Active **Project Data Sheet (PDS)** & governing Standards Hierarchy (Statutory → Grid Code/Utility → Client Spec → IEC/IEEE → Good Practice).
- Relevant discipline skills (`ee-primary-hv`, `ee-mv-lv-oil-gas`, `ee-secondary-pc`, `ee-power-system-studies`, `ee-brownfield-lifecycle` checker review checklist).
- Verify any suspect calculations using the bundled Python engines (`hv_calcs.py`, `mvlv_calcs.py`, `secondary_calcs.py`, `power_studies.py`).

Classify every finding strictly by EPC severity (color-coded automatically by the engine):
| Severity | Color | Meaning |
|---|---|---|
| `HOLD` | Red (`#C21C1C`) | Safety hazard, statutory/grid-code violation, or fatal error — DO NOT ISSUE / ENERGIZE |
| `MAJOR` | Orange (`#D94705`) | Equipment rating, protection stability, constructability, or spec non-compliance |
| `MINOR` | Amber (`#A37A00`) | Missing assumption, TBC, cross-reference, or consistency issue |
| `REC` | Green (`#217A2E`) | Best practice, optimization, or editorial improvement |
| `INFO` | Blue (`#145CB8`) | Verification note, query, or reference callout |

### Step 3 — Author Self-Contained Markups (`markups.json`)
Every markup placed on the PDF MUST be **self-contained** so the user understands the issue immediately on the page without opening another file. Include in each item:
- `id` (`C-01`, `C-02`, ...), `severity`, `page`, `title`
- `comment` — clear concise technical finding
- `ref` — verified standard clause / spec section (never fabricate clause numbers!)
- `action` — exact required revision / resolution
- Choose the clearest markup visual for each situation:
  - **`callout`** *(preferred default)*: Bordered tinted textbox + colored leader arrow pointing straight to the target (supports `"target_highlight": true` or `"target_cloud": true`!).
  - **`cloud`**: Classic EPC revision cloud around a drawing zone/symbol on an SLD or layout, auto-paired with a leader arrow + callout textbox.
  - **`highlight` / `underline` / `strikeout`**: Highlights/strikes flawed text in reports/specs and auto-pairs a margin callout box so the comment is visible immediately without hovering.
  - **`arrow`**: Standalone directional arrow (`start` → `end`) with optional label textbox (ideal for pointing to phase/polarity/routing paths).
  - **`textbox`**: Standalone bordered note box (general comments, title-block checks, legends).
  - **`rect` / `ellipse`**: Clean box or circle around a symbol or table cell, auto-paired with a callout.
  - **`stamp`**: Page-1 **Engineering Review Disposition Banner** (`APPROVED`, `APPROVED WITH COMMENTS`, `REVISE & RESUBMIT`, `REJECTED - HOLD`) with auto-tallied severity counts.

See [pdf_markup_standards_and_schema.md](./references/pdf_markup_standards_and_schema.md) and [sample_markups.json](./resources/sample_markups.json) for full field definitions.

### Step 4 — Generate the Redlined PDF (Never Overwrite Original!)
Save the reviewed copy beside the original using `<original_stem>_REVIEWED.pdf` (or `<stem>_REVIEWED_RevX.pdf` if revisioned):
```bash
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" annotate --input "<source.pdf>" --spec "<markups.json>" --output "<source_stem>_REVIEWED.pdf"
```
- **Keep annotations native & editable by default** (do NOT pass `--flatten` unless the user explicitly asks for flattened markups), so the user can open the file in **Adobe Acrobat, Bluebeam Revu, Foxit, or Microsoft Edge**, filter comments in the Comments panel, move/edit boxes, or reply directly.
- Pass `--append-rcs` only if the user also wants an embedded summary index page appended at the back of the PDF.

### Step 5 — Programmatic Verification & Mandatory Visual QA
Never hand back an uninspected marked-up PDF! Run both checks:
```bash
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" verify "<source_stem>_REVIEWED.pdf"
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" render-qa "<source_stem>_REVIEWED.pdf" --out-dir "<tmp_dir>/qa" --pages annotated --dpi 150
```
Visually inspect every rendered QA PNG to verify:
1. Every arrow tip points directly to the intended symbol, value, or text (never floating in empty space).
2. No textbox is clipped, cut off at page edges, or covering critical drawing content/other comments.
3. Severity colors, comment IDs (`C-01`, `C-02`, ...), and Page-1 disposition stamp are crisp and legible.
4. If any visual issue is found, adjust coordinates/`box_side`/`box_rect` in `markups.json`, re-run `annotate`, `verify`, and `render-qa` until clean.

### Step 6 — Revert to User with Concise Summary
Deliver:
1. Clickable path to the reverted **`<source_stem>_REVIEWED.pdf`** (confirming the original `.pdf` is untouched).
2. Brief Review Disposition & severity count summary (`HOLD / MAJOR / MINOR / REC`).
3. Compact matching index (`C-01`, `C-02`, ...) pointing to page numbers, synced with `ee-task-tracker` if a project is active.

---

## Live-Comment Cropped Screenshots Directly From the Real PDF (MANDATORY RULE)

When the user asks for a **screenshot, crop, zoomed snippet, or live comment image** of a PDF drawing, SLD, schematic, datasheet, or report:
- **NEVER generate a new image with an image generator or redraw/sketch electrical symbols from scratch!**
- Always render/crop **directly from the actual provided `.pdf`** via `crop-comment`, overlaying native arrows/callout boxes/clouds/highlights right onto the original PDF graphics:

```bash
# 1. Crop around a specific text/tag + overlay live comment from markups.json (auto-expands to include callout box!)
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" crop-comment --input "<source.pdf>" --page 1 --anchor-text "BIL 650 kV" --spec "<markups.json>" --output "<name>_p01_comment_crop.png" --dpi 200

# 2. Crop a specific region on a CAD drawing/SLD (using % coordinates from inspect --render-grid) + overlay live comments
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" crop-comment --input "<source.pdf>" --page 1 --region "5,45,95,75" --coords pct --spec "<markups.json>" --output "<name>_p01_ner_crop.png" --dpi 200

# 3. Auto-fit crop tightly around all comments on an already-reviewed PDF (or full-page screenshot if --region/--anchor-text/--auto-fit omitted)
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" crop-comment --input "<source_stem>_REVIEWED.pdf" --page 1 --auto-fit --output "<name>_p01_autofit.png" --dpi 200
```

---

## Back-Checking Subsequent Revisions (Rev B vs Rev A)
To verify whether previous redline comments were incorporated in a new PDF revision, extract existing annotations from the prior reviewed PDF:
```bash
python "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-pdf-review-markup/scripts/pdf_markup_engine.py" extract-comments "<prev_REVIEWED.pdf>" --markdown
```
Then cross-check every closed/open item against the new revision and revert `<new_stem>_BACKCHECK_REVIEWED.pdf` marking verified closures in `INFO` (blue) or `REC` (green) and unresolved items in `HOLD` / `MAJOR`.
