#!/usr/bin/env python3
"""Validate store assets against specs.json, and lint store copy for policy risks.

    python validate.py OUT_DIR [--config assets.json] [--strict]

With OUT_DIR/manifest.json (written by render.py), each file is checked against its target.
Without one, every image under OUT_DIR is matched to targets by pixel size (useful to audit
existing assets). Standard library only. Exit code 1 if any ERROR (or any WARN with --strict).
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SPECS = json.loads((SKILL_DIR / "specs.json").read_text(encoding="utf-8"))
TARGETS = SPECS["targets"]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warns: list[str] = []
        self.oks = 0

    def error(self, where: str, msg: str) -> None:
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warns.append(f"WARN  {where}: {msg}")


# --------------------------------------------------------------------------- image headers

def image_info(path: Path) -> dict:
    """Return {format, width, height, alpha, bit_depth} by reading the file header (PNG / JPEG)."""
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            bit_depth, color_type = head[24], head[25]
            alpha = color_type in (4, 6)
            f.seek(8)
            while True:  # tRNS chunk also means transparency
                hdr = f.read(8)
                if len(hdr) < 8:
                    break
                length, ctype = struct.unpack(">I4s", hdr)
                if ctype == b"tRNS":
                    alpha = True
                if ctype in (b"IDAT", b"IEND"):
                    break
                f.seek(length + 4, 1)
            return {"format": "png", "width": w, "height": h, "alpha": alpha,
                    "bit_depth": bit_depth, "color_type": color_type}
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
            while True:
                b = f.read(1)
                while b and b != b"\xff":
                    b = f.read(1)
                while b == b"\xff":
                    b = f.read(1)
                if not b:
                    break
                marker = b[0]
                if marker == 0xD8 or 0xD0 <= marker <= 0xD7 or marker == 0x01:
                    continue
                seg = f.read(2)
                if len(seg) < 2:
                    break
                seglen = struct.unpack(">H", seg)[0]
                if marker in sof:
                    precision = f.read(1)[0]
                    h, w = struct.unpack(">HH", f.read(4))
                    comps = f.read(1)[0]
                    return {"format": "jpg", "width": w, "height": h, "alpha": False,
                            "bit_depth": precision, "components": comps}
                f.seek(seglen - 2, 1)
    return {"format": "unknown"}


def ratio_ok(w: int, h: int, ratio: str) -> bool:
    a, b = (int(x) for x in ratio.split(":"))
    return abs(w * b - h * a) <= max(w, h) * 0.005  # allow ~0.5% rounding


# --------------------------------------------------------------------------- per-file checks

def check_file(path: Path, rel: str, tid: str, rep: Report) -> dict | None:
    info = image_info(path)
    if info["format"] == "unknown":
        rep.error(rel, "not a PNG or JPEG")
        return None
    w, h, size = info["width"], info["height"], path.stat().st_size
    n0 = len(rep.errors)

    if tid in ("ios-icon", "play-icon"):
        spec = SPECS["iconSpecs"]["ios" if tid == "ios-icon" else "play"]
        if [w, h] != spec["size"]:
            rep.error(rel, f"{w}x{h}, icon must be {spec['size'][0]}x{spec['size'][1]}")
        if info["format"] != "png":
            rep.error(rel, "icon must be PNG")
        if not spec["alpha"] and info["alpha"]:
            rep.error(rel, "App Store icon must not have an alpha channel/transparency")
        if spec.get("maxBytes") and size > spec["maxBytes"]:
            rep.error(rel, f"{size // 1024} KB > {spec['maxBytes'] // 1024} KB limit")
        if len(rep.errors) == n0:
            rep.oks += 1
        return info

    t = TARGETS[tid]
    if info["format"] not in t.get("formats", ["png", "jpg"]):
        rep.error(rel, f"format {info['format']} not accepted")
    if not t.get("alpha", False) and info["alpha"]:
        rep.error(rel, "has an alpha channel/transparency; stores require opaque RGB (flatten it)")
    if info["format"] == "png" and info.get("bit_depth", 8) > 8:
        rep.error(rel, f"{info['bit_depth']}-bit PNG; use 8 bits per channel (24-bit RGB)")
    if info["format"] == "jpg" and info.get("components") == 4:
        rep.error(rel, "CMYK JPEG; convert to sRGB")
    if t.get("maxBytes") and size > t["maxBytes"]:
        rep.error(rel, f"{size / 1048576:.1f} MB > {t['maxBytes'] / 1048576:.0f} MB limit")

    orient = t.get("orientations", "both")
    if orient == "portrait" and w > h and t["store"] == "ios":
        rep.error(rel, "landscape image for a portrait-only target")
    if orient == "landscape" and h > w:
        rep.error(rel, "portrait image for a landscape-only target")

    if "accepted" in t:
        sizes = {tuple(s) for s in t["accepted"]}
        if orient == "both":
            sizes |= {(b, a) for a, b in sizes}
        if (w, h) not in sizes:
            nice = ", ".join(f"{a}x{b}" for a, b in sorted(sizes))
            rep.error(rel, f"{w}x{h} is not an accepted size for {t['label']} ({nice})")
    rules = t.get("rules")
    if rules:
        short, long_ = min(w, h), max(w, h)
        if short < rules["minSide"]:
            rep.error(rel, f"short side {short}px < {rules['minSide']}px minimum")
        if long_ > rules["maxSide"]:
            rep.error(rel, f"long side {long_}px > {rules['maxSide']}px maximum")
        if long_ > short * rules["maxRatio"] + 0.5:
            rep.error(rel, f"aspect {long_}/{short}={long_ / short:.2f} exceeds {rules['maxRatio']}:1 "
                           f"(e.g. 1080x2400 phone captures must be composited onto 9:16)")
        if rules.get("ratios") and not any(ratio_ok(w, h, r) for r in rules["ratios"]):
            rep.error(rel, f"{w}x{h} must be {' or '.join(rules['ratios'])}")
    rec = t.get("recommended") or {}
    if rec.get("minSide") and min(w, h) < rec["minSide"]:
        rep.warn(rel, f"below {rec['minSide']}px recommended for promotion eligibility")
    if rec.get("ratios") and not any(ratio_ok(w, h, r) for r in rec["ratios"]):
        rep.warn(rel, f"{w}x{h} is not {'/'.join(rec['ratios'])}; may not be eligible for promotion")

    if len(rep.errors) == n0:
        rep.oks += 1
    return info


def guess_targets(w: int, h: int, rel: str) -> list[str]:
    if (w, h) == (1024, 1024):
        return ["ios-icon"]
    if (w, h) == (512, 512) and "icon" in rel.lower():
        return ["play-icon"]
    low = rel.lower().replace("_", "").replace("-", "")
    # 1. explicit Play folder / file names (fastlane supply layout or play-console-upload/<target>/)
    for key, tid in (("featuregraphic", "play-feature-graphic"), ("tvbanner", "play-tv-banner"),
                     ("seveninch", "play-tablet-7"), ("tablet7", "play-tablet-7"),
                     ("teninch", "play-tablet-10"), ("tablet10", "play-tablet-10"),
                     ("tvscreenshots", "play-tv"), ("wear", "play-wear"), ("chromebook", "play-chromebook"),
                     ("foldableouter", "play-foldable-outer"), ("foldable", "play-foldable-inner"),
                     ("phonescreenshots", "play-phone")):
        if key in low:
            return [tid]
    # 2. exact App Store sizes
    for tid, t in TARGETS.items():
        if t["store"] != "ios":
            continue
        acc = {tuple(s) for s in t.get("accepted", [])}
        if (w, h) in acc or ((h, w) in acc and t.get("orientations") == "both"):
            return [tid]
    # 3. anything else under an Android/Play-looking path is treated as a phone screenshot
    if any(k in low for k in ("android", "play")):
        return ["play-phone"]
    return []


# --------------------------------------------------------------------------- set-level checks

def check_sets(entries: list[dict], rep: Report) -> None:
    by = defaultdict(list)
    for e in entries:
        by[(e["target"], e.get("locale"))].append(e)
    locales = {e.get("locale") for e in entries if e.get("locale")}
    targets = {e["target"] for e in entries}

    for (tid, loc), items in sorted(by.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        t = TARGETS.get(tid)
        if not t or t["kind"] != "screenshot":
            continue
        lo, hi = t["count"]
        n = len(items)
        where = f"{tid} [{loc}]"
        if n > hi:
            rep.error(where, f"{n} screenshots, maximum is {hi}")
        if tid == "play-phone" and n < 2:
            rep.warn(where, "Play needs at least 2 screenshots in total to publish")
        rec = (t.get("recommended") or {}).get("minCount")
        if rec and n < rec:
            rep.warn(where, f"{n} screenshot(s); {rec}+ recommended (promotion / large-screen eligibility)")

    ios_shots = [t for t in targets if t.startswith("ios-iphone")]
    if ios_shots and not ({"ios-iphone-6.9", "ios-iphone-6.5"} & targets):
        rep.error("ios", "an iPhone 6.9\" or 6.5\" set is required for submission")
    if any(t.startswith("ios-ipad") for t in targets) and "ios-ipad-13" not in targets:
        rep.error("ios", "iPad apps need a 13\" iPad set")
    play = [t for t in targets if t.startswith("play-")]
    if play:
        for loc in locales:
            if ("play-feature-graphic", loc) not in by:
                rep.error(f"play [{loc}]", "feature graphic (1024x500) is required to publish")
        if "play-icon" not in targets:
            rep.warn("play", "no 512x512 hi-res icon found")
        if not ({"play-foldable-inner", "play-foldable-outer"} & targets):
            rep.warn("play", "no foldable screenshots: 3 will be required from April 2027 (see references/google-play.md)")
    for (tid, _), items in by.items():  # consistent orientation within a set
        if len({e.get("orientation") for e in items if e.get("orientation")}) > 1:
            rep.warn(tid, "mixes portrait and landscape screenshots")


# --------------------------------------------------------------------------- copy lint

PLAY_BANNED = [
    (r"#\s?1\b|\bno\.?\s?1\b|\bnumber one\b", "ranking claim"),
    (r"\bbest\b|\btop[- ]?(rated|ranked|app|\d+)\b|\bapp of the year\b|\bmost popular\b|\baward", "performance/ranking claim"),
    (r"\bfree\b|\bsale\b|\bdiscount|\d+\s?% off\b|\bcashback\b|\blimited[- ]time\b|\bdeal\b", "price/promotional wording"),
    (r"[$€£¥₹]\s?\d|\d\s?(usd|eur|gbp)\b", "price"),
    (r"\b\d+(\.\d+)?\s?[mk]\+?\s*(users|downloads|installs|people)\b|\bmillions? of (users|downloads)\b"
     r"|\b\d[\d,.]*\+?\s*(users|downloads|installs)\s*(worldwide)?\b", "user/download count claim"),
    (r"★|\b[0-5]\.\d\s?(stars?|rating)\b|\beditor'?s'? choice\b|\bfeatured by\b", "store rating/badge claim"),
    (r"\bzero fees?\b|\bno (monthly |hidden )?fees?\b|\bfee[- ]free\b", "fee/promotional wording"),
    (r"\b(download|install|play|try|get it|update|buy) now\b", "call to action"),
    (r"\biphone\b|\bipad\b|\bios\b|\bapp store\b|\bapple\b", "other platform mention"),
]
IOS_BANNED = [
    (r"\bandroid\b|\bgoogle play\b|\bplay store\b|\bpixel\b|\bgalaxy\b", "other platform mention (2.3.10)"),
    (r"\bfree\b|\bsale\b|\bdiscount|\d+\s?% off\b|[$€£¥₹]\s?\d", "pricing in metadata/screenshots (2.3.7)"),
    (r"#\s?1\b|\bnumber one\b|\bbest\b", "unverifiable superlative; must be substantiated"),
]


def lint_copy(cfg: dict, stores: set[str], rep: Report) -> None:
    limits = SPECS["metadataLimits"]
    for loc, L in cfg.get("locales", {}).items():
        texts = []
        for sid, cap in (L.get("captions") or {}).items():
            cap = {"title": cap} if isinstance(cap, str) else cap
            for k in ("eyebrow", "title", "subtitle"):
                if cap.get(k):
                    texts.append((f"caption '{sid}'.{k}", cap[k]))
            title = (cap.get("title") or "").replace("*", "")
            if len(title) > 40 or len(title.split()) > 7:
                rep.warn(f"[{loc}] caption '{sid}'", f"title is long ({len(title)} chars / {len(title.split())} words); aim for 2-6 words")
        if loc == cfg.get("defaultLocale", loc):   # on-image text outside captions (badges, text props)
            layers = [(sc.get("id"), "badges", b) for sc in cfg.get("screens", []) for b in sc.get("badges", [])]
            layers += [(sc.get("id"), "props", p) for sc in cfg.get("screens", []) for p in sc.get("props", [])]
            layers += [("panorama", "elements", p) for p in (cfg.get("panorama") or {}).get("elements", [])]
            for sid, kind, item in layers:
                for k in ("text", "value", "label"):
                    vals = item.get(k)
                    vals = vals.items() if isinstance(vals, dict) else [("", vals)]
                    for lk, v in vals:
                        if isinstance(v, (str, int, float)) and str(v).strip():
                            texts.append((f"screen '{sid}'.{kind}.{k}{'[' + lk + ']' if lk else ''}", str(v)))
        fg = L.get("featureGraphic") or {}
        for k in ("title", "tagline"):
            if fg.get(k):
                texts.append((f"featureGraphic.{k}", fg[k]))
        meta = L.get("metadata") or {}
        for store in ("ios", "play"):
            for field, val in (meta.get(store) or {}).items():
                lim = limits[store].get(field)
                n = len(val.encode("utf-8")) if field == "keywords" else len(val)
                if lim and n > lim:
                    rep.error(f"[{loc}] metadata.{store}.{field}", f"{n} > {lim} {'bytes' if field == 'keywords' else 'chars'}")
                texts.append((f"metadata.{store}.{field}", val))
        for where, text in texts:
            plain = text.replace("*", "")
            checks = []
            if "play" in stores and not where.startswith("metadata.ios"):
                checks += [("Play", p, why) for p, why in PLAY_BANNED]
            if "ios" in stores and not where.startswith("metadata.play") and not where.startswith("featureGraphic"):
                checks += [("Apple", p, why) for p, why in IOS_BANNED]
            for store, pat, why in checks:
                m = re.search(pat, plain, re.I)
                if m:
                    rep.warn(f"[{loc}] {where}", f"'{m.group(0)}': {why} - {store} may reject this")


# --------------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir")
    ap.add_argument("--config", help="assets.json to lint captions/metadata")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    args = ap.parse_args()

    out = Path(args.out_dir).resolve()
    rep = Report()
    entries: list[dict] = []
    manifest = out / "manifest.json"

    if manifest.exists():
        files = json.loads(manifest.read_text(encoding="utf-8"))["files"]
        for e in files:
            p = out / e["file"]
            if not p.exists():
                rep.error(e["file"], "listed in manifest but missing")
                continue
            info = check_file(p, e["file"], e["target"], rep)
            if info:
                entries.append({**e, "orientation": "landscape" if info["width"] > info["height"] else "portrait"})
    else:
        print(f"(no manifest.json; inferring targets from pixel sizes under {out})")
        for p in sorted(out.rglob("*")):
            if p.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                continue
            rel = str(p.relative_to(out))
            info = image_info(p)
            if info["format"] == "unknown":
                rep.error(rel, "unreadable image")
                continue
            guesses = guess_targets(info["width"], info["height"], rel)
            if not guesses:
                rep.error(rel, f"{info['width']}x{info['height']} matches no App Store size and no Play folder; cannot classify")
                continue
            check_file(p, rel, guesses[0], rep)
            loc = next((part for part in p.relative_to(out).parts if re.fullmatch(r"[a-z]{2}(-[A-Za-z0-9]{2,4}){0,2}", part)), None)
            entries.append({"file": rel, "target": guesses[0], "locale": loc,
                            "orientation": "landscape" if info["width"] > info["height"] else "portrait"})

    check_sets(entries, rep)
    if args.config:
        cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
        stores = {TARGETS[t.split(":")[0]]["store"] for t in cfg.get("targets", []) if t.split(":")[0] in TARGETS}
        stores = {"ios", "play"} if "both" in stores or not stores else stores
        lint_copy(cfg, stores, rep)

    for line in rep.errors + rep.warns:
        print(line)
    print(f"\n{rep.oks} file(s) OK, {len(rep.errors)} error(s), {len(rep.warns)} warning(s)  "
          f"[specs last verified {SPECS['lastVerified']}]")
    sys.exit(1 if rep.errors or (args.strict and rep.warns) else 0)


if __name__ == "__main__":
    main()
