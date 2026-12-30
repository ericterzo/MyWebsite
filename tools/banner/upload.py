"""A copy of the 300 dpi banner small enough for a printer's upload form (64 MB at most):
the same pixels as a high-quality JPEG, alone and inside an 850 x 2000 mm PDF.
Run after render300.py.

    python3 upload.py [name] [--bleed]      --bleed: 926.2 x 2076.2 mm, the finished 850 x 2000 mm marked as the trim box"""
import io, sys
from pathlib import Path

import img2pdf
import pymupdf
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "out"
args = [a for a in sys.argv[1:] if a != "--bleed"]
B = 38.1 if "--bleed" in sys.argv else 0.0
NAME = args[0] if args else "verdant-outpost-banner-hex-85x200cm"
LIMIT = 60_000_000                                 # bytes; a margin under 64 MB

src = Image.open(OUT / f"{NAME}-300dpi.png")
icc = src.info.get("icc_profile")
im = src.convert("RGB")
for q in (97, 95, 93, 91, 88, 85):                 # the best quality that fits; full colour detail (4:4:4)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, subsampling=0, dpi=(300, 300), optimize=True, icc_profile=icc)
    print("quality", q, round(buf.tell() / 1e6, 1), "MB")
    if buf.tell() <= LIMIT:
        break
else:
    raise SystemExit("still too big")
(OUT / f"{NAME}-upload.jpg").write_bytes(buf.getvalue())
mm = img2pdf.mm_to_pt
page = (mm(850 + 2 * B), mm(2000 + 2 * B))
pdf = img2pdf.convert(buf.getvalue(), layout_fun=img2pdf.get_layout_fun(page))
if B:
    d = pymupdf.open(stream=pdf)
    d[0].set_trimbox(pymupdf.Rect(mm(B), mm(B), mm(B + 850), mm(B + 2000)))
    pdf = d.tobytes()
(OUT / f"{NAME}-upload.pdf").write_bytes(pdf)
