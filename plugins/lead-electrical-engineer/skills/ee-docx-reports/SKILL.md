---
name: ee-docx-reports
description: >-
  Microsoft Word (.docx) Engineering Report & Template Workbench integrated with
  lead-electrical-engineer (Ir. Lead EE). Supports inspecting OOXML structure,
  creating fresh reusable .docx templates from previous study reports (preserving
  corporate styles, cover/footer artwork, table layouts, and dynamic TOC/TOF/TOT/SEQ/REF
  fields while stripping all source project data), populating templates from JSON or
  power_studies.py results, validating OOXML & data-leakage integrity, and refreshing
  Word fields + PDF visual QA via Microsoft Word COM. Activate whenever creating,
  cloning, templatizing, populating, or editing .docx engineering reports.
---

# Electrical Engineering `.docx` Reports & Templates (`ee-docx-reports`)

This skill pairs with the **`docx-engineering-report`** agent and connects all `lead-electrical-engineer` calculation and power system study skills directly to **client-ready Microsoft Word (`.docx`) deliverables**.

## Bundled Assets

- **OOXML Engine**: [docx_engine.py](./scripts/docx_engine.py) — Zero-external-dependency pure Python OOXML engine (`zipfile` + `xml.etree.ElementTree` + Windows Microsoft Word COM automation).
- **Master Load Flow Template**: [Load_Flow_Study_Report_Template.docx](./resources/Load_Flow_Study_Report_Template.docx) — Fresh, branded A4 Load Flow Study Report template with blue-wave cover/footer artwork, `#015EEA` styles, Document Control & Revision History, dynamic TOC/TOF/TOT/SEQ/REF/PAGE fields, ETAP-structured equipment tables, figure placeholder boxes, and Appendix dividers.
- **Placeholder Schema**: [Load_Flow_Study_Report_Template_Fields.json](./resources/Load_Flow_Study_Report_Template_Fields.json) — Complete JSON schema of every `{{PLACEHOLDER}}` token in the master template.

---

## Workflows & Commands

Invoke `docx_engine.py` from any workspace (adjust plugin path if using a subfolder workspace):

```powershell
$ENGINE = "~/.gemini/config/plugins\lead-electrical-engineer\skills\ee-docx-reports\scripts\docx_engine.py"
```

### 1. Inspect an Existing `.docx` Report
Audit sections, styles, tables, figures, bookmarks, dynamic fields, media files, and `{{PLACEHOLDER}}` tokens:
```powershell
python $ENGINE inspect "path/to/report.docx" [--json]
```

### 2. Create a Fresh Reusable Template from a Previous Load Flow Report
Preserves 100% of native styles, cover/footer branding graphics, dynamic fields, and ETAP table structures while removing source project names, numbers, and screenshots (replacing figures with styled placeholder boxes and pruning orphaned media):
```powershell
python $ENGINE templatize-loadflow --input "Previous_Report.docx" --output "Load_Flow_Study_Report_Template.docx" --fields-out "Load_Flow_Study_Report_Template_Fields.json"
```

### 3. Populate a `.docx` Template from Project JSON
Safely replaces `{{PLACEHOLDER}}` tokens across body paragraphs, tables, headers, footers, and document properties — even when Word splits tokens across multiple XML runs — while preserving run formatting (`<w:rPr>`):
```powershell
python $ENGINE populate --template "Load_Flow_Study_Report_Template.docx" --data "project_fields.json" --output "New_Project_Load_Flow_Report.docx"
```

### 4. Bridge `power_studies.py` Results Directly into `.docx`
Run multi-bus load flow via `ee-power-system-studies/scripts/power_studies.py` and render straight into the branded `.docx` template:
```powershell
python "power_studies.py" --json load-flow --network "project_network.json" --n-minus-1 > lf_results.json
python $ENGINE render-study --template "Load_Flow_Study_Report_Template.docx" --study-json "lf_results.json" --meta "project_meta.json" --output "Project_Load_Flow_Report.docx"
```

### 5. Validate OOXML Integrity & Zero Source-Project Leakage
Checks ZIP health, XML well-formedness across all parts, `_rels` target resolution, orphaned media, `mc:Ignorable` prefix validity, `REF` bookmark integrity, and optional forbidden-term regex scan:
```powershell
python $ENGINE validate "Load_Flow_Study_Report_Template.docx" --forbid "Nella|Pertamina|PHR|Bangko|SWNA|Riau"
```

### 6. Update Word Fields (TOC / TOF / TOT / SEQ / REF / PAGE) & Export PDF for Visual QA
Uses local Microsoft Word (`WINWORD.EXE`) COM automation on Windows to update every field and export a PDF so rendered pages can be inspected visually:
```powershell
python $ENGINE update-fields "Load_Flow_Study_Report_Template.docx" --pdf "preview.pdf"
```

---

## Quality Assurance Checklist (Mandatory Before Issuing)
1. **Zero OOXML Errors**: `docx_engine.py validate` exits `0` with zero missing targets, broken bookmarks, or unbound `mc:Ignorable` prefixes.
2. **Zero Data Leakage**: For fresh templates, `--forbid` confirms zero leftover names, document IDs, tags, or figures from the source project.
3. **Fields Updated**: `update-fields` refreshes TOC, Table of Figures, Table of Tables, SEQ caption numbering, REF cross-references, and page numbers with zero `"Error! Reference source not found."` messages.
4. **Visual Inspection**: Export to PDF and inspect Cover Page, Document Control, TOC/TOF/TOT, Section 4 equipment tables, Figure placeholder boxes, Section 6 result tables, and Appendix dividers.
5. **Engineering Sign-Off Alignment**: Ensure Document Control & Revision History table and the `Ir. Lead EE` commercial software verification disclaimer (ETAP / DIgSILENT PowerFactory / PSCAD / licensed engineer sign-off) are present.
