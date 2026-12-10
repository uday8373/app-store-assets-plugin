#!/usr/bin/env python3
"""Preview a rendered set the way shoppers see it: search-result thumbnails on light and dark store
backgrounds, plus the whole set as a strip. Look at the output to judge legibility and flow.

    python preview.py OUT_DIR [--target ios-iphone-6.9] [--locale en-US] [--out preview.png]

Reads OUT_DIR/manifest.json (written by render.py). Requires Pillow.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THUMB_W = 230          # ~1/3 of an iPhone search-results row at 2x
STRIP_H = 520
PAD = 28


def rounded(im: Image.Image, radius: int) -> Image.Image:
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255)
    out = Image.new("RGBA", im.size)
    out.paste(im.convert("RGB"), mask=mask)
    return out


def font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir")
    ap.add_argument("--target")
    ap.add_argument("--locale")
    ap.add_argument("--out")
    a = ap.parse_args()

    out = Path(a.out_dir).resolve()
    mf = out / "manifest.json"
    if not mf.exists():
        sys.exit(f"ERROR: {mf} not found (run render.py first)")
    files = [f for f in json.loads(mf.read_text(encoding="utf-8"))["files"] if f.get("screen")]
    if not files:
        sys.exit("ERROR: no screenshots in manifest")
    targets = list(dict.fromkeys(f["target"] for f in files))
    target = a.target or next((t for t in targets if t.startswith("ios-iphone")), None) or targets[0]
    if target not in targets:
        sys.exit(f"ERROR: no screenshots for target '{target}'. Available: {', '.join(targets)}")
    locales = list(dict.fromkeys(f["locale"] for f in files if f["target"] == target))
    locale = a.locale or locales[0]
    shots = [out / f["file"] for f in files if f["target"] == target and f["locale"] == locale]
    if not shots:
        sys.exit(f"ERROR: nothing for {target} [{locale}]. Targets: {targets}")

    ims = [Image.open(p) for p in shots]
    landscape = ims[0].width > ims[0].height
    n_thumb = 1 if landscape else 3
    tw = THUMB_W * (3 if landscape else 1)
    thumbs = [rounded(im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS), 18) for im in ims[:n_thumb]]
    th = thumbs[0].height
    strip = [rounded(im.resize((round(im.width * STRIP_H / im.height), STRIP_H), Image.LANCZOS), 22) for im in ims]

    row_w = n_thumb * tw + (n_thumb - 1) * 14
    W = max(2 * row_w + 3 * PAD, sum(s.width for s in strip) + (len(strip) + 1) * 16)
    H = PAD + 40 + th + PAD + 40 + STRIP_H + PAD
    sheet = Image.new("RGB", (W, H), (226, 228, 233))
    d = ImageDraw.Draw(sheet)
    f = font(22)

    for col, (bg, fg, label) in enumerate((((255, 255, 255), (20, 20, 20), "Search result: light"),
                                          ((0, 0, 0), (235, 235, 235), "Search result: dark"))):
        x0 = PAD + col * (row_w + PAD)
        d.rounded_rectangle((x0 - 10, PAD - 6, x0 + row_w + 10, PAD + 40 + th + 10), 16, fill=bg)
        d.text((x0, PAD), label, fill=fg, font=f)
        for i, t in enumerate(thumbs):
            sheet.paste(t, (x0 + i * (tw + 14), PAD + 36), t)

    y = PAD + 40 + th + PAD
    d.text((PAD, y), f"Full set: {target} [{locale}], {len(ims)} screenshot(s)", fill=(30, 30, 30), font=f)
    x = 16
    for s in strip:
        sheet.paste(s, (x, y + 36), s)
        x += s.width + 16

    dest = Path(a.out) if a.out else out / f"preview_{target}_{locale}.png"
    sheet.save(dest)
    print(dest)


if __name__ == "__main__":
    main()
