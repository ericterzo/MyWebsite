# Verdant Outpost roll-up banner (85 × 200 cm)

Three versions of the banner, built from HTML into a print PDF and rasters. Not part of the website: `tools/` is never published.

| File | Version |
|---|---|
| `banner-hex.html` | **Current one.** A Tavola! tiles at the top and Dakota sky at the bottom meet behind an old-paper hexagon (70% size) with the Verdant Outpost logo, overgrown with ivy evenly round its six edges. Footer: website QR (left, "Website"), Instagram-style QR (right, gradient with the camera glyph, "Instagram"), verdantoutpost.com and the Instagram logo + @verdant.outpost. |
| `banner-circle.html` | Same, with an old-paper circle instead of the hexagon (older QR footer). |
| `banner.html` | The first layout: A Tavola! panel, Verdant Outpost middle, Dakota panel, separated by thin lines. |

## Building

Needs the `italian-cards` repo checked out next to `MyWebsite` (the A Tavola! cards, tiles, label and fonts come from it), Python 3 with Pillow and numpy, Node with Playwright, and poppler (`pdftoppm`).

```bash
pip install potracer segno img2pdf
python3 tools/banner/make_assets.py          # images into tools/banner/out/ (cards re-rendered from italian-cards)
python3 tools/banner/hex_assets.py           # the hexagon's paper and ivy
node tools/banner/pdf.cjs banner-hex.html verdant-outpost-banner-hex-85x200cm.pdf    # vector print PDF in out/
python3 tools/banner/render300.py            # 300 dpi PNG + PDF of the hexagon version
python3 tools/banner/big.py verdant-outpost-banner-hex-85x200cm                      # 600 dpi JPEG + TIFF
```

Everything is in millimetres on an 850 × 2000 mm page. `out/` is not committed.

## Next task: a new Dakota 1877 panel (bottom of `banner-hex.html`)

Eric doesn't want the single AI painting (`out/town.png`, from the old website upload) as the Dakota panel any more. Replace it with a composition of real game components from his Dakota folder (the game's old name was **Mine Towns**): `G:\My Drive\Boardgame Design\MINE TOWNS` on his computer.

- Look through the folder first, especially his **pitch decks**, and take the style and layout ideas from them.
- Build a flat-lay style assembly of components: cards (fanned), mine carts, an arrangement of mine tiles, player boards, meeples, with soft shadows so it reads like a component spread, not AI art.
- Keep the **DAKOTA 1877** title (Rye, brown) and the line "Gather workers, mine the mountain and build the best town in the West" above it, the Dakota sky background meeting A Tavola! behind the hexagon, and the green footer with both QR codes below it unchanged.
- The panel runs from just below the hexagon (about 1290 mm) to the footer at 1770 mm; the title sits at about 1345 mm.
- Use the highest-resolution source files available: the banner prints at 85 × 200 cm, so art should be at least 150–300 dpi at its printed size.
- Copy the assets used into `tools/banner/` (or have `make_assets.py` read them from the folder) so the build can be repeated, show Eric a preview before rendering print files, then render the 300 dpi PNG + PDF.

Work on the `preview` branch of MyWebsite and push there.
