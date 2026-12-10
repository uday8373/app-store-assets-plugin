# Store screenshot design patterns (from real-world designs)

**Studied: 2026-12-10.** This file comes from reviewing all 37 shots on Dribbble's [app-store-graphics tag](https://dribbble.com/tags/app-store-graphics). They are professional ASO screenshot sets for fintech, health, productivity, utilities, media, education, games, travel and AI apps. Shot numbers like [S7] refer to the source list at the end.

The rules below are generalised in our own words. **Never copy a specific shot's layout, artwork, illustrations or copy.** Use the patterns as vocabulary, and build each app's set from its own brand and UI.

Read this file when planning a set (workflow step 3) and choosing a look. Read `best-practices.md` for strategy, and the store reference files for hard rules.

---

## 1. What the strongest sets have in common

1. **One idea per frame, written as a benefit.** Typically 2–5 words, verb-led ("Track every dollar", "Scan it, unveil the makeup"), with an optional one-line subline.
2. **Large, heavy headlines.** Weights 700–900 and tight leading (1.0–1.1). The headline cap height is about 5–8% of the canvas width, so it is still readable in a search-results thumbnail.
3. **One key word highlighted.** A second colour, or a highlighter bar behind the word, marks the payoff word ("Trade *with conviction*", "Plan your *day*"). This skill supports it with `*word*`.
4. **A single colour system per set.** Either one saturated brand colour throughout, or a deliberate progression (gradient hue shifting frame by frame [S7], or a pastel per feature [S20]).
5. **The device runs off the bottom edge.** Seen in about 20 of 37. It lets the UI be bigger and makes the set feel continuous (`"bleed": true`).
6. **Something breaks the frame.** A UI card, food photo, emoji, 3D object or character overlaps the device edge or the next screenshot. This adds depth and draws the eye to the feature [S2, S4, S12, S25, S36].
7. **The first frame differs from the rest.** It carries the brand: logo, hero photo, the core promise, or proof such as a rating or user count. The remaining frames each demo one feature.
8. **Realistic, populated UI.** Real-looking names, amounts, photos and charts. There are no empty states, and onboarding or login screens are never shown.
9. **Designers check the set in context.** 7 of 37 [S9, S11, S16, S20, S23, S26, S30] present the set inside a mock App Store search result or product page. Do the same as a QA step (see §7).

## 2. Composition patterns (catalogue)

| # | Pattern | What it looks like | Best for | Seen in | How to build it here |
|---|---|---|---|---|---|
| P1 | **Caption over device** (default) | Centred 2-line headline and subline at the top; one phone below, usually bleeding off the bottom | Everything; the safest choice | S7, S8, S16, S20, S23, S36 | `layout: caption-top`, `bleed: true` |
| P2 | **Caption under device** | Phone first, headline at the bottom (sometimes mixed within one set for rhythm) | Visual or UI-heavy apps where the screen is the hook | S10, S22 | `layout: caption-bottom` (per screen) |
| P3 | **Panorama / continuous canvas** | One background, photo or even a phone spans the boundary between two frames, inviting a swipe | Brand-forward sets, lifestyle and media | S3, S5, S6, S10, S15, S29, S37 | **Built in**: top-level `panorama` (background spanning `count × width`, plus `elements` placed in frame units, e.g. a device at `x: 3.0` straddles frames 3–4). Use `hideDevice` on the spanned frames. |
| P4 | **Hero first frame** | Frame 1 is brand-led: logo, oversized promise, lifestyle photo or rating, with a smaller phone | Apps with a strong brand or social proof | S1, S6, S14, S24, S25 | Per-screen background and caption. **Apple 2.3.3: still show real app UI in the frame.** |
| P5 | **Floating callout / exploded UI** | A UI component (card, notification, chart) lifted out of the screen, enlarged and shadowed, sometimes with a dashed magnifier line | Pointing at the exact feature the caption names | S4, S7, S22, S27, S28, S36 | **Built in**: `callouts: [{crop: [x,y,w,h], scale, dx, dy, outline}]` lifts a region of the screenshot out of the screen. |
| P6 | **Props breaking the frame** | Real objects, food, emoji, 3D icons or characters overlapping the device edge | Consumer, health/food, education, kids | S2, S12, S18, S19, S25, S36 | **Built in**: `props: [{image or text, x, y, width/size, rotate, layer}]`; transparent PNGs or emoji, front or behind the device. |
| P7 | **Tilted or fanned devices** | Phone rotated 5–15°, or 2–3 phones overlapping and fanned | Showing several screens or depth | S7, S24, S29 | **Built in**: `tilt` (degrees) and `devices: [{screen, x, y, rotate, scale, layer}]` for fanned extra phones. |
| P8 | **Feature checklist frame** | A list of 4–7 features with ✓ icons (or ✗ for "no fees" style comparisons) | First or last frame; feature-rich utilities | S4, S14, S30 | Caption-only frame with HTML list, or a dedicated template |
| P9 | **Social proof frame** | Testimonial cards, rating and stars, user counts, press logos | Last frame (Apple only, verified claims) | S3, S4, S25 | ⚠️ See §6. Avoid on Play. |
| P10 | **Big number** | One huge stat or value as the visual hero ("1,978 kcal", "4.5 g") | Health, finance, tracking | S1, S12, S25 | Caption title can be the number; or custom layer |
| P11 | **Pill or eyebrow caption** | A short label in a pill or small caps above the headline ("Summarize" → "Get key points"); or a one-word verb in a pill ("View", "Add", "Get") | Feature-per-frame sets, consistent rhythm | S1, S12, S15, S36, S37 | **Built in**: `caption.eyebrow` plus `theme.eyebrowStyle` (`pill` or `text`). For a pill around the headline verb itself, use a custom template. |
| P12 | **Device-free / illustrated** | Characters and scenes instead of phones; the UI is the game art | Games, kids apps | S18 | `layout: no-frame` or custom; game UI must still be real gameplay |
| P13 | **Companion device** | Apple Watch, lock screen, widget or notification shown alongside the phone | Apps with widgets, watch app, reminders | S31, S36 | Separate raw captures; a watch can be a `props` image or a `devices` entry |
| P14 | **RTL set** | Everything mirrored for Arabic: right-aligned captions, UI mirrored | Arabic, Hebrew, Persian and Urdu locales | S35 | Automatic for `ar`, `he`, `fa`, `ur` locales |

**Choosing:** default to P1 with bleed for the whole set. Add **one** accent pattern (P5 or P6) to make it distinctive. Use P4 or P8 only for frame 1 or the last frame. P3 is high-effort and high-impact, so reserve it for brands that ask for it. Don't stack three or more patterns in one frame; the strong sets stay simple.

## 2b. Production polish (what separates pro sets from naive ones)

The default template already does these; keep them on unless the brand calls for flat:
- **Real device frames**: a metal rim with highlight, black glass bezel, side buttons, a faint screen glare and a three-layer shadow (contact, mid, ambient). Flat black rectangles read as a wireframe. Use `theme.deviceFinish` (graphite on colour, titanium/silver on dark, white on light pastel).
- **Backgrounds with depth**: a mesh gradient (`theme.mesh`) instead of a two-stop linear one, a glow behind the device, and 15–25% grain. Use one structural decor (rings, grid or dots) on at most a frame or two.
- **Display typography**: 8+ u titles, weight 800, tight tracking (−0.03em), line-height ~1.04, one highlighted word in a pill, marker or gradient (`theme.highlight`), plus a small uppercase eyebrow.
- **Floating UI, not clip art**: depth comes from badges/stat cards and callouts made of the app's own UI. Emoji or crude drawn props look amateur; use props only with real, high-quality transparent art.
- **Raw captures matter most**: realistic content (real food photos, real names, real numbers) in the app screens. Placeholder blocks undo all of the above.
- **Glass badges** only read well where the background behind them is dark or busy; on white app UI use `light` or `dark`.

Ready-made combinations of these choices live in `templates/presets/` (see `config.md` → Presets); `scripts/gallery.py` renders an app in all of them for comparison.

## 3. Typography

- **Headline**: bold geometric or grotesk sans (SF Pro, Inter, Manrope, Poppins and similar), weights 700–900. Use sentence case for friendly apps. ALL CAPS condensed suits utilities and tools [S11, S33], but use it sparingly.
- **Two-tone headline**: base colour plus accent for the payoff word or phrase, the most common emphasis device. The alternative is a highlighter bar behind the word [S21, S34].
- **Eyebrow**: small, tracked-out caps or a pill label naming the feature, above a benefit headline [S1, S15].
- **Rhythmic one-word verbs**: "Plan / View / Add / Get" across frames make a set scannable [S36, S37]. The same goes for stacked triplets ("Smarter. Faster. Travel." [S16]).
- **Subline**: about 45–55% of the headline size, regular or medium weight, 70–85% opacity, at most 2 lines.
- **Alignment**: centred is dominant in portrait. Left-aligned works for editorial or premium looks [S3, S4]. Never justify.
- **Length budget**: if a headline needs more than 2 lines at full size, cut words instead of shrinking it. Localized versions run about 30% longer.

## 4. Colour and background

| Approach | Effect | Seen in | Watch out for |
|---|---|---|---|
| Saturated solid brand colour | Stands out against the white or dark store UI | S1 (lime), S9 (red), S21 (orange), S36 (royal blue) | Text contrast. Use white or black text only. |
| Gradient, hue-shifting per frame | Progression, invites swiping | S7, S8, S27 | Keep the hue family tight (2–3 neighbours) |
| Pastel per feature | Friendly; each feature gets its own colour | S20, S28, S30 | Can look disjointed. Keep type colour constant. |
| Light neutral and brand type | Premium, calm (fintech, productivity) | S3, S4 | Blends into the light-mode store. Use device shadow or coloured cards. |
| Dark and a neon accent | Pro, media, AI, sports, night use | S10, S15, S24, S29 | Blends into the dark-mode store. Use an accent glow or colour edge. |
| Photo background | Lifestyle, travel, mood | S6, S10, S14 | Darken or blur behind text. Licence the photo. |

Theme recipes for this skill's `theme` (starting points, not copies):
- **Bold fintech**: `background: #0b0b0b`, `accent: #d4ff3a`, `textColor: #fff`
- **Calm productivity**: `background: linear-gradient(180deg,#f6f7fb,#e9ecf5)`, `textColor: #0f172a`, `accent: #6d28d9`, `deviceColor: #1f2937`
- **Fresh health/food**: `background: linear-gradient(165deg,#e8f9ee,#c9f0d6)`, `textColor: #0b3d2e`, `accent: #16a34a`
- **Energetic consumer**: `background: linear-gradient(165deg,#ff7a18,#ff3d54)`, `textColor: #fff`, `accent: #fff3b0`
- **Night media/AI**: `background: radial-gradient(120% 80% at 50% 0%,#3b0a1e,#0b0b10)`, `textColor: #fff`, `accent: #ff4d6d`

## 5. Category playbook (what tends to work)

| Category | Typical direction |
|---|---|
| Fintech / banking | High contrast (black + neon, or deep blue/violet); big-number frame; security frame; real-looking but fictional amounts |
| Health / food / nutrition | Light fresh greens or peach; food photography breaking the frame; big calorie or score numbers; chips for nutrients |
| Productivity / notes / planners | Light neutral or one brand colour; exploded task cards; checklist frame; widgets and lock-screen notification frame |
| Utilities (converter, scanner, keyboard, remote) | One saturated colour; format chips or tool tiles floating; ALL-CAPS feature names; before/after |
| Media / music / video | Dark with glow; panorama; lifestyle photo; caption under device |
| AI tools | Show the input → output transformation in one frame; one-word verb headlines; avoid generic "AI" buzzwords as the only message |
| Education / kids / games | Illustrated characters and props; playful type; device-free frames allowed; show real gameplay or content |
| Travel / navigation / logistics | Map UI hero; photo collages; gradient progression; real-time tracking callout |

## 6. Compliance red flags seen in the gallery (don't copy these)

Dribbble shots are portfolio pieces, and many would be **rejected or risky in the real stores**:

| Seen | Why it's a problem | Do instead |
|---|---|---|
| Laurel badges ("#1", "Owner's Choice", "Ultimate tool", "Hundreds of users"), star ratings, "2M users", "50M+" [S2, S7, S11, S16, S25, S33] | **Play forbids** performance or ranking claims and store ratings in graphics. Apple requires claims to be accurate and verifiable. | Drop them on Play. On Apple, only use real, current, verifiable numbers or press quotes. |
| Third-party logos: streaming services, TV brands, sports leagues, payment brands, review sites [S3, S21, S24, S27, S29] | Trademark and IP: needs rights or licences (Apple 2.3.9, Play IP policy) | Generic icons, or your own integrations shown only as they appear in the app, with permission |
| Money and fee claims ("Get up to $400", "Zero fee", "No monthly fees") [S1, S14] | Price or promotional wording. Play rejects it in graphics; Apple 2.3.7. | State the benefit without price or promo terms, or keep it in the description |
| iPhone frames and iOS status bars on "iOS & Google Play" sets [S10, S15, S29, S36] | Play: other-platform imagery | Render Play sets from Android captures with a neutral or Android frame (`images["play-phone"]`) |
| Stock people photos [S1, S10, S14, S22] | Need licences. Medical apps imply outcomes. | Licensed or owned imagery only. Avoid before/after health claims. |
| Very small UI text and dense collages [S13, S19] | Unreadable at thumbnail size | One focal point per frame |
| More than 10 frames, mixed sizes, presentation boards [S13, S17] | Not uploadable. These are case-study layouts. | Exact store sizes per `specs.json` |

`validate.py --config` flags many of these phrases automatically. Logos and photos need a human or visual check.

## 7. QA: preview the set at real store size

Designers validate sets inside a mock store listing. After rendering, run:

```bash
python3 <skill>/scripts/preview.py <out_dir> [--target ios-iphone-6.9] [--locale en-US]
```

This writes `preview.png`: the first 3 screenshots at search-result thumbnail size, on both a light and a dark store background, plus the full set as a strip. **Look at it**, and check that:
- each headline is readable at thumbnail size
- frames 1–3 alone explain the app
- the set holds up on both backgrounds
- consecutive frames feel like one family

## Sources (all 37 shots reviewed)

| Ref | Shot |
|---|---|
| S1 | [Tilt fintech](https://dribbble.com/shots/26782299-Tilt-Fintech-App-Store-Graphics) |
| S2 | [Calorie tracker](https://dribbble.com/shots/27841472-App-Store-Screenshots-Design-Calorie-Tracker-App) |
| S3 | [Edge Hound trading](https://dribbble.com/shots/27371840-App-Store-Screenshots-for-Edge-Hound) |
| S4 | [To-do / habit app](https://dribbble.com/shots/27818364-App-Store-Screenshot-Design-for-iOS-Apps-UI-UX-ASO) |
| S5 | [Productivity redesign](https://dribbble.com/shots/27800732-Productivity-App-Store-Play-Store-Screenshot-Redesign) |
| S6 | [Pool photo exchange](https://dribbble.com/shots/6632315-Pool-Photo-Exchange) |
| S7 | [Global Flow logistics](https://dribbble.com/shots/27131124-Global-Flow-Logistics-App-Interface-Design) |
| S8 | [Novel financial](https://dribbble.com/shots/21432373-Novel-Financial-App-Store-Graphics) |
| S9 | [PDF converter](https://dribbble.com/shots/18968112-App-Store-Screenshots-PDF-Convertor) |
| S10 | [AI music / radio](https://dribbble.com/shots/27326903-App-Screenshots-iOS-Google-Play-Store-Feature-graphic) |
| S11 | [Grammar checker](https://dribbble.com/shots/18949265-App-Screenshots-App-Mockups) |
| S12 | [AI calorie tracker](https://dribbble.com/shots/26954590-ASO-Graphics-AI-Calorie-Tracker) |
| S13 | [ASO portfolio board](https://dribbble.com/shots/26085130-ASO-Design-App-Screenshots-Play-Store-App-Store) |
| S14 | [Money transfer](https://dribbble.com/shots/25714431-App-Store-Screenshots-iOS-Android) |
| S15 | [AI notes / recordings](https://dribbble.com/shots/27260635-App-Screenshots-App-Store-Play-Store-Feature-Graphic) |
| S16 | [GPS navigation](https://dribbble.com/shots/27361699-App-Store-Screenshots-GPS-Navigation-App) |
| S17 | [Education case study](https://dribbble.com/shots/27559663-Education-App-UX-UI-Design) |
| S18 | [Hair salon game](https://dribbble.com/shots/27785000-Hair-Salon-App-Store-Play-Store-Screenshot-Design) |
| S19 | [Keyboard](https://dribbble.com/shots/20141578-AppStore-GooglePlay-Screenshots-Keyboard) |
| S20 | [Sticky notes](https://dribbble.com/shots/27347059-App-Store-Screenshots-Sticky-Notes-App) |
| S21 | [Subscription manager](https://dribbble.com/shots/27221194-App-Store-Screenshots-Subscription-Manager-App) |
| S22 | [Skin tracker](https://dribbble.com/shots/27358702-App-Store-Screenshots-Moles-Skin-Tracker) |
| S23 | [Plant identifier](https://dribbble.com/shots/27347129-App-Store-Screenshots-Plant-Identifier-App) |
| S24 | [TV remote](https://dribbble.com/shots/26469722-Screenshots-for-Remote-App) |
| S25 | [Food scanner](https://dribbble.com/shots/27253653--App-Store-Screenshots-Design-for-Food-Scanner-Nutrition-Mob) |
| S26 | [Mood mascot app](https://dribbble.com/shots/25361736-Buddy-Moody-App-Store-Screenshots-Design-ASO-Marketing) |
| S27 | [Invoice maker](https://dribbble.com/shots/18961584-App-Screenshots-App-Store-Mockups) |
| S28 | [Image converter](https://dribbble.com/shots/18961649-App-Store-Graphics-Mockups) |
| S29 | [Sports scores](https://dribbble.com/shots/27260792-App-Screenshots-iOS-Google-Play-Store-Feature-graphic) |
| S30 | [AI daily planner](https://dribbble.com/shots/27347159-App-Store-Screenshots-AI-Daily-Planner-App) |
| S31 | [Shift-work calendar](https://dribbble.com/shots/27275900-App-Screenshots-iOS-Google-Play-Store-Feature-graphic) |
| S32 | [GPS icon (icon promo)](https://dribbble.com/shots/27904943-GPS-Navigation-Icon-Design) |
| S33 | [Paraphrase tool](https://dribbble.com/shots/18961564-App-Store-Screenshots-App-Mockups) |
| S34 | [Essay writer](https://dribbble.com/shots/18961664-App-Store-Graphics-App-Mockups) |
| S35 | [Arabic laundry app (RTL)](https://dribbble.com/shots/27260767-Get-App-Screenshots-iOS-Google-Play-Store-Feature-graphic) |
| S36 | [School planner](https://dribbble.com/shots/27260797-App-Screenshots-iOS-Google-Play-Store-Feature-graphic) |
| S37 | [School planner (variant)](https://dribbble.com/shots/27408003-Play-Store-App-Store-Screenshot-Design) |
