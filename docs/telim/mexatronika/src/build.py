#!/usr/bin/env python3
"""Builds the interactive training PDF from scratch, in each theme, and checks it.

    pip install pymupdf        # once; also needs Node with Playwright
    python3 docs/telim/mexatronika/src/build.py [--theme white|dark|both] [original-deck.pdf]

HTML pages -> Chromium print (and field positions) -> PyMuPDF adds links, bookmarks and fields -> checks.
Pass the original deck to also check that its wording survived. Default: both themes.
Output: out/Mexatronika-ve-reqemsal-istehsal-Telim.pdf (navy) and ...-Telim-white.pdf (white).
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
argv = sys.argv[1:]
theme = argv[argv.index("--theme") + 1] if "--theme" in argv else "both"
rest = [a for i, a in enumerate(argv) if a != "--theme" and (i == 0 or argv[i - 1] != "--theme")]
themes = ["white", "dark"] if theme == "both" else [theme]


def run(*cmd):
    print(">", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


for t in themes:
    sfx = "-white" if t == "white" else ""
    run(sys.executable, "-I", HERE / "build_html.py", "--theme", t)
    run("node", HERE / "print_measure.mjs", ROOT / "build" / f"telim{sfx}.html", ROOT / "build" / f"base{sfx}.pdf", ROOT / "build" / f"layout{sfx}.json")
    run(sys.executable, "-W", "ignore", HERE / "finish_pdf.py", "--theme", t)
    run(sys.executable, "-W", "ignore", HERE / "verify_pdf.py", "--theme", t, *rest)
