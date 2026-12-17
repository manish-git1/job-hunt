---
name: job-hunt
description: Find and apply to jobs on Naukri and LinkedIn (Easy Apply) via Claude in Chrome, answer screening questions only from the user's profile, list company-site jobs in a PDF, and log every application. Use when the user says "find jobs", "apply to jobs", "job hunt", "find more jobs in <city>", or "how many jobs have you applied".
---

# Job hunt (Naukri + LinkedIn)

Search fresh postings, apply to good fits, collect jobs the user must apply to themselves, and report.

## Files

- **Data folder:** `~/.claude/job-hunt-data/` (on Windows `%USERPROFILE%\.claude\job-hunt-data\`). It holds the user's own files and survives plugin updates:
  - `profile.md`: the candidate profile and search settings. **Answer only from this file.**
  - `applied-jobs.md`: every submitted application, plus a "Skipped" list.
  - `manual-jobs.json`: jobs the user must apply to themselves.
  - `setup-status.json`: progress of the three setup steps.

## Before anything: steps 1 and 2 must be done

This skill is **Step 3** of three. Read `setup-status.json` first:
- No `step1_profile`, or no `profile.md` → **stop**. Tell the user to run Step 1, **`/setup`** (as a plugin: `/job-hunt:setup`), which sets up their resume and preferences. Never run with the example profile.
- No `step2_dryrun` → **stop**. Tell the user to run Step 2, **`/dryrun`** (`/job-hunt:dryrun`), which connects Claude in Chrome and checks their portal sign-ins.
- Both present → continue. Only use the portals listed in `portals` (default: both). If `applied-jobs.md` or `manual-jobs.json` is missing, copy the template from this skill's base directory.

If the browser tools fail mid-run (extension disconnected), stop and tell the user to re-run Step 2.

## Every run, in order

1. Read `profile.md`, `applied-jobs.md` and `manual-jobs.json`. **Skip any job already in either file** (match on Naukri ID, LinkedIn job ID, or company+role) and any card LinkedIn marks "Applied".
2. Search and apply (sections below), using the cities, keywords and fit filter from `profile.md`. If the user names cities in their request, use those instead. Append each submitted application to `applied-jobs.md` **as soon as it succeeds**. Add skipped jobs to its "Skipped" line with a short reason.
3. Every fit you could not apply to (company-site only, another portal, or blocked by a question) → append to `manual-jobs.json` as `{"added","company","role","location","note","url","status":"open"}`.
4. Build the PDF: `python "<skill base dir>/make_pdf.py"`. It writes `~/Desktop/Manual_Apply_Jobs.pdf` with the `status: "open"` entries as clickable links. When the user says they applied to one, set its status to `"done"` and rebuild.
5. Report (format at the bottom).

**Unattended (scheduled) runs:** never guess. If a screening question isn't answerable from `profile.md`, close that form, add the job to `manual-jobs.json` with the note `blocked: <question>`, and continue.

## Answer policy

- Answer only from `profile.md`. If a question isn't covered, **stop and ask the user**, then offer to add the answer to `profile.md`. Never invent facts.
- Skills listed under "Do NOT have" are answered No or 0, even if that lowers the match.
- Contact details (phone, email, LinkedIn): use what the portal pre-fills from the user's saved profile or resume.

## Fit filter

Use the profile's fit filter. By default:
- **Apply** when the experience range includes the user's experience, the role is in the target list, it was posted within about 2 weeks, any salary shown reaches the minimum, and it is full-time.
- **Skip** when the JD states a higher minimum experience, the role is senior/lead/architect, it is part-time, it is a training/placement company, the pay is below the minimum, or it needs mandatory skills the user lacks.
- **Always read the JD's experience line.** Card ranges on Naukri and LinkedIn are often wrong.

## Browser workflow (Claude in Chrome)

Load the tools in one ToolSearch call: `tabs_context_mcp, tabs_create_mcp, navigate, computer, find, javascript_tool, get_page_text, browser_batch, tabs_close_mcp`. Work in a new tab, batch actions with `browser_batch`, and close the tab when done.

### Naukri

Use **one keyword per search**. Multi-keyword URLs get redirected and lose the experience and date filters.
`https://www.naukri.com/<keyword-slug>-jobs-in-<city>?k=<keyword>&l=<city1>%2C%20<city2>&experience=<yrs>&jobAge=7`
For remote, add `&wfhType=2` and leave out the city.

List results (wait about 2 s after navigating; output is capped near 1,000 characters, so keep it short):
```js
[...document.querySelectorAll('a.title')].map(a=>{const c=a.closest('.srp-jobtuple-wrapper')||a.parentElement.parentElement.parentElement; const t=c.innerText.replace(/\s+/g,' '); return [a.innerText.trim().slice(0,26),((c.querySelector('.comp-name')||{}).innerText||'').slice(0,15),(t.match(/\d+-\d+ Yrs/)||[''])[0],(t.match(/[\d.]+-[\d.]+ Lacs/)||[''])[0],(a.href.match(/(\d{12})/)||[''])[0]].join('|')}).filter(s=>!/\|([2-9]|1\d)-\d+ Yrs/.test(s)).join('\n')
```
Job page: `https://www.naukri.com/job-listings-<12-digit id>`. Read the title, the Apply button text, "Posted:", and the experience lines of the JD (text after "Job description").
- **"Apply on company site"**: don't apply; add it to `manual-jobs.json`.
- **"Apply"**: untick any "Follow <company>" checkbox, then click Apply. Don't put long sleeps in the same script as the click: the page navigates.
- **Screening questions** appear in a chat panel on the right. Click radio labels, or type into the "Type message here" box, then click Save at the bottom of the panel. Keep answers short (numbers only for year questions).
- **Success** means the title is "Apply Confirmation" or the URL contains `multiApplyResp={"<id>":200}`.
- **"Something went wrong"**: reload the job page and click Apply again. It resumes at the pending question.

### LinkedIn (Easy Apply only)

`https://www.linkedin.com/jobs/search/?keywords=<q>&geoId=<geo>&f_E=1%2C2&f_TPR=r604800&f_AL=true` (add `&f_WT=2` for remote).
geoId: India 102713980, Bengaluru 105214831, Hyderabad 105556991, Pune 114806696. For other cities, use the location box on LinkedIn.

1. Read the list with `document.querySelector('main').innerText`. Click a card by matching its title and company. Read the JD from the text after "About the job". Don't read `location.search`: it's blocked.
2. `find` "Easy Apply button in job details pane", then click it. The form is a modal; use screenshots and coordinates.
3. If "This job may not be the best fit" appears and the JD fits, click "Continue applying".
4. Contact and resume pages are prefilled (pick the newest resume), so click Next.
5. Answer the additional questions from `profile.md`.
6. On Review, scroll down, **untick "Follow <company>"**, check the answers, then Submit.
7. Dismiss the "Update profile" prompt with "Not now".

Jobs that have only an external "Apply" button go in `manual-jobs.json`.

## Rules

- Use only portals the user is already signed in to. Never enter passwords, create accounts, or sign in anywhere. For other portals, only collect links.
- Never apply twice. Check `applied-jobs.md` and the "Applied" badge.
- Don't change the user's resume or portal profile unless asked.
- Keep the volume reasonable. These sites restrict automation, and the user's account is at stake.

## Report to the user

1. A table of new applications (company, role, location, portal) and the running total.
2. Any non-obvious answers given.
3. Skipped jobs, one line each with the reason.
4. Company-site links for the user to apply to.
5. Questions that blocked an application.
6. The path to `Manual_Apply_Jobs.pdf` and how many open jobs it lists.
