# LinkedIn Profile Optimisation & Outreach Playbook

LinkedIn is a search engine used by recruiters via LinkedIn Recruiter (Boolean filters on **Headline,
Current Title, Skills, Location, Industry, Years of Experience**). It is also a live background
check against your CV.

---

## 1. CV ↔ LinkedIn Parity Rule (Non-Negotiable)

Before publishing any LinkedIn update, verify 1-to-1 consistency with `cv.md`:
- **Employers, official job titles, and employment dates (month/year)** must match `cv.md` verbatim.
  Discrepancies raise immediate flags during HireRight / Sterling / First Advantage background checks.
- Every metric, project, credential and authorship claim must trace to `cv.md` or `article-digest.md`.
- LinkedIn is *more conversational* than a CV (first person is fine in About), not *more inflated*.

---

## 2. LinkedIn Profile Architecture

### Headline (≤220 characters — highest search weight)
**Formula:** `Target/Current Role | 2–3 Core Domain Keywords & Standards | Differentiator or Scope`
- Avoid vague slogans ("Helping companies grow", "Passionate innovator").
- Front-load the exact title recruiters search for in the first 70 characters (visible on mobile & search cards).
- *Example (Engineering):* `Lead Electrical Engineer | HV/EHV Substations (66–500 kV GIS/AIS) & Protection (IEC 61850) | Greenfield & Brownfield EPC`
- *Example (Software/AI):* `Senior ML Platform Engineer | Production LLMOps, Distributed Inference & Python/Go | Scaling AI Systems`

### About Section (≤2,600 characters; first ~260–280 chars visible before "See more")
- **Lines 1–2 (the hook above the fold):** Who you are, seniority/domain, and your flagship proof point.
- **Middle (2–3 crisp paragraphs or tight bullet highlights):** Core problems you solve, 3–4 verified
  achievements with scope/outcomes, and the industries/standards you operate in.
- **Closing:** What roles/conversations you welcome (if actively searching or open) + clean contact
  pointer (email only if user wants public email; NEVER publish phone number).
- **Specialties line** (optional, natural prose or comma list): 8–12 high-signal search keywords
  genuinely backed by experience.

### Experience Section
- Mirror `cv.md` companies, titles and dates.
- Write 1–2 lines of context ("Scope: ...") + 3–5 outcome-oriented bullets per recent role.
- Attach **Featured** items / media only where non-confidential (published papers, public talks,
  open-source repos, portfolio demos, sanitised architecture write-ups).

### Skills, Licences & Settings
- **Skills (pin top 3):** Match the 3 highest-demand search terms of your target archetype; prune
  obsolete or irrelevant skills that dilute recruiter search ranking.
- **Licences & Certifications:** Include issuing body, date, credential ID where verifiable.
- **Custom URL:** `linkedin.com/in/firstname-lastname` (clean, no random trailing digits).
- **Open to Work:** Use **"Recruiters only"** when currently employed (note: LinkedIn hides it from
  your current employer's Recruiter seats, though third-party agencies or sister entities may still
  see it—always inform the user of this nuance before they toggle it). Green banner only if openly
  seeking / between roles and comfortable being publicly visible.

---

## 3. Outreach Strategy & Warm-Intro First Rule

Before writing any cold outreach (Hat A), check existing relationships first:
```powershell
Set-Location '~/dev/career-ops'; node contact-lookup.mjs --company "<Company>" --summary
Set-Location '~/dev/career-ops'; node linkedin-join.mjs --company "<Company>" --summary
```
Use career-ops `contacto` mode for finding targets and logging saved contacts (`data/contacts.tsv`).
**Privacy rule:** Never include the candidate's phone number in outreach drafts unless explicitly asked.

---

## 4. Character-Counted Message Templates (adapt from real facts — never send raw)

Verify character counts before handing over:
- **LinkedIn Free connection note:** strictly **≤200 characters** (spaces included).
- **LinkedIn Premium / Sales Navigator connection note:** strictly **≤300 characters**.
- **InMail / Direct Message / Email:** **75–140 words** (readable on a phone screen without scrolling).

### A. Connection Request — Recruiter / TA Partner (Free ≤200 chars)
> Hi {Name}, I applied for the {Role} ({Req ID}) at {Company}. With {X} yrs in {Core Domain},
> I'd love to connect and share how my work on {1 specific proof} maps to the team's needs.

### B. Connection Request — Hiring Manager (Premium ≤300 chars)
> Hi {Name}, I noticed your team is hiring a {Role} to tackle {specific JD priority}. I recently
> {1 verified achievement with scope/result} and just submitted my application. Would appreciate
> connecting in case my background is useful to your search.

### C. Connection Request — Team Peer / Coffee Chat (≤200 chars)
> Hi {Name}, fellow {domain} practitioner here — saw your work on {specific topic/team} at
> {Company}. I'm exploring the {Role} opening and would value 10 minutes on the team's tech/culture.

### D. Referral Request — Warm / 1st-Degree Contact (Email or LinkedIn DM)
> Hi {Name}, hope you're well.
>
> I saw {Company} opened a **{Role}** role ({Employer URL / Req ID}) and it lines up closely with
> my recent work — specifically {1–2 verified proof points tied to JD}.
>
> Before I submit directly, would you feel comfortable referring me or pointing me to the hiring
> manager? I've attached my tailored CV and a 3-line blurb you can paste directly so it takes under
> a minute. Totally understand if you don't know the team closely — zero pressure either way.
>
> Best, {Candidate Name}

*(Always include the copy-paste "Forwardable Blurb" so the referrer has zero friction: 3 sentences —
who the candidate is, 2 concrete proof points, link to req.)*

### E. Post-Application Follow-Up Cadence (use with `followup` mode)
- **Touch 1 (Day +1 to +2 after submitting):** Short LinkedIn note or email to recruiter/HM
  confirming submission + 1 crisp proof point.
- **Touch 2 (Day +7 to +10 business days, no reply):** Brief, polite nudge reiterating interest +
  one relevant insight or update (60–80 words). Never guilt-trip ("just checking if you saw my
  last email").
- **Touch 3 (Day +18 to +21, final polite close-the-loop):** "Checking in one last time on {Role}.
  Still very interested if the search is active; if priorities shifted, wishing you and the team
  all the best." Then stop chasing and focus energy on active pipelines.
- **Post-Interview Follow-Up:**
  - Within **24 hours**: personalised thank-you email referencing a concrete technical/business
    topic discussed + brief clarification on anything you want to sharpen.
  - **1–2 business days past promised timeline** (or 7 business days if no timeline given): polite
    status check to recruiter.
