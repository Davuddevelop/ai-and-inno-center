#!/usr/bin/env python3
"""Export every deck, guide and template as its own PDF, into docs/curriculum/pdf/.

    pip install markdown                      # once
    python3 docs/curriculum/src/build.py      # the decks must be built first
    python3 docs/curriculum/src/make_pdfs.py

Decks print one 16:9 slide per page. Guides and templates print on A4. Everything is written flat into one
folder so the links between guides (README -> Roles, and so on) work when the files are kept together.
Interactive parts of a deck (the Git sandbox, quizzes, timers) print in their starting state.
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile

try:
    import markdown
except ImportError:
    sys.exit("This needs the 'markdown' package:  pip install markdown")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "pdf"
SLIDES = ROOT / "slides"
FONTS = (HERE / "fonts.css").read_text().replace("url(fonts/", f"url({(SLIDES / 'fonts').as_uri()}/")

# (source file, output name, title shown in the footer)
GUIDES = [
    ("README.md", "Guide-README-Start-here", "README: start here"),
    ("CURRICULUM.md", "Guide-Curriculum", "The curriculum"),
    ("FACILITATOR.md", "Guide-Facilitator", "Facilitator guide"),
    ("ROLES.md", "Guide-Roles", "Roles, and who is best for each"),
    ("PLAYBOOK.md", "Guide-Hackathon-playbook", "The hackathon playbook"),
]
# Templates that are files to copy into a repo. Printed as a code listing with the path to save it at.
FILE_TEMPLATES = [
    ("pull_request_template.md", "Template-Pull-request", "Pull request template", ".github/pull_request_template.md"),
    ("issue-task.md", "Template-Issue-task", "Issue template: task", ".github/ISSUE_TEMPLATE/task.md"),
    ("issue-bug.md", "Template-Issue-bug", "Issue template: bug", ".github/ISSUE_TEMPLATE/bug.md"),
    ("README-template.md", "Template-Project-README", "Project README template", "README.md"),
    ("env.example", "Template-Env-example", "Environment file example", ".env.example"),
]
# Templates people fill in on paper or on screen. Printed as formatted forms.
FORM_TEMPLATES = [
    ("spec.md", "Template-Spec", "Spec"),
    ("ai-log.md", "Template-AI-log", "AI log"),
    ("one-pager.md", "Template-One-pager", "One-pager"),
    ("pitch-outline.md", "Template-Pitch-outline", "Pitch outline"),
    ("submission-checklist.md", "Template-Submission-checklist", "Submission checklist"),
    ("retro.md", "Template-Retro", "Retro"),
    ("team-agreements.md", "Template-Team-agreements", "Team agreements"),
    ("role-ranking-slip.md", "Template-Role-ranking-slip", "Role ranking slip"),
    ("scorecard.md", "Template-Demo-Day-scorecard", "Demo Day scorecard"),
]

PDF_BY_MD = {src: name for src, name, _ in GUIDES}
PDF_BY_MD.update({src: name for src, name, *_ in FILE_TEMPLATES + FORM_TEMPLATES})

CSS = """
@page { size: A4; }
* { box-sizing: border-box; }
body { font-family: 'Geist', 'Helvetica', 'Arial', sans-serif; font-size: 10.2pt; line-height: 1.5; color: #0f1b3a; margin: 0; }
.kicker { font-family: 'Geist Mono', 'Courier New', monospace; font-size: 7.5pt; letter-spacing: .18em; text-transform: uppercase; color: #3d5a00; margin-bottom: 6pt; }
.kicker::before { content: ""; display: inline-block; width: 22pt; height: 3pt; background: #b9ff4b; margin-right: 8pt; vertical-align: middle; }
h1 { font-family: 'Fraunces', Georgia, serif; font-weight: 500; font-size: 27pt; line-height: 1.08; letter-spacing: -.01em; margin: 4pt 0 10pt; color: #0a1226; }
h2 { font-family: 'Fraunces', Georgia, serif; font-weight: 500; font-size: 16.5pt; margin: 22pt 0 6pt; padding-top: 8pt; border-top: 1.2pt solid #0a1226; color: #0a1226; break-after: avoid; }
h3 { font-family: 'Fraunces', Georgia, serif; font-weight: 500; font-size: 12.5pt; margin: 14pt 0 4pt; color: #0a1226; break-after: avoid; }
h4 { font-size: 10.2pt; margin: 10pt 0 3pt; break-after: avoid; }
p { margin: 0 0 7pt; }
.lede { font-size: 11.5pt; color: #3a4a6e; }
hr { border: 0; border-top: .6pt solid #c9d3ea; margin: 14pt 0; }
a { color: #0a1226; text-decoration: underline; text-decoration-color: #9fb3dd; }
.ref { color: #0a1226; border-bottom: .6pt dotted #7b8db5; }
ul, ol { margin: 0 0 8pt; padding-left: 16pt; }
li { margin: 0 0 3pt; }
li.task { list-style: none; margin-left: -16pt; padding-left: 18pt; position: relative; }
li.task .box { position: absolute; left: 0; top: 2.5pt; width: 9pt; height: 9pt; border: 1.1pt solid #0a1226; border-radius: 2pt; }
code { font-family: 'Geist Mono', 'Courier New', monospace; font-size: 8.8pt; background: #eef2fb; padding: .5pt 3pt; border-radius: 3pt; word-break: break-word; }
pre { background: #0a1226; color: #e6ecfb; border-radius: 6pt; padding: 9pt 11pt; margin: 6pt 0 10pt; white-space: pre-wrap; word-break: break-word; break-inside: avoid; }
pre code { background: none; padding: 0; color: inherit; font-size: 8.4pt; line-height: 1.45; }
blockquote { margin: 8pt 0 10pt; padding: 8pt 12pt; border-left: 3pt solid #b9ff4b; background: #f3f7e8; break-inside: avoid; }
blockquote p:last-child { margin-bottom: 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 12pt; font-size: 9pt; }
th { font-family: 'Geist Mono', 'Courier New', monospace; font-size: 7pt; letter-spacing: .08em; text-transform: uppercase; text-align: left; background: #e9eefa; color: #2a3a5e; padding: 5pt 6pt; border-bottom: 1pt solid #0a1226; }
td { padding: 5pt 6pt; border-bottom: .6pt solid #d3dbee; vertical-align: top; }
tr { break-inside: avoid; }
td code { font-size: 8pt; }
.blank { display: inline-block; border-bottom: .8pt solid #0a1226; height: .9em; vertical-align: baseline; min-width: 2em; }
body.form td { height: 30pt; }
body.form td:first-child, body.form td:nth-child(2) { height: auto; }
.where { font-size: 9.5pt; background: #f3f7e8; border-left: 3pt solid #b9ff4b; padding: 7pt 11pt; margin: 8pt 0 10pt; }
.note { color: #5b6b8f; font-size: 8.8pt; margin-top: 14pt; }
"""


def esc(s):
    return html.escape(s, quote=False)


def outside_fences(text, fn):
    """Apply fn to the parts of a markdown text that are not inside ``` fences."""
    parts = re.split(r"(```.*?```)", text, flags=re.S)
    return "".join(p if i % 2 else fn(p) for i, p in enumerate(parts))


def gh_slug(value, sep="-"):
    """Heading ids the way GitHub makes them, so the in-document links keep working."""
    v = re.sub(r"<[^>]+>", "", value).lower().strip()
    v = re.sub(r"[^\w\- ]", "", v)
    return re.sub(r"\s", sep, v)


LIST_ITEM = re.compile(r"^\s*([-*+]|\d+\.)(\s|$)")
EMPTY_ITEM = re.compile(r"^\s*([-*+]|\d+\.)\s*$")
SHALLOW_ITEM = re.compile(r"^ {2,3}([-*+]|\d+\.)\s")


def blank_before_lists(text):
    """GitHub starts a list straight after a line of text; Python-Markdown wants a blank line first. Add it."""
    out = []
    for line in text.split("\n"):
        if EMPTY_ITEM.match(line):                 # "1." with nothing after it: keep it as a visible, empty item
            line = line.rstrip() + " &nbsp;"
        if SHALLOW_ITEM.match(line):               # GitHub nests at 2 or 3 spaces; Python-Markdown wants 4
            line = "    " + line.lstrip()
        prev = out[-1] if out else ""
        if (LIST_ITEM.match(line) and prev.strip() and not LIST_ITEM.match(prev)
                and not prev.startswith((" ", "\t", "|", "#", ">"))):
            out.append("")
        out.append(line)
    return "\n".join(out)


def render_markdown(text, escape_lt=False):
    text = outside_fences(text, blank_before_lists)
    text = outside_fences(text, lambda p: re.sub(r"_{3,}", lambda m: f"QQBLANK{len(m.group())}QQ", p))
    if escape_lt:                      # forms contain things like <feature name>, which are not HTML
        text = outside_fences(text, lambda p: p.replace("<", "&lt;"))
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                           extension_configs={"toc": {"slugify": gh_slug}})
    body = md.convert(text)
    # blanks become a drawn line, except inside code where they stay as underscores
    def blanks(seg):
        if seg.startswith(("<pre", "<code")):
            return re.sub(r"QQBLANK(\d+)QQ", lambda m: "_" * int(m.group(1)), seg)
        return re.sub(r"QQBLANK(\d+)QQ", lambda m: f'<span class="blank" style="width:{int(m.group(1)) * 0.5:.1f}em"></span>', seg)
    body = "".join(blanks(seg) for seg in re.split(r"(<pre.*?</pre>|<code>.*?</code>)", body, flags=re.S))
    body = re.sub(r"<li>\[ \] ", '<li class="task"><span class="box"></span>', body)
    body = re.sub(r"<li>\[[xX]\] ", '<li class="task"><span class="box"></span>', body)

    def link(m):
        href, inner = m.group(1), m.group(2)
        if href.startswith(("#", "http://", "https://")):
            return m.group(0)
        base = href.split("#")[0].rsplit("/", 1)[-1]
        if base in PDF_BY_MD:
            return f'<a href="{PDF_BY_MD[base]}.pdf">{inner}</a>'
        return f'<span class="ref">{inner}</span>'       # a file or folder that does not travel with a PDF
    return re.sub(r'<a href="([^"]*)">(.*?)</a>', link, body, flags=re.S)


def page(title, body, form=False):
    cls = ' class="form"' if form else ""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)} | AI &amp; Innovation Center</title>'
            f"<style>{FONTS}{CSS}</style></head><body{cls}>"
            f'<div class="kicker">AI &amp; Innovation Center</div>{body}</body></html>')


def main():
    OUT.mkdir(exist_ok=True)
    manifest = json.loads((SLIDES / "_manifest.json").read_text())
    jobs = []
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aic-pdf-"))

    for d in manifest:
        slug = re.sub(r"[^A-Za-z0-9]+", "-", d["title"]).strip("-")
        jobs.append({"kind": "deck", "input": str(SLIDES / d["file"]), "output": str(OUT / f"Week-{d['week']:02d}-{slug}.pdf"), "title": d["title"]})

    for src, name, title in GUIDES:
        f = tmp / f"{name}.html"
        f.write_text(page(title, render_markdown((ROOT / src).read_text(encoding="utf-8"))), encoding="utf-8")
        jobs.append({"kind": "page", "input": str(f), "output": str(OUT / f"{name}.pdf"), "title": title})

    for src, name, title, where in FILE_TEMPLATES:
        raw = (ROOT / "templates" / src).read_text(encoding="utf-8").rstrip("\n")
        body = (f"<h1>{esc(title)}</h1>"
                f'<div class="where">This is a file to copy into your repository. Save it as <code>{esc(where)}</code>.</div>'
                f"<pre><code>{esc(raw)}</code></pre>"
                f'<p class="note">Printed copy of <code>docs/curriculum/templates/{esc(src)}</code>.</p>')
        f = tmp / f"{name}.html"
        f.write_text(page(title, body), encoding="utf-8")
        jobs.append({"kind": "page", "input": str(f), "output": str(OUT / f"{name}.pdf"), "title": f"Template: {title}"})

    for src, name, title in FORM_TEMPLATES:
        f = tmp / f"{name}.html"
        f.write_text(page(title, render_markdown((ROOT / "templates" / src).read_text(encoding="utf-8"), escape_lt=True), form=True), encoding="utf-8")
        jobs.append({"kind": "page", "input": str(f), "output": str(OUT / f"{name}.pdf"), "title": f"Template: {title}"})

    jobs_file = tmp / "jobs.json"
    jobs_file.write_text(json.dumps(jobs))
    subprocess.run(["node", str(HERE / "pdf.mjs"), str(jobs_file)], check=True)
    for j in jobs:
        print("wrote", pathlib.Path(j["output"]).name)
    print(f"{len(jobs)} PDFs in {OUT}")


if __name__ == "__main__":
    main()
