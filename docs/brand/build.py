#!/usr/bin/env python3
"""Build the WiBox family icons from template.svg and glyphs/<project>.svg.

Needs rsvg-convert (librsvg) and ImageMagick 7 (magick) on the PATH. Standard library only.

  python3 build.py                     # every glyph -> out/<project>/..., and preview.png
  python3 build.py call --ha DIR       # + Home Assistant brand files (icon, icon@2x, logo, logo@2x)
  python3 build.py call --android RES  # + Android launcher (adaptive, monochrome, legacy) and notification icon

Per project, out/<project>/ gets:
  icon.svg, icon-<size>.png   the full icon (tile + module + glyph), sizes 512 256 128 64 48
  mark.svg, mark-<size>.png   module + glyph without the tile, transparent (logos, adaptive foreground)
  mono-<size>.png             one-colour silhouette of the mark (Android monochrome and notification icons)
  icon-small.svg, mark-small.svg, icon-small-<512|256|128>.png
                              the simplified variant (template-small.svg, glyphs/<project>-small.svg); the 64 and
                              48 px files above are rendered from it
"""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES = (512, 256, 128, 64, 48)
SMALL = 64  # this size and below use the simplified variant (template-small.svg)
LIGHT, DARK = "#F5F6F7", "#111418"  # Home Assistant's light and dark backgrounds, for the preview
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def run(*args: str) -> None:
    subprocess.run(args, check=True)


def compose(glyph: str, tile: bool, small: bool = False) -> str:
    """The icon SVG; small: the simplified variant (template-small.svg, glyphs/<glyph>-small.svg) for 64 px and below."""
    svg = (HERE / ("template-small.svg" if small else "template.svg")).read_text()
    svg = re.sub(r'\s*<circle[^>]*data-guide="1"/>', "", svg)  # the glyph-area guide is for editing only
    fragment = (HERE / "glyphs" / f"{glyph}{'-small' if small else ''}.svg").read_text()
    fragment = re.sub(r"<!--.*?-->", "", fragment, flags=re.S).strip()
    if not small:
        # Glyphs are drawn for a radius-64 area around (352, 352); the badge shows them a little larger.
        fragment = f'<g transform="translate(352 352) scale(1.12) translate(-352 -352)">{fragment}</g>'
    svg = svg.replace("<!--GLYPH-->", fragment)
    if not tile:
        svg = re.sub(r'<g id="background">.*?</g>', '<g id="background"/>', svg, flags=re.S)
    return svg


def png(svg: Path, out: Path, size: int, canvas: int | None = None) -> None:
    """svg rendered to size x size; with canvas, centred on a transparent canvas x canvas (padding)."""
    run("rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(out), str(svg))
    if canvas and canvas != size:
        run("magick", str(out), "-background", "none", "-gravity", "center", "-extent", f"{canvas}x{canvas}", str(out))


def mono(mark_png: Path, out: Path) -> None:
    """Silhouette: the light and amber parts of the mark become white, the ink outlines and details become holes."""
    run("magick", str(mark_png), "(", "-clone", "0", "-alpha", "off", "-colorspace", "gray", "-threshold", "45%", ")",
        "(", "-clone", "0", "-alpha", "extract", ")", "-delete", "0", "-compose", "multiply", "-composite",
        "-alpha", "off", "-background", "white", "-alpha", "shape", str(out))


def build(glyph: str) -> Path:
    out = HERE / "out" / glyph
    out.mkdir(parents=True, exist_ok=True)
    (out / "icon.svg").write_text(compose(glyph, True))
    (out / "mark.svg").write_text(compose(glyph, False))
    (out / "icon-small.svg").write_text(compose(glyph, True, small=True))
    (out / "mark-small.svg").write_text(compose(glyph, False, small=True))
    for size in SIZES:
        variant = "-small" if size <= SMALL else ""
        png(out / f"icon{variant}.svg", out / f"icon-{size}.png", size)
        png(out / f"mark{variant}.svg", out / f"mark-{size}.png", size)
    for size in (512, 256, 128):  # the simplified icon at large sizes too, for places that show it small (HA's icon.png)
        png(out / "icon-small.svg", out / f"icon-small-{size}.png", size)
    big = out / "mono-512.png"
    mono(out / "mark-512.png", big)
    for size in SIZES[1:]:
        if size <= SMALL:
            png(out / "mark-small.svg", out / "tmp.png", 512)
            mono(out / "tmp.png", out / "tmp-mono.png")
            run("magick", str(out / "tmp-mono.png"), "-resize", f"{size}x{size}", str(out / f"mono-{size}.png"))
        else:
            run("magick", str(big), "-resize", f"{size}x{size}", str(out / f"mono-{size}.png"))
    for tmp in ("tmp.png", "tmp-mono.png"):
        (out / tmp).unlink(missing_ok=True)
    return out


def ha(out: Path, dest: Path) -> None:
    """Home Assistant brands: icon 256/512 (tile), logo 256/512 (transparent mark). One set works on both themes.
    HA shows the icon at about 40-48 px (integration lists and cards), so it gets the simplified variant; the logo,
    shown larger, keeps the detailed mark."""
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy(out / "icon-small-256.png", dest / "icon.png")
    shutil.copy(out / "icon-small-512.png", dest / "icon@2x.png")
    shutil.copy(out / "mark-256.png", dest / "logo.png")
    shutil.copy(out / "mark-512.png", dest / "logo@2x.png")


def android(out: Path, res: Path) -> None:
    """Adaptive icon (108 dp layers, the mark drawn at 72 dp so its content stays in the 66 dp safe zone), legacy 48 dp icons, 24 dp notification icon."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name, factor in DENSITIES.items():
            mipmap = res / f"mipmap-{name}"
            mipmap.mkdir(parents=True, exist_ok=True)
            layer, inner = round(108 * factor), round(72 * factor)
            png(out / "mark.svg", mipmap / "ic_launcher_foreground.png", inner, layer)
            mono(mipmap / "ic_launcher_foreground.png", mipmap / "ic_launcher_monochrome.png")
            legacy = round(48 * factor)
            png(out / "icon.svg", mipmap / "ic_launcher.png", legacy)
            png(out / "icon.svg", tmp / "square.png", legacy)
            run("magick", str(tmp / "square.png"), "(", "+clone", "-alpha", "transparent", "-fill", "white", "-draw",
                f"circle {legacy / 2},{legacy / 2} {legacy / 2},0", ")", "-compose", "dstin", "-composite",
                str(mipmap / "ic_launcher_round.png"))
            drawable = res / f"drawable-{name}"
            drawable.mkdir(parents=True, exist_ok=True)
            stat, pad = round(24 * factor), round(22 * factor)
            png(out / "mark-small.svg", tmp / "stat.png", pad * 4, stat * 4)  # 24 dp: the simplified variant
            mono(tmp / "stat.png", tmp / "stat-mono.png")
            run("magick", str(tmp / "stat-mono.png"), "-resize", f"{stat}x{stat}", str(drawable / "ic_stat_wibox.png"))


def preview(glyphs: list[str], dest: Path) -> None:
    """The icons at 512, 128 and 48 px (48: the simplified variant), and the simplified variant at 128 px for review,
    on Home Assistant's light and dark backgrounds."""
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, bg in enumerate((LIGHT, DARK)):
            cells = []
            for glyph in glyphs:
                out = HERE / "out" / glyph
                cell = Path(tmp) / f"{i}-{glyph}.png"
                run("magick", "-size", "712x560", f"xc:{bg}",
                    str(out / "icon-512.png"), "-geometry", "+24+24", "-composite",
                    str(out / "icon-128.png"), "-geometry", "+560+24", "-composite",
                    str(out / "icon-48.png"), "-geometry", "+560+176", "-composite",
                    str(out / "icon-small-128.png"), "-geometry", "+560+408", "-composite", str(cell))
                cells.append(str(cell))
            row = Path(tmp) / f"row{i}.png"
            run("magick", *cells, "+append", str(row))
            rows.append(str(row))
        run("magick", *rows, "-append", str(dest))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("glyph", nargs="?", help="one project (a file in glyphs/); default: all")
    parser.add_argument("--ha", type=Path, help="write the Home Assistant brand files here")
    parser.add_argument("--android", type=Path, help="write the Android icons under this res/ folder")
    parser.add_argument("--preview", type=Path, default=HERE / "preview.png")
    args = parser.parse_args()
    glyphs = [args.glyph] if args.glyph else sorted(p.stem for p in (HERE / "glyphs").glob("*.svg") if not p.stem.endswith("-small"))
    for glyph in glyphs:
        out = build(glyph)
        if args.ha:
            ha(out, args.ha)
        if args.android:
            android(out, args.android)
    order = [g for g in ("firmware", "card", "call") if g in glyphs] + [g for g in glyphs if g not in ("firmware", "card", "call")]
    preview(order, args.preview)


if __name__ == "__main__":
    main()
