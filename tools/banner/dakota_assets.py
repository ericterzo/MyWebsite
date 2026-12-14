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
TOP, HEIGHT = 1400.0, 380.0                       # the layer's place on the banner, mm
W, H = round(850 * PX), round(HEIGHT * PX)
DY = -12.0                                        # moves the whole spread up (-) or down (+), mm
# The pieces below are laid out at one size, then the whole spread is enlarged by S about the
# footer (AY) and the middle of the banner: sideways only by SX, so it stays inside the edges.
S, SX, AY = 1.15, 1.08, 1772.0
LIFT = 22.0                                       # then all of it up, clear of the footer (at 1770), mm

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

ROCK_SHADE = 0.62                                  # the rock and the tunnel's rim, darker than in the files

def darker(pal):
    """The tile colours with the grey rock and rim darkened; gems, silver and the tunnel unchanged."""
    out = pal.copy()
    grey = (pal.max(1) - pal.min(1) < 20) & (pal.mean(1) > 80) & (pal.mean(1) < 215)
    out[grey] *= ROCK_SHADE
    return out

def openings(name, quarter_turns):
    """Which sides (N E S W) the tile's tunnel reaches, read from its pixels, after turning it."""
    src = next(p for p in TILE_FILES if p.stem == name or p.stem.startswith(name + " "))
    dark = np.asarray(Image.open(src).convert("L"), np.float32) < 80
    h, w = dark.shape
    edge = {"N": dark[2, w // 2 - 30:w // 2 + 30], "E": dark[h // 2 - 30:h // 2 + 30, w - 3],
            "S": dark[h - 3, w // 2 - 30:w // 2 + 30], "W": dark[h // 2 - 30:h // 2 + 30, 2]}
    sides = "NESW"
    return {sides[(sides.index(k) + quarter_turns) % 4] for k, v in edge.items() if v.mean() > 0.3}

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
    rgb = darker(PALETTE)[out].astype("uint8")
    im = Image.fromarray(rgb).resize((n // 2, n // 2), Image.LANCZOS)
    return rounded(im, round(0.5 * PX))


def token(sheet, box):
    """A building token cut out of its Game Crafter punch-out sheet (GAME CRAFTER PRINTS/): the
    region `box` (px), with the sheet's flat orange background flooded away from the corners."""
    from PIL import ImageDraw as D
    im = Image.open(SRC / "GAME CRAFTER PRINTS" / sheet).convert("RGB").crop(box)
    key = Image.new("RGB", im.size)
    key.paste(im)
    for c in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
        D.floodfill(key, c, (255, 0, 255), thresh=40)
    a = np.all(np.asarray(key) == (255, 0, 255), -1)
    m = Image.fromarray(((~a) * 255).astype("uint8")).filter(ImageFilter.MinFilter(3))
    D.floodfill(m, (m.width // 2, m.height // 2), 128)          # only the token in the middle,
    m = m.point(lambda v: 255 if v == 128 else 0)                 # not bits of its neighbours
    out = im.convert("RGBA")
    out.putalpha(m)
    return out.crop(out.getchannel("A").getbbox())

def render3d(name, px_per_mm_render, scale):
    """A cart or meeple from dakota3d.mjs, cropped, at `scale` times life size."""
    im = Image.open(OUT / "dakota" / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox())
    f = PX * scale / px_per_mm_render
    return im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)

CART_PPM = 2400 / (2 * 420 * np.tan(np.radians(6)))       # the renders' pixels per mm (camera in dakota3d.mjs)
MEEPLE_PPM = 2400 / (2 * 230 * np.tan(np.radians(6)))


def box_image(match):
    """An image from the box artwork (BOX/Dakotabox_2.pdf), with its transparency."""
    import io, pymupdf
    d = pymupdf.open(SRC / "BOX" / "Dakotabox_2.pdf")
    for x, smask, w, h, *_ in d.get_page_images(0, full=True):
        if match(w, h):
            pm = pymupdf.Pixmap(d, x)
            if pm.n - pm.alpha > 3:
                pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
            if smask:
                pm = pymupdf.Pixmap(pm, pymupdf.Pixmap(d, smask))
            return Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGBA")
    raise SystemExit("box image not found")

def paper():
    """The box's spattered watercolour paper behind the Dakota panel, out/dakota-paper.png: turned on
    its side to run across the banner, fading in from the sky at the top. Kept at its own
    resolution (about 130 dpi across 850 mm); it is soft enough not to need more."""
    im = box_image(lambda w, h: h > 4000 and 0.45 < w / h < 0.52).rotate(90, expand=True).convert("RGB")
    im = Image.fromarray((255 - (255 - np.asarray(im, np.float32)) * 0.55).astype("uint8"))   # paler, so the pieces stand out
    a = np.ones((im.height, im.width), np.float32)
    f = int(im.height * 0.28)
    a[:f] = np.linspace(0, 1, f)[:, None] ** 1.6
    im.putalpha(Image.fromarray((a * 255).astype("uint8")))
    im.save(OUT / "dakota-paper.png")
    return im.size

# ---------------------------------------------------------------- the table
print('paper', paper())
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
    if S != 1:
        im = im.resize((round(im.width * S), round(im.height * S)), Image.LANCZOS)
    cx, cy = 425 + (cx - 425) * SX, AY + (cy + DY - AY) * S - LIFT
    pad = round(12 * PX)
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    if rot:
        big = big.rotate(-rot, Image.BICUBIC, expand=True)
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

def perspective(im, top, squash):
    """Tilts a flat picture away from the viewer: the far (top) edge shrinks to `top` times the
    near edge and the whole is squashed to `squash` of its height, as a camera sees a table."""
    w, h = im.size
    H2 = round(h * squash)
    dst = [((1 - top) / 2 * w, 0), ((1 + top) / 2 * w, 0), (w, H2), (0, H2)]
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    A = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    coef = np.linalg.solve(np.array(A, float), np.array([c for uv in src for c in uv], float))
    return im.transform((w, H2), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)

# ---- the miner from the box, on the left, standing on the footer
miner = box_image(lambda w, h: 1500 < h < 2500 and 0.45 < w / h < 0.5)   # 851 x 1782 px
MH = 300 * S                                                              # his height, mm (131 dpi)
miner = miner.resize((round(MH * miner.width / miner.height * PX), round(MH * PX)), Image.LANCZOS)
paste_clip(miner, round(8 * PX), round((1772 - LIFT - MH - TOP) * PX))

# ---- the player board in the middle, turned a little; the meeples stand on its spaces
BX, BY, BROT, BS = 478.0, 1612.0, -2.0, 1.05        # centre (mm), turn, size against life size
bw, bh = 297 * BS, 210 * BS
place(board().resize((round(bw * PX), round(bh * PX)), Image.LANCZOS), BX, BY, rot=BROT, lift=2.5)

def on_board(u, v):
    """Banner mm of a point on the board, given as fractions of its width and height."""
    x, y = (u - 0.5) * bw, (v - 0.5) * bh
    c, s = np.cos(np.radians(BROT)), np.sin(np.radians(BROT))
    return BX + x * c - y * s, BY + x * s + y * c

# ---- building tokens on the board's town spaces: a Saloon in the middle of the bottom row, a
# School in the middle of the top-right row (sizes from the punch-out sheets at 300 dpi)
for sheet, box, u, v in (("CustomLargePunchout_Houses_front.png", (690, 2540, 1230, 3080), 0.425, 0.895),
                         ("CustomMediumPunchout_Schools_front.png", (280, 590, 830, 1260), 0.580, 0.635)):
    im = token(sheet, box)
    im = im.resize((round(im.width * BS), round(im.height * BS)), Image.LANCZOS)   # same scale as the board
    place(im, *on_board(u, v), rot=BROT + (1.5 if u < 0.5 else -2.0), lift=1.6)

# ---- the mine on the right, seen at an angle like the carts: it starts at the nearest tile and
# forks as it runs away from the viewer. (column, row) with row 4 nearest; tile file; quarter turns.
T, GAP = 56.0, 0.3                                 # tile size and the gap between tiles, mm
MINE = [((1, 4), "S__", 0),                        # the way in, open towards the viewer
        ((1, 3), "TJ", 2), ((2, 3), "T_R", 2),     # first fork: a branch to the right, past a ruby
        ((2, 2), "S_S", 0), ((2, 1), "E_DD", 0),   #   ... up past silver to two diamonds
        ((1, 2), "S_C", 0), ((1, 1), "TJ", 0),     # the main shaft past coal to a second fork
        ((0, 1), "E_G", 3), ((1, 0), "E_bonanza", 0)]   # gold to the left, the bonanza at the far end
ENTRANCE = ((1, 4), "S")                           # the one tunnel end left open: where the miners come in

def check_mine():
    """Every tunnel end must meet the next tile's tunnel, except the entrance, and every tile must
    be reachable from the entrance; stops the build otherwise."""
    step = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    opp = {"N": "S", "S": "N", "E": "W", "W": "E"}
    open_ = {cell: openings(n, q) for cell, n, q in MINE}
    for (c, r), sides in open_.items():
        for d in sides:
            if ((c, r), d) == ENTRANCE:
                continue
            nb = (c + step[d][0], r + step[d][1])
            if nb not in open_ or opp[d] not in open_[nb]:
                raise SystemExit(f"mine: the tunnel at {(c, r)} going {d} leads nowhere")
        for d in "NESW":
            nb = (c + step[d][0], r + step[d][1])
            if nb in open_ and opp[d] in open_[nb] and d not in sides:
                raise SystemExit(f"mine: the tunnel at {nb} runs into rock at {(c, r)}")
    seen, todo = set(), [ENTRANCE[0]]
    while todo:
        c, r = todo.pop()
        if (c, r) in seen:
            continue
        seen.add((c, r))
        todo += [(c + step[d][0], r + step[d][1]) for d in open_[(c, r)] if ((c, r), d) != ENTRANCE]
    if seen != set(open_):
        raise SystemExit(f"mine: not connected to the entrance: {set(open_) - seen}")

check_mine()
cols, rows = 3, 5
pitch = (T + GAP) * PX
flat = Image.new("RGBA", (round(cols * pitch + 4 * PX), round(rows * pitch + 4 * PX)), (0, 0, 0, 0))
rng = np.random.default_rng(3)
for (col, row), name, q in MINE:
    im = tile(name, T).rotate(-90 * q, expand=True).rotate(rng.uniform(-0.8, 0.8), Image.BICUBIC, expand=True)
    x = round(2 * PX + col * pitch + (pitch - im.width) / 2)
    y = round(2 * PX + row * pitch + (pitch - im.height) / 2)
    sh, (dx, dy) = shadow(im, (0.5, 0.8), 1.0, 0.3)
    flat.alpha_composite(sh, (x + dx, y + dy)); flat.alpha_composite(im, (x, y))
mine = perspective(flat, 0.7, 0.56)
place(mine, 717, 1615, rot=1.5, flat=False)

# ---- a fan of event cards next to the miner: Mine Collapse, Duel, Train
CS = 1.4
for n, (cx, cy, r) in zip((19, 30, 17), ((168, 1625, -13), (232, 1604, -1), (294, 1628, 12))):
    im = card(n).resize((round(63.5 * CS * PX), round(88.9 * CS * PX)), Image.LANCZOS)
    place(im, cx, cy, rot=r, lift=1.4)

# ---- meeples on the board: exploring the mine, and mining at 1$ and 2$
for name, u, v in (("meeple-red", 0.10, 0.31), ("meeple-blue", 0.555, 0.31), ("meeple-yellow", 0.63, 0.31)):
    place(render3d(name, MEEPLE_PPM, 1.7), *on_board(u, v), flat=False)

# ---- the carts, bigger than life so they read from a distance: three miners each
place(render3d("cart-a", CART_PPM, 2.3), 250, 1735, flat=False)
place(render3d("cart-b", CART_PPM, 2.3), 655, 1730, flat=False)

layer.save(OUT / "dakota-spread.png", dpi=(DPI, DPI))
print("dakota spread", layer.size)
