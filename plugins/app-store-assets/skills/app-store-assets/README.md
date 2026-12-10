# App Store Assets: a Claude skill

Creates Apple App Store and Google Play listing assets from your app's real screenshots:
captioned marketplace screenshots in every required size, the Play feature graphic, store icons,
captions and metadata text. Everything is checked against the current store specs and review rules,
and exported in the fastlane layout, ready to upload.

- Every size the stores take: iPhone 6.9"/6.5"/6.3"/6.1"/5.5", iPad 13"/11", Mac, Apple TV, Vision Pro, Watch;
  Android phone, 7"/10" tablet, Chromebook, foldable, TV and Wear OS; feature graphic, TV banner and icons
- 8 style templates (`aurora`, `daylight`, `midnight`, `pastel-pop`, `editorial`, `bold-block`, `frameless`, `spotlight`),
  each one built from your brand colour, plus a gallery that shows your app in all of them
- Realistic device frames, mesh backgrounds, floating stat cards, callouts, tilted/fanned phones, panoramas
- Localized captions and per-store locale codes
- A validator for sizes, alpha, counts and file size, plus caption linting for wording the stores reject
- A preview of the first screenshots at App Store search-result size

## Requirements

Rendering runs on your machine with a headless browser:

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
```

Python 3.9+. Without Playwright, the renderer falls back to an installed Google Chrome or Chromium.
The validator needs only the Python standard library.

## Install

**Claude Code (plugin)**, if this repo is published as a plugin marketplace:

```
/plugin marketplace add uday8373/app-store-assets-plugin
/plugin install app-store-assets@store-assets
```

**Claude Code (manual):** copy this folder to `~/.claude/skills/app-store-assets` (all your projects)
or to `<project>/.claude/skills/app-store-assets` (one project).

**Claude apps (claude.ai):** Settings → Capabilities → Skills → Upload, and choose `app-store-assets.zip`.
The specs, design guidance, copywriting and validation all work there. Rendering needs a browser in the
sandbox, so for full rendering use Claude Code.

## Use

Ask Claude in plain words, for example:

> Make App Store and Play Store screenshots for my app. Screens are in ./screenshots, icon is ./icon.png.
> It's a habit tracker, brand colour #6d28d9, English and German.

Claude plans the story with you, shows your screens in every style template so you can pick one,
then renders, validates and previews the set. Other requests: "check my store screenshots against
Apple and Google rules", "make a Play feature graphic", "write App Store captions for these screens".

To run the scripts yourself:

```bash
python3 scripts/gallery.py assets.json --out store-gallery        # compare style templates
python3 scripts/render.py  assets.json --out store-assets         # render everything
python3 scripts/validate.py store-assets --config assets.json     # check against store specs
python3 scripts/preview.py  store-assets                          # search-result size preview
```

`examples/sample-app/assets.json` is a complete example; `references/config.md` documents every option.

## Keeping it current

Store requirements change. `specs.json` and the reference files carry a "last verified" date
(currently 2026-12-10). Ask Claude to "check the store specs are still current" to re-verify them
against Apple's and Google's official pages.

## Notes

Not affiliated with or endorsed by Apple or Google. App Store, iPhone and iPad are trademarks of Apple Inc.;
Google Play and Android are trademarks of Google LLC. The design reference describes common patterns
and links to its public sources; it contains no copied artwork.

MIT licensed. See `LICENSE`.
