"""A 300 dpi PNG (10039 x 23622 px) of a banner PDF, and a PDF of that PNG at 850 x 2000 mm.

    python3 render300.py [name]      name defaults to verdant-outpost-banner-hex-85x200cm
"""
import os, subprocess, sys
from pathlib import Path
from PIL import Image
import img2pdf
Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "out"
NAME = sys.argv[1] if len(sys.argv) > 1 else "verdant-outpost-banner-hex-85x200cm"
DPI = 300
W, H = round(850 / 25.4 * DPI), round(2000 / 25.4 * DPI)
big = Image.new("RGB", (W, H))
for y in range(0, H, 4000):
    h = min(4000, H - y)
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-x", "0", "-y", str(y), "-W", str(W), "-H", str(h), "-singlefile", str(OUT / f"{NAME}.pdf"), str(OUT / "strip")], check=True)
    s = Image.open(OUT / "strip.png").convert("RGB"); big.paste(s, (0, y)); s.close(); os.remove(OUT / "strip.png")
png = OUT / f"{NAME}-300dpi.png"
big.save(png, dpi=(DPI, DPI), compress_level=6)
layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(850), img2pdf.mm_to_pt(2000)))
(OUT / f"{NAME}-300dpi.pdf").write_bytes(img2pdf.convert(str(png), layout_fun=layout))
print("done", W, H)
