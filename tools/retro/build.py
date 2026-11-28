#!/usr/bin/env python3
"""Build a retro GitHub profile README from a profile config.

    python3 scripts/build.py path/to/profile.json --out path/to/profile-repo

Writes README.md and <assets_dir>/{icons,headings,projects}/*.svg into --out.
Extended for this repo: groups[] (several icon sections), projects[] (linked cards),
assets_dir and order. Based on devcelio/retro-profile-readme (MIT).
Needs Python 3.8+ and pyfiglet (pip install pyfiglet) for the big name.
See references/config.md for every config key.
"""
import argparse, html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GLY = json.load(open(os.path.join(HERE, 'glyphs.json')))
ICONS, FONT = GLY['icons'], GLY['font_5x7']

DEFAULT_PALETTE = {  # light "paper" look that also reads on GitHub dark mode
    'paper': '#fbfaf6', 'ink': '#1d1c1a', 'accent': '#1846b8',
    'highlight': '#f2c230', 'bevel_light': '#ffffff', 'bevel_dark': '#b9b5aa'}
CANVAS, MARGIN, TILE, SCALE = 20, 2, 16, 3   # 60x60 px icon, 48 px tile, 12 px gap


def die(msg):
    sys.exit(f'build.py: {msg}')


# ---------------------------------------------------------------- svg helpers
def svg(w, h, rects, title):
    body = ''.join(f'<rect x="{x}" y="{y}" width="{rw}" height="{rh}" fill="{c}"/>'
                   for x, y, rw, rh, c in rects)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*SCALE}" height="{h*SCALE}" '
            f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges"><title>{html.escape(title)}</title>'
            f'{body}</svg>\n')


def card(P, x0, y0, w, h):
    """Paper card with a 1-unit ink outline (notched corners) and a soft bevel."""
    return [(x0+1, y0, w-2, 1, P['ink']), (x0+1, y0+h-1, w-2, 1, P['ink']),
            (x0, y0+1, 1, h-2, P['ink']), (x0+w-1, y0+1, 1, h-2, P['ink']),
            (x0+1, y0+1, w-2, h-2, P['paper']),
            (x0+1, y0+1, w-2, 1, P['bevel_light']), (x0+1, y0+1, 1, h-2, P['bevel_light']),
            (x0+1, y0+h-2, w-2, 1, P['bevel_dark']), (x0+w-2, y0+1, 1, h-2, P['bevel_dark'])]


def pixels(P, rows, ox, oy):
    col = {'#': P['ink'], '*': P['accent'], 'o': P['highlight']}
    return [(ox+x, oy+y, 1, 1, col[ch]) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in col]


def text_w(s):
    return sum(len(FONT[c][0]) + 1 for c in s) - 1 if s else 0


def text_px(s, x, y, color):
    out = []
    for c in s:
        out += [(x+xx, y+yy, 1, 1, color) for yy, r in enumerate(FONT[c]) for xx, ch in enumerate(r) if ch == '#']
        x += len(FONT[c][0]) + 1
    return out


def glyph_for(item):
    """Custom glyph from the config, a bundled one, or 1-2 letters as a fallback."""
    if item.get('glyph'):
        return item['glyph']
    if item['id'] in ICONS:
        return ICONS[item['id']]
    letters = ''.join(c for c in item.get('short', item['label']).upper() if c in FONT and c != ' ')[:2] or '?'
    print(f'  note: no bundled glyph for "{item["id"]}", using letters "{letters}"', file=sys.stderr)
    w = text_w(letters)
    grid = [['.'] * w for _ in range(7)]
    for x, y, *_ in text_px(letters, 0, 0, ''):
        grid[y][x] = '#'
    return [''.join(r) for r in grid]


def icon_svg(P, item):
    rows = glyph_for(item)
    gw, gh = max(map(len, rows)), len(rows)
    if gw > TILE - 2 or gh > TILE - 2:
        die(f'glyph for "{item["id"]}" is {gw}x{gh}; max is {TILE-2}x{TILE-2}')
    ox, oy = MARGIN + (TILE - gw) // 2, MARGIN + (TILE - gh) // 2
    return svg(CANVAS, CANVAS, card(P, MARGIN, MARGIN, TILE, TILE) + pixels(P, rows, ox, oy), item['label'])


def heading_svg(P, num, word):
    word = word.upper()
    bad = sorted({c for c in num + word if c not in FONT})
    if bad:
        die(f'heading "{word}" uses characters the pixel font lacks: {bad}')
    nw, ww = text_w(num), text_w(word)
    w, h = 6 + nw + (4 if num else 0) + ww + 6, 17
    r = card(P, 0, 0, w - 1, h - 1) + [(1, h-1, w-1, 1, P['ink']), (w-1, 1, 1, h-1, P['ink'])]
    x = 6
    if num:
        r += text_px(num, x, 4, P['accent']); x += nw + 4
    r += [(x-1, 8, ww+2, 4, P['highlight'])] + text_px(word, x, 4, P['ink'])
    return svg(w, h, r, word.title()), w * SCALE, h * SCALE


# --------------------------------------------------------------- ascii parts
def figlet(text, font):
    try:
        import pyfiglet
    except ImportError:
        die('pyfiglet is missing: pip install pyfiglet')
    lines = pyfiglet.figlet_format(text, font=font, width=300).rstrip('\n').split('\n')
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    return [l.rstrip() for l in lines]


def header_block(cfg, base):
    name = figlet(cfg['name'], cfg.get('figlet_font', 'roman'))
    W = cfg.get('width', 79)
    art = []
    if cfg.get('side_art'):
        art = open(os.path.join(base, cfg['side_art']), encoding='utf-8').read().rstrip('\n').split('\n')
    layout = cfg.get('side_art_layout', 'side')
    if layout not in ('side', 'stacked'):
        die(f'side_art_layout must be "side" or "stacked", not "{layout}"')
    gap = cfg.get('side_art_gap', 4)
    col = 1 + max(map(len, name)) + gap          # every side-art line starts at this column
    lines = []
    if layout == 'stacked' and art:              # art on top, centered over the window
        pad = ' ' * max(1, (W + 2 - max(map(len, art))) // 2)
        lines = [(pad + s).rstrip() for s in art] + [''] + [(' ' + a).rstrip() for a in name]
        col = len(pad)
    else:
        n = max(len(name), len(art))
        top_n, top_a = (n - len(name)) // 2, (n - len(art)) // 2
        for i in range(n):
            a = name[i - top_n] if 0 <= i - top_n < len(name) else ''
            s = art[i - top_a] if 0 <= i - top_a < len(art) else ''
            lines.append(((' ' + a).ljust(col) + s).rstrip() if s else (' ' + a).rstrip())
    ascii_w = max(len(' ' + l) for l in name)
    if ascii_w > W:
        die(f'figlet name is {ascii_w} columns wide (> width {W}); try a smaller figlet_font')
    if art and col + max(map(len, art)) > W + 5:
        print(f'  warning: name + side art is ~{col + max(map(len, art))} columns; '
              'it may scroll sideways on narrow screens', file=sys.stderr)

    win = cfg.get('window', {})
    inner = W - 4
    def row(s=''):
        if len(s) > inner:
            die(f'window line is {len(s)} chars, max {inner}: "{s}"')
        return ' | ' + s.ljust(inner) + ' |'
    lights = '(x) (-) (+)'
    bar = lights + win.get('title', '~/about.txt').center(inner - 2 * len(lights)) + ' ' * len(lights)
    box = [' .' + '-' * (W - 2) + '.', row(bar), ' |' + '-' * (W - 2) + '|', row()]
    for para in win.get('paragraphs', []):
        box += [row(l) for l in para] + [row()]
    if win.get('signature'):
        box[-1:] = [row(win['signature']), row()]
    box.append(" '" + '-' * (W - 2) + "'")
    return '\n'.join(lines + [''] + box)


def footer_block(cfg):
    f = cfg.get('footer')
    if not f:
        return ''
    lines = [f' {f.get("prompt", "user@host ~ %")} {f.get("command", "exit")}']
    lines += [(' ' + l if l else '') for l in f.get('lines', ['logout', 'Saving session...completed.', '', '[Process completed]'])]
    lines[-1] += f.get('cursor', '\u258c')
    return '\n'.join(lines)


# -------------------------------------------------------------------- readme
def chain(tags):
    """Back-to-back tags; line breaks fall inside the tag so no whitespace gap appears."""
    return '<p>\n  ' + '\n  >'.join(t[:-1] for t in tags) + '>\n</p>'


def project_svg(P, item, w):
    """Wide card: glyph on the left, NAME on a marker band, tagline in accent below."""
    rows = item.get('glyph') or glyph_for(item)
    gw, gh = max(map(len, rows)), len(rows)
    if gw > 14 or gh > 14:
        die(f'project glyph for "{item["name"]}" is {gw}x{gh}; max is 14x14')
    h = 24
    r = card(P, 0, 0, w - 1, h - 1) + [(1, h-1, w-1, 1, P['ink']), (w-1, 1, 1, h-1, P['ink'])]
    r += pixels(P, rows, 3 + (16 - gw) // 2, 1 + (h - 1 - gh) // 2)
    name, tag = item['name'].upper(), item.get('tagline', '').upper()
    for s in (name, tag):
        bad = sorted({c for c in s if c not in FONT})
        if bad:
            die(f'project text "{s}" uses characters the pixel font lacks: {bad}')
    r += [(21, 7, text_w(name) + 2, 4, P['highlight'])] + text_px(name, 22, 3, P['ink'])
    r += text_px(tag, 22, 13, P['accent'])
    return svg(w, h, r, item['name']), w * SCALE, h * SCALE


def build(cfg_path, out):
    base = os.path.dirname(os.path.abspath(cfg_path))
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    for k in ('name',):
        if k not in cfg:
            die(f'config is missing "{k}"')
    P = {**DEFAULT_PALETTE, **cfg.get('palette', {})}
    A = cfg.get('assets_dir', 'imgs')
    for d in ('icons', 'headings', 'projects'):
        os.makedirs(f'{out}/{A}/{d}', exist_ok=True)

    parts = ['```text\n' + header_block(cfg, base) + '\n```']
    num = 0

    def heading(key, word):
        nonlocal num
        num += 1
        n = f'{num:02d}' if cfg.get('numbered_headings', True) else ''
        s, w, h = heading_svg(P, n, word)
        open(f'{out}/{A}/headings/{key}.svg', 'w').write(s)
        alt = (n + ' ' if n else '') + word.capitalize()
        parts.append(f'<p><img src="./{A}/headings/{key}.svg" alt="{html.escape(alt)}" width="{w}" height="{h}"></p>')

    def icons(key, word, items, linked):
        if not items:
            return
        heading(key, word)
        tags = []
        for it in items:
            it.setdefault('label', it['id'].title())
            fname = f'{key}-{it["id"]}.svg'
            open(f'{out}/{A}/icons/{fname}', 'w').write(icon_svg(P, it))
            alt, title = html.escape(it.get('alt', it['label'])), html.escape(it.get('title', it['label']))
            img = f'<img src="./{A}/icons/{fname}" alt="{alt}" title="{title}" width="60" height="60">'
            tags.append(f'<a href="{html.escape(it["url"])}">{img}</a>' if it.get('url') else img)
        parts.append(chain(tags))

    def projects(word, items):
        if not items:
            return
        heading('projects', word)
        w = 22 + max(max(text_w(i['name'].upper()), text_w(i.get('tagline', '').upper())) for i in items) + 10
        for it in items:
            it.setdefault('label', it['name'])
            it.setdefault('id', it['name'].lower())
            s, pw, ph = project_svg(P, it, w)
            fname = it['id'] + '.svg'
            open(f'{out}/{A}/projects/{fname}', 'w').write(s)
            alt = html.escape(f"{it['name']}: {it.get('tagline', '')}".rstrip(': '))
            parts.append(f'<p><a href="{html.escape(it["url"])}"><img src="./{A}/projects/{fname}" '
                         f'alt="{alt}" title="{alt}" width="{pw}" height="{ph}"></a></p>')

    sections = cfg.get('sections', {})
    socials = list(cfg.get('socials', []))
    if cfg.get('email'):  # link only, the address never shows as text
        socials.append({'id': 'email', 'url': 'mailto:' + cfg['email'], 'label': 'Email', 'alt': 'Send me an email'})
    order = cfg.get('order', ['projects', 'groups', 'stack', 'social'])
    for part in order:
        if part == 'projects':
            projects(sections.get('projects', 'Projects'), cfg.get('projects', []))
        elif part == 'groups':
            for g in cfg.get('groups', []):
                icons(g['key'], g['title'], g['items'], False)
        elif part == 'stack':
            icons('stack', sections.get('stack', 'Stack'), cfg.get('stack', []), False)
        elif part == 'social':
            icons('social', sections.get('social', 'Social media'), socials, True)
    foot = footer_block(cfg)
    if foot:
        parts.append('```text\n' + foot + '\n```')
    open(f'{out}/README.md', 'w', encoding='utf-8').write('\n\n'.join(parts) + '\n')
    print(f'wrote {out}/README.md')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config')
    ap.add_argument('--out', default='.')
    a = ap.parse_args()
    build(a.config, a.out)
