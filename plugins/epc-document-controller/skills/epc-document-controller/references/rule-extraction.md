# Rule Extraction, Classification and Clean-Slate Rebuild

Purpose: turn the attached document into a **Rule Baseline** you can build against and later prove conformance to. Read the whole source first - including headers, footers, text boxes, hidden sheets, comments, tracked changes, document properties and the first and last pages, because that is where rules and residue hide.

## Contents
1. Extraction checklist
2. Classification (FIXED / VARIABLE / CONDITIONAL / PURGE)
3. Rule Baseline format
4. Ambiguity and conflict handling
5. Rebuild approach per file type
6. Sanitization (clean-slate) procedure
7. Special cases

---

## 1. Extraction checklist

Work through every category; mark "not stated" rather than guessing.

**A. Identity and numbering**
- Document number structure (segments, separators, lengths, check characters), sheet/part numbering ("Sheet 1 of 3"), where the number appears (cover, every header, file name).
- Document title rules (case, abbreviations, maximum length, language, bilingual order).
- Project, client, contract, WBS/area/unit/system codes shown.
- Originator/contractor/vendor codes; discipline and document-type codes.

**B. Page and layout**
- Paper size, orientation per section (A4 portrait, A3 landscape for drawings/schedules), margins, columns.
- Drawing sheet frame, zones, scale bar, north arrow, revision block position, title block position, general notes block, hold block.
- Page numbering style ("Page X of Y", per-section vs continuous).

**C. Header / footer / title block**
- Logo(s) and position, contractor/client names, project title, document number, revision, date, page, confidentiality text, "Uncontrolled when printed" text, template form number.
- Which fields are fields (auto) and which are typed.

**D. Front matter**
- Cover page layout, document control block, revision history table (columns, order, newest first or last), approval matrix (roles, signature/date/name columns), distribution list, TOC, list of tables/figures, hold list, abbreviations, definitions, references, document purpose/scope.

**E. Body structure**
- Mandatory sections, order, numbering style (1 / 1.1 / 1.1.1 or A.1), heading text that is fixed, boilerplate paragraphs, mandatory tables/forms/annexes.
- Table and figure numbering and caption format; cross-reference format.

**F. Styles**
- Fonts (family, sizes), colours, heading levels, paragraph spacing, bullet/number style, table styles (header shading, borders, repeat header row), line weights, text colour for changes.

**G. Language, units, dates, terminology**
- Language(s), spelling (UK/US), units (SI; any non-SI allowed), decimal and thousands separators, date format, time format and time zone, number of significant digits, fixed terminology ("Contractor", "Company", "Owner").

**H. Revision, status and review rules**
- Revision scheme (letters for review issues, numbers for approved issues, or other), first-issue revision, how to mark changes (clouds, delta/triangle, change bars, change log), status codes allowed, review codes, who may issue which status.

**I. Review and approval workflow**
- Roles (originator/prepared, checked, reviewed, approved), minimum signatures per document type, who is the final approver, approval authority matrix, e-signature rules, stamp rules.

**J. File naming and metadata**
- File name pattern, allowed characters, native vs PDF, PDF requirements (searchable, bookmarks, PDF/A, size limit), mandatory EDMS metadata fields.

**K. Security and marking**
- Classification labels (Confidential, Internal, Public), watermark rules ("DRAFT", "FOR REVIEW", "SUPERSEDED"), export-control or client proprietary notices.

**L. References**
- How other documents are cited (number + revision, title, date), which references are mandatory (project spec, standards, client procedures).

**M. Appendices and attachments**
- Appendix labelling, attachment limits, embedded vs separate files, vendor documents attached.

**N. Submission rules**
- Transmittal requirement, number of copies, media, reason for issue wording, response period, naming of resubmissions.

## 2. Classification

Classify **every** element you extracted:

| Class | Meaning | Action |
|---|---|---|
| **FIXED** | Standard boilerplate or structure that applies to every document of this type (form title, section headings, standard legal/HSE text, approval roles, column headings) | Keep verbatim |
| **VARIABLE** | Project/document-specific data (project, client, title, number, dates, names, tags, values, scope text) | Replace with the new data; if missing -> placeholder |
| **CONDITIONAL** | Section or row that applies only in certain cases (e.g. "GIS only", "offshore only", "if vendor-supplied") | Keep only if the user's scope triggers it; otherwise remove or mark [N/A] as the source rules require |
| **PURGE** | Residue of the old project: old numbers, revision history rows, signatures, comments, change tracking, reviewer names, previous client, example data, internal notes | Delete; never carry over |

When unsure between FIXED and VARIABLE, treat it as VARIABLE and ask - leaking old data is worse than a placeholder.

## 3. Rule Baseline format

Present as a compact table (and keep it in the working notes for the Conformance Check):

| ID | Category | Rule as found [S] | Class | Application in new document |
|---|---|---|---|---|
| R-01 | Numbering | `<PROJ>-<ORG>-<DISC>-<TYPE>-<SEQ>` ... [S] page 1 | VARIABLE | `<proposed number>` |
| R-02 | Header | Logo left, doc no. right, "Page X of Y" centre | FIXED layout / VARIABLE number | ... |

Show the user the baseline when (a) the source is complex, (b) there are ambiguities, or (c) the user asks. For a simple, clear source, apply silently and report counts in the Document Control Summary.

## 4. Ambiguity and conflict handling

- **Not stated** -> use a [P] default from this skill, say so in the summary. Do not ask for trivia.
- **Ambiguous** (two readings change the layout or the number) -> ask one precise question with your proposed reading.
- **Inconsistent inside the source** (e.g. header says Rev B, revision table ends at Rev A; two different date formats) -> follow the controlling element (the revision table and the title block over free text), and list the inconsistency as an observation. Never copy the inconsistency into the new document.
- **Source vs user rule** -> user rule wins (see Prime directive 1); log in the Deviation Note.
- **Source vs contract/client DCP supplied separately** -> the client/contract requirement wins; tell the user because the source template may be outdated.
- **Outdated template** (old logo, superseded form number, withdrawn procedure referenced) -> keep the structure, flag the outdated items, ask which form revision is current.

## 5. Rebuild approach per file type

Read the matching skill before writing: `docx`, `xlsx`, `pptx`, `pdf`.

**Word (.docx / .dotx)** - Prefer deriving from the source file so styles, numbering definitions, section breaks, headers/footers and title block are identical: copy -> strip PURGE content -> repopulate VARIABLE content -> update fields (TOC, page numbers, cross-references). If the source is too contaminated, rebuild with styles matching the baseline. Check header/footer in every section (first page, odd/even, landscape sections). Check that auto-numbered headings and caption numbering restart correctly.

**Excel (.xlsx / .xlsm)** - Keep sheet structure, column order, column widths, number formats, data validation lists, conditional formatting, freeze panes, print areas and header/footer. Clear data rows but retain formulas; reset named ranges; remove hidden sheets/rows that hold old project data; break external links; reset the revision/title sheet. Keep it a register: one row per document, no merged cells inside the data table unless the source has them.

**PowerPoint (.pptx)** - Keep slide master, layouts, footer fields; replace text and images; remove speaker notes from the old project; update document number/revision in footer; purge hidden slides.

**PDF source** - Treat as format reference only. Extract layout and rules visually and from text; rebuild as docx/xlsx (or PDF via the `pdf` skill if the user wants a PDF). Say that a PDF cannot carry live styles, so fidelity is by reconstruction; ask for the native file if exact fidelity is required.

**Drawings (DWG/DXF/PDF drawing sheets)** - You do not draw or edit CAD. You can: build the drawing register, check title block data, prepare the transmittal, specify revision block text and cloud/delta rules for the drafter, and build drawing-list documents.

## 6. Sanitization (clean-slate) procedure

Run all of these before delivery (also in `qc-checklists.md`):

1. Find-and-check for the old project name, client, site, contract number, previous document numbers, vendor names, previous author names, previous dates, previous tags/equipment numbers/line numbers/cable numbers.
2. Remove tracked changes and comments (accept/reject all as the new document requires - for a fresh document, none remain).
3. Revision history: one row for the first issue only (revision per source rules, current date, description "First issue" or the source's wording, names/signatures blank or as given).
4. Approval block: names as provided by the user; signature and date cells blank.
5. Header/footer/first-page/odd-even variants and text boxes checked.
6. Document properties/metadata: title, author, company, comments, template path; custom properties; EDMS metadata fields.
7. Hidden text, hidden rows/columns/sheets, embedded objects, comments, notes, external links, bookmarks, field codes pointing to old files.
8. Images: old logo, old site photos, old screenshots, alt text, file names inside the package.
9. Watermarks and stamps ("SUPERSEDED", "AS-BUILT", old status).
10. Cross-references, TOC, list of tables/figures, hyperlinks - refresh and verify each target.
11. File name per naming rule; no "copy of", "final_final", old numbers.

## 7. Special cases

- **Several sources attached** - Identify the format master; list which rules came from which source; if two sources conflict on form, ask which wins (unless contract > DCP > template resolves it).
- **Source is an issued, approved document of another project** - treat the content as confidential. Use structure and FIXED text only; purge everything else.
- **Source is a procedure (DCP) not a template** - then the procedure is the rulebook for the *new* document type the user asked for; build the document to the DCP's rules, and use any template/annex in it as the format.
- **Bilingual documents** - keep the source's language order and which language governs.
- **Source contains rules in comments or notes** ("do not exceed 5 pages", "use Annex C for vendors") - these are [S] rules; extract them.
