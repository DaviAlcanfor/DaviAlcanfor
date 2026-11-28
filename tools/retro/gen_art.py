"""Draw a small neural network as braille art for the header.

    python tools/retro/gen_art.py --layers 3 5 5 2 --cols 30 --rows 16 > tools/retro/art/neural-net.txt

Each braille cell is 2x4 dots, so the canvas is (cols*2) x (rows*4) dots. Edges are drawn
first, then every node is cleared and redrawn as a ring so lines stop at the node's edge.
Blank cells use U+2800 so GitHub keeps the block aligned.
"""
import argparse
import math

DOT = {(0, 0): 0x01, (0, 1): 0x02, (0, 2): 0x04, (1, 0): 0x08,
       (1, 1): 0x10, (1, 2): 0x20, (0, 3): 0x40, (1, 3): 0x80}


def line(px, a, b):
    (x0, y0), (x1, y1) = a, b
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n
        px.add((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)))


def disc(r):
    return [(dx, dy) for dx in range(-r - 1, r + 2) for dy in range(-r - 1, r + 2)
            if dx * dx + dy * dy <= (r + 0.5) ** 2]


def ring(r):
    return [(dx, dy) for dx, dy in disc(r) if (r - 0.9) ** 2 <= dx * dx + dy * dy]


def network(layers, w, h, r):
    xs = [round(r + 1 + i * (w - 2 * r - 3) / (len(layers) - 1)) for i in range(len(layers))]
    gap = (h - 2 * r - 3) / max(max(layers) - 1, 1)   # same spacing in every layer
    nodes = []
    for x, n in zip(xs, layers):
        top = (h - 1 - gap * (n - 1)) / 2
        nodes.append([(x, round(top + j * gap)) for j in range(n)])
    px = set()
    for left, right in zip(nodes, nodes[1:]):
        for a in left:
            for b in right:
                line(px, a, b)
    for layer in nodes:
        for cx, cy in layer:
            px -= {(cx + dx, cy + dy) for dx, dy in disc(r)}
            px |= {(cx + dx, cy + dy) for dx, dy in ring(r)}
    return px


def to_braille(px, cols, rows):
    out = []
    for cy in range(rows):
        row = ''
        for cx in range(cols):
            bits = sum(v for (dx, dy), v in DOT.items() if (cx * 2 + dx, cy * 4 + dy) in px)
            row += chr(0x2800 + bits)
        out.append(row)
    return '\n'.join(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--layers', type=int, nargs='+', default=[3, 5, 5, 2])
    ap.add_argument('--cols', type=int, default=30)
    ap.add_argument('--rows', type=int, default=16)
    ap.add_argument('--radius', type=int, default=3)
    a = ap.parse_args()
    print(to_braille(network(a.layers, a.cols * 2, a.rows * 4, a.radius), a.cols, a.rows))
