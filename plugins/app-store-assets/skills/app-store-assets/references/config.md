# assets.json reference

`render.py` reads one JSON file. Relative paths are resolved from the config file's folder. A complete example is in `examples/sample-app/assets.json`.

```jsonc
{
  "app": {
    "name": "Pantry",                       // used on the feature graphic
    "icon": "raw/icon-1024.png"             // square master (PNG), used for the icon outputs and the feature graphic
  },
  "targets": [                              // ids from specs.json, optional ":landscape" / ":portrait"
    "ios-iphone-6.9", "ios-ipad-13",
    "play-phone", "play-tablet-10", "play-feature-graphic", "icons"
  ],
  "defaultLocale": "en-US",                 // fallback for missing captions or images
  "localeMap": { "play": { "es-MX": "es-419" } },   // optional per-store locale codes
  "format": "png",                          // or "jpg"
  "layout": "caption-top",                  // caption-top | caption-bottom | no-frame
  "bleed": false,                           // device runs off the bottom (top for caption-bottom)
  "preset": "aurora",                       // style preset from templates/presets (see gallery.py --list); theme keys below override it
  "theme": {
    "brand": "#0d9488",                     // primary brand colour; presets build their palette from it (CSS var(--brand))
    "titleFont": "Georgia, serif",          // optional headline-only font
    "background": "linear-gradient(160deg,#0f766e,#14b8a6)",  // any CSS background
    "featureBackground": "...",            // optional, feature graphic only
    "textColor": "#ffffff",
    "accent": "#fde047",                    // colour for *highlighted* words
    "fontFamily": "Inter, sans-serif",      // or fontFile: "fonts/Brand.ttf", or fontCss: "https://fonts.googleapis.com/css2?family=..."
    "titleWeight": 800,
    "titleScale": 1,                        // >1 bigger captions, <1 smaller
    "subtitleOpacity": 0.85,
    "captionAlign": "center",               // start | center | end
    "captionMinHeight": 29,                 // caption box min height in % of the short side; keeps the device at the same spot across a set (0 = off)
    "mesh": ["#042f2c", "#0d9488", "#065f46", "#0e7490"], // mesh gradient: base colour + 1-4 colour pools (overrides background)
    "accent2": "#f97316",                   // second accent (gradient highlight, badge icon tiles, blobs)
    "highlight": "pill",                    // *word* style: color | pill | marker | gradient | underline | text
    "titleTracking": "-0.032em", "titleLineHeight": 1.04,
    "deviceFinish": "graphite",             // graphite | titanium | silver | black | white | flat | any CSS background
    "glare": true, "deviceButtons": true,   // screen glare and side buttons
    "decor": ["glow", "grain"],             // background decoration, also per screen: glow | rings | grid | dots | blobs | grain
    "eyebrowStyle": "pill",                 // "pill" (accent background) or "text" (small accent caps), for captions with an eyebrow
    "eyebrowTextColor": "#111111",          // text colour inside the pill
    "deviceColor": "#0b0b0f",               // bezel colour
    "deviceStyle": "frame",                 // or "none" (same as no-frame layout)
    "iconBackground": "#ffffff",            // fills transparent icon pixels (iOS icon can't have alpha)
    "featureTilt": -8                       // degrees for the phone on the feature graphic
  },
  "screens": [
    {
      "id": "plan",                         // links to captions; used in file names
      "image": "raw/{locale}/plan.png",     // phone UI; {locale} falls back to defaultLocale
      "images": {                           // per target id, store-family or family; REQUIRED for tablet/laptop/foldable/tv
        "play-phone": "raw/{locale}/android-plan.png",   // Android capture for Play
        "tablet": "raw/{locale}/ipad-plan.png",
        "play-tablet-10": "raw/{locale}/android-tablet-plan.png"
      },
      "background": "linear-gradient(...)",  // optional per-screen override
      "layout": "caption-bottom",           // optional per-screen override (also bleed, island)
      "template": "store-templates/callout.html", // optional custom template (relative to this file); also settable globally
      "extra": { "callout": { "image": "raw/en-US/plan-card.png", "x": 0.55, "y": 0.62 } }, // free-form data for custom templates
      "targets": ["ios"],                    // optional: only these target ids or stores ("ios" / "play")
      "skipTargets": ["play-tablet-10"],     // optional
      // Visual layers (all optional; see "Visual layers" below)
      "tilt": -6,
      "devices": [{ "screen": "groceries", "x": -0.42, "y": 0.04, "rotate": -14, "scale": 0.9 }],
      "callouts": [{ "crop": [0.05, 0.26, 0.90, 0.15], "scale": 1.16, "outline": "dashed" }],
      "props": [{ "image": "props/lemon.png", "x": 0.88, "y": 0.86, "width": 0.26, "rotate": -10 }],
      "badges": [{ "icon": "⏱", "iconBg": "#f97316", "value": "14 min", "label": "avg. dinner prep", "x": 0.8, "y": 0.47, "rotate": 3 }],
      "decor": ["rings", "glow", "grain"]
    }
  ],
  "featureGraphic": { "screen": "plan", "showIcon": true },   // screen = phone shown on the right (optional)
  "locales": {
    "en-US": {
      "captions": {
        "plan": { "eyebrow": "Weekly plan", "title": "Plan your week in *minutes*", "subtitle": "Meals picked around what you have" },
        "recipe": "Cook with confidence"        // a plain string is the title only
      },
      "featureGraphic": { "tagline": "Meal planning that *actually sticks*" },
      "metadata": {                             // optional: lint only (length + policy words)
        "ios":  { "name": "", "subtitle": "", "keywords": "", "promotionalText": "", "description": "" },
        "play": { "title": "", "shortDescription": "", "fullDescription": "" }
      }
    },
    "de-DE": { "captions": { "plan": { "title": "Plane deine Woche in *Minuten*" } } }
  }
}
```

## Presets

A preset is a JSON file in `templates/presets/` with `name`, `description`, `theme` and optional top-level `layout`, `bleed` and `tilt`. Preset colours may use `var(--brand)` and `color-mix(in srgb, var(--brand) 40%, #fff)`, so they adapt to `theme.brand`.

| Preset | Look | Suits |
|---|---|---|
| `aurora` | Dark brand mesh, yellow pill highlight, graphite phone, glow + grain | Most consumer apps |
| `daylight` | Light background with brand wash, brand pill eyebrow, silver phone, dot grid | Productivity, health, finance |
| `midnight` | Near-black, brand spotlight, gradient highlight, titanium phone, rings | Premium, AI, pro tools |
| `pastel-pop` | Pastel mesh, dark text, marker highlight, white phone, blobs | Lifestyle, food, kids, social |
| `editorial` | Paper background, left-aligned serif headline, brand underline | Reading, news, journaling, premium |
| `bold-block` | Solid brand colour, extra-large headline, white pill, tilted phone | Loud brands, simple apps |
| `frameless` | No device frame, screen as a floating card on neutral grey | Minimal, cross-platform |
| `spotlight` | Caption at the bottom, radial brand spotlight with rings | Alternating rhythm |

In the config, preset values are defaults and the config's `theme`, `layout`, `bleed` and `tilt` win. `render.py --preset NAME` (used by `gallery.py`) does the opposite: the preset wins and only `brand`, fonts and `iconBackground` are kept, and per-screen `decor`, `layout` and `background` are ignored, so each preset is shown as designed. A path ending in `.json` (relative to the config) loads a custom preset.

## Visual layers

Built-in versions of the patterns in `design-patterns.md`. Coordinates are fractions, so one config works at every store size.

| Key | Where | Fields | Notes |
|---|---|---|---|
| `tilt` | screen or global | degrees | Rotates the main device. Tilted stages shrink to 90% so corners stay on canvas (override with `deviceScale`). |
| `devices` | screen | `screen` (id of another screen, resolved per target) or `image`; `x`, `y` offsets in main-screen widths/heights (default −0.35, 0.05); `rotate` (default −8); `scale` (0.92); `layer` `back`/`front` | Fanned phones behind or in front of the main one. |
| `callouts` | screen | `crop: [x, y, w, h]` as fractions of the raw screenshot; `scale` (1.18); `dx`, `dy` nudge; `radius`; `outline` `solid`/`dashed`; `outlineColor`; `rotate`; `shadow: false` | Lifts the named UI out of the screen. Crop exactly the card the caption talks about. |
| `props` | screen | `image` (PNG with transparency, `{locale}` allowed) or `text` (emoji/symbol); `x`, `y` centre as fractions of the canvas; `width` (image, fraction of canvas width) or `size` (text); `rotate`; `layer` `front`/`back`; `opacity`; `shadow: false` | Objects breaking the frame. Use your own or licensed art only, no third-party logos. |
| `panorama` | top level | `background` (CSS), `image`, `imageOpacity`, `overlay` (CSS gradient for legibility), `elements` (same fields as props, plus `type: "device"`/`screen`, `x` in frame units `0…count`, `y` 0–1, `width` in frame widths), `targets` (limit to ids or stores) | Drawn across the whole set: frame *i* shows slice *i*. Set `"panorama": false` on a screen to opt out. Keep each frame readable on its own: the store shows frames one at a time in search. |
| `badges` | screen | `text`, or `value` + `label` (stat card); `icon` (emoji/character or image path); `iconBg`; `style` `light`/`dark`/`glass`/`accent`; `x`, `y` centre (fractions); `rotate`; `scale`; `layer` Text fields take a string or a `{locale: text}` map. `targets` (ids, stores or families such as `["phone"]`) keeps a badge off devices where it would cover content. | Floating UI chips: the most-used "depth" device in pro sets. Keep to 1–2 per frame and never put claims (ratings, user counts, prices) in them: the validator lints badge text. |
| `decor` | theme or screen | list of `glow`, `rings`, `grid`, `dots`, `blobs`, `grain`, or objects `{type, x, y, size, color, opacity, count, step, cell}` | Depth behind the device. `glow` + `grain` is a safe default; add `rings` or `grid` to one frame for rhythm. |
| `hideDevice` | screen | `true` | Caption-only frame (no capture needed), e.g. for a panorama hero or a device spanning two frames. |

Elements are layered: panorama → back props/devices → main device and callouts → front props → caption.

## Notes
- **Order** of `screens` is the store order. Extra screens beyond the store maximum (10 Apple, 8 Play) are dropped with a warning.
- **Image resolution order**: `images[<target id>]` → `images["<store>-<family>"]` (e.g. `play-phone`, `ios-tablet`, `play-tablet`) → `images[<family>]` → `image`. Families are `phone`, `tablet`, `laptop`, `foldable`, `tv`, `watch`.
- **Cross-platform apps**: give Play its own Android captures with `images["play-phone"]`. An iOS status bar or Dynamic Island on a Play listing counts as showing another platform. The renderer warns when a Play target falls back to the shared `image`. Large-screen families never fall back to the phone image. Missing ones are skipped and reported, because stores reject phone UI on tablet listings.
- **Raw screenshots** can have any size or aspect. The device frame adapts to the image's aspect ratio. For the best results, capture at native device resolution with a clean status bar.
- **Captions**: `*word*` highlights in the accent colour, and `\n` forces a line break. Long captions shrink automatically to at most about 30% of the canvas height.
- **RTL**: locales starting with `ar`, `he`, `fa` or `ur` render right-to-left.
- **Watch targets** (`ios-watch`, `play-wear`) aren't composited. Upload raw captures; `validate.py` still checks them.
- **New sizes**: add a target to `specs.json` (copy a similar one). The templates scale to any size.
- **Custom templates** (for layouts the built-in visual layers cannot express): copy `templates/screenshot.html` next to the config and edit it. Point at it with `"template"`, globally, per screen, or as `featureGraphic.template`. Keep the `/*__DATA__*/` placeholder and set `window.__READY = true` when done. The template receives `DATA.extra` (from the screen) and the full `DATA.caption` object, so any extra caption keys pass through. It also receives `DATA.assetsBase`, a `file://` URL of the config folder: resolve your own image paths against it with `new URL(path, DATA.assetsBase)`.
