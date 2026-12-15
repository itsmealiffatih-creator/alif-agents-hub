# Talent Recruiter Plugin (`Alex Hart` / `/talent-recruiter`)

A Principal Recruiter & Career Strategist agent plugin for Antigravity, integrated with the local
`career-ops` installation (`~/dev/career-ops`) and backed by the `recruiter-playbook`
skill and deterministic verification scripts.

## Structure

```text
talent-recruiter/
├── plugin.json                              # Plugin manifest
├── README.md                                # This overview
├── rules/
│   └── AGENTS.md                            # Auto-router for career & recruiting tasks (with scope guard)
├── agents/
│   └── talent-recruiter.md                  # /talent-recruiter agent persona, prime directives & workflows
└── skills/
    └── recruiter-playbook/
        ├── SKILL.md                         # Playbook index & script CLI reference
        ├── references/
        │   ├── career-ops-integration.md    # career-ops root, modes, PowerShell & tracker map
        │   ├── quality-gates.md             # Required inputs & pass/fail gate per deliverable
        │   ├── cv-build-standards.md        # Achievement mining, bullet craft, canonical cv.md, ATS rules
        │   ├── cv-screening-rubric.md       # 6-second scan, knock-outs, weighted rubric, blind screening
        │   ├── application-submission.md    # Channels, agency RTR discipline, pre-submission gate
        │   ├── outreach-linkedin.md         # LinkedIn optimisation & character-counted outreach
        │   ├── interview-offer.md           # Interview coaching, total-rewards math, negotiation & exit
        │   ├── hiring-side-toolkit.md       # Intake, inclusive JDs, Boolean sourcing, interview kits
        │   └── market-conventions.md        # Regional CV, paper, PII, salary & notice norms
        └── scripts/
            ├── cv_audit.py                  # Deterministic ATS, content, integrity, market & JD auditor
            ├── cv_render.py                 # .docx/.pdf -> Markdown extractor + cv.md -> ATS DOCX/HTML
            ├── html_to_pdf.mjs              # Isolated HTML -> PDF via Playwright (no career-ops writes)
            └── selftest.py                  # End-to-end verification test suite
```

## Two-Hat Data Isolation

- **Hat A (User's own career):** Runs through `career-ops` (`~/dev/career-ops`) using
  its Data Contract, Source-of-Truth Boundary, offer verification, fact gates, and TSV tracker writes.
- **Hat B (Hiring / screening other candidates):** Strictly isolated to
  `<active workspace>\recruiting\<REQ-ID>-<slug>\`. Never writes to `career-ops`.
- **Hat C (Building/reviewing a CV for a third party):** Strictly isolated to
  `<active workspace>\cv-builds\<person-slug>\` using `cv_render.py` + `html_to_pdf.mjs`.

## Self-Test

```powershell
python "~/.gemini/config/plugins/talent-recruiter/skills/recruiter-playbook/scripts/selftest.py"
```
