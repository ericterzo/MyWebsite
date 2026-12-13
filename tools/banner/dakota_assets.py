"""The Dakota 1877 panel of banner-hex.html: a flat-lay of real game components, out/dakota-spread.png.

    node tools/banner/dakota3d.mjs        the mine carts and meeples, from Eric's 3D cart model
    python3 tools/banner/dakota_assets.py

Reads the components straight from Eric's Dakota folder (the game's old name was Mine Towns), which
it never changes; set MINE_TOWNS to use another copy of it:

    Cards          DECK DESIGN/Deck EXP/Export_NN.png     825 x 1125 px, 300 dpi with 3 mm bleed
    Player board   Boards/new_player board.png            3508 x 2481 px, A4 at 300 dpi
    Mine tiles     MineTiles/*.png                        300 x 300 px; redrawn sharp at print size (below)
    Carts, meeples out/dakota/*.png from dakota3d.mjs     (Prints/minecart 3p.obj, Symbols/meeple.svg)

The result is one transparent PNG at 300 dpi, 850 x 320 mm, placed from 1460 mm down the banner.
Every position below is in banner millimetres; rotations in degrees, clockwise.
"""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SRC = Path(os.environ.get("MINE_TOWNS", "G:/My Drive/Boardgame Design/MINE TOWNS"))
DPI = 300
PX = DPI / 25.4                                   # pixels per mm
TOP, HEIGHT = 1460.0, 320.0                       # the layer's place on the banner, mm
W, H = round(850 * PX), round(HEIGHT * PX)
DY = -12.0                                        # moves the whole spread up (-) or down (+), mm

# ---------------------------------------------------------------- the pieces
def rounded(im, r_px):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r_px, fill=255)
    im = im.convert("RGBA")
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(m))))
    return im

def card(n):
    """A card without its 3 mm bleed (825 x 1125 -> 750 x 1050, 63.5 x 88.9 mm), corners rounded."""
    im = Image.open(SRC / "DECK DESIGN/Deck EXP" / f"Export_{n:02d}.png").convert("RGBA")
    l, t = (im.width - 750) // 2, (im.height - 1050) // 2
    return rounded(im.crop((l, t, l + 750, t + 1050)), 36)

def board():
    return rounded(Image.open(SRC / "Boards/new_player board.png").convert("RGB"), 40)

TILE_FILES = sorted(p for p in (SRC / "MineTiles").glob("*.png") if not p.stem.startswith("LV"))
PALETTE = None

def tile_palette():
    """The few flat colours the tiles are drawn in (the rock, the tunnel and its edge, the gem colours)."""
    ims = [np.asarray(Image.open(p).convert("RGB")).reshape(-1, 3) for p in TILE_FILES]
    allpx = np.concatenate(ims)
    q = Image.fromarray(allpx.reshape(1, -1, 3)).quantize(40, Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:120]).reshape(40, 3)
    counts = np.bincount(np.asarray(q).ravel(), minlength=40) / len(allpx)
    return pal[counts > 0.0015].astype(np.float32)

def tile(name, size_mm):
    """A mine tile redrawn at print size: every pixel snapped to the tiles' flat colours, then each
    colour's area enlarged smoothly, so the edges come out clean instead of blurred."""
    global PALETTE
    if PALETTE is None:
        PALETTE = tile_palette()
    src = next(p for p in TILE_FILES if p.stem == name or p.stem.startswith(name + " "))
    a = np.asarray(Image.open(src).convert("RGB"), np.float32)
    lab = np.argmin(((a[:, :, None, :] - PALETTE[None, None]) ** 2).sum(-1), -1)
    n = round(size_mm * PX) * 2                    # drawn at twice the size, then reduced: smooth edges
    best = np.full((n, n), -1.0, np.float32)
    out = np.zeros((n, n), np.int32)
    for k in np.unique(lab):
        m = Image.fromarray(((lab == k) * 255).astype("uint8")).resize((n, n), Image.BICUBIC)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(n / 300 * 0.6)), np.float32)
        better = m > best
        best[better], out[better] = m[better], k
    rgb = PALETTE[out].astype("uint8")
    im = Image.fromarray(rgb).resize((n // 2, n // 2), Image.LANCZOS)
    return rounded(im, round(0.5 * PX))

def render3d(name, px_per_mm_render, scale):
    """A cart or meeple from dakota3d.mjs, cropped, at `scale` times life size."""
    im = Image.open(OUT / "dakota" / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox())
    f = PX * scale / px_per_mm_render
    return im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)

CART_PPM = 2400 / (2 * 420 * np.tan(np.radians(6)))       # the renders' pixels per mm (camera in dakota3d.mjs)
MEEPLE_PPM = 2400 / (2 * 230 * np.tan(np.radians(6)))

# ---------------------------------------------------------------- the table
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

def shadow(im, off_mm, blur_mm, opacity):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(blur_mm * PX))
    s = Image.new("RGBA", im.size, (52, 34, 16, 0))
    s.putalpha(a.point(lambda v: int(v * opacity)))
    return s, (round(off_mm[0] * PX), round(off_mm[1] * PX))

def place(im, cx, cy, rot=0.0, lift=1.0, flat=True):
    """Puts `im` centred on (cx, cy) banner mm. Flat things (cards, tiles, the board) get a soft
    shadow down and to the right, longer the higher they sit (`lift`, mm); the 3D renders carry
    their own shadow, so `flat=False` adds only a faint contact shadow."""
    pad = round(12 * PX)
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    if rot:
        big = big.rotate(-rot, Image.BICUBIC, expand=True)
    cy += DY
    x = round(cx * PX - big.width / 2)
    y = round((cy - TOP) * PX - big.height / 2)
    if flat:
        s, (dx, dy) = shadow(big, (0.6 * lift, 0.9 * lift), 0.6 + 0.9 * lift, 0.42)
        paste_clip(s, x + dx, y + dy)
    paste_clip(big, x, y)

def paste_clip(im, x, y):
    l, t = max(0, -x), max(0, -y)
    r, b = min(im.width, W - x), min(im.height, H - y)
    if r > l and b > t:
        layer.alpha_composite(im.crop((l, t, r, b)), (x + l, y + t))

# the player board in the middle, turned a little; the meeples stand on its spaces
BX, BY, BROT, BS = 440.0, 1622.0, -2.0, 1.15        # centre (mm), turn, size against life size
bw, bh = 297 * BS, 210 * BS
b = board()
place(b.resize((round(bw * PX), round(bh * PX)), Image.LANCZOS), BX, BY, rot=BROT, lift=2.5)

def on_board(u, v):
    """Banner mm of a point on the board, given as fractions of its width and height."""
    x, y = (u - 0.5) * bw, (v - 0.5) * bh
    c, s = np.cos(np.radians(BROT)), np.sin(np.radians(BROT))
    return BX + x * c - y * s, BY + x * s + y * c

# the mine on the right, as it grows in play: (column, row), tile file, quarter turns clockwise
T, GAP = 40.0, 0.4                                 # tile size and the gap between tiles, mm
MINE = [((1, 0), "S__", 0), ((1, 1), "XJ", 0), ((0, 1), "E_G", 3), ((2, 1), "TJ", 0), ((3, 1), "E_DD", 1),
        ((1, 2), "S_C", 0), ((2, 2), "T_R", 3), ((3, 2), "E_bonanza", 1), ((1, 3), "E_S", 2)]
MX, MY, MROT = 655.0, 1515.0, 3.0                  # centre of the top-left grid square, and the mine's turn
rng = np.random.default_rng(3)
c, s = np.cos(np.radians(MROT)), np.sin(np.radians(MROT))
for (col, row), name, q in MINE:
    im = tile(name, T).rotate(-90 * q, expand=True)
    dx, dy = col * (T + GAP), row * (T + GAP)
    place(im, MX + dx * c - dy * s, MY + dx * s + dy * c, rot=MROT + rng.uniform(-1.0, 1.0), lift=0.8)

# a fan of event cards on the left: Mine Collapse, Duel, Train
CS = 1.45
for n, (cx, cy, r) in zip((19, 30, 17), ((95, 1628, -13), (162, 1606, -1), (228, 1630, 12))):
    im = card(n).resize((round(63.5 * CS * PX), round(88.9 * CS * PX)), Image.LANCZOS)
    place(im, cx, cy, rot=r, lift=1.4)

# meeples on the board: exploring the mine, and mining at 1$ and 2$
for name, u, v in (("meeple-red", 0.10, 0.31), ("meeple-blue", 0.555, 0.31), ("meeple-yellow", 0.63, 0.31)):
    place(render3d(name, MEEPLE_PPM, 1.7), *on_board(u, v), flat=False)

# the carts, bigger than life so they read from a distance: one in front of the cards, one under the mine
place(render3d("cart-a", CART_PPM, 2.3), 128, 1738, flat=False)
place(render3d("cart-b", CART_PPM, 2.4), 735, 1712, flat=False)

layer.save(OUT / "dakota-spread.png", dpi=(DPI, DPI))
print("dakota spread", layer.size)
