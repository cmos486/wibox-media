#!/usr/bin/env python3
"""GitHub social preview (1280 x 640) for a WiBox project: icon, name and one line of description.

Needs rsvg-convert. Run build.py first (it uses out/<project>/icon.svg).

  python3 social.py firmware "WiBox Media" "Custom firmware for the Fermax WiBox intercom module"

Writes social-preview.png next to this script. Upload it in GitHub: Settings > General > Social preview.
"""

import argparse
import base64
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
INK, TILE, BODY, BODY_SIDE, ACCENT = "#10292E", "#23707A", "#F7F5F0", "#CBD9DB", "#FFB238"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"


def wrap(text: str, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", help="a project in out/ (firmware, card, call)")
    parser.add_argument("name")
    parser.add_argument("tagline")
    parser.add_argument("--out", type=Path, default=HERE / "social-preview.png")
    args = parser.parse_args()
    icon = base64.b64encode((HERE / "out" / args.project / "icon-512.png").read_bytes()).decode()
    names, lines = wrap(args.name, 18), wrap(args.tagline, 34)
    # Block height: names at 76 px each, a 40 px rule gap, taglines at 48 px each; centred on the icon (y 320).
    top = 320 - (len(names) * 76 + 40 + len(lines) * 48) // 2
    name = "".join(f'<tspan x="500" dy="{0 if i == 0 else 76}">{escape(t)}</tspan>' for i, t in enumerate(names))
    rule = top + len(names) * 76 - 8
    tagline = "".join(f'<tspan x="500" dy="{0 if i == 0 else 48}">{escape(t)}</tspan>' for i, t in enumerate(lines))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="640">
  <rect width="1280" height="640" fill="{INK}"/>
  <rect x="0" y="600" width="1280" height="40" fill="{TILE}"/>
  <rect x="0" y="600" width="220" height="40" fill="{ACCENT}"/>
  <image x="100" y="140" width="340" height="340" xlink:href="data:image/png;base64,{icon}"/>
  <text x="500" y="{top + 62}" font-family="{FONT}" font-weight="bold" font-size="68" fill="{BODY}">{name}</text>
  <rect x="500" y="{rule}" width="96" height="8" rx="4" fill="{ACCENT}"/>
  <text x="500" y="{rule + 64}" font-family="{FONT}" font-size="36" fill="{BODY_SIDE}">{tagline}</text>
  <text x="500" y="560" font-family="{FONT}" font-size="26" fill="{TILE}">WiBox family &#183; github.com/cmos486</text>
</svg>"""
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "social.svg"
        src.write_text(svg)
        subprocess.run(["rsvg-convert", "-w", "1280", "-h", "640", "-o", str(args.out), str(src)], check=True)


if __name__ == "__main__":
    main()
