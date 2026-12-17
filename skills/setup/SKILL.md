---
name: setup
description: Step 1 of 3 of the job-hunt plugin. Sets up the user's resume, target roles, locations, experience, salary, notice period and screening-question answers, and writes ~/.claude/job-hunt-data/profile.md. Use when the user says "set up job hunt", "job hunt setup", "step 1", "add my resume", "update my job preferences", or when /job-hunt reports that setup is missing.
---

# Job hunt — Step 1: your resume and preferences

Build the user's profile: the only source of truth the job search uses to pick jobs and answer screening questions. Nothing gets submitted to an employer that isn't in this profile, so accuracy matters more than speed.

The three steps:
1. **`/setup`** (this skill): resume + preferences → `profile.md`
2. **`/dryrun`**: connect Claude in Chrome, check sign-ins, explore matching jobs without applying
3. **`job-hunt`**: search and apply for real

## Files

Data folder: `~/.claude/job-hunt-data/` (Windows: `%USERPROFILE%\.claude\job-hunt-data\`). Create it if missing. Templates live in the `job-hunt` skill's folder, a sibling of this skill's base directory (`../job-hunt/`).

| File | What |
|---|---|
| `profile.md` | The profile you write here (structure: `../job-hunt/profile.example.md`) |
| `resume.<pdf/docx>` | A copy of the user's resume |
| `applied-jobs.md`, `manual-jobs.json` | Copy from the templates **only if missing**: never overwrite, they hold the user's history |
| `setup-status.json` | Progress of the three steps (see the end) |

If `profile.md` already exists, read it, show the user a short summary, and ask whether to **update some sections** or **start over**. Updating is the default; only change what they ask for.

## Process

### 1. Check prerequisites
- Python 3 is installed (`python --version`, or `python3`).
- PyMuPDF is importable (`python -c "import fitz"`). If not, ask the user before running `pip install pymupdf`.
Report what's missing; it doesn't block the rest of setup.

### 2. Get the resume
Ask for the path to their resume (PDF preferred, DOCX fine). Then:
- **PDF**: read it with the Read tool.
- **DOCX**: `python -c "import docx,sys;print('\n'.join(p.text for p in docx.Document(sys.argv[1]).paragraphs))" "<path>"` (needs `pip install python-docx`; ask first), or ask the user to export a PDF.
- Copy it into the data folder as `resume.pdf` / `resume.docx`.
- Remind them to upload **the same resume** to their Naukri and LinkedIn profiles. The portals send the resume saved there, not this file.

Extract from the resume: current and past roles with dates, total experience, skills, projects, education. **Do not guess** anything the resume doesn't say; leave it for the questions below.

### 3. Ask about preferences
Show what you extracted in a few lines and let the user correct it. Then ask, using AskUserQuestion where the answer is a choice (suggest options from the resume; the user can always type "Other") and plain chat for free text:

1. **Target roles**: 3–6 job titles. Suggest them from the resume. Ask if there's a specific desired position.
2. **Locations**: preferred cities, other acceptable cities, remote OK?, willing to relocate?
3. **Experience to search with** (years), and the highest JD minimum they'd still apply to.
4. **Salary**: current CTC, expected CTC, minimum acceptable (to skip low-paying postings).
5. **Availability**: notice period, can start immediately?, full-time only?
6. **Skills you do NOT have**: list 5–10 skills that commonly appear in JDs for their target roles but aren't on the resume, and ask which they genuinely lack. These get answered "No / 0" on forms. Also confirm numeric answers per skill ("Python = 2 yrs", self-ratings out of 10).
7. **Declarations** commonly asked on forms: valid passport, shift/night-shift OK, criminal conviction, health-related leave, companies they've worked at or recently interviewed with, cover letter preference.
8. **Exclusions**: companies or kinds of employers to skip (e.g. training/placement firms, specific companies).

Keep it to a few rounds of questions; don't interrogate. Anything the user skips stays as `ASK` in the profile, and the job search stops and asks when a form needs it.

### 4. Write `profile.md`
Follow the section structure of `../job-hunt/profile.example.md` exactly (the job-hunt skill reads these headings). Fill in:
- **Search settings**: roles; **Naukri keywords** as single short phrases, one search each (e.g. `data analyst`, `power bi`); **LinkedIn queries** using `OR` and quotes; cities; experience years.
- **Fit filter**, **Experience**, **Skills** (Have / Do NOT have / numeric answers), **Projects**, **Education**, **Compensation & availability**, **Declarations**, **Contact** (always "take from the portal profile").

Show the user the finished profile (or the changed sections) and get a yes before saving. Never include passwords.

### 5. Finish
Update `setup-status.json` (create it if missing, keep other keys):
```json
{"step1_profile": "<YYYY-MM-DD>", "resume": "resume.pdf"}
```
Then tell the user:
- where `profile.md` is, and that they can edit it by hand anytime;
- any missing prerequisite (PyMuPDF, resume not on the portals);
- **next: Step 2** — run `/dryrun` (as a plugin: `/job-hunt:dryrun`) to connect Chrome and preview matching jobs.

## Rules
- Only facts from the resume or the user. If unsure, ask, or write `ASK`.
- Never overwrite `applied-jobs.md` or `manual-jobs.json` if they exist.
- The data folder is private; never copy it into the repository.
