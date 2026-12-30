# Verdant Outpost roll-up banner (85 Ã— 200 cm)

Three versions of the banner, built from HTML into a print PDF and rasters. Not part of the website: `tools/` is never published.

| File | Version |
|---|---|
| `banner-hex.html` | **Current one.** A Tavola! tiles at the top and Dakota sky at the bottom meet behind an old-paper hexagon (70% size) with the Verdant Outpost logo, overgrown with ivy evenly round its six edges. The Dakota panel is a flat-lay of real game components (`dakota_assets.py`). Footer: website QR (left, "Website"), Instagram-style QR (right, gradient with the camera glyph, "Instagram"), verdantoutpost.com and the Instagram logo + @verdant.outpost. |
| `banner-circle.html` | Same, with an old-paper circle instead of the hexagon (older QR footer). |
| `banner.html` | The first layout: A Tavola! panel, Verdant Outpost middle, Dakota panel, separated by thin lines. |

## Building

Needs the `italian-cards` repo checked out next to `MyWebsite` (the A Tavola! cards, tiles, label and fonts come from it), Python 3, Node with Playwright and three (`npm i playwright three` here or in a folder above), and poppler (`pdftoppm`). The Dakota panel reads Eric's Dakota folder, `G:\My Drive\Boardgame Design\MINE TOWNS` (set `MINE_TOWNS` for another copy); nothing in that folder is changed.

```bash
pip install pillow numpy potracer segno img2pdf
npx playwright install chromium
python3 tools/banner/make_assets.py          # images into tools/banner/out/ (cards re-rendered from italian-cards)
python3 tools/banner/hex_assets.py           # the hexagon's paper and ivy
node tools/banner/dakota3d.mjs               # mine carts and meeples, rendered from Eric's 3D cart model
python3 tools/banner/dakota_assets.py        # the Dakota component spread, out/dakota-spread.png
node tools/banner/preview.cjs                # quick previews: out/preview/banner.png and dakota.png
node tools/banner/pdf.cjs banner-hex.html verdant-outpost-banner-hex-85x200cm.pdf    # vector print PDF in out/
python3 tools/banner/render300.py            # 300 dpi PNG + PDF of the hexagon version
python3 tools/banner/upload.py               # the same as a JPEG + PDF under 64 MB, for a printer's upload form
python3 tools/banner/big.py verdant-outpost-banner-hex-85x200cm                      # 600 dpi JPEG + TIFF
```

With 1.5 in (38.1 mm) of bleed on every side, 926.2 x 2076.2 mm, for a printer that wants it. Only the
backgrounds grow; `out/preview/bleed.png` shows the finished size in red:

```
python3 tools/banner/bleed_assets.py
node tools/banner/pdf.cjs banner-hex.html verdant-outpost-banner-hex-85x200cm-bleed.pdf --bleed
python3 tools/banner/render300.py verdant-outpost-banner-hex-85x200cm-bleed --bleed
python3 tools/banner/upload.py verdant-outpost-banner-hex-85x200cm-bleed --bleed
```

Everything is in millimetres on an 850 × 2000 mm page. `out/` is not committed.

On Windows: italian-cards' build imports Playwright from `/opt/node-tools/node_modules` and builds paths from `URL.pathname`. Link `C:\opt\node-tools\node_modules` to a `node_modules` that has Playwright, and use `fileURLToPath` in `build/cards.mjs`, `build/box/render.mjs` (and `hat.as_posix()` in `build/box/art.py`).

## The Dakota panel

`dakota_assets.py` lays real components out like a photographed table, at about 1.15 times life size (the carts and meeples larger, so they read from a distance), with soft shadows from the top left:

| Piece | Source in the Dakota folder | At print size |
|---|---|---|
| Event cards (Mine Collapse, Duel, Train) | `DECK DESIGN/Deck EXP/Export_19, 30, 17.png` (bleed trimmed) | about 210 dpi |
| Player board | `Boards/new_player board.png` | about 260 dpi |
| Saloon and School tokens on the board | cut out of `GAME CRAFTER PRINTS/CustomLargePunchout_Houses_front.png` and `CustomMediumPunchout_Schools_front.png` | about 290 dpi |
| Mine tiles | `MineTiles/*.png` (300 px), redrawn sharp at 300 dpi from their flat colours, laid out in play (every tunnel leads back to the entrance at the nearest tile; `check_mine()` stops the build otherwise), rock darkened, tilted away from the viewer | 300 dpi |
| Mine carts, meeples | `Prints/minecart 3p.obj` and `Symbols/meeple.svg`, rendered in 3D by `dakota3d.mjs`; the meeples are 10 mm thick, so three stand in a row in a cart | 300 dpi or more |
| Miner silhouette (left) | the 851 × 1782 px miner in `BOX/Dakotabox_2.pdf`, 345 mm tall | 131 dpi |
| Watercolour paper behind the panel | the spattered paper in `BOX/Dakotabox_2.pdf`, turned on its side, paler, fading in under the sky (`out/dakota-paper.png`) | about 130 dpi (soft texture) |

Positions, sizes and which cards and tiles are used are at the bottom of `dakota_assets.py`; the meeples in the carts are at the top of `dakota3d.mjs`.

