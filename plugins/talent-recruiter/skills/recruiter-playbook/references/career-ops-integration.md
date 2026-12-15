# career-ops Integration Map (Hat A: the user's own career)

The authoritative sources are `~/dev/career-ops/AGENTS.md` (contract) and
`~/.gemini/config/skills/career-ops/SKILL.md` (router). This file is a working map:
if it ever disagrees with those, **they win**. Re-read them after a career-ops update.

## 1. Roots and loading order

| Item | Value |
|------|-------|
| `PROJECT_ROOT` | `~/dev/career-ops` |
| `DATA_ROOT` | `node doctor.mjs --json` → `data_root` (default: same as PROJECT_ROOT) |
| User Layer (never auto-updated) | `cv.md`, `config/profile.yml`, `config/cv-facts.json`, `modes/_profile.md`, `modes/_custom.md`, `modes/_brief.md`, `voice-dna.md`, `writing-samples/*`, `article-digest.md`, `portals.yml`, `data/*`, `documents/*`, `jds/*`, `reports/*`, `output/*`, `interview-prep/*`, `batch/tracker-additions/*` |
| System Layer (do not edit) | `modes/_shared.md` and other `modes/*.md`, `AGENTS.md`, `*.mjs`, `templates/*`, `dashboard/*`, `batch/*` (except tracker-additions) |

Loading order for a mode (from the router): resolved `modes/_shared.md` (English first, then the market
dir) → `modes/_profile.md` → `modes/_custom.md` → `modes/{mode}.md`. Some modes skip
`_shared.md`, and `triage` loads only its own file. Follow the router's "Context Loading by Mode" table.
Inject the output-language directive from `config/profile.yml` → `language.output`.

## 2. Session start (silent)

```powershell
Set-Location '~/dev/career-ops'; node doctor.mjs --json
Set-Location '~/dev/career-ops'; node update-system.mjs check
```

- `onboardingNeeded: true` → run the Intake Call before profile-dependent work.
- `unpersonalized` non-empty → warn before `scan`, `pipeline` or `batch`.
- `active_cli: unset` → after onboarding, run `node remember-cli.mjs antigravity`.
- Update available → tell the user: "career-ops update available (v{local} → v{remote}). Your data (CV,
  profile, tracker, reports) will NOT be touched. Want me to update?" Yes → `node
  update-system.mjs apply --confirm`. No → `node update-system.mjs dismiss --version {remote}`.

## 3. Intake Call = AGENTS.md onboarding (PowerShell recipe)

1. `node doctor.mjs --json --init-templates` (copies `_profile.md`, `_custom.md`, `_brief.md` and
   `voice-dna.md` from templates if they are absent, and preserves existing files).
2. **CV.** Paste, LinkedIn, an existing file, or build from scratch. Write `cv.md` in the career-ops
   heading shape (see `cv-build-standards.md` §4). Get approval first.
3. **Profile answers.** Full name, email, location and timezone, target roles, salary target range and
   currency (plus minimum), years of experience, and spend tier (economy, standard or premium). If years of experience < 2
   or the targets are entry level, ask about one-page CVs (`"cv": {"max_pages": 1}`). Ask about the experience
   filter stretch (`portals.experience_filter`).
4. **Portals.** Title keywords (positive and negative), countries and cities (never "Remote" as a place).
   Note that postings labelled only "Remote" won't match a country allow-list.
5. Write the answers JSON with `write_file` to `DATA_ROOT\data\.onboard-answers.json`, then:

   ```powershell
   Set-Location '~/dev/career-ops'; node onboard-write.mjs --answers '~/dev/career-ops/data/.onboard-answers.json'; Remove-Item '~/dev/career-ops/data/.onboard-answers.json'
   ```

   Shape (only answered fields; omit `minimum` if none was given):

   ```json
   {
     "candidate": { "full_name": "", "email": "", "location": "City, Region", "years_of_experience": 0 },
     "target_roles": [""],
     "compensation": { "target_range": "", "currency": "IDR", "minimum": "" },
     "location": { "country": "", "city": "", "timezone": "Asia/Jakarta" },
     "spend_tier": "standard",
     "archetypes": [{ "name": "", "level": "", "fit": "primary" }],
     "narrative": { "headline": "", "superpowers": [""], "proof_points": [{ "name": "", "hero_metric": "" }] },
     "portals": { "positive": [""], "negative": [], "countries": [""], "cities": [] }
   }
   ```

   To change an answer later, rerun with `--force --only profile` or `--force --only portals`. Never hand-edit
   `portals.yml` or the answered profile fields.
6. **Tracker.** If `data/applications.md` is missing, create it with the header from AGENTS.md Step 4.
7. **Get to know the user:** superpower, energising and draining work, deal-breakers, best achievement,
   publications. Store these in `config/profile.yml` (narrative), `modes/_profile.md` or
   `article-digest.md`, never in `_shared.md`.
8. **Ready:** `node remember-cli.mjs antigravity` → `node doctor.mjs` → confirm, and offer a recurring scan
   (the user can set it with `/schedule`).

## 4. Mode quick reference

| Mode | Purpose | Writes |
|------|---------|--------|
| `auto-pipeline` | JD or URL → evaluation report + PDF + tracker | report, PDF, TSV |
| `oferta` | Evaluation only (Blocks A–G; H at 4.5 or above) | report, TSV |
| `ofertas` | Compare or rank several offers | — |
| `triage` | Fast go/no-go from `_brief.md` | nothing |
| `pdf` | ATS-optimised tailored CV PDF (fact-gated; `--ats` variant; `--hm-audit`) | output/ |
| `text` / `latex` / `latex-tex` | Markdown / Overleaf / in-place .tex CV | output/ |
| `ats` | Payload lint + HTML ATS score | — |
| `cover` | Cover letter | output/ |
| `email` | Application email draft (never sends) | — |
| `apply` | Live form assistant via Playwright; stops before Submit | report persist |
| `contacto` | Find contacts + draft LinkedIn message | contacts |
| `deep` · `interview-redflag` | Company research · employer warning signs | — |
| `interview-prep` · `interview/plan` · `interview/practice` · `interview/debrief` | Interview cycle | interview-prep/ |
| `interview` | One-question-at-a-time profile and CV onboarding interview | cv.md / profile (confirmed) |
| `master-profile` · `intake` · `add` · `expand` | Build or enrich source-backed facts | confirmed writes only |
| `scan` · `discover` · `pipeline` · `batch` · `titles` | Find and process jobs | pipeline, scan-history |
| `tracker` · `followup` · `reply-watch` · `outcome` · `agent-inbox` | Pipeline admin | tracker via scripts |
| `patterns` · `calibrate` · `upskill` · `training` · `project` | Analytics and development | — |
| `offer-prep` | Contract clause walk + lawyer questions (not legal advice) | — |
| `retro` | Turn corrections into accepted rules | `_custom.md` / `_profile.md` |
| `update` | System update with diff preview | system files |

## 5. Script map (all run from PROJECT_ROOT)

| Need | Command |
|------|---------|
| Health / setup | `node doctor.mjs [--json]` |
| Posting live? | `node check-liveness.mjs <url>` |
| Fetch JD text (known ATS) | `node fetch-jd.mjs <url>` |
| Duplicate before applying | `node precheck-duplicate.mjs --company "<c>" --title "<t>" [--req <id>] [--url <u>]` |
| Reserve report number | `node reserve-report-num.mjs [--count N]` / `--release <range>` |
| Merge tracker additions | `node merge-tracker.mjs` |
| Change status | `node set-status.mjs --report <report#> <State> [--note "<text>"]` or `node set-status.mjs <tracker#\|company> <State>` |
| Seed follow-up after Applied | `node followup-seed.mjs <appNum> [--date YYYY-MM-DD]` |
| Follow-up cadence | `node followup-cadence.mjs` |
| Closing soon | `node closing-soon.mjs --summary [--within 7]` |
| Pipeline health | `node verify-pipeline.mjs` |
| Lifetime stats | `node stats.mjs --summary` |
| Keyword coverage (report vs CV) | `node keyword-match.mjs ...` |
| JD skill gap vs cv.md | `node jd-skill-gap.mjs --summary ...` |
| Title consistency | `node cv-title-check.mjs --summary` |
| CV sync check (first evaluation of session) | `node cv-sync-check.mjs` |
| ATS score of generated HTML | `node verify-ats.mjs output/<file>.html` |
| Story-bank provenance | `node story-provenance-check.mjs --summary` |
| Strip invisible Unicode before sending | `node clean-markers.mjs audit <file>` |
| Role clarity of a posting | `node role-clarity.mjs --summary ...` |
| Warm intros from LinkedIn export | `node linkedin-join.mjs --summary` |
| Record outcome | `node outcome.mjs <selector> <type>` |

Check `--help` on any script before first use in a session if its arguments are not shown here. Scripts
that read posting-derived values: pass them via a JSON file, never interpolated into the command line.

## 6. Tracker rules (hard)

- Never edit `data/applications.md` directly. New rows go in as a headed TSV in
  `DATA_ROOT\batch\tracker-additions\{num}-{company-slug}.tsv`:

  ```
  num	date	company	role	status	score	pdf	report	notes	url
  042	2026-12-09	Acme	Senior Engineer	Evaluated	4.2/5	✅	[042](reports/042-acme-2026-12-09.md)	one-line note	https://...
  ```

  Then run `node merge-tracker.mjs`.
- Canonical states only: `Evaluated, Applied, Responded, Assessment, Interview, Offer, Hired, Rejected,
  Discarded, SKIP`. No bold, no dates and no extra text in the status field.
- Never create a duplicate company+role row. Update the existing one.
- Agency postings: `via` column = the confirmed agency. Unknown end employer → company `?` plus a descriptor
  in notes.

## 7. Celebrations and asks

- On `Hired`, celebrate first, then follow AGENTS.md "Hired Wall" exactly (one ask, user-submitted, no
  salary).
- After an interactive run that saved an evaluation report, run `node community-asks.mjs next` and
  relay its output exactly as AGENTS.md says. If it prints nothing, say nothing.
