#!/usr/bin/env python3
"""Build the window images used in README.md.

Each assets/src/<name>.html file is the inside of one window. This script wraps it,
together with the shared styles in assets/src/style.css, into assets/<name>.svg.
(GitHub strips CSS from READMEs but keeps it inside SVG images, and an image can't
load an outside stylesheet, so every SVG gets its own copy of the styles.)

Run it after editing anything in assets/src:

    python3 assets/build.py

The first line of each .html file sets the image size, e.g. <!-- size: 430x370 -->.
The window is the image minus a 30px margin for the shadow. If text gets cut off
at the bottom of a window, raise the height.
"""
import re
import sys
from pathlib import Path
from xml.dom import minidom
from xml.parsers.expat import ExpatError

ASSETS = Path(__file__).resolve().parent
SRC = ASSETS / "src"
SIZE = re.compile(r"\s*<!--\s*size:\s*(\d+)\s*x\s*(\d+)\s*-->\s*")

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<!-- Built by assets/build.py from assets/src/{name}.html. Edit that file, not this one. -->
<style><![CDATA[
{css}
]]></style>
<foreignObject width="100%" height="100%">
<div xmlns="http://www.w3.org/1999/xhtml" class="window">
"""
TAIL = """
</div>
</foreignObject>
</svg>
"""


def build(page, css):
    """Write assets/<name>.svg from one source page. Returns an error message or None."""
    text = page.read_text(encoding="utf-8")
    size = SIZE.match(text)
    if not size:
        return "the first line must set the size, like <!-- size: 430x370 -->"
    w, h = size.groups()
    head = HEAD.format(w=w, h=h, name=page.stem, css=css)
    body = text[size.end():].rstrip()
    try:
        minidom.parseString(head + body + TAIL)
    except ExpatError as err:
        line = err.lineno - head.count("\n") + text[:size.end()].count("\n")
        return (f"line {line}: {err.args[0].split(':')[0]}. "
                "Usually a bare & (write &amp;) or a tag that isn't closed.")
    (ASSETS / f"{page.stem}.svg").write_text(head + body + TAIL, encoding="utf-8")
    print(f"built assets/{page.stem}.svg ({w}x{h})")
    return None


def main():
    css = (SRC / "style.css").read_text(encoding="utf-8").strip()
    errors = 0
    for page in sorted(SRC.glob("*.html")):
        problem = build(page, css)
        if problem:
            print(f"assets/src/{page.name}: {problem}", file=sys.stderr)
            errors += 1
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
