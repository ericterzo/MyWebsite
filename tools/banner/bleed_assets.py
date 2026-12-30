"""The backgrounds of banner-hex.html with 1.5 in (38.1 mm) more on every side, for printers who want
bleed: the A Tavola! tiles drawn wider (they are centred, so every tile stays where it was) and the
Dakota paper mirrored outwards. Run after hex_assets.py and dakota_assets.py; pdf.cjs --bleed uses them."""
import os, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CARDS_REPO = Path(os.environ.get("CARDS_REPO", HERE.parents[2] / "italian-cards"))
B = 38.1

sys.path.insert(0, str(CARDS_REPO / "build/box"))
import art
art.textures()
w, h = 850 + 2 * B, 990 + 2 * B
(OUT / "tav-tiles-bleed.svg").write_text(art.svg_doc((0, 0, w, h), art.tiles(w, h, scale=13.0)))
subprocess.run(["node", str(CARDS_REPO / "build/box/render.mjs"), str(OUT / "tav-tiles-bleed.svg"),
                str(OUT / "tav-tiles-bleed.png"), "8"], cwd=CARDS_REPO, check=True)

p = np.asarray(Image.open(OUT / "dakota-paper.png"))
n = round(B * p.shape[1] / 850)
K = 16                                             # its outermost pixels are a darker scan edge: mirror from just inside
Image.fromarray(np.pad(p[:, K:-K], ((0, 0), (n + K, n + K), (0, 0)), mode="symmetric")).save(OUT / "dakota-paper-bleed.png")
print("bleed backgrounds in", OUT)
