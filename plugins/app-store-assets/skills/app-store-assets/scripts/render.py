#!/usr/bin/env python3
"""Render App Store / Google Play assets from an assets.json config.

    python render.py assets.json --out store-assets [--only ios-iphone-6.9,play-phone]
                     [--locales en-US,de-DE] [--format png|jpg] [--keep-html]

Requires: pillow, and either playwright (pip install playwright && python -m playwright install chromium)
or a local Chrome / Chromium / Edge (set CHROME_PATH to override). See references/config.md.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SPECS = json.loads((SKILL_DIR / "specs.json").read_text(encoding="utf-8"))
TEMPLATES = SKILL_DIR / "templates"
RTL_PREFIXES = ("ar", "he", "iw", "fa", "ur")
LARGE_FAMILIES = {"tablet", "laptop", "foldable", "tv"}


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def warn(msg: str) -> None:
    print(f"WARN:  {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- targets

def load_target(tid: str) -> dict:
    base, _, orient = tid.partition(":")
    spec = SPECS["targets"].get(base)
    if spec is None:
        die(f"unknown target '{base}'. Known: {', '.join(SPECS['targets'])}")
    w, h = spec["size"]
    allowed = spec.get("orientations", "both")
    if orient not in ("", "portrait", "landscape"):
        die(f"bad orientation in '{tid}' (use :portrait or :landscape)")
    if orient and allowed not in ("both", orient):
        die(f"target '{base}' only supports {allowed}")
    if (orient == "landscape" and h > w) or (orient == "portrait" and w > h):
        w, h = h, w
    return dict(spec, id=base, key=tid, width=w, height=h, orientation="landscape" if w > h else "portrait")


# --------------------------------------------------------------------------- inputs

def as_uri(value: str | None, base: Path) -> str | None:
    if not value:
        return None
    if value.startswith(("http://", "https://", "data:", "file:")):
        return value
    p = (base / value).resolve()
    if not p.exists():
        return None
    return p.as_uri()


def resolve_image(screen: dict, target: dict, locale: str, default_locale: str, base: Path) -> str | None:
    """Lookup: images[target id] -> images['<store>-<family>'] -> images[family] -> image.
    '{locale}' falls back to the default locale."""
    images = screen.get("images", {})
    store = target["store"] if target["store"] in ("ios", "play") else ""
    pattern = images.get(target["id"]) or images.get(f"{store}-{target['family']}") or images.get(target["family"])
    if pattern is None:
        if target["family"] in LARGE_FAMILIES or target["family"] == "watch":
            return None  # never reuse phone UI on a large screen or a watch
        pattern = screen.get("image")
    if not pattern:
        return None
    for loc in (locale, default_locale):
        uri = as_uri(pattern.replace("{locale}", loc), base)
        if uri:
            return uri
    return None


def asset_uri(pattern: str | None, locale: str, default_locale: str, base: Path) -> str | None:
    """Resolve a config path (with optional {locale}) to a URI, falling back to the default locale."""
    if not pattern:
        return None
    for loc in (locale, default_locale):
        uri = as_uri(pattern.replace("{locale}", loc), base)
        if uri:
            return uri
    return None


def resolve_layers(items: list, ctx: tuple, where: str, label: str) -> list:
    """Resolve images in devices / props / panorama elements.

    Each item may use "image" (a path, {locale} allowed), "screen" (reuse another screen's capture for this
    target, which respects the per-device image rules), or "text" (props only, e.g. an emoji)."""
    t, locale, default_locale, base, screens = ctx
    out = []
    for k, raw in enumerate(items or []):
        item = dict(raw)
        if item.get("screen"):
            ref = next((s for s in screens if s["id"] == item["screen"]), None)
            uri = ref and resolve_image(ref, t, locale, default_locale, base)
            if not uri:
                warn(f"{where}: {label}[{k}] screen '{item['screen']}' has no image for {t['id']}; dropped")
                continue
            item["image"] = uri
            if label == "panorama.elements":
                item.setdefault("type", "device")
        elif item.get("image"):
            uri = asset_uri(item["image"], locale, default_locale, base)
            if not uri:
                warn(f"{where}: {label}[{k}] image '{item['image']}' not found; dropped")
                continue
            item["image"] = uri
        elif label == "devices" or item.get("type") == "device":
            warn(f"{where}: {label}[{k}] needs 'screen' or 'image'; dropped")
            continue
        elif not item.get("text"):
            warn(f"{where}: {label}[{k}] needs 'image' or 'text'; dropped")
            continue
        out.append(item)
    return out


WARNED_BADGE: set = set()
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif")


def resolve_badges(items: list, locale: str, default_locale: str, base: Path, where: str, target: dict) -> list:
    """Badges are text; only an image "icon" (a path) needs resolving. Emoji / short text icons pass through.

    text / value / label may be a string or a {locale: string} map (falls back to the default locale).
    "targets" limits a badge to target ids, stores or families (e.g. ["phone"] to keep it off tablets)."""
    out = []
    for k, raw in enumerate(items or []):
        tg = raw.get("targets")
        if tg and not (target["id"] in tg or target["store"] in tg or target["family"] in tg):
            continue
        item = dict(raw)
        for f in ("text", "value", "label"):
            v = item.get(f)
            if isinstance(v, dict):
                item[f] = v.get(locale, v.get(default_locale))
                if locale not in v and (where, f, k) not in WARNED_BADGE:
                    WARNED_BADGE.add((where, f, k))
                    warn(f"{where}: badges[{k}].{f} has no '{locale}' text; using {default_locale}")
        if not (item.get("text") or item.get("value") is not None):
            warn(f"{where}: badges[{k}] needs 'text' or 'value'; dropped")
            continue
        icon = item.get("icon")
        if isinstance(icon, str) and icon.lower().endswith(IMAGE_EXT):
            uri = asset_uri(icon, locale, default_locale, base)
            if not uri:
                warn(f"{where}: badges[{k}] icon '{icon}' not found; icon dropped")
            item["icon"] = uri
        out.append(item)
    return out


PRESETS = TEMPLATES / "presets"
BRAND_KEYS = ("brand", "fontFamily", "fontFile", "fontCss", "titleFont", "iconBackground")
PRESET_TOP_KEYS = ("layout", "bleed", "tilt")


def list_presets() -> list[str]:
    return sorted(p.stem for p in PRESETS.glob("*.json"))


def apply_preset(cfg: dict, name: str, base: Path, force: bool = False) -> dict:
    """Merge a style preset under the config.

    Normal use ("preset" in the config): preset values are defaults; anything in cfg.theme / cfg.layout wins.
    force (--preset, used by gallery.py): the preset wins and only the brand keys of cfg.theme are kept,
    so every preset is shown as designed, in the app's colours and fonts."""
    path = (base / name) if name.endswith(".json") else PRESETS / f"{name}.json"
    if not path.exists():
        die(f"preset '{name}' not found. Available: {', '.join(list_presets())}")
    pre = json.loads(path.read_text(encoding="utf-8"))
    cfg = dict(cfg)
    user_theme = cfg.get("theme", {})
    kept = {k: v for k, v in user_theme.items() if k in BRAND_KEYS} if force else user_theme
    cfg["theme"] = {**pre.get("theme", {}), **kept}
    for k in PRESET_TOP_KEYS:
        if k in pre and (force or k not in cfg):
            cfg[k] = pre[k]
    if force:   # per-screen style overrides would hide the preset's look
        cfg["screens"] = [{k: v for k, v in sc.items() if k not in ("decor", "layout", "background")}
                          for sc in cfg.get("screens", [])]
    return cfg


def localized(cfg: dict, locale: str, default_locale: str) -> dict:
    loc = cfg.get("locales", {})
    merged = dict(loc.get(default_locale, {}))
    for k, v in loc.get(locale, {}).items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = {**merged[k], **v}
        else:
            merged[k] = v
    return merged


# --------------------------------------------------------------------------- browser

class Renderer:
    def __init__(self) -> None:
        self.mode = None
        try:
            from playwright.sync_api import sync_playwright  # noqa: F401
            self.mode = "playwright"
        except ImportError:
            self.chrome = find_chrome()
            if self.chrome:
                self.mode = "chrome"
                warn(f"playwright not installed; falling back to headless {self.chrome}")
        if not self.mode:
            die("need playwright (pip install playwright && python -m playwright install chromium) "
                "or Chrome/Chromium/Edge installed (or CHROME_PATH set)")

    def __enter__(self):
        if self.mode == "playwright":
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            try:
                self._browser = self._pw.chromium.launch(args=["--allow-file-access-from-files"])
            except Exception as e:  # browser binary missing
                self._pw.stop()
                die(f"could not launch Chromium ({e}). Run: python -m playwright install chromium")
        return self

    def __exit__(self, *exc):
        if self.mode == "playwright":
            self._browser.close()
            self._pw.stop()

    def shot(self, html: Path, w: int, h: int, out: Path) -> None:
        if self.mode == "playwright":
            page = self._browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            try:
                page.goto(html.as_uri())
                page.wait_for_function("window.__READY === true", timeout=60000)
                err = page.evaluate("window.__ERROR || null")
                if err:
                    raise RuntimeError(f"template error in {html.name}: {err}")
                page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
            finally:
                page.close()
        else:
            cmd = [self.chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                   "--force-device-scale-factor=1", "--allow-file-access-from-files",
                   "--virtual-time-budget=10000", f"--window-size={w},{h}", f"--screenshot={out}", html.as_uri()]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if r.returncode != 0 or not out.exists():
                raise RuntimeError(f"chrome failed: {r.stderr.strip()[-500:]}")


def find_chrome() -> str | None:
    if os.environ.get("CHROME_PATH"):
        return os.environ["CHROME_PATH"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(p).exists():
            return p
    return None


# --------------------------------------------------------------------------- post-processing

def finalize(raw: Path, dest: Path, fmt: str, w: int, h: int, max_bytes: int | None) -> Path:
    """Flatten to RGB (stores reject alpha), enforce exact size, convert format, respect size limit."""
    from PIL import Image
    im = Image.open(raw)
    if im.size != (w, h):
        warn(f"{dest.name}: browser produced {im.size}, resizing to {w}x{h}")
        im = im.resize((w, h), Image.LANCZOS)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "jpg":
        dest = dest.with_suffix(".jpg")
        im.save(dest, "JPEG", quality=92, optimize=True, progressive=True)
    else:
        im.save(dest, "PNG", optimize=True)
    if max_bytes and dest.stat().st_size > max_bytes:
        jpg = dest.with_suffix(".jpg")
        for q in (92, 88, 84, 80):
            im.save(jpg, "JPEG", quality=q, optimize=True, progressive=True)
            if jpg.stat().st_size <= max_bytes:
                break
        if dest != jpg:
            dest.unlink()
        warn(f"{jpg.name}: PNG exceeded {max_bytes // 1048576} MB, saved as JPEG")
        dest = jpg
    return dest


def make_icons(cfg: dict, base: Path, out: Path, locales: list[str], manifest: list) -> None:
    from PIL import Image
    src = cfg.get("app", {}).get("icon")
    if not src:
        warn("icons: no app.icon in config, skipping")
        return
    path = (base / src).resolve()
    if not path.exists():
        warn(f"icons: {path} not found, skipping")
        return
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    if w != h:
        warn(f"icons: source is {w}x{h}, not square; center-cropping")
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    if im.size[0] < 1024:
        warn(f"icons: source is {im.size[0]}px; supply a 1024px master for best quality")
    corners = [im.getpixel(p)[3] for p in ((0, 0), (im.size[0] - 1, 0), (0, im.size[1] - 1), (im.size[0] - 1, im.size[1] - 1))]
    if min(corners) < 255:
        warn("icons: source has transparent corners (pre-rounded?). Both stores want a full-bleed square; "
             "corners will be filled with theme.iconBackground")
    fill = cfg.get("theme", {}).get("iconBackground", "#FFFFFF")

    ios = Image.new("RGB", im.size, fill)
    ios.paste(im, mask=im.split()[3])
    ios = ios.resize((1024, 1024), Image.LANCZOS)
    ios_path = out / "icons" / "AppIcon-1024.png"
    ios_path.parent.mkdir(parents=True, exist_ok=True)
    ios.save(ios_path, "PNG", optimize=True)
    manifest.append({"file": str(ios_path.relative_to(out)), "target": "ios-icon", "locale": None})

    play = im.resize((512, 512), Image.LANCZOS)
    if min(corners) < 255:
        flat = Image.new("RGBA", play.size, fill)
        flat.alpha_composite(play)
        play = flat
    play_path = out / "icons" / "play-icon-512.png"
    play.save(play_path, "PNG", optimize=True)
    manifest.append({"file": str(play_path.relative_to(out)), "target": "play-icon", "locale": None})
    for loc in locales:
        play_loc = cfg.get("localeMap", {}).get("play", {}).get(loc, loc)
        dst = out / "fastlane" / "metadata" / "android" / play_loc / "images" / "icon.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(play_path, dst)
        manifest.append({"file": str(dst.relative_to(out)), "target": "play-icon", "locale": loc})
    print(f"  icons: {ios_path.relative_to(out)}, {play_path.relative_to(out)}")


# --------------------------------------------------------------------------- main

def store_locale(cfg: dict, store: str, locale: str) -> str:
    """Map a config locale to the store's code, e.g. localeMap: {"play": {"es-MX": "es-419"}}."""
    return cfg.get("localeMap", {}).get(store, {}).get(locale, locale)


def output_path(out: Path, target: dict, locale: str, index: int, screen_id: str) -> Path:
    if target["store"] == "ios":
        orient = "_landscape" if target["key"].endswith(":landscape") else ""
        return out / "fastlane" / "screenshots" / locale / f"{index:02d}_{target['slug']}{orient}_{screen_id}.png"
    if target.get("fastlane", True):
        return out / "fastlane" / "metadata" / "android" / locale / "images" / target["folder"] / f"{index}_{screen_id}.png"
    return out / "play-console-upload" / locale / target["id"] / f"{index:02d}_{screen_id}.png"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--out", default="store-assets")
    ap.add_argument("--only", help="comma-separated target ids (default: config targets)")
    ap.add_argument("--locales", help="comma-separated locales (default: all in config)")
    ap.add_argument("--format", choices=["png", "jpg"], default=None)
    ap.add_argument("--keep-html", action="store_true", help="keep generated HTML for debugging")
    ap.add_argument("--preset", help="style preset to use instead of the config's (name in templates/presets, or a .json path); "
                                     "only brand keys (brand, fonts, iconBackground) of the config theme are kept")
    args = ap.parse_args()

    try:
        import PIL  # noqa: F401
    except ImportError:
        die("Pillow is required: pip install pillow")

    cfg_path = Path(args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if args.preset or cfg.get("preset"):
        cfg = apply_preset(cfg, args.preset or cfg["preset"], cfg_path.parent, force=bool(args.preset))
    base = cfg_path.parent
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    locales = args.locales.split(",") if args.locales else list(cfg.get("locales", {}) or ["en-US"])
    default_locale = cfg.get("defaultLocale") or locales[0]
    target_ids = args.only.split(",") if args.only else cfg.get("targets", [])
    if not target_ids:
        die("no targets: set 'targets' in the config or pass --only")
    fmt = args.format or cfg.get("format", "png")
    theme = dict(cfg.get("theme", {}))
    if theme.get("fontFile"):
        theme["fontFile"] = as_uri(theme["fontFile"], base) or die(f"fontFile not found: {theme['fontFile']}")
    app = cfg.get("app", {})
    icon_uri = as_uri(app.get("icon"), base)
    screens = cfg.get("screens", [])

    manifest: list[dict] = []
    tmp = Path(tempfile.mkdtemp(prefix="store-assets-"))
    problems = 0
    warned: set = set()

    with Renderer() as r:
        for tid in target_ids:
            t = load_target(tid)
            if t["kind"] == "icons":
                make_icons(cfg, base, out, locales, manifest)
                continue
            if t.get("compose") is False:
                warn(f"{t['id']}: {t['required']} Skipping composition; upload raw captures for this target.")
                continue
            for locale in locales:
                L = localized(cfg, locale, default_locale)
                rtl = locale.lower().startswith(RTL_PREFIXES)
                jobs = []
                if t["kind"] == "feature-graphic":
                    fg = {**cfg.get("featureGraphic", {}), **L.get("featureGraphic", {})}
                    img = None
                    if fg.get("screen"):
                        sc = next((s for s in screens if s["id"] == fg["screen"]), None)
                        img = sc and resolve_image(sc, dict(t, family="phone"), locale, default_locale, base)
                    data = {"width": t["width"], "height": t["height"], "theme": theme, "rtl": rtl,
                            "appName": fg.get("title", app.get("name", "")), "tagline": fg.get("tagline", ""),
                            "icon": icon_uri if fg.get("showIcon", True) else None, "image": img,
                            "background": fg.get("background")}
                    name = "featureGraphic.png" if t["id"] == "play-feature-graphic" else "tvBanner.png"
                    dest = out / "fastlane" / "metadata" / "android" / store_locale(cfg, "play", locale) / "images" / name
                    fg_tpl = fg.get("template")
                    jobs.append(((base / fg_tpl).resolve() if fg_tpl else TEMPLATES / "feature-graphic.html", data, dest, None))
                else:
                    selected = [s for s in screens
                                if (not s.get("targets") or t["id"] in s["targets"] or t["store"] in s["targets"])
                                and t["id"] not in s.get("skipTargets", [])]
                    limit = t["count"][1]
                    if len(selected) > limit:
                        warn(f"{t['id']}: {len(selected)} screens, store max is {limit}; using the first {limit}")
                        selected = selected[:limit]
                    pano_cfg = cfg.get("panorama")
                    if pano_cfg and pano_cfg.get("targets") and not (
                            t["id"] in pano_cfg["targets"] or t["store"] in pano_cfg["targets"]):
                        pano_cfg = None
                    for i, s in enumerate(selected, 1):
                        hide = bool(s.get("hideDevice"))
                        img = None if hide else resolve_image(s, t, locale, default_locale, base)
                        if not img and not hide:
                            why = (f"no '{t['family']}' (or '{t['id']}') image; stores require real {t['family']} UI"
                                   if t["family"] in LARGE_FAMILIES else "image not found")
                            warn(f"{t['key']} [{locale}] screen '{s['id']}': {why}; skipped")
                            problems += 1
                            continue
                        imgs = s.get("images", {})
                        if (not hide and t["store"] == "play" and not (imgs.get(t["id"]) or imgs.get(f"play-{t['family']}"))
                                and (s["id"], "play") not in warned):
                            warned.add((s["id"], "play"))
                            warn(f"screen '{s['id']}': Play targets use the shared image; make sure it is an Android "
                                 f"capture (no iOS status bar/Dynamic Island) or set images['play-{t['family']}']")
                        own = cfg.get("locales", {}).get(locale, {}).get("captions", {})
                        if locale != default_locale and s["id"] not in own and (s["id"], locale) not in warned:
                            warned.add((s["id"], locale))
                            warn(f"[{locale}] no caption for '{s['id']}', using {default_locale} text")
                        cap = L.get("captions", {}).get(s["id"], {})
                        if isinstance(cap, str):
                            cap = {"title": cap}
                        data = {"width": t["width"], "height": t["height"], "family": t["family"], "store": t["store"],
                                "layout": s.get("layout", cfg.get("layout", "caption-top")),
                                "bleed": s.get("bleed", cfg.get("bleed", False)),
                                "island": s.get("island", cfg.get("island")),
                                "background": s.get("background"), "theme": theme, "rtl": rtl,
                                "caption": cap, "image": img, "extra": s.get("extra"),
                                "assetsBase": base.as_uri() + "/",
                                "hideDevice": hide,
                                "tilt": s.get("tilt", cfg.get("tilt")),
                                "deviceScale": s.get("deviceScale"),
                                "callouts": s.get("callouts", []),
                                "index": i - 1, "count": len(selected)}
                        ctx = (t, locale, default_locale, base, screens)
                        where = f"{t['key']} [{locale}] screen '{s['id']}'"
                        data["devices"] = resolve_layers(s.get("devices", []), ctx, where, "devices")
                        data["props"] = resolve_layers(s.get("props", []), ctx, where, "props")
                        data["badges"] = resolve_badges(s.get("badges", []), locale, default_locale, base, where, t)
                        if "decor" in s:
                            data["decor"] = s["decor"]
                        if pano_cfg and s.get("panorama", True) is not False:
                            pano = dict(pano_cfg)
                            if pano.get("image"):
                                pano["image"] = asset_uri(pano["image"], locale, default_locale, base)
                                if not pano["image"]:
                                    warn(f"{where}: panorama.image not found")
                            pano["elements"] = resolve_layers(pano_cfg.get("elements", []), ctx, where, "panorama.elements")
                            data["panorama"] = pano
                        tpl = s.get("template", cfg.get("template"))
                        tpl_path = (base / tpl).resolve() if tpl else TEMPLATES / "screenshot.html"
                        if not tpl_path.exists():
                            die(f"template not found: {tpl_path}")
                        jobs.append((tpl_path, data,
                                     output_path(out, t, store_locale(cfg, t["store"], locale), i, s["id"]), s["id"]))

                for template, data, dest, sid in jobs:
                    html_src = Path(template).read_text(encoding="utf-8")
                    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
                    html = tmp / f"{t['id']}_{locale}_{sid or 'fg'}.html"
                    html.write_text(html_src.replace("/*__DATA__*/", f"window.DATA = {payload};"), encoding="utf-8")
                    raw = html.with_suffix(".raw.png")
                    try:
                        r.shot(html, data["width"], data["height"], raw)
                        final = finalize(raw, dest, fmt, data["width"], data["height"], t.get("maxBytes"))
                    except Exception as e:  # keep going, report at the end
                        warn(f"{dest.name}: {e}")
                        problems += 1
                        continue
                    if args.keep_html:
                        shutil.copyfile(html, final.with_suffix(".html"))
                    manifest.append({"file": str(final.relative_to(out)), "target": t["id"], "locale": locale,
                                     "screen": sid, "width": data["width"], "height": data["height"]})
                    print(f"  {t['key']:<24} {locale:<7} {final.relative_to(out)}")

    shutil.rmtree(tmp, ignore_errors=True)
    (out / "manifest.json").write_text(json.dumps({"config": str(cfg_path), "files": manifest}, indent=2), encoding="utf-8")
    print(f"\nRendered {len(manifest)} files into {out}  ({problems} problem(s))")
    print(f"Next: python3 \"{Path(__file__).resolve().with_name('validate.py')}\" \"{out}\" --config \"{cfg_path}\"")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
