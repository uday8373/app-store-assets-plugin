#!/usr/bin/env python3
"""Render the app's own screens in every style preset and lay them out side by side, so the user can choose.

Usage:
  python gallery.py assets.json [--out store-gallery] [--target ios-iphone-6.9] [--locale en-US]
                    [--presets aurora,daylight] [--screens 3] [--jobs 3]
  python gallery.py --list

Writes OUT/<preset>/ (full-size renders) and OUT/gallery_<target>_<locale>.png (one row per preset).
Each preset keeps only the brand keys of the config theme (brand, fonts, iconBackground), so it is shown
as designed but in the app's colours. Pick one, then set "preset": "<name>" in assets.json.
Requires Pillow plus what render.py needs (Playwright or Chrome).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRESETS = HERE.parent / "templates" / "presets"
FONT_PATHS = ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/Library/Fonts/Arial.ttf", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def presets() -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(PRESETS.glob("*.json"))}


def font(size: int):
    from PIL import ImageFont
    for p in FONT_PATHS:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrap(draw, text: str, fnt, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?")
    ap.add_argument("--out", default="store-gallery")
    ap.add_argument("--target", help="target id to preview (default: first iPhone target, else first target)")
    ap.add_argument("--locale", help="locale (default: config defaultLocale)")
    ap.add_argument("--presets", help="comma-separated preset names (default: all)")
    ap.add_argument("--screens", type=int, default=3, help="screens per preset in the sheet (default 3)")
    ap.add_argument("--jobs", type=int, default=3, help="presets rendered in parallel")
    ap.add_argument("--list", action="store_true", help="list presets and exit")
    args = ap.parse_args()

    all_p = presets()
    if args.list or not args.config:
        for name, p in all_p.items():
            print(f"  {name:12} {p.get('description', '')}")
        if not args.config:
            print("\nUsage: gallery.py assets.json [--target ...]")
        return

    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit("ERROR: Pillow is required (pip install pillow)")

    cfg_path = Path(args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    targets = [t for t in cfg.get("targets", []) if t.startswith(("ios-", "play-")) and t not in ("play-feature-graphic", "play-tv-banner")]
    target = args.target or next((t for t in targets if t.startswith("ios-iphone")), targets[0] if targets else "ios-iphone-6.9")
    locale = args.locale or cfg.get("defaultLocale") or next(iter(cfg.get("locales", {})), "en-US")
    names = args.presets.split(",") if args.presets else list(all_p)
    unknown = [n for n in names if n not in all_p]
    if unknown:
        sys.exit(f"ERROR: unknown preset(s) {', '.join(unknown)}. Available: {', '.join(all_p)}")
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    def run(name: str) -> tuple[str, list[Path], str]:
        dest = out / name
        cmd = [sys.executable, str(HERE / "render.py"), str(cfg_path), "--out", str(dest),
               "--only", target, "--locales", locale, "--preset", name]
        r = subprocess.run(cmd, capture_output=True, text=True)
        mf = dest / "manifest.json"
        if r.returncode not in (0, 1) or not mf.exists():
            lines = (r.stderr or r.stdout).strip().splitlines()
            return name, [], lines[-1] if lines else f"exit {r.returncode}"
        files = [dest / f["file"] for f in json.loads(mf.read_text())["files"]
                 if f["target"] == target and f["locale"] == locale]
        return name, sorted(files)[: args.screens], ""

    print(f"Rendering {len(names)} preset(s) for {target} [{locale}] ...")
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        results = list(ex.map(run, names))

    # ---- Contact sheet: one row per preset (label column + thumbnails).
    TH = 640                                     # thumbnail height
    rows = [(n, fs) for n, fs, _ in results if fs]
    for n, fs, err in results:
        if not fs:
            print(f"  {n}: FAILED {err}")
    if not rows:
        sys.exit("ERROR: nothing rendered")
    sizes = [Image.open(rows[0][1][0]).size]
    tw = int(TH * sizes[0][0] / sizes[0][1])
    LABEL, GAP, PAD = 420, 24, 40
    n_cols = max(len(fs) for _, fs in rows)
    W = PAD * 2 + LABEL + n_cols * (tw + GAP) - GAP
    H = PAD * 2 + len(rows) * (TH + PAD) - PAD
    sheet = Image.new("RGB", (W, H), (244, 244, 246))
    dr = ImageDraw.Draw(sheet)
    f_name, f_desc = font(44), font(24)
    for r, (name, files) in enumerate(rows):
        y = PAD + r * (TH + PAD)
        dr.text((PAD, y + 8), name, fill=(17, 17, 20), font=f_name)
        dy = y + 76
        for line in wrap(dr, all_p[name].get("description", ""), f_desc, LABEL - 40)[:9]:
            dr.text((PAD, dy), line, fill=(90, 90, 100), font=f_desc)
            dy += 34
        dr.text((PAD, y + TH - 40), f'"preset": "{name}"', fill=(120, 120, 130), font=f_desc)
        for c, f in enumerate(files):
            im = Image.open(f).convert("RGB").resize((tw, TH), Image.LANCZOS)
            x = PAD + LABEL + c * (tw + GAP)
            mask = Image.new("L", (tw, TH), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, TH - 1), radius=22, fill=255)
            sheet.paste(im, (x, y), mask)
    dest = out / f"gallery_{target}_{locale}.png"
    sheet.save(dest)
    print(f"\nGallery: {dest}")
    print("Full-size renders per preset are in", out)
    print('Choose one, then set "preset": "<name>" in the config (theme.brand sets the colour).')


if __name__ == "__main__":
    main()
