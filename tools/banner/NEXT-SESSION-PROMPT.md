You're picking up work on a printed roll-up banner for my board game company, Verdant Outpost Games. A cloud session built it and pushed everything to GitHub; you're running on my computer so you can use my local files.

## Setup

1. Clone https://github.com/ericterzo/MyWebsite and https://github.com/ericterzo/italian-cards into the same parent folder, side by side.
2. In MyWebsite, check out the `preview` branch. All banner work is in `tools/banner/`. Read `tools/banner/README.md` first: it has the build steps.
3. Install what the build needs if it's missing: Python 3 with `pillow numpy potracer segno img2pdf`, Node with Playwright (and its Chromium), and poppler (`pdftoppm`).
4. Rebuild the current banner exactly as it is (`make_assets.py`, `hex_assets.py`, then `node pdf.cjs banner-hex.html verdant-outpost-banner-hex-85x200cm.pdf`) and look at a low-res render of it, so you know the starting point before changing anything.

Commit and push your work to the `preview` branch of MyWebsite as you go. Never push to the default branch. `tools/` isn't published on the website.

## The banner as it is now (keep all of this)

The current version is `tools/banner/banner-hex.html`. Everything below is something I've asked for and approved; don't change it unless I say so.

- **Size:** 85 cm wide × 200 cm tall (850 × 2000 mm), portrait roll-up banner.
- **Three areas, top to bottom**, kept separate and not mixed together:
  - **Top: A Tavola!** On the blue-and-gold tile pattern from the A Tavola! box, the "A Tavola! · Italian card games" label and a fan of five food cards (Carbonara, Parmigiano, Tajarin al tartufo, Prosciutto, Pizza).
    - The cards must always be the **latest card designs** from the italian-cards repo, re-rendered with its own build (`make_assets.py` does this). Pull italian-cards first.
  - **Middle: the Verdant Outpost logo**:
    - the watchtower with the gold meeple;
    - VERDANT OUTPOST in Bevan;
    - GAMES in spaced gold letters underneath.
    - This sits on an **old-paper hexagon**: flat-topped, burnt and darker towards the edges, with a dark green and gold rim. It's at **70% of its original size**, with the whole group scaled about its centre.
    - The hexagon is **overgrown with climbing ivy**, spread **evenly round all six edges** (one stem per edge), not bunched at the sides and bottom; I said that looked like a beard.
    - Most leaves point outwards so the name stays clear.
    - **No flying saucers or other decorations** around the logo; I asked for those to be removed.
  - **Bottom: Dakota 1877**, with the title DAKOTA 1877 in Rye (brown) and the line "Gather workers, mine the mountain and build the best town in the West".
- **Backgrounds meet behind the hexagon:** the A Tavola! tiles run down from the top and the Dakota sky runs up from the bottom. They meet behind the hexagon along a **thin** navy/gold/brown line. I asked for the separating lines to be thin and light, not heavy bands.
- **Footer** (dark green strip at the very bottom):
  - **Left QR code** goes to https://www.verdantoutpost.com/: dark green on a white tile, with "**Website**" underneath.
  - **Right QR code** goes to https://www.instagram.com/verdant.outpost/ and is styled like Instagram's own:
    - squares in a pink-to-purple gradient;
    - the Instagram camera logo on a white tile in the middle (high error correction so it still scans);
    - a magenta rim, and "**Instagram**" underneath.
  - In the middle, **verdantoutpost.com** and, under it, a **small Instagram logo next to @verdant.outpost**.
  - Both QR codes must scan. Check them by decoding the rendered output (for example with OpenCV's QRCodeDetector) after any change.

## The job: replace the Dakota artwork

I don't like that the Dakota panel uses one big AI painting (the watercolour western town, `out/town.png`). Replace it with a **composition of real Dakota 1877 game components**, so the panel gives an idea of the game without looking like AI art.

- **Source material:** my folder `G:\My Drive\Boardgame Design\MINE TOWNS`. Mine Towns is Dakota 1877's old name.
  - Look through it properly first, including my **pitch decks**, and take the style, colours and layout ideas from them.
  - Tell me what you found before you start composing.
- **What to show:** an attractive arrangement, like a photographed flat-lay of the game on a table, of:
  - **cards**, for example a few fanned;
  - **mine carts**;
  - **mine tiles** in an arrangement, as they'd be laid out in play;
  - **player boards**;
  - **meeples**.
  - Use soft, consistent shadows and slight rotations so the pieces look physical. Keep it tidy and readable from a few metres away, not cluttered.
- **Keep:** the DAKOTA 1877 title and the tagline line above the components, and the Dakota sky background meeting A Tavola! behind the hexagon. The green footer with both QR codes stays exactly as it is.
- **Space:** the Dakota area runs from just below the hexagon (about 1290 mm) to the footer, which starts at 1770 mm. The title is at about 1345 mm and the line at about 1440 mm, so the components have roughly 1480–1770 mm. You can move the title and line up a little if the composition needs more room.
- **Resolution:**
  - Use the highest-resolution files in the folder. Each piece should be at least 150 dpi, and ideally 300 dpi, at the size it prints on the banner.
  - If something is only available small, tell me rather than stretching it.
  - Prefer vector (SVG/PDF) where the folder has it.
- **Repeatable:** copy the assets you use into `tools/banner/` (or have the scripts read them from the folder) and add the steps to the build scripts and README, so the banner can be rebuilt later.

## Process

1. Show me a low-res preview of the whole banner, plus a close-up of the Dakota panel, before rendering any print files.
2. Expect a few rounds of changes; keep everything else on the banner unchanged between rounds.
3. When I approve, render the **300 dpi PNG and PDF** (`python3 tools/banner/render300.py`, which gives 10,039 × 23,622 px and an 850 × 2000 mm PDF). Also render the vector print PDF with `pdf.cjs`.
4. Commit and push the source to the `preview` branch and give me the paths of the finished files.

Keep any text you add on the banner short and plain. I don't want it to read as AI-written.
