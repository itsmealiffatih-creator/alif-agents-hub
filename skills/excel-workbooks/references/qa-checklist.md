# QA checklist

Run every line against the finished file. No item is skipped silently: pass it, fix it, or waive it with a stated reason.

## Trust

- Every total ties to its detail - filter total, `SUMIFS` summary, and total row agree.
- No formula error anywhere: search for `#REF!`, `#VALUE!`, `#DIV/0!`, `#N/A`, `#NAME?`.
- No hardcoded number sitting inside a formula where an input cell belongs.
- No value pasted over a calculation that should still update.
- No `IFERROR` hiding an intermediate step.
- No plug cell added to make something balance.
- A check cell exists for the key number and reads `OK`.
- Formulas are recalculated and read back - not assumed.

## Structure

- One table per sheet, header row at the top of the data region.
- No merged cells inside a data region, no blank rows or columns splitting a table.
- No repeating blocks of the same table stacked down one sheet.
- Each sheet has one declared type, and sheets trying to be two things have been split.
- Raw imports are untouched and clearly named with their date.
- Reporting reads from staging or raw; nothing writes back up the layer ladder.

## Formulas

- First and last row of every filled block compute the same thing.
- Absolute references on rates, thresholds, and headers.
- Lookups use `XLOOKUP` or `INDEX`-`MATCH` with an explicit not-found argument.
- No whole-column references in large ranges.
- Volatile functions confined to where they are genuinely needed.
- No circular reference, and iterative calculation is off.

## Data integrity

- No text stored where a number belongs (`=ISNUMBER` passes on every numeric column).
- Every date column is a real date, in one unambiguous display format.
- One number format per column; money precision matches the currency; no scientific notation.
- Percentages stored as decimals.
- Sign convention consistent and stated.
- No duplicate IDs in a register; closed-vocabulary columns hold only allowed values.
- Periods are equal length, or the exception is documented.

## Readability

- Header row and key identifier column frozen.
- Column widths fit the content; nothing clipped.
- Inputs visually distinct from formulas; legend present if colour carries meaning.
- One accent colour plus neutrals; red/amber/green only for status, paired with a word or symbol.
- Units in labels or headers, not implied.
- Dates in one format throughout.

## Deliverable

- Saved as a new file with a timestamped name; the original is untouched.
- Chart, image, pivot, and macro content confirmed still present (or the limitation stated).
- Print area set, orientation and scale chosen, header row repeating on every printed page.
- Cycle closed: nothing left hidden, no stray scratch sheet, no orphan defined names.
