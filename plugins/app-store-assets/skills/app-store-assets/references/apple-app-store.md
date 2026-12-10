# Apple App Store: asset requirements

**Last verified: 2026-12-10.** Apple adds sizes when new devices ship (usually September). Re-check the sources below if this date is more than about 6 months old.

## Screenshots

General rules:
- Upload **1–10 screenshots** per display size per localization.
- Formats are `.png`, `.jpg` or `.jpeg`. Use RGB with **no transparency or alpha channel**.
- Each image must match one of the accepted pixel sizes exactly, in portrait or landscape (swap width and height).
- You only *have* to supply the largest size per device class. Smaller sizes are scaled down from it automatically. Upload a dedicated set only if your UI differs meaningfully on that size.
- Minimum for submission: **one iPhone set (6.9" or 6.5")**, plus **one iPad set (13")** if the app runs on iPad.

### iPhone
| Display | Accepted portrait sizes (px) | Example devices | Status |
|---|---|---|---|
| 6.9" | 1320×2868, 1290×2796, 1260×2736 | 17 Pro Max, 16 Pro Max, 16 Plus, 15 Pro Max, iPhone Air | **Required** (or 6.5") |
| 6.5" | 1284×2778, 1242×2688 | 14 Plus, 13 Pro Max, 11 Pro Max, XS Max | Required if no 6.9" |
| 6.3" | 1206×2622, 1179×2556 | 17, 17 Pro, 16 Pro, 16, 15 Pro, 15 | Optional (scaled) |
| 6.1" | 1170×2532, 1125×2436, 1080×2340 | 16e, 14, 13, 12, 11 Pro, X/XS | Optional (scaled) |
| 5.5" | 1242×2208 | 8 Plus, 7 Plus | Optional (scaled) |
| 4.7" | 750×1334 | SE (2nd/3rd gen), 8 | Optional (scaled) |
| 4" | 640×1136, 640×1096 | SE (1st gen) | Optional |

### iPad
| Display | Accepted portrait sizes (px) | Status |
|---|---|---|
| 13" | 2064×2752, 2048×2732 | **Required if the app runs on iPad** |
| 12.9" | 2048×2732 | Optional (scaled from 13") |
| 11" | 1668×2420, 1668×2388, 1640×2360, 1488×2266 | Optional (scaled) |
| 10.5" | 1668×2224 | Optional |
| 9.7" | 1536×2048, 1536×2008, 768×1024, 768×1004 | Optional |

iPad screenshots must show the **iPad UI**. Stretched or framed iPhone UI is a common Guideline 2.3.3 rejection.

### Other platforms
| Platform | Sizes (px) | Notes |
|---|---|---|
| Mac | 2880×1800, 2560×1600, 1440×900, 1280×800 (16:10) | Required for Mac apps |
| Apple TV | 1920×1080, 3840×2160 | Required for tvOS |
| Apple Vision Pro | 3840×2160 | Required for visionOS |
| Apple Watch | Ultra 3: 422×514 · Ultra/Ultra 2: 410×502 · Series 10/11: 416×496 · Series 7–9: 396×484 · Series 4–6/SE: 368×448 · Series 3: 312×390 | Required for watchOS. One size is enough. Raw captures, no frames. |
| iMessage apps / sticker packs | Same as iPhone and iPad | |

## App previews (video)
- **Up to 3** per display size per localization. They autoplay muted in search results and on the product page.
- **Length 15–30 seconds**, maximum **500 MB**.
- `.mov`, `.m4v` or `.mp4`, H.264 or ProRes 422 (HQ only).
- Up to 30 fps. Stereo AAC audio track (256 kbps, 44.1 or 48 kHz).
- Resolutions (portrait; swap for landscape):

| Device class | Preview resolution |
|---|---|
| iPhone 6.9" / 6.7" / 6.5" / 6.3" / 6.1" (Face ID) | 886×1920 |
| iPhone 5.5" | 1080×1920 |
| iPhone 4.7" | 750×1334 |
| iPad 13" / 12.9" / 11" / 10.5" | 1200×1600 |
| iPad 9.7" | 900×1200 |
| Mac, Apple TV | 1920×1080 |
| Apple Vision Pro | 3840×2160 |

- Content must be **captured from the app** on device or simulator (Guideline 2.3.4). Narration, text overlays and transitions are allowed. Don't show hands interacting with a device, other apps, or content the app doesn't produce.
- Set a strong **poster frame**. It shows wherever the video doesn't autoplay.

## App icon
- **1024×1024 PNG**, no transparency or alpha channel, square corners. iOS applies the mask, so don't round it yourself.
- It ships in the app binary (asset catalog), not uploaded in App Store Connect. Since iOS 18 you can also provide dark and tinted variants, and Icon Composer (Liquid Glass) layered icons on iOS 26 and later.
- Keep it simple and recognisable at 60 px. Avoid text and photos. Don't use Apple hardware or UI imagery.

## Metadata limits
| Field | Limit |
|---|---|
| App name | 30 characters |
| Subtitle | 30 characters |
| Promotional text | 170 characters (editable without a new version) |
| Description | 4,000 characters |
| Keywords | 100 bytes, comma-separated, no spaces needed after commas |
| What's New | 4,000 characters |

## Review Guideline 2.3 (Accurate Metadata): what gets rejected
- **2.3.1**: no hidden or undocumented features. Metadata must reflect the real app.
- **2.3.3**: screenshots must show the app **in use**, not just title art, a login page or a splash screen. Text and image overlays are fine. Each device size must show the app on that device.
- **2.3.4**: previews must be screen captures of the app itself. Narration and overlays are allowed.
- **2.3.7**: no keyword stuffing, competitor or trademarked app names, or pricing info ("free", "50% off") in the name, subtitle, keywords or screenshots. The name is limited to 30 characters.
- **2.3.8**: metadata (icon, screenshots, previews) must be suitable for a 4+ audience even if the app is rated higher.
- **2.3.9**: you must have rights to everything shown. Use fictional account and user data, not real people's.
- **2.3.10**: don't mention or show other mobile platforms (Android, Google Play) or their devices, icons or UI.
- Also avoid Apple product images or names used as endorsements, the Apple logo, and "Apple Design Award" style badges unless you won and follow Apple's marketing guidelines.

## Optimisation features
- **Product Page Optimization**: A/B test up to 3 treatments of icon, screenshots and previews against the original.
- **Custom Product Pages**: up to 70 alternate product pages (raised from 35 in 2025), each with its own screenshots, previews and promotional text, and a unique URL for ads and campaigns. Also usable as targets for keyword-matched search results.
- **In-app events**: event card image **1920×1080 (16:9)** and event details image **1080×1920 (9:16)**, or video (15–30 s). Event name 30 characters, short description 50, long description 120.

## Sources
- https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications
- https://developer.apple.com/app-store/review/guidelines/#accurate-metadata
- https://developer.apple.com/app-store/product-page/
- https://developer.apple.com/design/human-interface-guidelines/app-icons
