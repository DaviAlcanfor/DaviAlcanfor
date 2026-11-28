---
name: Davi Alcanfôr GitHub Profile (retro)
description: Paper-and-pixel profile, ASCII header with a braille neural net, pixel icon tiles.
colors:
  paper: "#fbfaf6"
  ink: "#1d1c1a"
  accent: "#1846b8"
  highlight: "#f2c230"
components:
  header:   { kind: "figlet roman + braille art (tools/retro/art/neural-net.txt)", width: "79 cols" }
  window:   { kind: "ASCII Mac window", title: "~/about.txt" }
  heading:  { file: "assets/headings/*.svg", font: "5x7 pixel, A-Z 0-9" }
  project:  { file: "assets/projects/*.svg", kind: "linked card, glyph + name + tagline" }
  icon:     { file: "assets/icons/<group>-<id>.svg", size: "60x60", glyph: "max 14x14" }
  footer:   { kind: "Python REPL training log" }
---

# Design system: retro

Profile variant in `readmes/`. Make it live with `python tools/select_readme.py retro`.

Everything here is generated. Do not hand-edit `README.md` or `assets/`; change
`tools/retro/profile.json` and rebuild:

```bash
pip install pyfiglet
python tools/retro/build.py tools/retro/profile.json --out readmes/retro
python tools/retro/preview.py readmes/retro   # optional, needs Playwright; writes preview-*.png (do not commit)
```

## Layout

1. Header: `Davi` in figlet `roman` with a 3-4-2 neural net drawn in braille to its right.
   Regenerate the net with `python tools/retro/gen_art.py --layers 3 4 2 --cols 30 --rows 15 --radius 4`.
2. `~/about.txt` window: bio, max 75 chars per line.
3. Numbered pixel headings: Projects, Languages, ML / Data, Tools, Find me.
4. Project cards link to the repos. Icon groups are not links; socials are.
5. Footer: a `model.fit(...)` REPL with a cursor.

## Icons

Glyphs are pixel grids in `profile.json` (`#` ink, `*` accent, `o` highlight, `.` empty),
max 14x14 per tile. Hover text comes from `label`.
