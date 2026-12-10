---
name: app-store-assets
description: Create Apple App Store and Google Play store-listing assets for mobile apps. This covers marketing screenshots with captions and device frames for iPhone, iPad, Android phone/tablet/foldable/Chromebook, plus the Play feature graphic, store icons, captions/copy, metadata text and app preview video storyboards. Each asset is sized and validated against the current store specs and review guidelines, and exported in fastlane layout. Use whenever the user asks for App Store or Play Store screenshots, ASO/store listing graphics, a feature graphic, store icons, app preview planning, localized store assets, or wants to check existing store assets against Apple/Google requirements.
---

# App Store & Google Play asset generator

You turn raw app screenshots into store-ready marketing assets. Make them correct (exact sizes, formats, policy-safe) and persuasive (benefit-led story, readable captions).

## Files in this skill

| File | Read it when |
|---|---|
| `references/apple-app-store.md` | Any iOS/iPadOS/macOS target: sizes, previews, icon, metadata limits, Review Guideline 2.3 |
| `references/google-play.md` | Any Play target: screenshots per device, feature graphic, icon, video, foldable 2027 rule, metadata policy |
| `references/best-practices.md` | Planning the screenshot story, writing captions, design and localization |
| `references/design-patterns.md` | Choosing a visual direction: 14 composition patterns, typography, colour recipes and a category playbook, from 37 professional sets. Also covers which portfolio habits get rejected by the stores. |
| `references/config.md` | Writing the `assets.json` config for the renderer |
| `specs.json` | Machine-readable spec table used by the scripts (single source of truth) |
| `scripts/render.py` | Renders screenshots, feature graphic and icons from `assets.json` |
| `scripts/validate.py` | Checks output (sizes, alpha, format, counts, file size) and lints copy for policy problems |
| `scripts/gallery.py` | Renders the app's own screens in every style preset and puts them side by side so the user can pick one (`--list` shows presets) |
| `templates/presets/*.json` | Style presets (aurora, daylight, midnight, pastel-pop, editorial, bold-block, frameless, spotlight): complete looks that take the app's brand colour |
| `scripts/preview.py` | Shows a rendered set at real search-result size on light and dark store backgrounds |
| `templates/screenshot.html`, `templates/feature-graphic.html` | HTML/CSS layouts the renderer screenshots. Edit these to restyle. |

## Workflow

### 1. Gather inputs
Ask only for what you can't find yourself. If the user is in their app's repo, look for the app name, brand colours (asset catalogs, `colors.xml`, theme files), the icon (`AppIcon.appiconset`, `ic_launcher` / `mipmap-xxxhdpi`, Play `ic_launcher-playstore.png`) and existing fastlane folders.

You need:
- **Stores and devices**: iPhone? iPad? Android phone, tablets, Chromebook, foldable, Wear OS, TV?
- **Raw screenshots** of the real app UI, one set per device family. iPad/tablet assets must show tablet UI.
  - If there are none, offer to capture them: `xcrun simctl io booted screenshot file.png` for iOS Simulator, `adb exec-out screencap -p > file.png` for Android. Before capturing, clean the status bar: `xcrun simctl status_bar booted override --time 9:41 --batteryLevel 100 --cellularBars 4` on iOS, or Android demo mode.
- **App name, 3–6 key benefits, target audience, brand colours/font, locales.**
- **Icon source**: a square master, ideally 1024×1024, full-bleed, not pre-rounded.

### 2. Check the specs are current
Read the relevant reference files. Each has a **Last verified** date. If it is more than about 6 months old, or a new iPhone/iPad/Android form factor has launched since, re-check the official pages listed under "Sources" in that file. Use WebSearch/WebFetch or a browser if you have one. Tell the user about any changes, and update `specs.json` and the reference file.

### 3. Plan the story (show this to the user before rendering)
Follow `references/best-practices.md`. Pick a visual direction from `references/design-patterns.md`: one base pattern, at most one accent pattern, and a colour recipe that fits the app's category. Propose it to the user in one or two lines.

**Let the user choose a style.** Unless they already specified a look, write a minimal `assets.json` (screens, captions, `theme.brand`), run `python <skill>/scripts/gallery.py path/to/assets.json --out store-gallery`, show them `gallery_<target>_<locale>.png`, and recommend 1–2 presets that fit the category (`design-patterns.md` §5). Set `"preset"` to their choice. If none fits, start from the closest one and override `theme` keys, or write a new preset file (copy one in `templates/presets/`).
 Produce a table: order · raw screen · caption title · subtitle · pattern · notes. Rules of thumb:
- The first 2–3 screenshots carry most of the conversion: lead with the core value, not onboarding or login.
- One benefit per screenshot. Titles are about 2–6 words, verb- or benefit-led, readable at thumbnail size. Use `*word*` to highlight in the accent colour.
- No prices, rankings ("#1", "Best"), awards, or calls to action ("Download now") on Play assets. Name no other platforms (no "Android" on iOS, no "iPhone" on Play).
- Plan per store if needed: Play allows 8 per device type, Apple allows 10.

### 4. Write `assets.json`
See `references/config.md`, and use `examples/sample-app/assets.json` as a starting point. Put it next to the raw screenshots.

### 5. Render
```bash
pip install playwright pillow && python -m playwright install chromium   # first time only
python <skill>/scripts/render.py path/to/assets.json --out path/to/store-assets
```
Useful flags: `--only ios-iphone-6.9,play-phone`, `--locales en-US,de-DE`, `--format jpg`, `--keep-html` (keeps the HTML next to the PNG for debugging).
If Playwright is unavailable but Chrome, Chromium or Edge is installed, the renderer falls back to headless Chrome. Pillow is always required: it removes the alpha channel, which both stores reject.

### 6. Validate (always) and review
```bash
python <skill>/scripts/validate.py path/to/store-assets --config path/to/assets.json
```
Fix every **ERROR** before delivering. Explain **WARN**s to the user: they are policy or promotion-eligibility risks.
Then **look at the rendered images yourself** with your image-reading tool. Check:
- text is not clipped or too small
- the device is not cropped badly
- there is enough contrast
- nothing important sits under the centre play button on the feature graphic
- it is consistent across the set

Then check the set the way shoppers see it:
```bash
python <skill>/scripts/preview.py path/to/store-assets [--target ios-iphone-6.9] [--locale en-US]
```
Look at the `preview_*.png` it writes. Headlines must be readable at thumbnail size, frames 1–3 must explain the app on their own, and the set must hold up on both the light and dark store backgrounds.

Iterate on the config or template until it looks right. Production polish (realistic device frames, mesh backgrounds, glow/grain decor, highlight styles, floating badges) and eyebrow labels, floating callouts, props, tilted/fanned devices and panoramas are built in; follow `design-patterns.md` §2b so sets do not look naive (see `config.md` → "Visual layers"). Anything beyond those is built by copying `templates/screenshot.html` to a project-specific template and setting `"template"` in the config.

### 7. Deliver
The output folder is in fastlane layout:
- `fastlane/screenshots/<locale>/` is for `deliver` (iOS), which matches devices by pixel size.
- `fastlane/metadata/android/<locale>/images/` is for `supply` (phone, tablet, TV and Wear screenshots, `featureGraphic.png`, `icon.png`).
- `play-console-upload/` holds Chromebook and foldable shots. supply does not upload these, so they are uploaded by hand.
- `icons/AppIcon-1024.png` goes into the Xcode asset catalog. The App Store icon comes from the build, not from App Store Connect.
- `manifest.json` lists every file and its target.

Summarise for the user:
- what was produced
- which store requirements are covered and which still need the user (e.g. an iPad set if the app supports iPad, the 2027 Play foldable shots)
- the validator result

## Other asset types

- **Store copy / metadata**: write the name, subtitle, keywords, promotional text and description (Apple), or title, short and full description (Play). Respect the limits in `specs.json → metadataLimits`. Put the copy in the config's `metadata` block so `validate.py --config` checks lengths and banned phrases.
- **App preview / promo video**: you can't render video here. Produce a shot-by-shot storyboard instead (timestamps, screen, on-screen text, 15–30 s for Apple). Include the export specs from the reference files. Apple previews must be captured from the app itself.
- **In-app events (Apple) / promotional content (Play)**: the image sizes are in the reference files. Add a custom target to `specs.json` if needed. The templates scale to any size.
- **Auditing existing assets**: point `validate.py` at a folder with no manifest. It infers targets from pixel sizes and reports problems.

## Hard rules
- Never invent UI the app doesn't have, and never show features that aren't shipped (Apple 2.3.1/2.3.3, Play metadata policy).
- Never put a phone screenshot into a tablet frame or canvas. The renderer refuses; tell the user a tablet capture is needed.
- Use fictional, non-personal data in screenshots (Apple 2.3.9). Keep content appropriate for the lowest age rating (Apple 2.3.8).
- Don't use Apple or Google trademarks, badges, or other apps' content without rights.
