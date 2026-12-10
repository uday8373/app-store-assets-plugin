# Store screenshot best practices (ASO)

## How people actually see your screenshots
- Most users decide in a few seconds, from **search results**. On iOS, search shows the first 3 portrait screenshots, or the first landscape one, or the app preview. On Play, the first few screenshots are shown in a horizontal strip.
- They are seen at **thumbnail size** (about 1/4 to 1/3 of the screen width). Anything that isn't legible there doesn't count.
- So: **screenshots 1–3 are the ad**, and 4–10 are supporting detail for people who are already interested.

## Plan the story
1. List the app's top 3–6 **benefits** (outcomes for the user), not features. "Know exactly where your money goes" beats "Expense categories".
2. Order by what makes someone install:
   1. **Hook**: the core value proposition, ideally with the most visually striking screen.
   2. **Primary use case**: the main thing users do daily.
   3. **Differentiator**: why this app over competitors.
   4. **Secondary features and social proof** that is allowed. Apple allows real press quotes and awards you actually won. Play forbids awards and rankings in assets.
   5. **Closing**: breadth (integrations, platforms, widgets, privacy).
3. Never lead with onboarding, login, empty states, settings or permission dialogs.
4. One idea per screenshot. If you need two sentences, it's two screenshots.

## Write captions
- **Title**: 2–6 words, about 30 characters at most. Lead with a verb or the benefit: "Plan a week of meals in minutes".
- **Subtitle** (optional): one short line of support. Skip it if the title is clear.
- Use the user's language (search terms, real job-to-be-done). Captions are OCR-indexed on Apple, so including relevant keywords helps a little.
- Highlight one key word in the accent colour (`*word*` in the config).
- Keep tense and voice consistent across the set. Use sentence case, not Title Case Everywhere.
- Avoid on Play: "best", "#1", "top", "free", "download/install now", prices. Avoid on Apple: other platforms, prices, unverifiable superlatives.

## Visual design
> For a catalogue of composition patterns, typography, colour recipes and per-category directions from 37 professional sets, see `design-patterns.md`. Its §6 lists portfolio habits (laurels, ratings, third-party logos, fee claims, iPhone frames on Play) that the stores reject.

- **Contrast first**: caption text needs at least 4.5:1 contrast against the background. Test at 25% zoom.
- **Consistent system**: same layout, type scale and device position on every screenshot. Vary only the background tint or accent if you want a sense of progression.
- **Brand colour backgrounds** beat plain white. White screenshots disappear against the white store UI, and the same goes for dark mode.
- **Device frames** help the user read the screen as an app and add polish. A generic frame is fine. Frameless (`no-frame` layout) gives the UI more pixels and works well for content-heavy apps such as games, maps and photo apps.
- **Bleed** (device running off the bottom edge) lets the UI be bigger and creates a sense of continuation.
- **Panoramic sets**: one continuous background across consecutive screenshots encourages swiping. Do this in the template only if the user asks, because it constrains reordering.
- **Show real, attractive data**: populated, realistic, diverse, fictional content. Never lorem ipsum, never empty lists, never real personal data.
- **Status bar**: clean it. 9:41, full battery and signal, no notifications.
- **Dark mode**: if the app supports it, consider one dark screenshot. Don't mix themes randomly.
- **Landscape**: use it only for apps that are used in landscape (games, video, drawing). On iOS a landscape first screenshot changes the search layout to a single image.

## Device-specific sets
- iPad, tablet and Chromebook sets must show the **large-screen UI**: split views, sidebars, multi-column. Use them to show off the large-screen experience, not as stretched phone shots.
- Foldables (Play, 2027): show the unfolded experience, such as a two-pane layout or table-top mode.
- Watch (Apple and Wear OS): raw UI only, with the best complications and glanceable info.

## Localization
- Localize captions for each store locale you support, at minimum your top markets. Machine translation must be reviewed for length: German and Finnish run about 30% longer, so keep titles short.
- Localize the UI in the screenshots too. Capture the app in that language (the `{locale}` placeholder in the config handles this).
- Right-to-left languages (Arabic, Hebrew): the template mirrors automatically when the locale starts with `ar`, `he`, `fa` or `ur`. Check the result.
- Use culturally appropriate content (names, currency, imagery) in the fictional data.

## Testing and iteration
- Use Apple Product Page Optimization and Play Store listing experiments. Change one variable at a time: first screenshot, caption style, colour.
- Test for at least one full week to smooth out day-of-week effects. Watch the conversion rate (product page view to install), not just installs.
- Use custom product pages and custom store listings to match screenshots to ad campaigns or audiences.
- Refresh assets when the UI changes significantly. Outdated screenshots cause rejections and churn.

## Pre-delivery checklist
- [ ] Every asset passes `validate.py` with no errors
- [ ] First 3 screenshots tell the core story on their own
- [ ] Captions are legible at about 25% zoom, with contrast ≥ 4.5:1
- [ ] Real app UI only, with current version, clean status bar and fictional data
- [ ] Tablet sets show tablet UI
- [ ] No prices, rankings, CTAs or other-platform mentions (store-specific)
- [ ] Feature graphic: nothing important in the centre (video play button) or at the edges
- [ ] Every locale rendered and spot-checked; no text overflow
- [ ] Icon: iOS 1024 opaque, Play 512 full-square, neither pre-rounded
