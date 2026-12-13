"""Renders a banner PDF at 600 dpi (20079 x 47244 px) in strips: out/<name>-600dpi.tif and .jpg.

    python3 big.py [name]     name defaults to verdant-outpost-banner-85x200cm
"""
import os, subprocess, sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "out"
NAME = sys.argv[1] if len(sys.argv) > 1 else "verdant-outpost-banner-85x200cm"
PDF = OUT / f"{NAME}.pdf"
W, H = round(850 / 25.4 * 600), round(2000 / 25.4 * 600)
big = Image.new("RGB", (W, H))
for y in range(0, H, 4000):
    h = min(4000, H - y)
    subprocess.run(["pdftoppm", "-r", "600", "-png", "-x", "0", "-y", str(y), "-W", str(W), "-H", str(h), "-singlefile", str(PDF), str(OUT / "strip")], check=True)
    s = Image.open(OUT / "strip.png").convert("RGB"); big.paste(s, (0, y)); s.close(); os.remove(OUT / "strip.png")
    print("strip", y, flush=True)
big.save(OUT / f"{NAME}-600dpi.jpg", quality=95, subsampling=0, dpi=(600, 600))
big.save(OUT / f"{NAME}-600dpi.tif", compression="tiff_lzw", dpi=(600, 600))
print("done", flush=True)
