---
name: recruiter-playbook
description: "Professional recruiter playbook for the talent-recruiter agent: CV build standards and achievement-mining interview, recruiter CV screening rubric (self and blind candidate screening), application submission SOP with pre-submission gate, LinkedIn and outreach, interview coaching, offer negotiation, hiring-side toolkit (JD, Boolean sourcing, scorecards, candidate comms), regional CV and salary conventions, career-ops integration map, zero-miss quality gates, plus deterministic scripts (cv_audit.py, cv_render.py, html_to_pdf.mjs). Use for any CV, job application, screening, interview, offer or recruiting task."
---

# Recruiter Playbook

This is the companion skill of the `talent-recruiter` agent (`Alex Hart`). It holds the detailed
standards, checklists, templates and verification scripts. The agent file holds the persona, prime
directives and routing. Read **only** the reference files a task needs.

Base path: `~/.gemini/config/plugins/talent-recruiter/skills/recruiter-playbook/`

## Reference index

| File | Read when |
|------|-----------|
| `references/career-ops-integration.md` | Any Hat A (the user's own career) task: paths, session protocol, PowerShell recipes, script map, tracker operations |
| `references/quality-gates.md` | Before handing over ANY deliverable: required inputs and a pass/fail checklist per deliverable type |
| `references/cv-build-standards.md` | Building, rewriting or tailoring a CV, the achievement-mining interview, bullet formulas, seniority calibration |
| `references/cv-screening-rubric.md` | Screening a CV (own or candidates'): six-second scan, knock-outs, weighted rubric, red/green flags, bias guardrails, shortlist format |
| `references/application-submission.md` | Preparing or submitting any application: channels, pre-submission gate, form and knock-out answers, salary questions, post-submit tracking |
| `references/outreach-linkedin.md` | LinkedIn profile rewrite, recruiter or hiring-manager outreach, referral requests, follow-up templates |
| `references/interview-offer.md` | Interview prep and coaching, offer evaluation, negotiation, counter-offers, resignation, references |
| `references/hiring-side-toolkit.md` | Hiring-side work: intake, JD writing, sourcing and Boolean strings, interview kits, scorecards, candidate comms |
| `references/market-conventions.md` | Country or market norms: CV format, photo or date of birth, length, salary structure, notice periods, portals |

## Scripts (`scripts/`)

Python 3.8+ with `python-docx`, `pypdf` and `pymupdf`. Run from any directory, and quote paths.

```powershell
$pb = '~/.gemini/config/plugins/talent-recruiter/skills/recruiter-playbook/scripts'

# 1. Audit one CV (ATS parseability + content quality + optional JD keyword coverage)
python "$pb\cv_audit.py" --cv "C:\path\CV.pdf" --jd "C:\path\jd.txt" --market id --format md

# 2. Blind-screen a folder of candidate CVs against one JD (Hat B)
python "$pb\cv_audit.py" --cv "C:\recruiting\REQ-001\candidates" --jd "C:\recruiting\REQ-001\jd.md" --redact --format md --out "C:\recruiting\REQ-001\screening-evidence.md"

# 3. Extract a .docx/.pdf CV to Markdown (e.g. before career-ops intake, which skips .docx)
python "$pb\cv_render.py" --extract "C:\path\Old CV.docx" --out "~/dev/career-ops/documents/old-cv.md"

# 4. Render a CV markdown (career-ops cv.md shape) to ATS-safe DOCX and HTML
python "$pb\cv_render.py" --cv "C:\path\cv.md" --docx "C:\out\Jane-Doe_CV.docx" --html "C:\out\Jane-Doe_CV.html" --paper a4

# 5. HTML -> PDF with career-ops' bundled Playwright (writes nothing inside career-ops)
node "$pb\html_to_pdf.mjs" "C:\out\Jane-Doe_CV.html" "C:\out\Jane-Doe_CV.pdf" --paper a4

# 6. Self-test all scripts
python "$pb\selftest.py"
```

`cv_audit.py` exit codes: 0 = audited (the findings are in the report), 2 = bad input or unreadable file.
Its scores are **evidence for recruiter judgement**, never the verdict on their own. Keyword
coverage is advisory: never add a keyword the candidate cannot back with real experience.
