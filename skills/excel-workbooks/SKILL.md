---
name: Excel Workbooks
description: Spreadsheet work on .xlsx/.xlsm/.csv files - building, auditing, cleaning, restructuring, or reformatting workbooks, dashboards, trackers, financial models, pivot tables, and fixing broken formulas or layouts.
---

# Excel Workbooks

A workbook earns its keep on three things, in this order: **the numbers are right**, **the reader knows where to look**, **the file stays correct next month**. Design, flow, and readability are inseparable from correctness - a beautiful sheet nobody can audit is a liability.

This skill classifies the sheet before touching it, because the right answer differs by type: a register is not a model, and a dashboard is not a tracker. Applying one set of rules to all of them is what produces the classic spreadsheet mess - title rows above headers, merged cells in a data region, colour used as decoration, and formulas that quietly disagree down a column.

## Non-negotiables

These hold for every sheet type. Everything else is disclosed in the references.

- **Copy first.** Write to a new file (`<name>_<YYYYMMDD-HHMM>.xlsx`), never over the file the user gave you. Their original is the rollback.
- **Formulas, not pasted values**, for anything that can change. A number typed over a calculation is the defect you cannot see later.
- **One table per sheet.** One header row, immediately at the top of the data region, no blank rows, columns, or merged cells inside it. Excel's Table, filter, pivot, and sort machinery all assume this.
- **One meaning per column.** A date column holds dates, a money column holds numbers - never a mix, never numbers stored as text.
- **Inputs are marked.** Assumptions, rates, and manual entries sit together on an assumptions sheet (or a fenced block), visually distinct from formulas - the blue-font/black-font convention, a shaded Inputs column, or both. Whoever changes the number can see what they changed.
- **Number formats are set, not implied.** Money at the currency's real precision, percentages as percentages, dates as `dd-mmm-yyyy`. Scientific notation on a large number is a bug.
- **Structure before cosmetics.** Frozen panes, one accent colour, one font family. Formatting that hides a broken total makes the file worse.
- **Labels in the language of the file.** If the existing workbook is in Indonesian, new headers and labels are in Indonesian too.

## Workflow

### 1. Survey before writing

Read the whole workbook first: sheet order and tab names, used range per sheet (ignore `max_row` - formatting inflates it), merged cells, defined names, Excel Tables, data validation, conditional formatting, charts, hidden rows/sheets, and whether any column is text-that-should-be-a-number or a date-that-should-be-a-date.

Completion: you can state, for every sheet, its type and its one-line job.

### 2. Classify every sheet

Read `references/sheet-types.md` and assign each sheet a type. Sheets that are trying to be two things at once are the source of most of the mess: choose the type that serves the sheet's real job and move the other job to its own sheet.

Completion: every sheet has a declared type, written down, with no sheet left as "miscellaneous".

### 3. Diagnose against that type

Judge each sheet against the design, flow, and readability rules for its type. Rank defects by cost, not by how visible they are:

1. **Trust** - wrong numbers, hardcoded overrides, broken ties, silent `IFERROR` masking, stale cached values.
2. **Structure** - merged cells in data, blank separator rows, one table pretending to be three, duplicated source data.
3. **Formulas** - inconsistent formulas down a column, volatile functions in a large range, whole-column references, lookup breakage.
4. **Reading** - no frozen headers, missing units, colour with no meaning, mismatched number formats, print area that splits a table.

Completion: a written defect list, each item tied to a sheet, a cell range, and the rule it breaks.

### 4. Fix in order

Correctness, then structure, then formulas, then presentation. Every step is verified before the next one starts - a formatting pass over a broken model buries the bug under polish.

Read `references/formulas-and-modeling.md` before changing calculation logic, and `references/tooling.md` before picking a library or script.

Completion: every defect from step 3 is either fixed or explicitly waived with the reason.

### 5. Build what is missing

New sheets (a dashboard, a summary, a cleaned register) are built to their type's rules, not to taste. Check the layer boundary while you build: raw data feeds staging, staging feeds reporting, and reporting never writes back.

Completion: every new sheet has a declared type and passes that type's rules.

### 6. Red team pass

Run every item in `references/qa-checklist.md` against the finished file. Recalculate, reopen, and read the values back - never trust a write you have not read.

Completion: every checklist item passes, or is waived with a stated reason. Nothing is skipped silently.

## Reporting back

Lead with the number, not the aesthetics: what was wrong that could produce a wrong answer, then what changed structurally, then what changed visually. Name the new file and the backup. If you waived something, say so in the same breath as the fix.
