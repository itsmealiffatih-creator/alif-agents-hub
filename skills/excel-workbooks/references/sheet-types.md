# Sheet types

Ten types cover nearly every business sheet. Pick one per sheet; the rules below are what separates a sheet that survives six months from one that gets rebuilt.

Two properties repeat across types and are worth naming once: a **layer** is one of raw, staging, or reporting, and data only ever moves down that ladder. A **foot** is the control total that proves a table adds up - every register and model needs one.

## Register / log

Append-only records: transactions, payments, inventory movements, attendance, invoices.

- **Design:** one row per event, one header row at the top, an ID column that never repeats, and a date column as the second column. Fixed column order - new fields append to the right, never inserted. A status column that takes a closed set of values, enforced by data validation.
- **Flow:** the register is the only truth. Everything else reads from it and nothing writes to it. Downstream summaries are pivot tables or `SUMIFS` on their own sheet.
- **Readability:** freeze the header row and the ID column, format as an Excel Table so filters and formulas extend themselves, money right-aligned with one currency format, and a total row below the table that is clearly separate from it (a formatted row, not data).
- **Failure it invites:** someone sorts a column range instead of the table; a total row inside the filter range; merged cells spanning two events; reopened files with different number formats per month.

## Tracker

Live status of things in progress: tasks, checklists, pipelines, supplier confirmations, a wedding plan.

- **Design:** ID, item, owner, due date, status, notes - in that order. Status is a short closed vocabulary, never free text. A due-date column and a status column are enough to drive every conditional format; do not add a `days left` column as a value, compute it.
- **Flow:** the tracker is a working sheet, so it is the one type where a human edits many cells. Keep computed columns grouped on the right, and freeze everything left of them. Progress roll-ups live on a separate summary sheet.
- **Readability:** conditional formatting keyed to status and overdue-ness (not to arbitrary colours), rows tall enough to read, owner names not initials, and a legend when colour carries meaning.
- **Failure it invites:** colour used as the only status signal, a status field with fourteen spellings of "done", and `TODAY()`-driven colour that makes an old printout look current.

## Calculator / form

One instance computed from inputs: a quote builder, loan schedule, unit-cost calculator, budget for a single event.

- **Design:** three vertical bands - inputs at the top, calculation in the middle, result at the bottom. One input per labelled row with the unit in the label (`Rate (% p.a.)`, not `Rate`). Defaults pre-filled. Nothing computed lives inside the input band.
- **Flow:** strictly top to bottom, one direction, no formula reaching back above its own input. A single instance sheet is copied per use case - never stacked as repeating blocks down one sheet.
- **Readability:** inputs visually distinct (shaded or blue font), results larger and boxed, assumptions and their source written in a notes block, print area set to the used range only.
- **Failure it invites:** a constant buried in a formula, so the "calculator" cannot be recalculated; several instances on one sheet with their formulas pointing at the wrong block.

## Financial model

Multi-sheet projections: assumptions, drivers, statements, scenarios.

- **Design:** assumptions sheet first, then drivers, then statements, then checks. Every hard number in the whole model traces back to the assumptions sheet. Time across columns (periods), line items down rows, one consistent period definition - no mixing monthly and annual columns in one block.
- **Flow:** assumptions -> drivers -> statements -> outputs, one direction only. No statement formula reads another statement's output; both read the drivers. Scenarios are a switch on the assumptions sheet, not three parallel copies of the model.
- **Readability:** input cells in blue, formulas in black, cross-sheet links in green; units in the header (`'000 IDR`), a checks sheet at the end that ties each statement, and a cover sheet naming the version, author, and last change.
- **Failure it invites:** plug numbers typed into a statement to make it balance, hardcoded growth rates inside formulas, circular references patched with iterative calculation, and periods of unequal length compared as if equal.

## Dashboard / report

A read-only view for someone who will not scroll: KPIs, charts, a headline table.

- **Design:** own sheet, top-left origin, sized to one screen or exactly one A4 page. Left-to-right, top-to-bottom narrative: headline numbers, then trend, then breakdown, then detail. Every tile labelled with its unit and its period. Charts with no gridlines, no 3D, no chart junk, axis labels at readable size.
- **Flow:** read-only. Every cell is a formula, a pivot, or a link - no manual entry on a dashboard, ever. Source data lives in a register or staging sheet.
- **Readability:** colour limited to one accent plus neutrals; red/amber/green reserved for status and paired with an arrow or word so colour is not the only carrier; number formats rounded at the display boundary (2 dp money, 1 dp percent); formulas that return blank rather than `#N/A` when a period has no data.
- **Failure it invites:** a dashboard that is really a data sheet with charts on top, tiles computed with different filters so the KPI and the detail disagree, and conditional formats rebuilt per cell instead of per range.

## Dataset / staging

Raw imports, exports, and intermediate joins. The sheet nobody shows but everything depends on.

- **Design:** untouched raw import - no formatting, no merged cells, one header row, no totals. Cleaning happens in the next sheet over, where every transformation is visible as a column or a formula, or in a documented script.
- **Flow:** raw is immutable. Staging reads raw and is disposable - it can be rebuilt from raw at any time. Reporting reads staging.
- **Readability:** label the sheet `raw_<source>_<YYYYMMDD>` so its age is obvious, keep a note of where the data came from and when, and never let a human type into it.
- **Failure it invites:** cleaning in place, so the original is gone and the numbers can never be re-derived; silently overwriting the import and losing a month of history.

## Template

A blank structure handed to other people: forms, submissions, recurring reports.

- **Design:** an instructions block above or beside the entry area (not merged into the header row), data validation on every field that has a closed set of values, locked structure with only entry cells unlocked, and an example row that is clearly marked as an example.
- **Flow:** the person filling it in only ever touches the unlocked cells. The template itself is never the working file - it is copied, then filled.
- **Readability:** a visible "how to fill this in" block, red asterisks with a stated meaning for required fields, and a submission filename convention written on the sheet.
- **Failure it invites:** a template that gets filled in place, so the next person starts from dirty data; validation added to the example row only, so it protects nothing.

## Presentation table

Print-ready or client-facing summary: the table that goes in a deck, a proposal, or a PDF.

- **Design:** the exact final table and nothing else on the sheet - no helper columns, no scratch calculations. Totals and subtotals with a consistent convention (bold total, single top rule). Rows in the order the reader needs, not the order the source had.
- **Flow:** built from a staging or summary sheet, values refreshed by formula or by a documented paste-special. It is an output, so it may contain values where the source is a model.
- **Readability:** print orientation, margins, and scale set; header row repeats on every printed page; no text clipped by column width; currency and percent symbols on every cell in a formatted block rather than only in the header.
- **Failure it invites:** helper columns left visible and printed; the table re-sorted in place while the numbers behind it no longer match; a "final" version that stops matching the model it came from.

## Schedule / Gantt

Time across columns, workstreams down rows: project plans, production schedules, event timelines.

- **Design:** fixed block on the left (No, item, category, start, end, duration, status), then one narrow column per period, then a legend row above the header rather than beside the chart. Period columns are real dates with a display format (`d/m`), never text labels, so the axis can be extended by fill.
- **Flow:** the left block is the data; the shaded cells are the view, driven by conditional formatting against the start and end dates. A change to a date must move the bar without anyone repainting it by hand.
- **Readability:** freeze at the first period column (e.g. `I6`) so labels stay put while scrolling through time; one colour per milestone kind with a legend that states what each means; today and the go-live date marked with a single vertical line or filled column.
- **Failure it invites:** colouring bars manually, so the schedule is a drawing rather than a schedule; merged group headers across the whole width, which breaks sorting; weekly columns with unequal widths and no date in the header, so nobody can tell which week a bar covers.

## Comparison matrix / survey

One row per item, one repeated block per option: vendor price surveys, quote comparisons, option scoring.

- **Design:** a **two-row header** is legitimate here and worth the cost: block label on the top row (`VENDOR 1` merged across its pair), field name on the row beneath (`Nama`, `Harga`). Keep the item columns (No, category, item, estimate) as single columns so they still align. An explicit `Terpilih` and `Harga Deal` pair at the right end records the decision.
- **Flow:** every block has the same fields in the same order, so a formula written for block 1 can be filled right. The decision columns are the only place a human writes about the choice - the estimate is copied, never overwritten.
- **Readability:** identical widths per block, a gap or border between blocks, prices in the same currency format in every block, and a `Selisih` (vs estimate) column so the comparison can be read without mental arithmetic.
- **Failure it invites:** inconsistent field order between blocks, so nothing can be compared across; an unfilled `Harga Deal` that leaves the whole survey decorative; a two-row header applied to an item list that people then try to sort.

## Choosing when a sheet is two types

A sheet that is both a register and a dashboard will do neither. Split it: the register keeps the rows, the dashboard keeps the formulas. If a sheet must stay a single sheet, pick the type that serves the person opening the file, and move the other job to a new sheet with a name that says which is which.
