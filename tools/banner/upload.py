"""A copy of the 300 dpi banner small enough for a printer's upload form (64 MB at most):
the same pixels as a high-quality JPEG, alone and inside an 850 x 2000 mm PDF.
Run after render300.py."""
import io
from pathlib import Path

import img2pdf
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "out"
NAME = "verdant-outpost-banner-hex-85x200cm"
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
page = (img2pdf.mm_to_pt(850), img2pdf.mm_to_pt(2000))
(OUT / f"{NAME}-upload.pdf").write_bytes(
    img2pdf.convert(buf.getvalue(), layout_fun=img2pdf.get_layout_fun(page)))
