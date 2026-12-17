# job-hunt — a Claude Code plugin

Let Claude search **Naukri** and **LinkedIn (Easy Apply)** for jobs that fit you, apply to the good ones, and collect the rest (company-site-only jobs) into a clickable PDF you can work through yourself.

It drives your own signed-in Chrome through the **Claude in Chrome** extension, answers screening questions **only from a profile file you write**, and keeps a log so it never applies twice.

## What it does

Every time you run `/job-hunt` (or say "find more jobs in Hyderabad", "how many have you applied?" …):

1. Reads your profile, your application log and your manual-apply list.
2. Searches Naukri and LinkedIn for fresh postings that match your roles, cities and experience.
3. Reads each JD's real experience requirement (job cards are often wrong) and skips what doesn't fit.
4. Applies via Naukri "Apply" and LinkedIn "Easy Apply", unticking "Follow company" boxes.
5. Puts "Apply on company site" jobs into `Manual_Apply_Jobs.pdf` on your Desktop.
6. Reports: new applications, answers it gave, skipped jobs with reasons, links for you, blocked questions.

## Requirements

- [Claude Code](https://claude.com/claude-code)
- Google Chrome with the **Claude in Chrome** extension connected to Claude Code (`claude --chrome`)
- Signed in to **naukri.com** and **linkedin.com** in that Chrome profile, with your resume uploaded on both
- Python 3 with PyMuPDF: `pip install pymupdf`

## Install

```
/plugin marketplace add manish-git1/job-hunt
/plugin install job-hunt@job-hunt-plugin
```

Or, without the plugin system, copy `skills/job-hunt/` into `~/.claude/skills/job-hunt/`.

## Set up your profile

Run `/job-hunt` once. It creates your data folder and stops:

```
~/.claude/job-hunt-data/
├── profile.md          ← fill this in (copied from profile.example.md)
├── applied-jobs.md     ← application log, kept up to date by Claude
└── manual-jobs.json    ← jobs for you to apply to yourself
```

Fill in `profile.md` honestly: target roles, cities, experience, skills you **do** and **don't** have, CTC, notice period, declarations. Then run `/job-hunt` again.

If a screening question isn't covered by your profile, Claude stops and asks you (and can add your answer to the profile). In unattended runs it skips that job and lists the question instead of guessing.

## Usage

```
/job-hunt
find more jobs in Bengaluru and remote too
how many jobs have you applied
I applied to the Zensar one   ← marks it done and rebuilds the PDF
```

### Optional: run it daily

`scripts/run-daily.ps1` (Windows) runs `/job-hunt` headless; point Windows Task Scheduler at it. On macOS/Linux use cron with the same `claude -p "/job-hunt …" --chrome --allowedTools …` command. Unattended runs never guess answers.

## Disclaimer — read this

- **Terms of service.** LinkedIn and Naukri restrict automated activity. Using this may get your account limited or banned. You run it at your own risk; keep the volume modest.
- **You are responsible for what is submitted.** Everything sent to employers comes from your `profile.md`. Keep it accurate, and review the report after each run.
- **Privacy.** Your profile and logs stay on your machine in `~/.claude/job-hunt-data/`. Never commit that folder.
- The page-reading snippets depend on the sites' current HTML and may break when they change.

## License

MIT
