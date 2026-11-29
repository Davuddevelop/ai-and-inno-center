#!/usr/bin/env python3
"""Checks the finished PDF: structure, links, bookmarks, fields that really fill in and render, and the text.

    python3 docs/telim/mexatronika/src/verify_pdf.py [path-to-original-deck.pdf]

Fails with a non-zero exit code if anything is wrong. The optional original deck is used to check that its wording survived.
"""
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
THEME = "white" if "--theme" in sys.argv and sys.argv[sys.argv.index("--theme") + 1] == "white" else "dark"
SUFFIX = "-white" if THEME == "white" else ""
args = [a for i, a in enumerate(sys.argv[1:], 1) if a != "--theme" and sys.argv[i - 1] != "--theme"]
PDF = ROOT / "out" / f"Mexatronika-ve-reqemsal-istehsal-Telim{SUFFIX}.pdf"
layout = json.loads((ROOT / "build" / f"layout{SUFFIX}.json").read_text())
meta = json.loads((ROOT / "build" / "pages.json").read_text())

fails = 0
def ok(cond, name, extra=""):
    global fails
    if not cond:
        fails += 1
    print(f"{'pass' if cond else 'FAIL'}  {name}{'' if cond else '   ' + str(extra)}")


doc = pymupdf.open(PDF)
N = doc.page_count
ok(N == len(meta["pages"]) and all(abs(p.rect.width - 960) < 1 and abs(p.rect.height - 540) < 1 for p in doc), f"{N} pages, all 16:9 (960 x 540 pt)", (N, doc[0].rect))

# ------------------------------------------------------------------ fields
want = collections.Counter(f["kind"] for p in layout for f in p["fields"])
have = collections.Counter(w.field_type_string for p in doc for w in p.widgets())
ok(have["CheckBox"] == want["check"] and have["RadioButton"] == want["radio"] and have["ComboBox"] == want["combo"] and have["Text"] == want["text"],
   "every field slot on the pages became a field of the right kind", (dict(want), dict(have)))

names = collections.defaultdict(list)           # collected while each page is open: widgets cannot outlive their page
for p in doc:
    for w in p.widgets():
        st = w.button_states()["normal"] if w.field_type_string in ("RadioButton", "CheckBox") else None
        names[w.field_name].append({"type": w.field_type_string, "value": w.field_value, "states": st, "page": p.number})
non_radio_dupes = [n for n, ws in names.items() if len(ws) > 1 and ws[0]["type"] != "RadioButton"]
ok(not non_radio_dupes, "no two fields share a name (except the buttons of a radio group)", non_radio_dupes)
ok(all(len(ws) == 4 for n, ws in names.items() if re.match(r"m[123]_q\d", n)), "each quiz question has four answer buttons")
ok(sum(1 for n in names if re.match(r"m[123]_q\d", n)) == 9, "nine quiz questions")
radio_bad = []
for n, ws in names.items():
    if ws[0]["type"] == "RadioButton":
        states = [w["states"][1] for w in ws]
        if len(set(states)) != len(states) or any(w["value"] != "Off" for w in ws):
            radio_bad.append((n, states, [w["value"] for w in ws]))
ok(not radio_bad, "every radio button has its own value, and none starts selected", radio_bad[:2])

# fields must not overlap each other or a link (a mis-click would be a bug)
overlaps = []
for p in doc:
    ws = [w.rect for w in p.widgets()]
    ls = [l["from"] for l in p.get_links()]
    for i, a in enumerate(ws):
        for b in ws[i + 1:]:
            if a.intersects(b) and (a & b).get_area() > 4:
                overlaps.append((p.number + 1, "field-field"))
        for b in ls:
            if a.intersects(b) and (a & b).get_area() > 4:
                overlaps.append((p.number + 1, "field-link"))
ok(not overlaps, "no field overlaps another field or a link", overlaps[:3])

# ------------------------------------------------------------------ links
bad_links, edges = [], collections.defaultdict(set)
for p in doc:
    for l in p.get_links():
        if l["kind"] != pymupdf.LINK_GOTO or not (0 <= l["page"] < N) or not p.rect.contains(l["from"]):
            bad_links.append((p.number + 1, l))
        else:
            edges[p.number].add(l["page"])
ok(not bad_links, "every link goes to a real page and sits inside its page", bad_links[:2])
ok(sum(len(p.get_links()) for p in doc) == sum(len(p["links"]) for p in layout), "all link slots became links")
seen, todo = {0}, [0]
while todo:
    for nxt in edges[todo.pop()]:
        if nxt not in seen:
            seen.add(nxt); todo.append(nxt)
ok(len(seen) == N, "every page can be reached by clicking from the cover", sorted(set(range(N)) - seen))
pn = {p["key"]: p["n"] - 1 for p in meta["pages"]}
back_to_toc = [p for p in range(1, N) if pn["toc"] not in edges[p] and p != pn["toc"]]
ok(not back_to_toc, "every page links back to the contents", [p + 1 for p in back_to_toc][:5])
# a quiz page must link to its answer key
key_of = {"m1-quiz": "key1", "m2-quiz": "key2", "m3-quiz": "key3"}
ok(all(pn[k] in edges[pn[q]] for q, k in key_of.items()), "each quiz page links to its answer key")

# ------------------------------------------------------------------ bookmarks and metadata
toc = doc.get_toc()
ok(len(toc) == len(meta["bookmarks"]) and all(1 <= t[2] <= N for t in toc), "bookmarks present, all pointing at real pages", len(toc))
ok(doc.metadata["title"].startswith("Mexatronika") and "az" in str(doc.xref_get_key(doc.pdf_catalog(), "Lang")), "title and language (az) are set", doc.metadata["title"])

# ------------------------------------------------------------------ fill in every kind of field, save, reopen, render
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    f = pymupdf.open(PDF)
    pick = {"check": "res_m1_1", "combo": "m1_match_1", "text": "plan_idea", "radio": ("m1_q1", "D")}
    page_of = {}
    for p in f:
        for w in p.widgets():
            page_of[w.field_name] = p.number
    for p in f:
        for w in p.widgets():
            if w.field_name == pick["check"]:
                # tick it the way a viewer does (appearance state + value). update() would redraw it in PyMuPDF's own style
                f.xref_set_key(w.xref, "AS", "/Yes"); f.xref_set_key(w.xref, "V", "/Yes")
            elif w.field_name == pick["combo"]:
                w.field_value = "D"; w.update()
            elif w.field_name == pick["text"]:
                w.field_value = "Əlavə ağıllı idarəetmə: ölçmə, şüa, çıxış"; w.update()
    # choose radio D the way a viewer does: the chosen button's state on, parent value set
    rp = f[page_of["m1_q1"]]
    kids = [w for w in rp.widgets() if w.field_name == "m1_q1"]
    parent = int(f.xref_get_key(kids[0].xref, "Parent")[1].split()[0])
    for w in kids:
        on = w.button_states()["normal"][1]
        f.xref_set_key(w.xref, "AS", f"/{on}" if on == "D" else "/Off")
    f.xref_set_key(parent, "V", "/D")
    filled = td / "filled.pdf"; f.save(filled); f.close()

    g = pymupdf.open(filled)
    vals = {}
    for p in g:
        for w in p.widgets():
            if w.field_name in ("res_m1_1", "m1_match_1", "plan_idea", "m1_q1"):
                vals[w.field_name] = (w.field_value, pymupdf.Rect(w.rect))
    ok(vals["res_m1_1"][0] == "Yes", "a ticked check box keeps its value after saving")
    ok(vals["m1_match_1"][0] == "D", "a chosen drop-down letter is kept")
    ok(vals["plan_idea"][0] == "Əlavə ağıllı idarəetmə: ölçmə, şüa, çıxış", "Azerbaijani text typed in a text box is kept exactly", vals["plan_idea"][0])
    gp = g[page_of["m1_q1"]]
    rvals = [(w.field_value, pymupdf.Rect(w.rect)) for w in gp.widgets() if w.field_name == "m1_q1"]
    ok(any(v == "D" for v, _ in rvals), "choosing a radio button selects it")
    ok(sum(1 for v, _ in rvals if v != "Off") == 1, "and only that one is selected")

    def lime_pixels(pageno, r):
        pix = g[pageno].get_pixmap(dpi=220, clip=r)
        n = 0
        for i in range(0, len(pix.samples), pix.n):
            R, G, B = pix.samples[i], pix.samples[i + 1], pix.samples[i + 2]
            if G > 200 and R > 140 and B < 120:
                n += 1
        return n
    ok(lime_pixels(page_of["res_m1_1"], vals["res_m1_1"][1]) > 30, "the ticked box is drawn with a lime tick")
    ok(lime_pixels(page_of["m1_q1"], next(r for v, r in rvals if v == "D")) > 30, "the chosen radio button is drawn with a lime dot")
    ok(lime_pixels(page_of["m1_q1"], next(r for v, r in rvals if v == "Off")) < 5, "an unchosen radio button shows no dot")
    g[page_of["plan_idea"]].get_pixmap(dpi=110).save(ROOT / "build" / f"filled-check{SUFFIX}.png")
    g.close()

# ------------------------------------------------------------------ text
alltext = "\n".join(p.get_text() for p in doc)
norm = lambda s: re.sub(r"\s+", " ", s)
ok("Mexatronika və rəqəmsal istehsal" in norm(doc[0].get_text()), "page 1 text extracts with Azerbaijani letters intact")
ok("�" not in alltext, "no replacement characters in the text")
odd = sorted({c for c in alltext if ord(c) > 127 and c not in "əƏıİğĞşŞçÇöÖüÜ—–·«»°\n\r\t "})
ok(not odd, "only expected non-ASCII characters appear", "".join(odd))
fonts = subprocess.run(["pdffonts", str(PDF)], capture_output=True, text=True).stdout.splitlines()[2:]
unembedded = [l.split()[0] for l in fonts if l.strip() and " no  no" in l]
ok(fonts and set(unembedded) <= {"Helvetica"}, "every font on the pages is embedded (only the form fields use plain Helvetica)", unembedded)

# ------------------------------------------------------------------ the original deck's wording
orig = pathlib.Path(args[0]) if args else None
if orig and orig.exists():
    ot = "\n".join(p.get_text() for p in pymupdf.open(orig))
    sents = [norm(s).strip() for s in re.split(r"(?<=[.!?])\s+|\n", ot) if len(s.strip()) > 28]
    hay = norm(alltext)
    missing = [s for s in sents if s not in hay]
    print(f"      {len(sents) - len(missing)} of {len(sents)} longer sentences from the original deck appear word for word")
    for m in missing:
        print("      differs:", m[:110])

print(f"\n{'all checks passed' if not fails else str(fails) + ' check(s) failed'}")
sys.exit(1 if fails else 0)
