# CV Build & Rewrite Standards

A CV has one job: earn a recruiter screen and a hiring-manager interview by proving—in six
seconds and then on a deeper read—that the candidate can do the target job at the target level
without risk.

---

## 1. Achievement-Mining Interview (building from scratch or lifting weak bullets)

Most candidates write job descriptions ("Responsible for managing substations") instead of
evidence ("Led 150 kV GIS bay extension across 3 EPC contractors; energised 2 weeks ahead of
outage window with zero LTI"). When facts are thin, mine them systematically, role by role:

1. **Context & scope:** What was the company/asset/product? What was the team size, budget,
   voltage/capacity/user scale, geography, or P&L? Who did you report to and who reported to you?
2. **Hardest problem:** What was broken, stuck, high-risk, or ambiguous when you arrived or during
   that project?
3. **Your specific action:** What did *you* decide, design, negotiate, build, audit, or change?
   Separate **"I"** from **"we"**—recruiters probe ownership immediately.
4. **Tools, standards & methods:** Which specific systems, software, codes, or frameworks did you
   use? (Clarify *used* vs *configured* vs *built*—never conflate.)
5. **Result & proof:** What changed because of your work? Time saved, cost avoided, uptime/reliability
   improved, defects caught, revenue won, audit passed, schedule met, stakeholders aligned?

**When the candidate has no exact number (Zero-Fabrication Rule):**
Never guess or invent a percentage. Offer legitimate alternatives:
- **Order-of-magnitude / verified range** the candidate genuinely knows (e.g., "across 12+ sites",
  "managing a 6-person team").
- **Operational / compliance proof** (e.g., "passed PLN witness testing on first attempt",
  "zero rework during commissioning", "adopted as the department standard").
- **Scope anchor** (e.g., "150/20 kV GIS substation", "USD 15M brownfield package", "3-country rollout").
- If the candidate cannot confirm a figure, honour the **4-option confirmation UX**: confirm as
  stated / provide exact figure / keep narrative-only (no number) / mark `user-cannot-confirm`.

---

## 2. Bullet Formula & Craft

**Formula:** `Strong Action Verb + Specific Scope / What You Owned + Measurable Result or Concrete Proof (+ How / Tools / Standards)`

| Weak (duty list) | Strong (evidence-backed) |
|---|---|
| Responsible for protection relay studies and SLD review | Audited 150 kV protection SLDs and relay coordination settings (IEC 60255) across 4 substations, identifying 11 CT saturation/selectivity issues prior to FAT |
| Worked on backend APIs and improved performance | Refactored order-matching APIs in Go and PostgreSQL, cutting p99 latency from 420 ms to 95 ms at 12k req/s peak load |
| Managed vendor relationships and project schedules | Negotiated scope and recovery schedules across 5 equipment vendors on a USD 18M brownfield upgrade, recovering 3 weeks of critical-path slip |

**Hard rules:**
- Start with a strong past-tense verb for prior roles, present tense for current role.
- Never open with "Responsible for", "Duties included", "Helped with", "Assisted in", "Tasked with".
- Zero first-person pronouns (`I`, `me`, `my`, `we`, `our`).
- 1–2 lines per bullet (max ~28 words). If a bullet hits 3 lines, split or tighten.
- Lead each role with the 2 highest-impact bullets for the target job (recruiters read top-down).
- 4–6 bullets for the current/most recent role; 3–5 for the next 1–2 roles; 1–3 for roles >8–10 years ago.
- Ban cliché fillers: *results-driven, detail-oriented, team player, hard-working, passionate,
  go-getter, dynamic, synergy, thought leader, seasoned professional, proven track record*.

**Verb bank by competency:**
- *Leadership & Ownership:* Led, Directed, Headed, Spearheaded, Championed, Mentored, Built, Scaled
- *Engineering & Build:* Designed, Engineered, Architected, Commissioned, Configured, Automated, Integrated, Validated
- *Audit, Risk & Quality:* Audited, Investigated, Resolved, Mitigated, Verified, Standardised, Certified, Remediated
- *Delivery & Operations:* Delivered, Executed, Coordinated, Mobilised, Streamlined, Recovered, Reduced, Accelerated
- *Commercial & Stakeholder:* Negotiated, Secured, Presented, Advised, Partnered, Aligned, Closed, Forecasted

---

## 3. Format, Length & Seniority Calibration

**Format selection:**
- **Reverse-chronological (default, 90%+ of cases):** Expected by ATS and recruiters worldwide.
- **Combination / Hybrid (career pivots, returners, technical-to-management moves):** Short
  "Key Highlights" or grouped "Core Competencies" block above a full reverse-chronological work
  history. Never omit dates or employers.
- **Pure functional CV:** Never recommend. Recruiters read it as hiding gaps, demotions or short tenures.

**Seniority calibration:**

| Level | Target length | Section emphasis |
|---|---|---|
| Graduate / Entry (<2 yrs) | **1 page** | Header → Summary (2–3 lines) → Education (top, with thesis/relevant coursework/honours) → Internships/Projects → Skills & Certs |
| Mid-level IC (2–6 yrs) | **1–2 pages** (1 page in US/tech; 1–2 in APAC/EU/engineering) | Header → Summary (3 lines) → Work Experience (results & hands-on depth) → Projects → Education & Certs → Skills |
| Senior / Lead / Principal (6–15 yrs) | **2 pages** | Header → Summary (3–4 lines + 2 hero proof points) → Core Competencies (6–8 phrases) → Work Experience (scope, technical leadership, business impact) → Selected Projects (if EPC/consulting) → Education, Licences & Certs → Skills |
| Manager / Director / VP / C-Suite | **2 pages** (up to 3 for senior EPC/oil & gas project portfolios in APAC/GCC) | Header → Executive Summary (scale: team, budget, P&L, geography) → Core Leadership Areas → Experience (commercial, org & transformation outcomes) → Board/Advisory/Education |

**Handling tricky histories (honest, never deceptive):**
- **Multiple roles at one company:** Stack under one company heading with total tenure, then list
  each title and its dates underneath so progression is unmistakable.
- **Short stints / layoffs / fixed-term contracts:** Label contract/consulting roles explicitly
  `(Contract)` or `(Fixed-Term)`. Keep dates accurate (MM/YYYY). Address layoffs neutrally only if
  needed in cover letter or interview—never defensive on the CV.
- **Career gaps (>6 months):** Explain briefly in one factual line if helpful (e.g., *Career Break —
  Full-time MSc / Family Care / Relocating, 2023–2024*) rather than stretching adjacent dates.
- **Very old experience (>12–15 years ago):** Condense into a brief `Earlier Career` section
  (Company, Title, Years, 0–1 line) unless directly relevant to the target role.

---

## 4. Canonical `cv.md` Shape (career-ops compatible)

career-ops scripts (`doctor.mjs`, `cv-title-check.mjs`, `verify-cv-structure.mjs`,
`jd-skill-gap.mjs`) and the playbook's `cv_render.py` parse `cv.md` by heading convention. Always
maintain this exact structure for Hat A (and Hat C when rendering via `cv_render.py`):

```markdown
# Full Name

**Location:** City, Country
**Email:** name@example.com
**Phone:** +62 xxx xxxx xxxx (omit in outreach; include on CV per market norm)
**LinkedIn:** linkedin.com/in/handle
**Portfolio:** domain.com (optional)
**GitHub:** github.com/handle (optional)

## Professional Summary

3–4 concise lines naming target role/domain, years of experience, core specialisations,
and 1–2 verifiable proof points with real numbers.

## Core Competencies

- Competency Phrase 1 | Competency Phrase 2 | Competency Phrase 3 | Competency Phrase 4

## Work Experience

### Company Name — City, Country

**Exact Job Title**
YYYY-MM – Present

- Action + scope + result bullet 1
- Action + scope + result bullet 2

### Previous Company — City, Country

**Exact Job Title**
YYYY-MM – YYYY-MM

- Action + scope + result bullet 1

## Projects

- **Project Name** (Role / Year) — Concrete scope, standards/tech, measurable outcome

## Education

- Degree, Major — University Name, Location (YYYY)

## Certifications

- Certification / Professional Licence Name — Issuing Body (YYYY, Licence # if applicable)

## Skills

- **Category 1:** Skill A, Skill B, Skill C
- **Category 2:** Skill D, Skill E, Skill F
```

**Parsing invariants:**
- Experience heading must be one of: `## Work Experience`, `## Experience`, `## Professional Experience`,
  `## Employment History`, `## Work History`.
- Each role header is `### Company — Location` (or `### Company -- Location`), followed by a bold
  `**Title**` line, then a plain dates line (`YYYY-MM – YYYY-MM`, `YYYY – YYYY`, or `Mon YYYY – Present`).
- Skills sit under `## Skills` (or a heading containing "Skills").
- Preserve exact company names, descriptors (`· {descriptor}`), chronological order and official
  titles when tailoring so `verify-cv-structure.mjs` and `cv-title-check.mjs` stay green.

---

## 5. ATS Hygiene & Ethical Keyword Tailoring

**ATS parseability rules:**
- Single-column layout (no two-column sidebars, no text boxes, no floating callouts).
- Standard section headers only (avoid creative headers like "My Journey" or "Toolbox").
- No nested tables; avoid layout tables altogether in `.docx` and `.html`.
- No critical info (name, email, phone) inside Word/PDF page headers or footers (many ATS parsers
  skip headers/footers entirely).
- No text baked into images, icons, skill bars, star ratings or SVGs.
- Standard system/embedded fonts (Calibri, Arial, Helvetica Neue, Liberation Sans, Segoe UI,
  Georgia; 10–11 pt body, 12–14 pt section headings, 18–24 pt name).
- Margins 0.5–0.75 in (12.7–19 mm); generous line spacing (1.15–1.35) and whitespace.
- Selectable UTF-8 text; avoid CSS `letter-spacing` or `small-caps` that splits heading glyphs on
  extraction (`P R O F E S S I O N A L` fails section parsers).

**Ethical keyword tailoring:**
- **Allowed:** Reordering bullets and skills so JD-relevant evidence appears first; adopting the
  JD's exact synonym for something the candidate *genuinely did* (e.g. CV says "fault-current study"
  and JD says "short-circuit analysis (IEC 60909)" → use "short-circuit / fault-current analysis
  (IEC 60909)" if the candidate actually used IEC 60909).
- **Allowed:** Writing out both the acronym and full term once (e.g., `Gas-Insulated Switchgear (GIS)`).
- **Forbidden:** Adding tools/standards/skills the candidate hasn't used, upgrading "exposure to"
  into "expert in", hidden/white-font text, or keyword stuffing that reads awkwardly to a human.
- **Distribution:** Place top JD-aligned real keywords naturally in Summary (top 4–5), first bullet
  of the most relevant roles, Core Competencies, and Skills.

---

## 6. Format Selection: PDF vs DOCX vs LaTeX

| Channel / Situation | Recommended format | Generator |
|---|---|---|
| Direct online ATS / employer portal (Workday, Greenhouse, Lever, Ashby, SmartRecruiters) | **PDF** (text-selectable, single-column) | Hat A: career-ops `pdf` mode · Hat C: `cv_render.py --html` + `html_to_pdf.mjs` |
| Recruitment agencies, headhunters, APAC/GCC/UK consultancies, portals asking for Word | **DOCX** (clean, editable so agency can rebrand/redact without corrupting layout) | Hat A: career-ops `text` → `cv_render.py --docx` · Hat C: `cv_render.py --docx` |
| Academic, research, quant, or user maintains a `.tex` CV | **LaTeX / PDF** | Hat A: career-ops `latex` / `latex-tex` |
| Plain-text form / paste box | **Markdown / ATS HTML** | Hat A: career-ops `text` or `pdf --ats` |
