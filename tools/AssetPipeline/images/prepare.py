"""Crop and compress generated art to WebP. Usage: python prepare.py <out dir> name=path[@WxH] ..."""
import pathlib
import sys

from PIL import Image, ImageOps

out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for arg in sys.argv[2:]:
    name, src = arg.split("=", 1)
    src, _, size = src.partition("@")
    size, _, top = size.partition("^")  # WxH^y picks the vertical crop centre (0 top, 1 bottom)
    im = Image.open(src).convert("RGB")
    if size:
        w, h = map(int, size.split("x"))
        im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, float(top or 0.35)))
    dst = out / f"{name}.webp"
    im.save(dst, "WEBP", quality=82, method=5)
    print(dst.name, im.size, dst.stat().st_size // 1024, "KB")
