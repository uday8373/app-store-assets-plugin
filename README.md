# store-assets: a Claude Code plugin marketplace

Contains one plugin, **app-store-assets**: it creates App Store and Google Play screenshots,
the Play feature graphic, store icons and listing copy from your app's real screenshots.
Everything is sized to the current store specs, validated against the review rules, available in
8 style templates and exported in the fastlane layout.

## Install

In Claude Code:

```
/plugin marketplace add uday8373/app-store-assets-plugin
/plugin install app-store-assets@store-assets
```

Then install the renderer's dependencies once:

```bash
python3 -m pip install pillow playwright
python3 -m playwright install chromium
```

## Use

> Make App Store and Play Store screenshots for my app. Screens are in ./screenshots, brand colour #6d28d9.

Full documentation: [plugins/app-store-assets/skills/app-store-assets/README.md](plugins/app-store-assets/skills/app-store-assets/README.md)

## Update

```
/plugin marketplace update store-assets
```

MIT licensed. Not affiliated with Apple or Google.
