"""Build Manual_Apply_Jobs.pdf from manual-jobs.json.

Usage: python make_pdf.py [output.pdf]
Reads ~/.claude/job-hunt-data/manual-jobs.json (override with JOB_HUNT_DATA env var).
Default output: ~/Desktop/Manual_Apply_Jobs.pdf (or the home folder if there is no Desktop).
Only entries with status "open" are listed (set status to "done" once applied).
Requires: pip install pymupdf
"""
import datetime
import html
import json
import os
import pathlib
import sys

import fitz  # PyMuPDF

DATA = pathlib.Path(os.environ.get("JOB_HUNT_DATA", pathlib.Path.home() / ".claude" / "job-hunt-data"))
desktop = pathlib.Path.home() / "Desktop"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (desktop if desktop.is_dir() else pathlib.Path.home()) / "Manual_Apply_Jobs.pdf"

src = DATA / "manual-jobs.json"
if not src.exists():
    sys.exit(f"No {src} yet - run /job-hunt once to create the data folder.")
jobs = [j for j in json.loads(src.read_text(encoding="utf-8")) if j.get("status", "open") == "open"]
jobs.sort(key=lambda j: j.get("added", ""), reverse=True)

rows = "".join(
    f"<tr><td>{i}</td><td>{html.escape(j['company'])}</td><td>{html.escape(j['role'])}</td>"
    f"<td>{html.escape(j.get('location', ''))}</td><td>{html.escape(j.get('note', ''))}<br/>"
    f"<a href=\"{html.escape(j['url'])}\">{html.escape(j['url'])}</a></td><td>{html.escape(j.get('added', ''))}</td></tr>"
    for i, j in enumerate(jobs, 1)
)
doc_html = f"""
<h2>Jobs to apply manually</h2>
<p>Generated {datetime.date.today():%d %b %Y} &middot; {len(jobs)} open</p>
<table>
<tr><th>#</th><th>Company</th><th>Role</th><th>Location</th><th>Where / link</th><th>Added</th></tr>
{rows}
</table>
"""
css = """
* {font-family: sans-serif; font-size: 9pt;}
h2 {font-size: 15pt;}
table {border-collapse: collapse; width: 100%;}
th, td {border: 1px solid #999; padding: 3px; vertical-align: top;}
th {background-color: #e8e8e8;}
a {color: #1a55c4;}
"""

story = fitz.Story(html=doc_html, user_css=css)
writer = fitz.DocumentWriter(str(OUT))
page = fitz.paper_rect("a4-l")
where = page + (30, 30, -30, -30)
more = True
while more:
    dev = writer.begin_page(page)
    more, _ = story.place(where)
    story.draw(dev)
    writer.end_page()
writer.close()

# Story output has no link annotations; add clickable links over each URL.
pdf = fitz.open(str(OUT))
for pg in pdf:
    for j in jobs:
        for rect in pg.search_for(j["url"]):
            pg.insert_link({"kind": fitz.LINK_URI, "from": rect, "uri": j["url"]})
pdf.saveIncr()
pdf.close()
print(f"Wrote {OUT} ({len(jobs)} jobs)")
