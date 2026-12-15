---
name: ee-sld-drawing-review
description: >-
  End-to-end Protection Single-Line Diagram (SLD) and Electrical Engineering Drawing
  Checker Review workflow. Combines PyMuPDF coordinate-accurate text/block extraction
  and high-DPI visual cropping, bay-by-bay feeder current and CT ratio loading audits,
  IEC 61869 / IEC 62271 / IEC 81346 / 87B-50BF port-mapping and EPC Document Control QC,
  3-tab corporate Excel Comments Review Sheet (CRS) generation with live COUNTIF formulas
  and contractor dropdowns, and non-destructive native PDF redline markup (highlight boxes,
  leader arrows, callout cards, popup CRS comments, and PNG visual QA). Activate whenever
  reviewing a PDF SLD, protection SLD, key SLD, schematic, or producing a CRS and marked-up
  engineering drawing.
---

# Protection SLD & Engineering Drawing Checker Review (`ee-sld-drawing-review`)

Proven multi-sheet checker review workflow (battle-tested on 230 kV GIS 1.5-CB Diameter Protection SLDs under Singapore EMA / SP PowerGrid & IEC standards). Produces **two synchronized client/contractor-ready deliverables** from any multi-sheet PDF drawing:
1. **3-Tab Corporate Excel Comments Review Sheet (`.xlsx`)** — `Summary & Dashboard` (live `COUNTIF`/`COUNTIFS` & Disposition Code 1–4), `Comments Review Sheet` (color-coded `HOLD` / `MAJOR` / `MINOR` / `REC` + contractor response dropdowns), and `Feeder & CT Audit` (live bay current & CT loading % formulas).
2. **Non-Destructive Redline-Annotated Markup PDF (`- MARKUP.pdf`)** — native PDF annotations (compatible with PDF-XChange Editor, Adobe Acrobat, and Bluebeam Revu): translucent highlight box directly over each offending part, crisp leader arrow, non-overlapping margin callout card (`[CRS-xxx SEVERITY]`), full CRS text + resolution in the Comments Pane, and top status disposition stamp.

---

## Bundled CLI Tooling (`scripts/sld_review_tools.py`)

Run directly via Python (`pymupdf` + `openpyxl`):

```powershell
$SLD_TOOL = "~/.gemini/config/plugins/lead-electrical-engineer/skills/ee-sld-drawing-review/scripts/sld_review_tools.py"
```

### Stage 1 — Extract Coordinates, Text Blocks & High-DPI Visual Crops
Never review a multi-sheet SLD from low-res thumbnails alone. Extract every text block with `(x0, y0, x1, y1)` bounding boxes and render high-DPI quadrant crops for visual verification:
```powershell
python $SLD_TOOL inspect --pdf "<drawing.pdf>" --out-dir "<scratch/sld_inspect>" --dpi 220 [--pages 1,5,6,8]
```
Outputs:
- `all_text_blocks.json` — exact text + coordinates per page for cross-sheet diffing and precise PDF markup placement.
- `page_XX_full.png` & high-DPI crops (`top_left`, `bottom_left`, `right_panel`) to inspect with `read_file`.

### Stage 2 — Machine-Verify Bay Feeder Currents & CT Ratio Loading
Verify every feeder/GSU/transformer circuit against its drawn CT primary rating at `1.0 pu` and minimum operating voltage (e.g., `0.90 pu`, PF `0.85` per grid code):
```powershell
python $SLD_TOOL audit-ct --input "<feeders.json>" [--json]
```
Flags **`OVERLOAD (>100%)`**, **`HIGH (>80%)`**, and **`UNDERLOAD (<15%)`** automatically. Also run `ee-secondary-pc/scripts/secondary_calcs.py ct-check` whenever CT knee-point ($V_k$), burden, or actual $ALF'$ data is present.

### Stage 3 — Systematic Technical & Document Control Audit
Walk every sheet against [Protection SLD & EPC Doc Control Audit Checklist](./references/sld_protection_review_checklist.md):
- Busbar naming & bus-section tagging (`1A/1B`, `2A/2B`)
- Bay CT primary sizing, core accuracy class (`5P20`/`PX`/`TPY` vs `0.2S`/`0.5`), `1A` vs `5A` consistency, HRR vs LMD core wiring, and **zero unequal hardwired CT paralleling**
- 87B / 50BF Central Unit port-mapping reconciliation across ALL sheets + `CORE 1` vs `CORE 2` verification
- Bus Section (`=D05` / coupler) overlapping CTs (CB dead zone), 50BF, BCU (`25`), backup `50/51`, and maintenance earthing switches
- Busbar VT sectioning & Synchrocheck (`25`) out-of-phase closing hazard across open bus sections
- Double-sided maintenance earthing switches on every CB (`.A`, `.B`, `.C`, bus section)
- Shunt reactor / dual-GSU tee protection zones & feeder VT placement (line side vs tee side) + dual `3P` windings / VT MCBs / `60` VTFF
- Revenue metering accuracy (`Cl. 0.2S` CT `FS<=5` / `Cl. 0.2` VT per EMA/PLN/TNB metering codes)
- IEC 81346 tag uniqueness & `-Q` vs `-T` polarity/inversion
- EPC Pre-Issue Doc Control QC (Title Block blanks, 3-way Rev mismatch PDF/DWG/Title Block, date sanity, blank Refs/Notes, Checker ≠ Approver, local file-path plot-stamp leak, Symbol Legend 1-for-1 check, CAD typos)

Classify every finding strictly as:
- 🔴 **`HOLD`** — Life/equipment safety hazard, guaranteed protection maloperation, or severe overload/code violation → **Code 3 (`REJECTED — HOLD / REVISE & RESUBMIT`)**
- 🟠 **`MAJOR`** — Major technical, utility/grid-code compliance, or EPC Document Control failure
- 🟡 **`MINOR`** — Drafting, legend, or cross-sheet label inconsistency
- 🟢 **`REC`** — Editorial cleanup or best-practice engineering notes

### Stage 4 — Generate 3-Tab Excel CRS & Native Redline Markup PDF
1. **Build the 3-Tab Excel CRS (`.xlsx`)** from a structured JSON review file:
   ```powershell
   python $SLD_TOOL build-crs --spec "<crs_spec.json>" --output "<CRS - Project - Drawing.xlsx>"
   ```
2. **Build the Native Redline Markup PDF (`- MARKUP.pdf`)** without modifying the original PDF:
   ```powershell
   python $SLD_TOOL annotate-pdf --pdf "<drawing.pdf>" --spec "<markup_spec.json>" --output "<drawing - MARKUP.pdf>" --preview-dir "<scratch/markup_previews>" --preview-pages 1,5,6
   ```
3. **Mandatory Visual QA**: Open the rendered preview PNGs (`--preview-dir`) with `read_file` to verify zero overlapping callout boxes, zero clipped text, accurate target highlight alignment, and legible leader arrows before issuing!

---

## Reference Documentation
- [Protection SLD & EPC Doc Control Audit Checklist](./references/sld_protection_review_checklist.md) — Complete 12-category technical, safety, and document-control audit checklist + Severity/Disposition criteria + JSON schema examples for `sld_review_tools.py`.
