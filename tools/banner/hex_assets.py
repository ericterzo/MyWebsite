"""Hexagon version (banner-hex.html): the old-paper hexagon, its rim and the ivy climbing over it.

    python3 tools/banner/hex_assets.py      (after make_assets.py)

Everything is in banner millimetres: the hexagon is flat-topped, centred at (425, 980), with
corners 350 mm from the centre. The ivy is drawn as vector paths, seeded so it comes out the same
every time; change SEED for different growth.
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent / "out"
CX, CY, R = 425.0, 980.0, 350.0
RI = R * math.sqrt(3) / 2                     # centre to the flat top and bottom edges
SEED = 7
V = [(CX + R * math.cos(math.radians(a)), CY - R * math.sin(math.radians(a))) for a in (0, 60, 120, 180, 240, 300)]
# V[0] right, V[1] top right, V[2] top left, V[3] left, V[4] bottom left, V[5] bottom right

# ---------------------------------------------------------------- the paper
def blotches(w, h, sigma, seed):
    rng = np.random.default_rng(seed)
    sw, sh = max(8, int(w / sigma)), max(8, int(h / sigma))
    z = Image.fromarray((rng.random((sh, sw)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    z = np.asarray(z.filter(ImageFilter.GaussianBlur(w / sw)), np.float32) / 255
    return (z - z.mean()) / (z.std() + 1e-6)

def paper():
    PX = 6000                                   # across the hexagon, corner to corner
    W, H = PX, int(round(PX * math.sqrt(3) / 2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = np.abs(xx - W / 2) / (W / 2)            # 1 at the left and right corners
    y = np.abs(yy - H / 2) / (H / 2)            # 1 at the top and bottom edges
    del xx, yy
    d = np.maximum(y, x + y / 2)                # 1 on the hexagon's outline
    base = np.array([239, 226, 196], np.float32)
    burnt = np.array([176, 136, 84], np.float32)
    stain = 0.5 * blotches(W, H, 400, 1) + 0.3 * blotches(W, H, 120, 2) + 0.2 * blotches(W, H, 40, 3)
    edge = np.clip((d - 0.66) / 0.34, 0, 1) ** 1.8
    amount = np.clip(0.10 + 0.06 * stain + 0.75 * edge, 0, 1)
    del stain, edge
    col = base * (1 - amount[..., None]) + burnt * amount[..., None]
    del amount
    col += np.random.default_rng(4).normal(0, 6, (H, W)).astype(np.float32)[..., None]
    alpha = np.clip((1 - d) * H / 2, 0, 1)
    Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype("uint8"), "RGBA").save(OUT / "paper-hex.png")

# ---------------------------------------------------------------- the ivy
LEAF = ("M0,0.12 C-0.12,0.06 -0.5,0.24 -0.76,0.04 C-0.98,-0.14 -0.74,-0.36 -0.5,-0.34 "
        "C-0.62,-0.6 -0.36,-0.86 -0.15,-0.68 C-0.1,-0.88 -0.04,-1 0,-1.06 C0.04,-1 0.1,-0.88 0.15,-0.68 "
        "C0.36,-0.86 0.62,-0.6 0.5,-0.34 C0.74,-0.36 0.98,-0.14 0.76,0.04 C0.5,0.24 0.12,0.06 0,0.12 Z")
VEINS = "M0,0.06 L0,-0.92 M0,-0.02 L-0.62,-0.06 M0,-0.02 L0.62,-0.06 M0,-0.3 L-0.36,-0.56 M0,-0.3 L0.36,-0.56"
GREENS = ["#2c5226", "#36622c", "#437234", "#52833c", "#62934a", "#76a55a"]
STEM = "#5a4a2c"

def f(v):
    return f"{v:.2f}"

def along(points, step=4.0):
    """Points every `step` mm along a polyline."""
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out + [points[-1]]

def wobble(pts, rng, amp=7.0):
    """Offsets the points sideways by a smooth random wave, so the stem meanders."""
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    out, s = [], 0.0
    for i, (x, y) in enumerate(pts):
        if i:
            s += math.hypot(x - pts[i - 1][0], y - pts[i - 1][1])
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1
        nx, ny = -ty / L, tx / L
        o = amp * (0.6 * math.sin(s / 37 + ph[0]) + 0.3 * math.sin(s / 13 + ph[1]) + 0.2 * math.sin(s / 71 + ph[2]))
        out.append((x + nx * o, y + ny * o))
    return out

def smooth(pts):
    """Catmull-Rom through the points, as one SVG path."""
    d = [f"M{f(pts[0][0])},{f(pts[0][1])}"]
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(0, i - 1)], pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}")
    return "".join(d)

def leaf(x, y, ang, size, col):
    deg = math.degrees(ang) + 90               # the leaf path points up (-y); turn it to `ang`
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(deg)}) scale({f(size)})">'
            f'<path d="{LEAF}" fill="{col}" stroke="#1f3a1b" stroke-width="{f(0.6 / size)}"/>'
            f'<path d="{VEINS}" fill="none" stroke="#c9dca8" stroke-opacity=".55" stroke-width="{f(0.9 / size)}" stroke-linecap="round"/></g>')

def tendril(x, y, ang, rng, size):
    pts, a, r = [], ang, size
    for i in range(26):
        pts.append((x, y))
        a += 0.32 * (1 + i / 10)
        r *= 0.93
        x += math.cos(a) * r * 0.35
        y += math.sin(a) * r * 0.35
    return f'<path d="{smooth(pts)}" fill="none" stroke="{STEM}" stroke-width="0.9" stroke-linecap="round"/>'

def vine(points, rng, leaf_max=19.0, every=15.0, width=4.2, branches=True):
    pts = wobble(along(points), rng)
    n = len(pts)
    stems, leaves, curls = [], [], []
    # the stem, thick at the root and thin at the tip, drawn as a few tapering pieces
    pieces = 5
    for k in range(pieces):
        a, b = k * (n - 1) // pieces, min(n - 1, (k + 1) * (n - 1) // pieces + 1)
        w = width * (1 - 0.7 * k / (pieces - 1))
        stems.append(f'<path d="{smooth(pts[a:b + 1])}" fill="none" stroke="{STEM}" stroke-width="{f(w)}" stroke-linecap="round"/>')
    s, nxt, side = 0.0, rng.uniform(4, 10), 1
    for i in range(1, n - 1):
        s += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        if s < nxt:
            continue
        nxt = s + every * rng.uniform(0.7, 1.25)
        t = i / (n - 1)
        tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        heading = math.atan2(ty, tx)
        # mostly outwards, away from the hexagon's middle, so the name stays clear
        nx, ny = -math.sin(heading), math.cos(heading)
        outward = 1 if nx * (pts[i][0] - CX) + ny * (pts[i][1] - CY) > 0 else -1
        side = outward if rng.random() < 0.68 else -outward
        ang = heading + side * math.radians(rng.uniform(30, 85))
        size = leaf_max * (1.0 - 0.5 * t) * rng.uniform(0.7, 1.15) * (1 if side == outward else 0.62)
        pet = size * 0.55
        lx, ly = pts[i][0] + math.cos(ang) * pet, pts[i][1] + math.sin(ang) * pet
        stems.append(f'<path d="M{f(pts[i][0])},{f(pts[i][1])} L{f(lx)},{f(ly)}" stroke="{STEM}" stroke-width="1.1" stroke-linecap="round"/>')
        leaves.append(leaf(lx, ly, ang + rng.uniform(-0.3, 0.3), size, rng.choice(GREENS)))
        if rng.random() < 0.14:
            curls.append(tendril(pts[i][0], pts[i][1], ang - side * 1.2, rng, 10))
        if branches and t < 0.85 and rng.random() < 0.16:
            # a side shoot wandering off the stem, mostly outwards
            ba = heading + outward * math.radians(rng.uniform(25, 70))
            L = rng.uniform(40, 95)
            mid = (pts[i][0] + math.cos(ba) * L * 0.5 + rng.uniform(-8, 8), pts[i][1] + math.sin(ba) * L * 0.5 + rng.uniform(-8, 8))
            end = (pts[i][0] + math.cos(ba + rng.uniform(-0.5, 0.5)) * L, pts[i][1] + math.sin(ba + rng.uniform(-0.5, 0.5)) * L)
            leaves.append(vine([pts[i], mid, end], rng, leaf_max * 0.75, every * 0.9, width * 0.4, False))
    # a small leaf at the tip
    x, y = pts[-1]
    h = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    leaves.append(leaf(x, y, h, leaf_max * 0.4, GREENS[-1]))
    return "".join(stems) + "".join(curls) + "".join(leaves)

def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

def ivy():
    rng = random.Random(SEED)
    out = 6.0                                   # how far outside the outline the stems run
    def push(p):
        dx, dy = p[0] - CX, p[1] - CY
        L = math.hypot(dx, dy)
        return (p[0] + dx / L * out, p[1] + dy / L * out)
    v = [push(p) for p in V]
    groups = [
        # up the left side from the bottom-left corner, over the left corner and along the top
        vine([(v[4][0] - 30, v[4][1] + 40), v[4], v[3], v[2], lerp(v[2], v[1], 0.42)], rng, 30, 10, 5.5),
        vine([(v[4][0] - 10, v[4][1] + 30), lerp(v[4], v[3], 0.5), v[3], lerp(v[3], v[2], 0.7)], rng, 26, 11, 4.0),
        # up the right side from the bottom-right corner, onto the top edge
        vine([(v[5][0] + 35, v[5][1] + 35), v[5], v[0], v[1], lerp(v[1], v[2], 0.38)], rng, 30, 10, 5.5),
        vine([(v[5][0] + 15, v[5][1] + 30), lerp(v[5], v[0], 0.6), v[0], lerp(v[0], v[1], 0.6)], rng, 26, 11, 4.0),
        # a shorter one creeping along the bottom edge
        vine([(v[4][0] + 10, v[4][1] + 25), lerp(v[4], v[5], 0.55)], rng, 22, 11, 3.6),
        vine([(v[5][0] - 5, v[5][1] + 25), lerp(v[5], v[4], 0.3)], rng, 20, 11, 3.2),
        # one hanging over the top-right corner, down the right side
        vine([lerp(v[2], v[1], 0.62), lerp(v[2], v[1], 0.4)], rng, 18, 11, 2.8),
    ]
    rim = " ".join(f"{f(x)},{f(y)}" for x, y in V)
    inner = " ".join(f"{f(CX + (x - CX) * 0.955)},{f(CY + (y - CY) * 0.955)}" for x, y in V)
    y0, y1 = 560, 1400
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y0} 850 {y1 - y0}" width="850mm" height="{y1 - y0}mm">'
           f'<polygon points="{rim}" fill="none" stroke="#385427" stroke-width="10" stroke-linejoin="round"/>'
           f'<polygon points="{rim}" fill="none" stroke="#d9a21f" stroke-width="2.5" stroke-linejoin="round"/>'
           f'<polygon points="{inner}" fill="none" stroke="#385427" stroke-opacity=".55" stroke-width="1.6" stroke-linejoin="round"/>'
           + "".join(groups) + "</svg>")
    (OUT / "hex-ivy.svg").write_text(svg)

if __name__ == "__main__":
    paper()
    ivy()
    print("hexagon assets in", OUT)
