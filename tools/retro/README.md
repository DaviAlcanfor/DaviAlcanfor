# tools/retro

Generator for `readmes/retro/`. Based on [devcelio/retro-profile-readme](https://github.com/devcelio/retro-profile-readme)
(MIT, see `LICENSE-retro-profile-readme`), extended with:

- `groups[]`: several icon sections, each `{ key, title, items }`
- `projects[]`: wide linked cards `{ id, name, tagline, url, glyph }`
- `assets_dir`: output folder for SVGs (`assets`, to match `select_readme.py`)
- `order`: section order, e.g. `["projects", "groups", "social"]`
- `gen_art.py`: braille neural-net art generator

See `readmes/retro/DESIGN.md` for the build commands.
