# Tooling

Pick the tool before writing code. The wrong one destroys formatting, charts, or formulas and you will only find out after the file is saved.

| Job | Tool |
| --- | --- |
| Read values, summarise, reshape for analysis | `pandas` |
| Build a **new** workbook with full formatting control | `xlsxwriter` |
| **Edit** an existing workbook, keep its structure | `openpyxl` |
| Keep charts, images, pivots, or exact fidelity | Excel itself (COM) or hand the edit to the user |
| Recalculate formulas after a scripted write | Excel COM, or LibreOffice headless |
| Quick look at sheet names and shapes | `python -c` with `openpyxl(...).sheetnames` |

## Hard limits worth knowing before starting

- **`openpyxl` does not evaluate formulas.** It writes the formula string and stores no value. Reading the file back with `data_only=True` returns `None` for those cells until Excel (or LibreOffice) has calculated and saved. Set `wb.calculation.fullCalcOnLoad = True` so Excel recalculates on open, and never treat `None` from a formula cell as an empty result.
- **`openpyxl` drops things on round-trip.** Charts, images, shapes, and pivot tables do not survive a load-and-save. If the workbook has any of these, either preserve the affected sheets untouched (write only to sheets that have none), or do the edit in Excel via COM, or ask the user to make that one change by hand.
- **`pandas` writes data only.** `to_excel` discards all formatting, widths, freeze panes, conditional formats, and validations. Use it to produce a clean dataset, not a deliverable.
- **`xlsxwriter` cannot read.** It only creates. Editing an existing file is `openpyxl`'s job.
- **`.xlsm` needs `keep_vba=True`** when loading with `openpyxl`, or the macros are stripped.
- **Merged cells:** only the anchor cell accepts a value; writing to another cell in the merge raises. Unmerge, write, re-merge - or better, remove the merge.
- **`ws.max_row` / `max_column` lie** when formatting or deleted content extends the sheet. Compute the real extent from cells that have values.
- **Writing types:** pass `datetime`/`date` for dates (a string stays a string), and set `cell.number_format` explicitly - otherwise 24000000 renders as `2.4E+07`.
- **CSV is not a workbook.** No types, no formats, no multiple sheets; leading zeros vanish and long numbers go scientific. Use `encoding="utf-8-sig"` when writing CSV for Excel on Windows so non-ASCII names survive.

## Environment on this machine

`python` on PATH resolves to **`C:\ETAP 2101\ThirdParty\Python\Python384\python.exe`** - a third-party bundled 3.8.4, not the user's interpreter. Invoke the real one explicitly:

```
~/AppData\Local\Programs\Python\Python312\python.exe
```

Installed there as of 2026-11-15: `openpyxl`, `pandas`, `xlsxwriter`. Verify what is available before writing a script rather than assuming.

## Working pattern

```python
import shutil, datetime
from openpyxl import load_workbook

src = "Book.xlsx"
dst = f"Book_{datetime.datetime.now():%Y%m%d-%H%M}.xlsx"
shutil.copy2(src, dst)                      # copy first, always

wb = load_workbook(dst, keep_vba=dst.endswith(".xlsm"))
ws = wb["Sheet1"]

# ... edits ...

wb.calculation.fullCalcOnLoad = True        # formulas need a recalc pass
wb.save(dst)
```

Then verify by reading back - assert sheet count, assert the cells you wrote, and confirm no formula cell came back as `None` by mistake.

## Recalculating

Writing a formula is not computing it. Pick one and know which you ran:

- **Excel COM (Windows, Excel installed)** - opens the file, calculates, saves:
  ```powershell
  $x = New-Object -ComObject Excel.Application
  $x.Visible = $false; $x.DisplayAlerts = $false
  $wb = $x.Workbooks.Open("C:\path\file.xlsx")
  $wb.Application.CalculateFull()
  $wb.Save(); $wb.Close()
  $x.Quit()
  ```
  This is also the escape hatch when `openpyxl` would drop a chart or pivot.
- **LibreOffice headless**, if installed: `soffice --headless --convert-to xlsx --outdir out in.xlsx` recalculates on load for most files.
- **Neither available:** tell the user the formulas are correct but uncalculated and that opening the file in Excel will populate them. Do not claim values you have not verified.

## Verifying a write

A saved file is not a verified file. Reopen and check, in this order: sheet list unchanged, no chart/pivot unexpectedly missing, written cells hold the expected values and types, formulas still present (not flattened to values), number formats applied, and the total row still ties.

Report what you changed and what you deliberately did not touch.
