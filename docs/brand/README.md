# WiBox family icons

One icon system for the WiBox projects: the same tile, the same simplified WiBox module, and a round badge with
each project's own glyph. Flat drawing, thick outlines, readable at 48 px. No Fermax logos, names or marks.

| Project | Glyph | File |
|---|---|---|
| [wibox-media](https://github.com/cmos486/wibox-media) (firmware) | chip with code brackets | `glyphs/firmware.svg` |
| [wibox-intercom-video-card](https://github.com/cmos486/wibox-intercom-video-card) | screen playing video | `glyphs/card.svg` |
| [wibox-intercom-call](https://github.com/cmos486/wibox-intercom-call) | door and phone handset | `glyphs/call.svg` |

![preview](preview.png)

This folder in wibox-media is the master. The other repos carry a copy of `template.svg`, `build.py` and their own
glyph in their `docs/brand/`.

## Palette

| Role | Hex | Used for |
|---|---|---|
| Tile | `#23707A` | background square. A mid teal: it contrasts with both Home Assistant's light (`#F5F6F7`) and dark (`#111418`) backgrounds, so one icon serves both themes |
| Ink | `#10292E` | every outline and detail |
| Body | `#F7F5F0` | the module's front, light fills inside glyphs |
| Body side | `#CBD9DB` | the module's depth |
| Accent | `#FFB238` | the badge, the module's LED |

Outlines are 14 px at 512 (module and badge), 16 px for the Wi-Fi arcs, 9 to 12 px inside glyphs, all round caps and
joins. Tile corner radius 112 px at 512.

## Layers (`template.svg`, 512 x 512)

1. `background`: the rounded tile. Removed for the transparent "mark" (logos, Android adaptive foreground).
2. `module`: the WiBox drawn simply: a slightly tall rounded box with depth, Wi-Fi mark, LED, slider button and vents.
3. `glyph`: the amber badge (centre 352,352, radius 114) and, at `<!--GLYPH-->`, the project's glyph.

### Simplified variant (`template-small.svg`, 64 px and below)

At 48 px the detailed glyphs look alike. Small sizes use a variant with the same palette and layers: the module as a
plain silhouette (no Wi-Fi, LED, button or vents), a larger badge (centre 316,316, radius 150, about 55 % of the
icon, 20 px outline) and a thick glyph without fine details from `glyphs/<project>-small.svg` (strokes 18 to 22 px,
inside a radius-96 area around 316,316).

## Sizes produced (`out/<project>/`)

- `icon.svg`, `icon-512/256/128/64/48.png`: the full icon; 64 and 48 are rendered from the simplified variant.
- `icon-small.svg`, `mark-small.svg`, `icon-small-512/256/128.png`: the simplified variant at larger sizes, for places
  that display the icon small.
- `mark.svg`, `mark-*.png`: without the tile, transparent.
- `mono-*.png`: one-colour silhouette of the mark (ink details become holes) for Android themed icons and
  notification icons.
- `build.py <project> --ha DIR`: Home Assistant brand files `icon.png` (256) and `icon@2x.png` (512) from the
  **simplified** variant (Home Assistant shows the icon at about 40 to 48 px, where it reads better), `logo.png` (256)
  and `logo@2x.png` (512) from the detailed transparent mark. No `dark_*` files: the tile works on both themes.
- `build.py <project> --android RES`: adaptive launcher layers per density (108 dp; the mark drawn at 72 dp so it
  stays in the 66 dp safe zone), the monochrome layer, legacy square and round 48 dp icons (detailed: a launcher draws them at 48 dp,
  i.e. 96 to 192 px), and `drawable-*/ic_stat_wibox.png` (24 dp notification icon, from the simplified variant). The background colour is the tile colour, set in the app's resources.

## Regenerate

Needs `rsvg-convert` (librsvg) and ImageMagick 7 (`magick`); Python standard library only.

```
python3 build.py              # all glyphs -> out/, and preview.png (512, 128 and 48 px on light and dark,
                              # plus the simplified variant at 128 px)
```

### GitHub social preview

`social.py` draws the 1280 x 640 image GitHub shows when the repo is linked: the icon, the name and one line. Run
`build.py` first.

```
python3 social.py firmware "WiBox Media" "Custom firmware for the Fermax WiBox intercom: see, talk and open the door, no vendor cloud"
```

It writes `social-preview.png`. GitHub has no API for it: upload it by hand in the repo's Settings > General >
Social preview > Edit > Upload an image.

## A new project

1. Draw its glyph in `glyphs/<name>.svg`: one `<g>` with plain shapes in the palette above, inside a circle of radius
   64 around (352, 352) (the template shows that circle as a guide; the badge shows the glyph at 1.12x). Ink outlines
   9 to 12 px, light fills `#F7F5F0`, solid parts in ink. Keep it to two or three shapes so it reads at 48 px.
2. Draw `glyphs/<name>-small.svg` too: the same idea in two thick shapes, for `template-small.svg`.
3. `python3 build.py <name>` and check `preview.png` and `out/<name>/icon-48.png` at real size.
4. Copy `template.svg`, `template-small.svg`, `build.py`, `glyphs/<name>*.svg` and this README into the new repo's `docs/brand/`.
