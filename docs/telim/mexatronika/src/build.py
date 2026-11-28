#!/usr/bin/env python3
"""Builds the interactive training PDF from scratch and checks it.

    pip install pymupdf        # once
    python3 docs/telim/mexatronika/src/build.py [original-deck.pdf]

HTML pages -> Chromium print (and field positions) -> PyMuPDF adds links, bookmarks and fields -> checks.
Pass the original deck to also check that its wording survived. Output: out/Mexatronika-ve-reqemsal-istehsal-Telim.pdf
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent


def run(*cmd):
    print(">", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


run(sys.executable, "-I", HERE / "build_html.py")
run("node", HERE / "print_measure.mjs", ROOT / "build" / "telim.html", ROOT / "build" / "base.pdf", ROOT / "build" / "layout.json")
run(sys.executable, "-W", "ignore", HERE / "finish_pdf.py")
run(sys.executable, "-W", "ignore", HERE / "verify_pdf.py", *sys.argv[1:])
