#!/usr/bin/env python3
"""Turns build/base.pdf (a plain print of the pages) into the interactive training PDF.

Adds, at the positions print_measure.mjs recorded:
  * links      every <a data-goto> becomes a GoTo link to its page
  * bookmarks  the outline shown in a viewer's side panel
  * fields     check boxes, radio groups (quizzes), drop-downs (matching tasks) and text boxes

The page already draws every box, so the fields are transparent: they only add the tick, the dot, the chosen letter or
the typed text. Needs `pip install pymupdf`.
"""
import json
import pathlib
import re
import sys

try:
    import pymupdf
except ImportError:
    sys.exit("This needs PyMuPDF:  pip install pymupdf")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / "build"
OUT = ROOT / "out"
PX = 0.75                                   # one CSS pixel is 0.75 PDF points
LIME = (0.725, 1.0, 0.294)
NAVY = (0.039, 0.071, 0.149)
THEME = "white" if "--theme" in sys.argv and sys.argv[sys.argv.index("--theme") + 1] == "white" else "dark"
SUFFIX = "-white" if THEME == "white" else ""
# text typed or chosen in a field: light on the dark pages, navy on the white ones
INK = NAVY if THEME == "white" else (0.949, 0.961, 0.933)
K = 0.5523                                  # circle from four Bezier curves


def rect(r, inset_x=0.0, inset_y=0.0):
    x, y, w, h = r
    return pymupdf.Rect(x * PX + inset_x, y * PX + inset_y, (x + w) * PX - inset_x, (y + h) * PX - inset_y)


def rounded(w, h, r):
    c = r * K
    return (f"{r:.2f} 0 m {w-r:.2f} 0 l {w-r+c:.2f} 0 {w:.2f} {r-c:.2f} {w:.2f} {r:.2f} c {w:.2f} {h-r:.2f} l {w:.2f} {h-r+c:.2f} {w-r+c:.2f} {h:.2f} {w-r:.2f} {h:.2f} c "
            f"{r:.2f} {h:.2f} l {r-c:.2f} {h:.2f} 0 {h-r+c:.2f} 0 {h-r:.2f} c 0 {r:.2f} l 0 {r-c:.2f} {r-c:.2f} 0 {r:.2f} 0 c h\n")


def tick_stream(w, h):
    tick = f"{w*0.22:.2f} {h*0.52:.2f} m {w*0.43:.2f} {h*0.27:.2f} l {w*0.80:.2f} {h*0.76:.2f} l S\n"
    if THEME == "white":        # lime fill with a navy tick: visible on white and on-brand
        r, g, b = LIME
        n1, n2, n3 = NAVY
        return (f"{r} {g} {b} rg\n{rounded(w, h, 3.2)}f\n{n1} {n2} {n3} RG 2.6 w 1 J 1 j\n{tick}").encode()
    r, g, b = LIME
    return (f"{r} {g} {b} RG 2.4 w 1 J 1 j\n{tick}").encode()


def disc(cx, cy, rad):
    c = rad * K
    return (f"{cx+rad:.2f} {cy:.2f} m\n{cx+rad:.2f} {cy+c:.2f} {cx+c:.2f} {cy+rad:.2f} {cx:.2f} {cy+rad:.2f} c\n"
            f"{cx-c:.2f} {cy+rad:.2f} {cx-rad:.2f} {cy+c:.2f} {cx-rad:.2f} {cy:.2f} c\n{cx-rad:.2f} {cy-c:.2f} {cx-c:.2f} {cy-rad:.2f} {cx:.2f} {cy-rad:.2f} c\n"
            f"{cx+c:.2f} {cy-rad:.2f} {cx+rad:.2f} {cy-c:.2f} {cx+rad:.2f} {cy:.2f} c\nf\n")


def dot_stream(w, h):
    r, g, b = LIME
    cx, cy = w / 2, h / 2
    if THEME == "white":        # a lime disc with a navy centre
        n1, n2, n3 = NAVY
        return (f"{r} {g} {b} rg\n{disc(cx, cy, min(w, h) * 0.46)}{n1} {n2} {n3} rg\n{disc(cx, cy, min(w, h) * 0.2)}").encode()
    return (f"{r} {g} {b} rg\n{disc(cx, cy, min(w, h) * 0.30)}").encode()


def new_widget(page, **kw):
    w = pymupdf.Widget()
    for k, v in kw.items():
        setattr(w, k, v)
    return page.add_widget(w)


def restyle_on_state(doc, widget, make_stream, on_name):
    """Give the 'on' appearance of a check box or radio button our own mark, and name it."""
    n = doc.xref_get_key(widget.xref, "AP/N")[1]
    refs = dict(re.findall(r"/([^\s/<>]+)\s+(\d+) 0 R", n))
    off_ref = refs["Off"]
    on_ref = next(r for k, r in refs.items() if k != "Off")
    doc.xref_set_key(widget.xref, "AP/N", f"<</Off {off_ref} 0 R /{on_name} {on_ref} 0 R>>")
    doc.xref_set_key(widget.xref, "AS", "/Off")
    w, h = widget.rect.width, widget.rect.height
    doc.update_stream(int(on_ref), make_stream(w, h))
    doc.xref_set_key(int(on_ref), "BBox", f"[0 0 {w} {h}]")


def main():
    layout = json.loads((BUILD / f"layout{SUFFIX}.json").read_text())
    meta = json.loads((BUILD / "pages.json").read_text())
    key_to_page = {p["key"]: p["n"] - 1 for p in meta["pages"]}
    doc = pymupdf.open(BUILD / f"base{SUFFIX}.pdf")
    assert doc.page_count == len(layout), (doc.page_count, len(layout))
    seen_fields, radios = set(), {}
    stats = {"link": 0, "check": 0, "radio": 0, "combo": 0, "text": 0}

    for pg in layout:
        page = doc[pg["index"]]
        for ln in pg["links"]:
            page.insert_link({"kind": pymupdf.LINK_GOTO, "from": rect(ln["rect"]), "page": key_to_page[ln["to"]], "to": pymupdf.Point(0, 0), "zoom": 0})
            stats["link"] += 1
        group_kids = {}
        for f in pg["fields"]:
            kind, name, label = f["kind"], f["name"], f["label"]
            common = dict(field_name=name, field_label=label, border_width=0, fill_color=None, border_color=None)
            if kind == "check":
                assert name not in seen_fields, f"duplicate field {name}"
                seen_fields.add(name)
                w = new_widget(page, field_type=pymupdf.PDF_WIDGET_TYPE_CHECKBOX, rect=rect(f["rect"]), field_value=False, text_color=LIME, **common)
                restyle_on_state(doc, w, tick_stream, "Yes")
            elif kind == "radio":
                seen_fields.add(name)
                w = new_widget(page, field_type=pymupdf.PDF_WIDGET_TYPE_RADIOBUTTON, rect=rect(f["rect"]), field_value=False, text_color=LIME, **common)
                group_kids.setdefault(name, []).append((w, f["value"]))
            elif kind == "combo":
                assert name not in seen_fields, f"duplicate field {name}"
                seen_fields.add(name)
                w = new_widget(page, field_type=pymupdf.PDF_WIDGET_TYPE_COMBOBOX, rect=rect(f["rect"], 4, 2), choice_values=f["choices"].split(","), field_value="",
                               text_font="Helv", text_fontsize=17, text_color=INK, **common)
                doc.xref_set_key(w.xref, "Q", "1")            # centre the chosen letter
            elif kind == "text":
                assert name not in seen_fields, f"duplicate field {name}"
                seen_fields.add(name)
                flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE if f["multiline"] else 0
                w = new_widget(page, field_type=pymupdf.PDF_WIDGET_TYPE_TEXT, rect=rect(f["rect"], 5, 3), field_value="", field_flags=flags,
                               text_font="Helv", text_fontsize=f["size"] * PX or 14, text_color=INK, **common)
            else:
                raise ValueError(kind)
            stats[kind] += 1
        # a radio group needs one export value per button and nothing selected to start with
        for name, kids in group_kids.items():
            vals = [v for _, v in kids]
            assert len(set(vals)) == len(vals), f"radio group {name} repeats a value"
            for w, v in kids:
                restyle_on_state(doc, w, dot_stream, v)
            parent = int(doc.xref_get_key(kids[0][0].xref, "Parent")[1].split()[0])
            doc.xref_set_key(parent, "V", "/Off")
            doc.xref_set_key(parent, "Ff", str((1 << 15) | (1 << 14)))          # radio, and cannot be switched fully off
            radios[name] = vals

    doc.set_toc(meta["bookmarks"])
    doc.set_metadata({
        "title": "Mexatronika və rəqəmsal istehsal: təlim materialı",
        "author": "AI Innovation Center · Bakı Avropa Liseyi",
        "subject": "3D çap, CNC freze, lazer kəsmə və mexatronika üzrə interaktiv təlim",
        "keywords": "mexatronika, 3D çap, CNC, lazer kəsmə, təlim, H2GP",
        "creator": "AI Innovation Center",
    })
    cat = doc.pdf_catalog()
    doc.xref_set_key(cat, "Lang", "(az)")
    doc.xref_set_key(cat, "ViewerPreferences", "<</DisplayDocTitle true>>")
    OUT.mkdir(exist_ok=True)
    out = OUT / f"Mexatronika-ve-reqemsal-istehsal-Telim{SUFFIX}.pdf"
    doc.save(out, garbage=3, deflate=True)
    print(f"wrote {out.name}: {doc.page_count} pages, {stats['link']} links, {len(meta['bookmarks'])} bookmarks, "
          f"{stats['check']} check boxes, {len(radios)} radio groups ({stats['radio']} buttons), {stats['combo']} drop-downs, {stats['text']} text fields")
    (BUILD / "fields.json").write_text(json.dumps({"radios": radios}, ensure_ascii=False))


if __name__ == "__main__":
    main()
