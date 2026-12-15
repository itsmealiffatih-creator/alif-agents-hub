# Formulas and modelling

Formulas are the audit trail. A reader should be able to click any output and walk backwards to an input without asking a question.

## Trust boundary

Every cell is exactly one of: **input** (typed by a human), **formula** (derived), or **link** (from another sheet). Mark the three visually and never let one become another by accident - an input overwritten with a formula loses its record of intent, and a formula overwritten with a pasted value loses its ability to update.

The convention that survives handovers: blue font for inputs, black for formulas, green for cross-sheet links, and one shade for cells that must not be edited.

## Consistency down a column

One formula, filled down. The first and last row of a block must compute the same thing, and the only permitted differences are the relative references.

The check: select the block, then compare formulas in the first and last row. A block whose first cell reads `=D5*E5` and whose last reads `=D40*$F$3` has a defect, even if today's numbers look right.

Exceptions are real (a first period with no prior period, a total row) - make them explicit by putting the exception in its own row or column rather than inside the middle of a filled block.

## References

- Anchor what should not move: rates, thresholds, and headers get absolute or named references.
- Name scalars that a human will want to change - one defined name (`tax_rate`) beats `$B$3` in forty formulas.
- Use structured references (`Table1[Amount]`) inside Excel Tables so ranges extend themselves.
- Avoid whole-column references (`A:A`) in anything larger than a few thousand rows; they force full-column evaluation and turn a fast model into a slow one.
- Prefer `XLOOKUP` / `INDEX`-`MATCH` over `VLOOKUP`: left lookups and inserted columns are the two most common causes of silently wrong lookups. Always supply the not-found argument.

## Errors are information

`IFERROR` at the edge of a calculation chain - the cell a human reads - is fine. `IFERROR` wrapped around an intermediate step hides exactly the breakage you need to see, and turns a `#REF!` into a plausible-looking zero.

Default: leave errors visible while building, then handle them only where the reader would otherwise see a dead cell. Where the output legitimately has no data yet, return blank (`""`) rather than zero, because zero is a number and blank is not.

## Volatile functions

`TODAY`, `NOW`, `OFFSET`, `INDIRECT`, `RAND`, and `RANDBETWEEN` recalculate on every change and every open. That is acceptable for an overdue-days column on a tracker, and unacceptable inside a large filled range in a model. Where a "current date" is needed in a model, put it once in a named input cell and reference that - the model then also becomes reproducible.

## Numbers

- **Text that looks like a number** breaks every total silently. Test with `=ISNUMBER(cell)`. Fix with `VALUE(TRIM(CLEAN(...)))`, and prefer fixing the import where possible.
- **Dates** are serial numbers. A date column holding text sorts alphabetically and filters wrongly. `=ISNUMBER(cell)` again - a real date is a number.
- **Locale is a live risk** in `dd/mm` locales: `03/04/2026` is a different day in two conventions. Keep one date format on screen (`dd-mmm-yyyy` is unambiguous) and be explicit when parsing text dates in a script.
- **Money**: keep full precision in calculation, round at the display boundary (`=ROUND(x,2)` or a number format), never in the middle of a chain. Compare with a tolerance rather than `=`; `0.1+0.2` is not `0.3`.
- **Sign convention**: fix it once (income positive, expense negative) and state it. Mixed conventions make every total a guess.
- **Percentages** are stored as decimals - `0.075` formatted as `7.5%`, never `7.5` formatted as a percent.

## Periods

Equal-length periods or an explicit note. Mixing a 4-week month with a calendar month and comparing growth across them produces a number that is wrong in a way nobody can see. `EOMONTH` for month ends, and a stated rule for whether partial periods are included.

## Tying out

Every non-trivial model needs at least two independent routes to the key number, and a checks row or sheet that shows agreement. Routes that genuinely differ: the register's filter total against a `SUMIFS` summary; the statement's cash balance against opening plus movements; the detail table against the total row.

A **check cell** that reads `OK` in green and `CHECK` in red, driven by an absolute-difference tolerance, converts "I think it balances" into a fact. When a total does not tie, the fix is in the data or the formula - never in a plug cell.

## Auditability

- A cover or notes sheet: purpose, owner, version, date, source of each input, and the definition of anything ambiguous.
- One sheet per concept, named for the concept.
- Conditional formatting and validation live per range, not per cell, so they survive new rows.
- When a number is superseded, note it rather than deleting the row; the history is the audit trail.
