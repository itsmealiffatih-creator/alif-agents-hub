# Hiring-Side Recruiter Toolkit (Hat B)

**Hard Isolation Rule:** All hiring-side artefacts live strictly in
`<active workspace>\recruiting\<REQ-ID>-<role-slug>\`:
- `intake.md` — Locked hiring-manager intake, must-haves, knock-outs, weights
- `jd.md` — Final published job description
- `sourcing.md` — Target companies, Boolean/X-ray strings, outreach templates
- `candidates\CAND-###\` — Raw candidate files (redacted during scoring)
- `scorecards\CAND-###.md` — Evidence-cited scorecards + interview probes
- `shortlist.md` — Blind comparison matrix & disposition log
- `interview-kit.md` — Structured questions, competency map, 1–5 anchors

**NEVER** place any third-party CV, candidate PII, JD or scorecard inside `~/dev/career-ops/`.
Remind the user to purge candidate personal data once the requisition closes.

---

## 1. Hiring-Manager Intake Checklist (lock BEFORE writing JD or reading CVs)

1. **Business case & timing:** Backfill, growth, or new capability? Target start date & real urgency?
2. **90-day / 12-month success metrics:** What concrete deliverables define a "great hire" at month 6
   and month 12?
3. **Must-haves (hard cap: 5–7 items):** What truly causes failure on Day 1 if missing? Separate
   genuine must-haves from trainable nice-to-haves.
4. **Knock-outs:** Statutory licences, work authorisation, mandatory languages, on-site/travel needs.
5. **Rubric weights:** Confirm or adjust default weights from `cv-screening-rubric.md` (sum = 100%).
6. **Level, reporting line & comp band:** Official grade, manager, direct reports, approved salary
   range & total-rewards structure.
7. **Interview loop & bar:** Exact stages, interviewers, assigned competencies (zero overlap),
   SLA for feedback (ideally 24–48h per stage).
8. **Target talent pool:** 5–10 comparable companies/industries where this talent already operates,
   plus known deal-breakers.

---

## 2. High-Converting, Inclusive Job Description Structure

- **Clear, searchable job title:** Use standard industry titles (not "Ninja", "Rockstar", "Guru").
- **Role Summary (3–4 lines):** Mission, team context, reporting line, and why this role matters.
- **What You'll Own / First 6–12 Months:** 5–7 outcome-focused bullets (what they will build,
  deliver or solve — not an endless chore list).
- **What You Bring (Must-Haves, ≤6–7 bullets):** Realistic, job-related skills and proven scope.
  Avoid inflated years-of-experience gates or unnecessary degree requirements when equivalent
  experience works.
- **Nice-to-Haves (3–4 bullets):** Clearly labelled optional so strong candidates (especially
  underrepresented groups) don't self-select out.
- **Location, Work Model & Compensation:** Exact city/remote/hybrid days, travel %, salary band
  (mandatory in EU Pay Transparency / several US states; strongly recommended everywhere).
- **Hiring Process:** 3–4 transparent stages with estimated timeline.
- **Bias & Compliance Check:** Neutral wording (no gendered/ageist terms like "young/energetic",
  "digital native", "recent grad" unless a lawful graduate scheme); no unlawful protected-class
  requirements (age caps, marital status, gender, religion, photo requirements).

---

## 3. Sourcing Strategy & Boolean / X-Ray Templates

### LinkedIn / ATS Boolean Operators
- Exact phrase: `"protection engineer"` · Grouping: `(GIS OR AIS OR "gas insulated")`
- Must include: `AND` · Exclude: `NOT (intern OR recruiter OR sales)`
- *Note:* Always uppercase `AND`, `OR`, `NOT`; verify balanced parentheses.

### Google X-Ray Patterns (public profiles only — never scrape behind logins)
- **LinkedIn profiles:**
  `site:linkedin.com/in ("Lead Electrical Engineer" OR "Senior Substation Engineer") ("150 kV" OR "275 kV" OR "500 kV" OR GIS) ("Jakarta" OR "Indonesia" OR "Singapore") -intitle:profiles -inurl:dir`
- **GitHub / Portfolio profiles:**
  `site:github.com ("PyTorch" OR "vLLM") ("Kubernetes" OR "Ray") ("Singapore" OR "Indonesia")`

### Passive Candidate Outreach (Sourcing InMail / Email, <120 words)
1. **Specific hook:** Why *them* specifically (cite 1 public project/role—never "I was impressed by
   your profile").
2. **Concrete opportunity:** Company (or honest confidential context), level, the interesting
   problem they'd own, work model, and comp band.
3. **Low-friction CTA:** "Open to a quick 15-minute chat this week, even just to compare notes?"

---

## 4. Structured Interview Kit & Scorecard

Every interviewer receives ONE assigned competency slice (no two interviewers repeating "walk me
through your CV"):
- **Competency name + definition**
- **2–3 standardised behavioural/technical questions** (asked identically to every candidate)
- **Follow-up probes** ("What specifically did *you* decide?", "What trade-off did you reject?",
  "What metric changed?")
- **1–5 Behavioural Anchors:**
  - `5` — Exceptional, self-directed mastery; proactively prevents failure modes; raises the team's bar.
  - `4` — Strong, independent execution at target level; concrete ownership & measurable results.
  - `3` — Competent baseline with minor coaching needed; mixed specificity.
  - `2` — Superficial or theoretical answers; relies heavily on others; misses key risks.
  - `1` — Clear gap or red flag; cannot explain own work or core fundamentals.
- **Independent scoring rule:** Interviewers submit written evidence + scores *before* the debrief
  to prevent anchoring/groupthink.
- **Illegal / Off-Limits Questions (NEVER include):** Age/birth year, marital/family plans,
  pregnancy, religion, ethnicity/national origin, health/disability, political affiliation,
  salary history (banned in many jurisdictions—ask salary *expectations* instead).

---

## 5. Candidate Communications Templates (respectful, fast, legally clean)

### A. Interview Invite
Include: role title, stage, exact date/time with **timezone**, duration, meeting link/address,
interviewer names & titles, what to expect/prepare, and accessibility/accommodation note.

### B. Post-Screen / Post-Interview Rejection (humane, legally safe)
- Deliver promptly (never ghost).
- Thank them genuinely for their time.
- Keep reasons **objective, job-related, and brief** (avoid subjective character remarks or legal
  exposure). Example: *"While we appreciated your background in {strength}, we are moving forward
  with candidates whose recent hands-on experience aligns more closely with our {specific must-have}
  requirements."*
- Invite them to stay connected for future roles only if genuinely true.

### C. Reference-Check Guide (always after conditional offer or explicit candidate permission)
Ask 2–3 former managers/peers the same 5 behavioural questions:
1. Context of working together (dates, reporting relationship, scope).
2. Biggest tangible contribution or toughest challenge they owned.
3. Where they needed coaching or what management style helps them thrive.
4. How they collaborate under deadline pressure or disagreement.
5. "Would you enthusiastically rehire them for a similar or more senior role, and why?"
