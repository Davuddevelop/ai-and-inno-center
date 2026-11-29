# Mexatronika və rəqəmsal istehsal: interactive training PDF

A 34-page interactive training (təlim) in Azerbaijani, built from the "Rəqəmsal İstehsal Seriyası" slide deck and styled
like the course decks in `docs/curriculum`: same navy ground, lime accent, Fraunces / Geist / Geist Mono.

## What is in the PDF

| Part | Pages |
|---|---|
| Cover, contents (progress tick per module, name and class fields), the three directions | 1 to 3 |
| Modul 1: Mexatronika (parts, the sensor-decision-action loop, open and closed loop as a diagram and as a task) | 4 to 10 |
| Modul 2: 3D çap (workflow, preparing a model, layer height and infill drawings, trade-offs, safety) | 11 to 16 |
| Modul 3: CNC və lazer (CAD/CAM flow, CNC rules, laser cutting, kerf drawing and task, checklist) | 17 to 23 |
| Modul 4: comparing the three methods. Modul 5: H2 Grand Prix | 24 to 27 |
| Results sheet, personal plan | 28 to 29 |
| Answer key (3 pages), glossary, closing page | 30 to 34 |

Every page of the original deck is covered, using its own wording wherever it already had it. Added: exercises, checklists,
nine quiz questions, three explanatory drawings (open vs closed loop, layer height and infill, laser kerf), an answer key
and a glossary. The drawings are inline SVG in `src/diagrams.py`; they show an idea, not a measurement, and carry no numbers.

## What is interactive

* **Links** on every page (previous, next, contents) and on every exercise (to the answer key), plus **bookmarks**.
* **Check boxes** for safety checklists, progress and self-assessment.
* **Drop-downs** for matching and ordering tasks.
* **Radio buttons** for the quizzes (one answer per question).
* **Text boxes** for the name and class (on the contents page), reflections and the personal plan.

Learners should save the PDF after filling it in; a viewer only keeps what is typed if the file is saved.

There is no automatic scoring: that needs JavaScript inside the PDF, which only Adobe's viewer runs. Learners check
themselves against the answer key and tick the questions they got right.

Fields work in Adobe Acrobat/Reader, Chrome, Edge and Apple Preview. Many phone and tablet viewers show the pages and
follow links but do not fill in fields.

## Build

```bash
pip install pymupdf                       # also needs Node with Playwright (npm i playwright)
python3 docs/telim/mexatronika/src/build.py [original-deck.pdf]
```

It builds two versions by default: `out/Mexatronika-ve-reqemsal-istehsal-Telim-white.pdf` (white pages) and
`out/Mexatronika-ve-reqemsal-istehsal-Telim.pdf` (navy pages, like the course decks). Use `--theme white` or `--theme dark`
to build one. The build stops if any page overflows its safe area, and the final
step checks links, bookmarks, fields (it fills in every kind and renders the result) and the text. Pass the original deck to
also compare its wording.

* Edit the text and layout in `src/build_html.py`, the drawings in `src/diagrams.py`, styles in `src/telim.css`. Pages listed in `ROOMY`
  (in `build_html.py`) get larger type and spacing; the build's overflow check tells you if one no longer fits.
* The white version only re-maps colours, in
  `src/theme-white.css`: text colours keep at least 4.5:1 on white, lime stays a fill (buttons, tick boxes, the marker under
  italic words), and the accent text uses a deeper green. Our logo is white, so the white version uses `assets/logo-mark-navy.png`,
  the same shape recoloured navy. The design system is `docs/curriculum/src/engine.css`.
* `assets/` holds the photos from the original deck, with baked-in bars cropped away, the clean center logo, and the
  Baku Avropa Liseyi seal cut out of the original's logo strip.
* PyMuPDF is AGPL-licensed. It is used only as a build tool here; the PDF it produces is not affected.

## Needs a human review

The new teaching text (exercises, checklists, quiz questions, answer key, glossary) was written for this PDF and has not been
reviewed by an Azerbaijani-language editor or by the college's instructors. Review the safety wording for 3D printing, CNC and
laser cutting in particular before learners rely on it.
