"""Builds every image the banner uses into tools/banner/out/ (not committed).

    pip install potracer segno
    python3 tools/banner/make_assets.py      (needs the italian-cards repo next to MyWebsite)

Then: node tools/banner/pdf.cjs (the 850 x 2000 mm PDF) and python3 tools/banner/big.py (600 dpi).
"""
import shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
CARDS_REPO = SITE.parent / "italian-cards"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# Fonts
shutil.copy(CARDS_REPO / "fonts/brand/Bevan-Regular.ttf", OUT)
shutil.copy(CARDS_REPO / "fonts/brand/Rye-Regular.ttf", OUT)
shutil.copy(SITE / "wp-content/themes/gox/public/fonts/Roboto-latin_latin-ext-500.woff2", OUT / "roboto500.woff2")

# The watchtower, traced to vector from the original V.O. logo
import potrace
im = Image.open(CARDS_REPO / "brand/source/verdant-outpost-original.png").convert("RGB")
a = np.asarray(im).astype(int)[:600]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
gold = (r > 150) & (r - b > 80)
ink = (a.mean(2) < 200) | gold

def trace(mask, scale=4):
    m = Image.fromarray((mask * 255).astype("uint8")).resize((mask.shape[1] * scale, mask.shape[0] * scale), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    p = potrace.Bitmap(np.asarray(m) <= 127).trace(turdsize=20, alphamax=1.0, opttolerance=0.2)
    d = []
    for c in p:
        s = c.start_point
        d.append(f"M{s.x/scale:.2f},{s.y/scale:.2f}")
        for seg in c.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x/scale:.2f},{seg.c.y/scale:.2f}L{seg.end_point.x/scale:.2f},{seg.end_point.y/scale:.2f}")
            else:
                d.append(f"C{seg.c1.x/scale:.2f},{seg.c1.y/scale:.2f} {seg.c2.x/scale:.2f},{seg.c2.y/scale:.2f} {seg.end_point.x/scale:.2f},{seg.end_point.y/scale:.2f}")
        d.append("Z")
    return "".join(d)

(OUT / "tower.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="190 16 432 574"><path fill="#385427" fill-rule="evenodd" d="{trace(ink)}"/><path fill="#CF9129" fill-rule="evenodd" d="{trace(gold)}"/></svg>')

# Cirrus clouds, faded out at the edges
c = Image.open(SITE / "assets/home/cirrus.webp").convert("RGB").resize((2000, 1558), Image.LANCZOS)
w, h = c.size
yy, xx = np.mgrid[0:h, 0:w]
rr = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
c.putalpha(Image.fromarray((np.clip(1 - rr, 0, 1) ** 0.8 * 0.55 * 255).astype("uint8")))
c.save(OUT / "clouds.png")

# Dakota town, faded in at the top
t = Image.open(SITE / "wp-content/uploads/go-x/u/53798fca-54f7-48b2-a604-a15d59b68792/image.png").convert("RGB")
t = t.resize((t.width * 2, t.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 40, 2))
w, h = t.size
al = np.ones((h, w), np.float32)
f = int(h * 0.42)
al[:f] = np.linspace(0, 1, f)[:, None] ** 1.3
t.putalpha(Image.fromarray((al * 255).astype("uint8")))
t.save(OUT / "town.png")

# QR codes: the website, and Instagram in Instagram's magenta
import segno

def qr(url, ink, name):
    q = segno.make(url, error="m", micro=False)
    n = len(q.matrix)
    d = []
    for y, row in enumerate(q.matrix):
        x = 0
        while x < n:
            if row[x]:
                e = x
                while e < n and row[e]:
                    e += 1
                d.append(f"M{x},{y}h{e-x}v1h{x-e}z")
                x = e
            else:
                x += 1
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {n+8} {n+8}" shape-rendering="crispEdges"><rect x="-4" y="-4" width="{n+8}" height="{n+8}" fill="#fff"/><path fill="{ink}" d="{"".join(d)}"/></svg>')

qr("https://www.verdantoutpost.com/", "#1d2a14", "qr.svg")


def qr_instagram(url, name):
    """Instagram-style: high error correction so a badge can sit in the middle, the modules in a
    pink-to-purple gradient, and the camera glyph on a white rounded tile in Instagram's colours."""
    q = segno.make(url, error="h", micro=False)
    n = len(q.matrix)
    c = n / 2
    hole = 5.0                                   # half the badge's size, in modules
    d = []
    for y, row in enumerate(q.matrix):
        for x, on in enumerate(row):
            if on and not (abs(x + 0.5 - c) < hole + 0.5 and abs(y + 0.5 - c) < hole + 0.5):
                d.append(f"M{x},{y}h1v1h-1z")
    g = 3.9                                      # half the glyph's size
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {n+8} {n+8}">
<defs>
  <linearGradient id="mods" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#e1306c"/><stop offset=".5" stop-color="#c13584"/><stop offset="1" stop-color="#833ab4"/></linearGradient>
  <radialGradient id="glyph" cx=".25" cy="1.05" r="1.25"><stop offset="0" stop-color="#fdc468"/><stop offset=".25" stop-color="#fa7e1e"/><stop offset=".5" stop-color="#d62976"/><stop offset=".75" stop-color="#962fbf"/><stop offset="1" stop-color="#4f5bd5"/></radialGradient>
</defs>
<rect x="-4" y="-4" width="{n+8}" height="{n+8}" fill="#fff"/>
<path fill="url(#mods)" shape-rendering="crispEdges" d="{"".join(d)}"/>
<rect x="{c-hole}" y="{c-hole}" width="{2*hole}" height="{2*hole}" rx="2" fill="#fff"/>
<g transform="translate({c} {c})">
  <rect x="{-g}" y="{-g}" width="{2*g}" height="{2*g}" rx="2.2" fill="url(#glyph)"/>
  <rect x="{-g+0.75}" y="{-g+0.75}" width="{2*g-1.5}" height="{2*g-1.5}" rx="1.5" fill="none" stroke="#fff" stroke-width="0.62"/>
  <circle r="1.6" fill="none" stroke="#fff" stroke-width="0.62"/>
  <circle cx="1.85" cy="-1.85" r="0.42" fill="#fff"/>
</g>
</svg>"""
    (OUT / name).write_text(svg)

qr_instagram("https://www.instagram.com/verdant.outpost/", "qr-instagram.svg")

# A Tavola!: the current cards at about 600 dpi, the box's tiles and its label
subprocess.run(["node", "build/cards.mjs", "pasta-6", "formaggi-8", "pasta-10", "carni-8", "forno-8", "--dpr=5", f"--out={OUT / 'cards'}"], cwd=CARDS_REPO, check=True)
sys.path.insert(0, str(CARDS_REPO / "build/box"))
import art
art.textures()
(OUT / "tav-tiles.svg").write_text(art.svg_doc((0, 0, 850.0, 720.0), art.tiles(850.0, 720.0, scale=13.0)))
(OUT / "tav-cart.svg").write_text(art.svg_doc((-33, -18, 33, 18), art.cartouche(0, 0, shadow=False)))
render = str(CARDS_REPO / "build/box/render.mjs")
subprocess.run(["node", render, str(OUT / "tav-tiles.svg"), str(OUT / "tav-tiles.png"), "8"], cwd=CARDS_REPO, check=True)
subprocess.run(["node", render, str(OUT / "tav-cart.svg"), str(OUT / "tav-cart.png"), "200"], cwd=CARDS_REPO, check=True)
print("assets in", OUT)

# ---- Circle version (banner-circle.html) ----
# Tiles running down to the middle, where they meet Dakota behind the circle
(OUT / "tav-tiles-tall.svg").write_text(art.svg_doc((0, 0, 850.0, 990.0), art.tiles(850.0, 990.0, scale=13.0)))
subprocess.run(["node", render, str(OUT / "tav-tiles-tall.svg"), str(OUT / "tav-tiles-tall.png"), "8"], cwd=CARDS_REPO, check=True)

# Old paper disc: warm base, blotchy stains, fine grain, edges burnt darker
def blotches(n, sigma, seed):
    rng = np.random.default_rng(seed)
    small = max(8, int(n / sigma))
    z = Image.fromarray((rng.random((small, small)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC)
    z = z.filter(ImageFilter.GaussianBlur(n / small))
    z = np.asarray(z, np.float32) / 255
    return (z - z.mean()) / (z.std() + 1e-6)

N = 6000
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
rr = np.sqrt((xx - N / 2) ** 2 + (yy - N / 2) ** 2) / (N / 2)
del xx, yy
base = np.array([239, 226, 196], np.float32)
burnt = np.array([176, 136, 84], np.float32)
stain = 0.5 * blotches(N, 400, 1) + 0.3 * blotches(N, 120, 2) + 0.2 * blotches(N, 40, 3)
edge = np.clip((rr - 0.62) / 0.38, 0, 1) ** 1.8
amount = np.clip(0.10 + 0.06 * stain + 0.75 * edge, 0, 1)
del stain, edge
col = base[None, None, :] * (1 - amount[..., None]) + burnt[None, None, :] * amount[..., None]
del amount
grain = np.random.default_rng(4).normal(0, 6, (N, N)).astype(np.float32)
col += grain[..., None]
del grain
paper_tex = Image.open(art.TEX / "paper.png").convert("L").resize((N, N), Image.BICUBIC)
col *= (0.85 + 0.15 * np.asarray(paper_tex, np.float32) / 255)[..., None]
alpha = np.clip((1 - rr) * N / 2, 0, 1)
disc = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype("uint8")
Image.fromarray(disc, "RGBA").save(OUT / "paper-circle.png")
print("circle assets done")
