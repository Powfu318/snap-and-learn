"""Simulate a parent's phone photo of a worksheet page.

  photo: realistic - slight perspective tilt and rotation, uneven lighting with a shadow,
         warm paper tint, mild blur, phone-camera JPEG compression, some background around the page
  hard:  the same, stronger - bigger tilt, darker shadow, more blur, lower resolution

Usage: python src/photo_variants.py [--set engageny]
Writes pages/photo/<same path>.png and pages/hard/<same path>.png
"""
import argparse
import io
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent

LEVELS = {
    "photo": dict(tilt=0.04, rot=3, shadow=0.35, blur=1.0, scale=0.9, jpeg=55),
    "hard": dict(tilt=0.09, rot=7, shadow=0.6, blur=2.2, scale=0.6, jpeg=35),
}


def perspective_coeffs(src, dst):
    """Coefficients for PIL's PERSPECTIVE transform mapping dst quad -> src quad."""
    import numpy as np
    a = []
    for (x, y), (u, v) in zip(dst, src):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    b = [c for p in src for c in p]
    return list(np.linalg.solve(np.array(a, float), np.array(b, float)))


def photograph(img, p, rng):
    img = img.convert("RGB")
    w, h = img.size
    # place the page on a darker table background
    pad = int(0.08 * w)
    canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (96, 84, 72))
    canvas.paste(img, (pad, pad))
    W, H = canvas.size
    # perspective: move each corner inward by a random amount
    t = p["tilt"]
    jit = lambda s: rng.uniform(0, t) * s
    dst = [(jit(W), jit(H)), (W - jit(W), jit(H)), (W - jit(W), H - jit(H)), (jit(W), H - jit(H))]
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    canvas = canvas.transform((W, H), Image.PERSPECTIVE, perspective_coeffs(src, dst), Image.BICUBIC,
                              fillcolor=(80, 70, 60))
    canvas = canvas.rotate(rng.uniform(-p["rot"], p["rot"]), Image.BICUBIC, expand=False, fillcolor=(80, 70, 60))
    # uneven light: a diagonal shadow band plus a warm tint
    shade = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(shade)
    x0 = rng.uniform(0.3, 0.7) * W
    d.polygon([(x0, 0), (W, 0), (W, H), (x0 - 0.4 * W, H)], fill=int(255 * p["shadow"]))
    shade = shade.filter(ImageFilter.GaussianBlur(W * 0.08))
    dark = Image.new("RGB", (W, H), (20, 18, 15))
    canvas = Image.composite(dark, canvas, shade)
    tint = Image.new("RGB", (W, H), (255, 236, 205))
    canvas = Image.blend(canvas, tint, 0.12)
    canvas = canvas.filter(ImageFilter.GaussianBlur(p["blur"]))
    canvas = canvas.resize((int(W * p["scale"]), int(H * p["scale"])), Image.BILINEAR)
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=p["jpeg"])
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="engageny")
    a = ap.parse_args()
    pages = [p for p in json.loads((ROOT / "pages" / "pages.json").read_text()) if p.get("set") == a.set]
    for level, params in LEVELS.items():
        for page in pages:
            rng = random.Random(f"{page['id']}-{level}")
            out = ROOT / "pages" / level / page["file"]
            out.parent.mkdir(parents=True, exist_ok=True)
            photograph(Image.open(ROOT / "pages" / page["file"]), params, rng).save(out)
        print(level, len(pages), "pages")
