# job-hunt — a Claude Code plugin

Let Claude search **Naukri** and **LinkedIn (Easy Apply)** for jobs that fit your resume, apply to the good ones, and collect the rest (company-site-only jobs) into a clickable PDF you can work through yourself.

It drives your own signed-in Chrome through the **Claude in Chrome** extension, answers screening questions **only from a profile built from your resume and your answers**, and keeps a log so it never applies twice.

## How it works: 3 steps

```
 Step 1: /setup            Step 2: /dryrun                  Step 3: /job-hunt
 ───────────────           ──────────────────────           ─────────────────────
 resume + preferences  →   Chrome extension check     →     search, apply, report
 → profile.md              sign-in check, preview jobs      (repeat whenever you like)
                           (nothing is applied to)
```

| Step | Command | What you do | What Claude does |
|---|---|---|---|
| 1 | `/setup` | Give your resume, answer a few questions | Reads the resume, builds your profile, saves it after you approve |
| 2 | `/dryrun` | Install the Chrome extension, sign in to Naukri / LinkedIn | Checks everything works, previews matching jobs **without applying**, suggests profile tweaks |
| 3 | `/job-hunt` | Review the report | Searches, applies to good fits, lists company-site jobs in a PDF |

Steps 1 and 2 are one-time. `/job-hunt` won't start until both are done, and tells you which one is missing.

> **Command names.** Installed as a plugin, the commands are namespaced: `/job-hunt:setup`, `/job-hunt:dryrun`, `/job-hunt:job-hunt`. Copied into `~/.claude/skills/`, they are `/setup`, `/dryrun`, `/job-hunt`. Plain words work too: "step 1", "do a dry run", "find jobs".

## Requirements

- [Claude Code](https://claude.com/claude-code)
- **Google Chrome** with the **Claude in Chrome** extension (set up in step 2)
- Accounts on **naukri.com** and/or **linkedin.com**, with your resume uploaded on them
- **Python 3** with PyMuPDF (`pip install pymupdf`), used to build the manual-apply PDF

## Install

From GitHub, inside Claude Code:

```
/plugin marketplace add manish-git1/job-hunt
/plugin install job-hunt@job-hunt-plugin
```

Or from a local clone:

```
git clone https://github.com/manish-git1/job-hunt.git
claude                      # start Claude Code, then:
/plugin marketplace add ./job-hunt
/plugin install job-hunt@job-hunt-plugin
```

Or, without the plugin system, copy the three folders in `skills/` (`job-hunt`, `setup`, `dryrun`) into `~/.claude/skills/`. Keep them side by side: `/setup` and `/dryrun` use files from the `job-hunt` folder.

---

## Step 1 — Your resume and preferences: `/setup`

Run `/setup` and Claude will:

1. **Check prerequisites**: Python and PyMuPDF (it asks before installing anything).
2. **Ask for your resume**: the path to a PDF (preferred) or DOCX. It reads it and saves a copy in your data folder.
3. **Show what it extracted**: roles, dates, total experience, skills, projects, education. Correct anything that's wrong.
4. **Ask about your preferences**:
   - target roles, and any specific desired position
   - preferred and acceptable cities, remote, willingness to relocate
   - years of experience to search with, and the highest JD minimum you'd still apply to
   - current, expected and minimum acceptable salary
   - notice period, immediate start, full-time only
   - skills common in your target JDs that you **don't** have (answered "No / 0" on forms), and numeric answers like "Python = 2 yrs"
   - common declarations: passport, shifts, past employers, cover letter, etc.
   - companies or kinds of employers to skip
5. **Show the full profile** and save it only after you say yes.

Anything you skip stays as `ASK` in the profile; the job search stops and asks you when a form needs it.

Your data lives outside the repo, on your machine only:

```
~/.claude/job-hunt-data/          (Windows: %USERPROFILE%\.claude\job-hunt-data\)
├── profile.md          ← your profile: the ONLY source of answers given to employers
├── resume.pdf          ← copy of your resume
├── applied-jobs.md     ← application log, kept up to date by Claude
├── manual-jobs.json    ← jobs for you to apply to yourself
├── explore-results.md  ← jobs found by the last dry run
└── setup-status.json   ← which steps are done
```

Run `/setup` again any time to update your preferences, or edit `profile.md` by hand.

> **Upload the same resume to your Naukri and LinkedIn profiles.** The portals send the resume saved there, not the local copy.

## Step 2 — Connect Chrome and do a dry run: `/dryrun`

First, connect the browser:

1. Install **Claude in Chrome** from the [Chrome Web Store](https://chromewebstore.google.com) (search "Claude"), pin it, and sign in with the **same Claude account** you use for Claude Code.
2. Start Claude Code with `claude --chrome`, or run `/chrome` inside Claude Code and enable it.
3. In that Chrome, sign in to **naukri.com** and **linkedin.com** yourself. Claude never types passwords or OTPs.

Then run `/dryrun`. Claude works through a checklist and **never clicks Apply, Submit, Save or Follow**:

| Check | Pass means |
|---|---|
| Step 1 done | `profile.md` exists |
| Chrome connected | the extension answers and Claude can open a tab |
| Naukri signed in | your Naukri dashboard loads (and a resume is visible on your profile) |
| LinkedIn signed in | your LinkedIn feed loads |
| Job preview | a small search finds jobs; Claude reads up to ~10 JDs and rates each **Strong / Possible / Skip** against your resume, with reasons and how it would be applied |
| PDF tool | `make_pdf.py` can build a test PDF |

You get the checklist (with a fix for every ❌), a table of matching jobs with links (also saved to `explore-results.md`), and suggestions such as "these keywords return nothing relevant" or "most good jobs need skill X". Claude changes your profile only if you agree.

Step 2 counts as done when Chrome is connected and at least one portal is signed in. `/job-hunt` then only uses the portals that passed.

## Step 3 — The real hunt: `/job-hunt`

Each run, Claude:

1. Checks steps 1 and 2 are done, then reads your profile, application log and manual-apply list.
2. Searches Naukri and LinkedIn for fresh postings (about the last week) matching your roles, cities and experience.
3. Reads each JD's **real** experience requirement (job cards are often wrong) and applies your fit filter: experience, role, seniority, salary, full-time, skills you lack.
4. Skips anything already applied to or already listed.
5. Applies via Naukri **Apply** and LinkedIn **Easy Apply**, answering screening questions **only from your profile**, and unticks "Follow company" boxes.
6. Logs each application to `applied-jobs.md` as soon as it succeeds.
7. Puts jobs you must apply to yourself (company site, other portals, blocked questions) into `manual-jobs.json` and builds **`Manual_Apply_Jobs.pdf`** on your Desktop, with clickable links.
8. Reports:
   - a table of new applications and the running total
   - any non-obvious answers it gave
   - skipped jobs with reasons
   - company-site links for you
   - questions that blocked an application
   - the PDF path and how many open jobs it lists

If a screening question isn't covered by your profile, Claude **stops and asks you**, then offers to add the answer to your profile so it isn't asked again.

### Everyday use

```
/job-hunt
find more jobs in Bengaluru and remote too
how many jobs have you applied
I applied to the Zensar one        ← marks it done and rebuilds the PDF
/setup                             ← change roles, cities, salary…
/dryrun                            ← re-check after Chrome or sign-in problems
```

### Optional: run it daily

`scripts/run-daily.ps1` (Windows) opens Chrome if needed and runs `/job-hunt` headless; point Windows Task Scheduler at it. Logs go to `~/.claude/job-hunt-data/logs/`. On macOS/Linux use cron with the same `claude -p "/job-hunt …" --chrome --allowedTools …` command.

Finish steps 1 and 2 interactively first. Unattended runs never guess: a job with an unanswerable question goes to the manual-apply list with the question noted.

## Troubleshooting

| Problem | Fix |
|---|---|
| `/job-hunt` says setup is missing | Run `/setup` (step 1), then `/dryrun` (step 2) |
| Chrome tools not found / extension not responding | Make sure Chrome is open, the extension is signed in, and Claude Code was started with `claude --chrome` (or `/chrome`); then `/dryrun` |
| Portal shows ❌ signed out | Sign in yourself in that Chrome window, then `/dryrun` again |
| Dry run finds few or no jobs | Accept the keyword / city suggestions, or run `/setup` to broaden roles or locations |
| PDF not created | `pip install pymupdf` |
| Wrong resume sent | Upload the right one on the portal's profile page; that's the one the portals send |

## Repository layout

```
.claude-plugin/          plugin and marketplace manifests
skills/setup/            step 1: /setup
skills/dryrun/           step 2: /dryrun
skills/job-hunt/         step 3: /job-hunt, plus templates and make_pdf.py
scripts/run-daily.ps1    optional scheduled run (Windows)
```

## Disclaimer — read this

- **Terms of service.** LinkedIn and Naukri restrict automated activity. Using this may get your account limited or banned. You run it at your own risk; keep the volume modest.
- **You are responsible for what is submitted.** Everything sent to employers comes from your `profile.md`. Keep it accurate, and review the report after each run.
- **Privacy.** Your resume, profile and logs stay on your machine in `~/.claude/job-hunt-data/`. Never commit that folder.
- The page-reading snippets depend on the sites' current HTML and may break when they change.

## License

MIT
