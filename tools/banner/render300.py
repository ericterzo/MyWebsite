"""A 300 dpi PNG (10039 x 23622 px) of a banner PDF, and a PDF of that PNG at 850 x 2000 mm.

    python3 render300.py [name] [--bleed]      name defaults to verdant-outpost-banner-hex-85x200cm

--bleed: the PDF from pdf.cjs --bleed, 926.2 x 2076.2 mm (10939 x 24522 px).
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import img2pdf
Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "out"
args = [a for a in sys.argv[1:] if a != "--bleed"]
B = 38.1 if "--bleed" in sys.argv else 0.0
NAME = args[0] if args else "verdant-outpost-banner-hex-85x200cm"
DPI = 300
MM = (850 + 2 * B, 2000 + 2 * B)
W, H = round(MM[0] / 25.4 * DPI), round(MM[1] / 25.4 * DPI)
big = Image.new("RGB", (W, H))

def strip(y):
    h, out = min(4000, H - y), OUT / f"strip-{y}"
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-x", "0", "-y", str(y), "-W", str(W), "-H", str(h), "-singlefile", str(OUT / f"{NAME}.pdf"), str(out)], check=True)
    return y, out.with_suffix(".png")

with ThreadPoolExecutor(3) as pool:                # three strips at a time
    for y, f in pool.map(strip, range(0, H, 4000)):
        with Image.open(f) as s:
            big.paste(s.convert("RGB"), (0, y))
        f.unlink()
png = OUT / f"{NAME}-300dpi.png"
big.save(png, dpi=(DPI, DPI), compress_level=6)
layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(MM[0]), img2pdf.mm_to_pt(MM[1])))
(OUT / f"{NAME}-300dpi.pdf").write_bytes(img2pdf.convert(str(png), layout_fun=layout))
print("done", W, H)
