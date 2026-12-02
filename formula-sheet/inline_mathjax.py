#!/usr/bin/env python3
"""Make a formula sheet work offline: swap its MathJax <script src> for the bundled copy. Standard library only.

  inline_mathjax.py SHEET.html
      Rewrites SHEET.html in place. A sheet that is already inlined is left unchanged (it exits with a message).
"""
import re
import sys
from pathlib import Path

MATHJAX = Path(__file__).with_name("mathjax") / "tex-svg.js"  # MathJax 3.2.2, Apache-2.0 (mathjax/LICENSE)
TAG = re.compile(r'<script src="https://cdnjs\.cloudflare\.com/ajax/libs/mathjax/3\.2\.2/es5/tex-svg\.js"></script>')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sheet = Path(sys.argv[1])
    html = sheet.read_text(encoding="utf-8")
    if not TAG.search(html):
        sys.exit("No MathJax <script src> found (already inlined?): " + str(sheet))
    js = MATHJAX.read_text(encoding="utf-8")
    assert "</script" not in js.lower()
    sheet.write_text(TAG.sub(lambda _: "<script>" + js + "</script>", html, count=1), encoding="utf-8", newline="\n")
    print("Inlined MathJax into", sheet)


if __name__ == "__main__":
    main()
