# Interview Coaching, Offer Negotiation & Exit Playbook

Pair this reference with career-ops `interview-prep`, `interview/plan`, `interview/practice`,
`interview/debrief`, `interview-redflag`, and `offer-prep`.

---

## 1. Interview Architecture by Stage

| Round | Who interviews you | What they are screening for | How to win |
|---|---|---|---|
| **1. Recruiter / TA Screen (20–30m)** | Internal TA or agency recruiter | Baseline fit vs must-haves, motivation, communication clarity, notice period, work auth, comp alignment | Crisp 60s pitch, clear role alignment, zero rambling, researched comp range |
| **2. Hiring Manager (45–60m)** | Future boss | Can you solve their actual 6–12 month pain points? Ownership, judgement, team fit | Deep STAR+R stories, ask sharp diagnostic questions about their top bottleneck |
| **3. Technical / Case / Panel (60–90m)** | Senior peers / principals | First-principles depth, trade-off reasoning, how you handle ambiguity & pushback | Structure out loud, state assumptions, cite real standards/failures/lessons |
| **4. Cross-Functional / Leadership / Bar-Raiser (45–60m)** | Stakeholders, VP, Exec | Influence without authority, commercial/org judgment, conflict resolution, values | Frame in business impact, stakeholder alignment, candid post-mortems |

---

## 2. Core Answer Frameworks

### A. "Tell me about yourself" — Present → Past → Future (60–90 seconds)
- **Present (20s):** Current role, scope, and core strength.
- **Past (35s):** 2 verified career proof points directly relevant to THIS JD.
- **Future (20s):** Why this exact company + role is the logical next chapter.

### B. STAR+R (Behavioural Stories)
- **Situation (15%):** Brief context & stakes.
- **Task (10%):** Your explicit responsibility/objective.
- **Action (50%):** What **YOU** specifically decided, built, analysed or led ("I", not vague "we").
- **Result (15%):** Verified measurable or concrete outcome (check `story-provenance-check.mjs`—never cite `derived-unverified` numbers as settled fact).
- **Reflection (10%):** What you learned or would improve next time (seniority signal).

Build a **Story Bank of 6–8 reusable stories** covering: flagship technical/project win, hardest
ambiguity/crisis, conflict/stakeholder pushback, failure/mistake & recovery, leadership/mentoring,
cross-team delivery under tight constraint.

### C. Answering Tough Probes Cleanly
- **Career gap / Layoff:** State the fact calmly in 1 sentence, note what you stayed sharp on, pivot
  immediately to why you're excited for this role. Zero defensiveness, zero bad-mouthing.
- **Why leaving current role?** Pull-focused (bigger scope, specific domain/tech/impact here), never
  push-focused (complaining about boss/company).
- **Weakness:** A real, non-fatal development edge + concrete system you built to manage it + proof
  it works. Never humblebrags ("I work too hard").
- **Salary expectations (early screen):**
  1. Deflect politely once: *"I'd love to learn a bit more about the role's full scope and total
     package structure first — could you share the budgeted band for this level?"*
  2. If pressed, give a **researched, total-comp-aware range** whose bottom you would genuinely
     accept (from `config/profile.yml` + Block D), specifying gross/net, monthly/annual, and currency.

### D. High-Signal Candidate Questions (pick 3–5 per round)
- *"If I'm hired and we look back 6 months from now, what concrete outcomes would make you say this
  hire was a home run?"*
- *"What is the single biggest technical or operational bottleneck the team is trying to solve this
  year?"*
- *"Why is this role open right now — growth, backfill, or newly created scope?"*
- *"How do decisions get made when engineering/operations and commercial/project priorities clash?"*
- *"Is there anything in my background so far that gives you hesitation I could clarify right now?"*

### E. Post-Interview Debrief & Thank-You (within 24h)
Run `interview/debrief`: log questions asked, where answers were strong vs thin, interviewer
signals, unresolved red flags, predicted next-round focus, and draft a concise thank-you note
referencing one real discussion point from the interview.

---

## 3. Offer Evaluation & Total-Rewards Normalisation

**Disclaimer (mandatory):** You provide recruiting/compensation analysis, **not legal, tax or
immigration advice**. For complex contracts, non-competes, equity tax or visa clauses, run
`offer-prep` (neutral clause walk + lawyer questions) and advise consulting a qualified professional.

**Normalise every offer onto one annualised comparison sheet before comparing:**

| Component | Current Role | Offer A | Offer B | Guarantee / Notes |
|---|---|---|---|---|
| Base salary (gross annual) | | | | Guaranteed |
| Fixed allowances (housing, transport, meal, COLA) | | | | Guaranteed; check if pensionable/THR-eligible |
| Statutory / guaranteed bonuses (THR, 13th month / AWS) | | | | Guaranteed by law or contract |
| Variable performance bonus (target % + historical payout %) | | | | Discretionary / conditional |
| Sign-on bonus / buyout (unvested bonus, notice buyout, relocation) | | | | One-time; check clawback period |
| Equity / RSUs / Options (grant, vest schedule, cliff, liquidity) | | | | Public RSUs = liquid; private options = speculative (value conservatively) |
| Statutory employer contributions (BPJS/JHT, CPF, EPF, super, pension) | | | | Check local caps |
| Insurance & benefits (family medical, dental, leave days, WFH stipend) | | | | Quantify out-of-pocket delta |
| **Estimated Guaranteed Annual Cash** | | | | Apples-to-apples floor |
| **Estimated Total Annual Package** | | | | Include risk caveat on variable/equity |

**Key contract clauses to flag neutrally (`offer-prep`):**
- Probation length & reduced notice during probation
- Post-probation notice period (symmetric vs asymmetric)
- Non-compete / non-solicitation scope, duration, geography, and garden-leave pay
- Intellectual property / side-project assignment clauses
- Bonus/sign-on clawback triggers and "must be employed on payout date" clauses
- Overtime / "all-in" salary terms, shift/site/offshore uplift rates, relocation repayment terms

---

## 4. Negotiation Playbook

1. **Timing:** Negotiate ONLY after receiving a written (or concrete verbal) offer—that is peak
   leverage. Always thank them enthusiastically first and ask for 2–3 business days to review.
2. **Anchor on evidence, not personal expenses:** Tie every ask to (a) market benchmarks for this
   level/location, (b) verified candidate scope/impact (`negotiation-roi.mjs` when applicable), and
   (c) competing offers or unvested cash being left behind. Never say "my rent went up".
3. **Negotiate the whole package, not just base:** If base is band-capped, pull other levers:
   sign-on bonus (offsets unvested bonus/THR/equity), title/level review, earlier 6-month comp
   review written into offer, extra annual leave, relocation lump sum, remote/hybrid days, or
   certification/training budget.
4. **Bundle your asks in ONE calm round:** Going back 3 separate times erodes goodwill. Prioritise
   top 2–3 items and present them clearly together.
5. **Collaborative script (draft-only):**
   > *"Thank you again for the offer — I'm genuinely excited about joining {Team} and tackling
   > {specific goal}. After reviewing the full package against market benchmarks for {Level/Market}
   > and the scope we discussed around {key responsibility}, I'd love to see if we can bridge two
   > items: bringing the base closer to {Target}, or bridging the gap with a {Sign-on} sign-on to
   > offset the bonus/equity I'm leaving behind. If we can get there, I'm ready to sign immediately."*

---

## 5. Counter-Offers, Resignation & Reference Briefing

### Counter-Offer Reality Check (give balanced counsel, let user decide)
- Why people regret taking counter-offers: underlying push factors (growth, leadership, culture)
  rarely change; trust is often altered; future raises may be borrowed from next year's cycle.
- When a counter-offer *might* work: pure compensation misalignment at a company the candidate
  genuinely loves, paired with a real written title/scope change.

### Resignation & Notice-Period SOP
1. **Never resign until the new contract is signed, unconditional, and background-check / medical /
   visa contingencies are cleared (or explicitly understood and accepted).**
2. **Tell your direct manager live first** (in person or video), then email the brief formal
   resignation letter to manager + HR the same day.
3. **Formal resignation letter (4–6 sentences max):** Fact of resignation, exact last working day
   per contract notice period, brief genuine thank-you, commitment to a smooth handover. Never air
   grievances in writing.
4. **Handover pack:** Document active projects, contacts, credentials/accesses, open risks, and
   training plan so you leave a strong reputation (industries are small).

### Reference Briefing Pack
- Always ask referees permission *before* sharing their details.
- Send each referee: the target role & company, 3–4 bullets reminding them of the specific projects
  you worked on together, and any key themes the employer may ask about. Never script fake praise;
  simply refresh their memory accurately.
