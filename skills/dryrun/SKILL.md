---
name: dryrun
description: Step 2 of 3 of the job-hunt plugin. Checks that the Claude in Chrome extension is installed and connected, that the user is signed in to Naukri and LinkedIn, then does a dry run that searches and ranks jobs matching the user's resume and profile WITHOUT applying. Use when the user says "step 2", "dry run", "check chrome", "test job hunt", "explore jobs", "preview jobs that fit me", or when /job-hunt reports the browser check is missing.
---

# Job hunt — Step 2: connect Chrome and do a dry run

Make sure everything the real run needs works, and show the user which jobs fit them, **without applying to anything**.

The three steps:
1. **`/setup`**: resume + preferences → `profile.md`
2. **`/dryrun`** (this skill): connect Claude in Chrome, check sign-ins, explore matching jobs
3. **`job-hunt`**: search and apply for real

**Hard rule for this whole skill: never click Apply, Easy Apply, Submit, Save job, Follow, or anything that changes the user's accounts.** Only navigate and read.

Data folder: `~/.claude/job-hunt-data/` (Windows: `%USERPROFILE%\.claude\job-hunt-data\`).

## Checklist

Track each check as ✅ / ❌ and show the full list at the end.

### 0. Step 1 is done
Read `setup-status.json` and `profile.md`. If `step1_profile` is missing or `profile.md` doesn't exist, stop and tell the user to run **`/setup`** first (as a plugin: `/job-hunt:setup`).

### 1. Claude in Chrome is connected
Load the browser tools in one ToolSearch call:
`select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp`

Then call `tabs_context_mcp` with `createIfEmpty: true`.

If the tools don't exist or the call fails, stop and walk the user through:
1. Install **Claude in Chrome** from the Chrome Web Store: https://chromewebstore.google.com (search "Claude"). Google Chrome is required.
2. Pin it, open it, and sign in with the **same Claude account** as Claude Code.
3. Restart Claude Code with `claude --chrome`, or run `/chrome` inside Claude Code and enable it.
4. Run this step again.

Don't continue the dry run until this works.

### 2. Signed in to the job portals
Open a **new tab** (`tabs_create_mcp`) and use it for everything below; close it at the end.

- **Naukri**: go to `https://www.naukri.com/mnjuser/homepage`. Signed in if it stays there and shows the user's dashboard; signed out if it redirects to a login page or shows "Login" / "Register".
- **LinkedIn**: go to `https://www.linkedin.com/feed/`. Signed in if the feed loads; signed out if it redirects to `/login`, `/authwall` or `/checkpoint`.
- **Resume on the portal** (best effort): on Naukri's profile page (`https://www.naukri.com/mnjuser/profile`) check the Resume section shows an uploaded file. Report what you see; don't upload anything.

If signed out: ask the user to sign in **themselves** in that Chrome window, then re-check. **Never type passwords, OTPs or create accounts.** One portal working is enough to continue; report the other as ❌.

### 3. Explore jobs that fit (read-only)
Using the search settings and fit filter in `profile.md`, follow the **search** instructions in the `job-hunt` skill (`../job-hunt/SKILL.md`, sections "Naukri" and "LinkedIn": URLs, list-reading snippet, JD reading). Keep it small:
- 2 Naukri keywords and 1 LinkedIn query, preferred cities (or remote) only.
- Read the JD of up to ~10 promising jobs in total. Skip anything already in `applied-jobs.md`.

For each job read, judge fit against the **resume and profile**:
- **Strong / Possible / Skip**, with one-line reasons (experience match, role match, skills they have vs. mandatory skills they lack, salary, location).
- How it would be applied: Naukri **Apply**, LinkedIn **Easy Apply**, or **company site** (manual).
- Any screening question you can see coming that `profile.md` couldn't answer.

Write the results to `explore-results.md` in the data folder (overwrite it each dry run), with links.

### 4. PDF tool works
Run `python "<job-hunt skill dir>/make_pdf.py" "<data folder>/dryrun-test.pdf"`, then delete `dryrun-test.pdf`. ❌ if PyMuPDF is missing (suggest `pip install pymupdf`).

### 5. Tune the profile
From what you saw, suggest concrete changes, e.g.:
- keywords returning nothing relevant → replace them; too few results → add cities/remote or broaden roles;
- most good jobs need a skill marked "Do NOT have" → tell the user (don't change it);
- fit filter too strict/loose given the results;
- screening answers that will be needed but are `ASK` / missing.

Apply a change to `profile.md` only after the user agrees.

## Finish

If checks 1 and 2 (at least one portal) passed, update `setup-status.json` (keep other keys):
```json
{"step2_dryrun": "<YYYY-MM-DD>", "portals": ["naukri", "linkedin"]}
```
(list only the portals that passed).

Report to the user:
1. The checklist (✅ / ❌ with how to fix each ❌).
2. A table of the matching jobs: fit, company, role, location, experience, apply method, link.
3. Suggested profile changes (and which were applied).
4. **Next: Step 3** — run `/job-hunt` to search and apply for real. Remind them that LinkedIn and Naukri restrict automation, and to keep volumes modest.

If a required check failed, don't mark step 2 done; say exactly what to fix and to run this step again.
