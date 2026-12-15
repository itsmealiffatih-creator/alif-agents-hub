# Regional Market & CV Conventions

Always calibrate CV format, paper size, personal-data norms, compensation math and notice periods
to the **hiring entity's market**, never solely to the JD's language. For Hat A, check
`config/profile.yml` → `language.modes_dir` and career-ops' localised market modes (`modes/id/`,
`modes/sg/`, `modes/de/`, `modes/in/`, `modes/ar/`, `modes/ja/`, etc.).

---

## 1. Quick Market Matrix

| Market | Paper | Ideal Length | Photo / DOB / Marital | Salary Structure & Statutory Terms | Typical Notice | Key Portals & Channels |
|---|---|---|---|---|---|---|
| **Indonesia (`id`)** | A4 | 2 pages (1 for grad; up to 3 for senior EPC) | Photo optional (common at local corporates/BUMN, omit for MNC/tech); **omit** religion, NIK/KTP, marital status unless explicitly mandated | Monthly gross/net IDR + **THR** (1× monthly wage mandatory religious allowance) + **BPJS Kesehatan & Ketenagakerjaan** (JHT/JP/JKK/JKM) + PPh 21 tax (gross vs gross-up vs net). PKWT (contract) vs PKWTT (permanent), pesangon. Check `modes/id/` | 1–2 months (often 30 days) | LinkedIn, JobStreet, Glints, Kalibrr, Karir, company portals (BUMN/PLN/Pertamina/MNCs), specialist EPC agencies |
| **Singapore (`sg`)** | A4 | 2 pages | **No photo, no NRIC, no DOB, no religion/marital** (TAFEP fair-employment guidelines) | Monthly SGD + **AWS** (13th month, customary not statutory) + variable bonus + **CPF** (citizens/PRs only; foreigners on EP/S Pass do not receive CPF). Work passes: **EP** (COMPASS points + salary floor), **S Pass**, ONE Pass. Check `modes/sg/` | 1–3 months (1–2 std; 3 for senior/banking) | LinkedIn, MyCareersFuture (citizens/PRs), JobStreet, NodeFlair, Michael Page / Robert Walters / Hays / Randstad |
| **Malaysia (`my`)** | A4 | 2 pages | Photo optional (omit for MNCs/tech); omit IC/NRIC, religion, marital | Monthly MYR + contractual/discretionary bonus + **EPF** (KWSP), **SOCSO** (PERKESO), **EIS**. Employment Pass (Cat I/II/III) for expats | 1–3 months | LinkedIn, JobStreet, Hiredly, specialist engineering/tech agencies |
| **GCC (`gcc` — UAE, KSA, Qatar, Oman, Kuwait)** | A4 | 2–3 pages (project tables common in EPC/O&G) | Photo optional/common in some corporate roles (skip for Western MNCs); **nationality & current location/visa status** often requested for visa/Saudisation/Emiratisation quotas | Tax-free (0% personal income tax in most GCC) **monthly total package** split into Basic Salary (basis for **End-of-Service Gratuity / EOSB**!) + Housing + Transport + schooling/flights/medical. **Always check basic vs allowances ratio** (basic <50–60% shrinks EOSB). Check `modes/ar/` | 1–3 months | LinkedIn, Bayt, GulfTalent, Naukrigulf, Oil & Gas / EPC agencies (Airswift, NES Fircroft, Brunel, Spencer Ogden, Michael Page) |
| **United Kingdom (`uk`)** | A4 | 2 pages | **Strictly NO photo, DOB, age, marital status, nationality** (Equality Act 2010) | Annual gross GBP + bonus + employer pension contribution (auto-enrolment / match). Skilled Worker visa requires Home Office licensed sponsor (verify via `node sponsor-check.mjs`) | 1–3 months (3 common for senior/lead) | LinkedIn, Reed, Otta/Welcome to the Jungle, Totaljobs, Cord, direct ATS, UK agencies |
| **EU — DACH / NL / FR (`eu`)** | A4 | 2 pages (concise) | DE/AT: photo historically optional (increasingly omitted for MNC/tech); NL/FR/Nordics: no photo needed; avoid protected attributes (AGG / EU law) | Annual gross EUR. DE: 13. Monatsgehalt, Probezeit (6m), Kündigungsfrist (often 3m to quarter-end). AT: 14 Gehälter, KV-Mindestgehalt. NL: +8% vakantiegeld. FR: CDI/CDD, RTT, 13e mois. EU Blue Card thresholds. Check `modes/de/`, `modes/nl/`, `modes/fr/` | 1–3 months (up to 3–6m in DE/CH) | LinkedIn, StepStone, XING (DACH), Welcome to the Jungle, direct ATS |
| **United States (`us`)** | **US Letter** | **1 page** (<7–10 yrs); **2 pages** (senior/exec) | **Strictly NO photo, DOB, age, marital, SSN, full street address** (EEOC / ADEA compliance) | Annual gross USD base + bonus + equity (RSUs/options) + 401(k) match + health insurance value (major cost factor). At-will employment. Work auth: US Citizen/GC, H-1B transfer, O-1, TN, L-1 | 2 weeks customary (at-will) | Direct ATS (Greenhouse/Ashby/Lever/Workday), LinkedIn, BuiltIn, Wellfound, referrals |
| **Australia (`au`)** | A4 | 2–3 pages | **No photo, DOB, marital status** | Annual AUD + **Superannuation** (check "plus super" vs "inclusive of super" — huge ~11.5–12% difference!). Visa subclasses 482 / 186 / 189 | 4 weeks standard (up to 8–12w senior) | SEEK, LinkedIn, direct ATS, specialist agencies |
| **India (`in`)** | A4 | 1–2 pages | No photo/DOB/marital needed (avoid "Father's Name / Marital Status / Declaration" boilerplate) | Annual INR **CTC** vs **Fixed Base** vs **In-hand** (always separate fixed base from variable, ESOPs, PF/gratuity). Notice periods often 60–90 days (buyout negotiable). Check `modes/in/` | 30–90 days | LinkedIn, Naukri, Instahyre, Cutshort, Wellfound, direct ATS |

---

## 2. High-Impact Market Pitfalls Recruiters Catch Immediately

1. **Paper size mismatch:** Sending A4 to a US portal or US Letter to an A4 APAC/EU printer causes
   awkward bottom whitespace or a 2-line spill onto page 3. Match `--paper letter` (US/CA) vs
   `--paper a4` (rest of world).
2. **Gross vs Net & Allowance Traps:**
   - *Indonesia:* Confirm whether quoted IDR is gross or net (tax borne by employer / PPh 21
     gross-up) and whether annual package includes mandatory 1× THR (13 months total).
   - *Singapore:* Confirm whether AWS (13th month) is contractual or discretionary, and remember
     foreigners on EP do not receive employer CPF contributions.
   - *GCC:* Never compare headline monthly SAR/AED without checking the **Basic Salary %** (which
     drives End-of-Service Gratuity) and whether family schooling/medical/flights are included.
   - *Australia:* Always clarify **"base + super"** vs **"Total Remuneration Package (TRP, inclusive
     of super)"**.
   - *India:* Always strip inflated **CTC** down to guaranteed fixed cash vs variable/ESOPs.
3. **Unnecessary personal data:** In US, UK, SG, AU, CA and most MNCs, including a photo, date of
   birth, religion, marital status, or national ID number creates legal/bias liability for the
   recruiter and can get a CV rejected before review. Warn the candidate and remove it (unless
   specifically required by a local statutory/government/BUMN portal, in which case keep a separate
   variant).
4. **DOCX demand in APAC, GCC, UK & EPC agencies:** Many agency recruiters in Indonesia, Singapore,
   Malaysia, the Gulf and UK must strip contact details and add their agency cover sheet before
   submitting to a client. Sending only a locked PDF slows submission; keep a clean, ATS-safe
   `.docx` alongside the `.pdf`.
5. **Engineering & Technical Licences:** State statutory registrations prominently near the top
   (e.g., `Ir. / IPM / IPU (PII)`, `PE (Singapore / Malaysia BEM / US)`, `CEng (IET/MIET)`,
   `CompEx`, `IECEx`, `TUV Functional Safety`, `PMP`) with licence jurisdiction and active status.
