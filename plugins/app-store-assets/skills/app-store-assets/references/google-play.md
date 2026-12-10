# Google Play: asset requirements

**Last verified: 2026-12-10.** Google changes large-screen and foldable requirements often. Re-check the sources below if this date is more than about 6 months old.

## App icon (hi-res, store listing)
- **512×512**, 32-bit PNG (alpha allowed), **max 1024 KB**.
- Upload a **full square**. Play applies the rounded mask (corner radius about 20% of the size) and the shadow dynamically. Don't round corners or add drop shadows yourself.
- Keep the key artwork inside the central keyline area. No badges or text like "Free", "New", "#1" or "Sale".

## Feature graphic (required to publish)
- **1024×500**, JPEG or 24-bit PNG (**no alpha**), max 15 MB.
- Shown at the top of the listing, in promotions, and as the poster of your promo video.
- **If a promo video is set, Google overlays a play button in the centre.** Keep text and key art out of the centre and away from the edges, because edges may be cropped on some surfaces.
- Use minimal, large text. Don't repeat the screenshots. Don't put critical info near the edges.

## Screenshots: general rules
- JPEG or 24-bit PNG (**no alpha**), max 8 MB each.
- Minimum side 320 px, maximum side 3840 px. The long side can't be more than **twice** the short side (max 2:1). Modern 19.5:9 phone captures such as 1080×2400 **fail** this rule. Composite them onto a 9:16 canvas, which the renderer does.
- **Up to 8 per device type.** **At least 2 screenshots** in total across device types to publish.
- Screenshots must show the actual in-app or in-game experience.

### Per device type
| Device type | Recommended size | Requirements and notes | fastlane `supply` folder |
|---|---|---|---|
| Phone | 1080×1920 (9:16) or 1920×1080 (16:9) | **4+ at ≥1080 px, 9:16 or 16:9, are needed to be eligible for promotion and recommendations.** Games: landscape 16:9 is recommended. | `phoneScreenshots` |
| 7" tablet | 1080×1920 or 1200×1920 | 4+ screenshots, 1080–7680 px per the help page, 16:9/9:16. Google's capture guide recommends 16:10 (2560×1600). Must show tablet UI. | `sevenInchScreenshots` |
| 10" tablet | 1600×2560 or 2560×1600 | Same as 7". Needed for large-screen promotion and "tablet" badging. | `tenInchScreenshots` |
| Chromebook | 1920×1080 or 3840×2160 | 4+ screenshots, **exactly 16:9**, 1920–7680 px wide. | (manual upload) |
| Foldable | inner 1:1 or 4:3 · outer 10:16 or 16:10 | **From April 2027: 3 foldable screenshots required.** Apps also need the standard 2 phone shots; games need 1 phone shot in their primary orientation. Uploads open since Nov 2026. Capture with the emulator profiles "Foldable (1:1 inner display)" and "Foldable (4:3 inner display)". | (manual upload) |
| Wear OS | ≥384×384, **1:1** | At least 1 screenshot. **App UI only: no device frame, mask, captions or transparency.** | `wearScreenshots` |
| Android TV | 1920×1080 (16:9) | Required for TV apps, plus a **TV banner 1280×720**. | `tvScreenshots` |
| Android XR / Automotive | See Play Console | Form-factor specific. Check the Console's upload dialog. | (manual upload) |

### April 2027 adaptive quality rule
By April 2027, apps must meet **Tier 3 ("adaptive ready")** of the Android adaptive app quality guidelines on foldables, or they can't publish or update. Tier 3 means filling the display without letterboxing and keeping state through rotation and fold/unfold. Games follow a large-screen baseline dated August 2027. Plan foldable screenshots alongside this work.

## Promo video
- A **YouTube URL**: public or unlisted, embeddable, not age-restricted, **no ads or monetisation**, not a playlist or channel.
- 30 seconds to 2 minutes is recommended. Landscape is recommended. Show the app within the first seconds, because many viewers don't turn sound on.
- The feature graphic is its poster, with a centre play button overlaid.

## Metadata limits
| Field | Limit |
|---|---|
| App title | 30 characters |
| Short description | 80 characters |
| Full description | 4,000 characters |

## Metadata policy and preview-asset rules (rejection risks)
These apply to the **title, icon, developer name** and, per the asset guidelines, to **screenshots, the feature graphic and video**:
- **No performance or ranking claims**: "#1", "Top", "Best", "App of the Year", "Most popular", Play Store awards or chart badges, download counts.
- **No price or promotional info**: "Free", "Sale", "Discount", "50% off", "Cashback", "Limited time".
- **No calls to action**: "Download now", "Install now", "Play now", "Try now", "Update now".
- **No misleading content**: features the app doesn't have, fake UI, imitation of other apps, unrelated celebrities or brands.
- Don't mention or show other platforms (iPhone, App Store, Apple devices).
- No emoji, repeated special characters, or ALL CAPS in the title unless it is part of the brand.
- Avoid time-sensitive content (dates, seasonal promos) in evergreen assets. Use Promotional content / LiveOps for events.
- Text in screenshots is fine, but keep it short. Screenshots shouldn't be mostly text.

## Optimisation features
- **Store listing experiments**: A/B test icon, feature graphic, screenshots, video and descriptions. Run them per locale.
- **Custom store listings**: up to 50, targeted by country, pre-registration, inactive users, Google Ads campaigns or a unique URL.
- **Promotional content (LiveOps)**: event images are 1920×1080 (16:9). Check the Console's current spec.

## Sources
- https://support.google.com/googleplay/android-developer/answer/9866151 (Add preview assets)
- https://support.google.com/googleplay/android-developer/answer/9898842 (Metadata policy)
- https://support.google.com/googleplay/android-developer/answer/13393723 (Store listing best practices)
- https://developer.android.com/google/play/requirements/screenshots-android-cli (screenshot capture guide)
- https://developer.android.com/blog/posts/google-play-adaptive-quality-standards (2027 foldable requirement)
- https://developer.android.com/docs/quality-guidelines/adaptive-app-quality
- https://developer.android.com/distribute/google-play/resources/icon-design-specifications
