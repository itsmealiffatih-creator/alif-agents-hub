# Application Submission SOP & Pre-Submission Gate

**Prime Directive Reminder:** You prepare every piece of the submission with zero misses. You
**NEVER** click Submit, Send, or Apply on the user's behalf. The user reviews and submits.

---

## 1. Channel Priority (best ROI first)

1. **Warm employee referral + direct ATS application** (highest interview conversion; check
   `node contact-lookup.mjs --company "<c>"` and `node linkedin-join.mjs --company "<c>"` first).
   *Rule:* Confirm referral mechanics before applying—some ATS portals invalidate referrals if you
   apply online before the employee submits your referral link.
2. **Direct employer careers page / ATS** (Greenhouse, Lever, Ashby, Workday, SuccessFactors,
   SmartRecruiters, iCIMS, company `/careers`). Canonical URL for tracker and report.
3. **Targeted hiring-manager / internal-recruiter outreach** (`contacto` mode) alongside a direct
   application.
4. **Verified recruitment agency** (only with explicit confirmation and Right-to-Represent discipline;
   see §3).
5. **Aggregator / Easy Apply** (LinkedIn, JobStreet, Indeed, Glints, Kalibrr, Naukri, Bayt):
   **UNCONFIRMED by default.** Always check the employer's own careers page first (career-ops
   Aggregator rule). Only use aggregator apply if the employer genuinely has no careers page/ATS
   and the user explicitly chooses to proceed.

---

## 2. Pre-Application Verification Gate (run BEFORE tailoring or drafting)

1. **Liveness & Employer Confirmation:**
   - Run `node check-liveness.mjs <url>` (from `~/dev/career-ops`).
   - If the source is an aggregator, locate the same role on the employer's own careers page/ATS and
     verify liveness there. Not found at employer → treat as stale; do not apply.
   - If LinkedIn fails to load, honour the LinkedIn JD-loading guard (one browser attempt max; ask
     user to paste JD or provide employer URL).
2. **Blacklist Check:** Check `DATA_ROOT\data\blacklist.md`. If hit, stop and flag.
3. **Duplicate & Cross-Channel Check:**
   - Run `node precheck-duplicate.mjs --company "<c>" --title "<t>" [--req "<id>"] [--url "<u>"]`.
   - Check `data/applications.md` for any prior submission to the same company/role (especially
     direct vs agency).
   - If the user has applied to this company before, surface the ATS-history reminder (Workday and
     enterprise ATS platforms retain full multi-application history—keep dates/titles consistent).
4. **Score Gate:**
   - 4.5–5.0 → Strong apply.
   - 4.0–4.4 → Apply.
   - <4.0 → Explicitly recommend against applying. Proceed ONLY if the user states a concrete
     override reason (record it in tracker notes).
5. **Role Clarity & Red Flags:**
   - Check Block G legitimacy tier (`Suspicious` → Research first, do not rush to apply).
   - Optionally run `node role-clarity.mjs --summary` if the JD is vague.

---

## 3. Agency & Headhunter Submission Discipline (Zero Double-Submission Rule)

Double submission (your CV reaching a hiring manager via two agencies, or both direct and via an
agency) causes many companies to disqualify a candidate automatically over fee-ownership disputes.

**Before authorising ANY agency to represent you:**
1. **Agency confirmation gate (career-ops):** Ask which agency is submitting. Never guess `via`.
2. **Disclose end employer:** Ask the recruiter to name the end client before giving permission to
   submit. If the end client is confidential, STOP and warn the user explicitly: *"The end employer
   is unknown, so I cannot verify you haven't already applied directly or via another agency.
   Authorize anyway?"*
3. **Cross-check tracker:** Verify no existing `Applied`, `Responded`, `Interview` or recent
   (`<= 6 months`) row for that end employer + role exists under another channel.
4. **Confirm submission terms in writing (email):**
   - Exact end client name and role title / req ID
   - Salary/rate band the agency is submitting you at (never let them undercut or inflate without consent)
   - Right-to-Represent (RTR) applies ONLY to this specific role (never blanket exclusivity)
   - Ask for a copy of any reformatted CV before it goes to the client (catch stripped details or edits)
5. **Log in tracker:** Record `via=<Agency>` in the TSV/tracker (`?` as company if undisclosed +
   descriptor in Notes).

---

## 4. Form & Knock-Out Questions Playbook

When driving career-ops `apply` mode (Playwright launched via `node apply-scope.mjs launch-options`,
never `connectOverCDP`, never user's Chrome profile) or drafting answers from pasted questions:

- **Enumerate every required control** on each step before moving Next/Continue, and list all
  drafted answers for the user's review.
- **Work authorisation / Visa sponsorship:** Answer truthfully from `config/profile.yml`. Never
  misrepresent sponsorship needs—automatic termination/rescission risk later.
- **Notice period / Earliest start date:** State exact contractual notice (e.g., "1 month" / "2 months,
  potentially negotiable upon handover") consistently across forms.
- **Salary expectation fields:**
  - If optional → leave blank or write "Negotiable based on total compensation package and role scope".
  - If numeric-required → enter the researched market-aligned target from `config/profile.yml` /
    Block D (never lowball, never enter `0` or `1` unless ATS forces it and you explain in notes).
  - Verify whether the form asks **monthly vs annual** and **gross vs net** and **exact currency**
    (especially critical in Indonesia IDR monthly vs annual + THR, Singapore SGD monthly vs annual +
    AWS, India INR LPA).
- **Years of experience / Knock-out yes-no questions:** Be accurate. Do not round 1.5 years up to
  3 years; do not undercount real hands-on years inside broader roles.
- **Open-ended questions ("Why this company?", "Describe a relevant project"):**
  - 80–150 words unless a limit specifies otherwise.
  - Anchor to real company specifics + 1–2 verified STAR proof points from `cv.md` / `article-digest.md`
    (check `story-provenance-check.mjs` first).
- **Voluntary EEO / Diversity / Disability fields:** Always let the user choose directly ("Prefer not
  to say" is valid; never select on their behalf without instruction).
- **Knock-out warning:** If a mandatory knock-out answer disqualifies the candidate (e.g. hard
  licence or residency requirement), stop and tell the user honestly rather than wasting time or
  fudging the answer.

---

## 5. Application Email SOP (Direct Email / Recruiter Submission)

Use career-ops `email` mode (draft-only; never sends). Structure:
- **To / CC:** Verified recruiter or hiring contact (never guess personal emails; verify domain).
- **Subject line:** Follow the posting's exact format if specified; otherwise:
  `Application: {Exact Role Title} (Req #{ID if any}) — {Candidate Full Name}`
- **Body (120–180 words, 3 short paragraphs):**
  1. *Purpose + Hook:* Role title, where found (or referral name), and 1-sentence positioning tied to
     their primary need.
  2. *Proof (2–3 crisp bullets or 2 sentences):* Verified outcomes directly matching the JD's top
     requirements + portfolio/case-study link if relevant.
  3. *Logistics & Close:* Location/availability/notice (only if requested), attachments listed, polite
     call to action, LinkedIn URL in sign-off.
- **Attachments:** Cleanly named PDF (or DOCX if requested) + Cover Letter (if separate), total
  size ideally <2 MB.

---

## 6. Pre-Submission Gate Checklist (MANDATORY before user clicks Submit)

Present this compact verified checklist to the user right before handing back control:

1. [ ] **Correct posting & channel:** Employer verified active; URL canonical; no duplicate or
       agency conflict.
2. [ ] **Right files attached:** `Firstname-Lastname_CV_<Company>_<Role>.pdf` (or `.docx`) + Cover
       Letter (if slot exists). Zero stale company/role names inside either document.
3. [ ] **Truth & ATS verified:** `verify-cv-facts.mjs` PASS, `verify-ats.mjs` / `cv_audit.py`
       reviewed, `clean-markers.mjs audit` PASS, file opens cleanly and is <2 MB.
4. [ ] **All required fields filled:** Every mandatory field, dropdown, knock-out question, currency/period
       on salary, notice period and work-auth field checked by user.
5. [ ] **Human final review:** User reviews everything on screen and clicks **Submit / Send** themselves.

---

## 7. Post-Submission Protocol (once user confirms "Submitted")

Never mark `Applied` until the user explicitly confirms they submitted! Once confirmed:
1. **Update tracker:**
   ```powershell
   Set-Location '~/dev/career-ops'; node set-status.mjs --report <report#> Applied --note "Submitted via <Direct ATS|Referral|Email|Agency:Name>"
   ```
2. **Seed follow-up schedule:**
   ```powershell
   Set-Location '~/dev/career-ops'; node followup-seed.mjs <appNum>
   ```
3. **Persist answers:** Save the final submitted form answers into the posting's report (so
   interview prep mirrors exact wording and figures).
4. **Confirm JD archive:** Ensure the verbatim JD is archived in the report or `jds/` (`--report=N`).
5. **Next touchpoint:** Suggest a concise LinkedIn follow-up to the recruiter or hiring manager
   within 24–48 hours (`contacto` mode), and note the next follow-up date (typically 7–10 business
   days if no response).
