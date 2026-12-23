# Desk portfolio design system · v2 "Field broadcast"

A design system for a 3D desk portfolio (Three.js, GSAP, Vite): the camera sits down at a desk, the monitor plays web projects, the phone turns over to show mobile projects. v2 replaces v1's dark "cyberpunk HUD" with a direction rebuilt from how Arknights: Endfield actually presents itself: a pale studio set, imagery first, hairline detail, one yellow slab, heavy serif title cards, and motion that is edited like film.

Everything here is original. It borrows principles, proportions and timing, never the game's logo, wordmark, emblems, fonts, characters, art, CJK marks or taglines.

## 1. What changed from v1, and why
v1 read as "make it cyberpunk": a dark UI full of bordered boxes, hazard stripes and yellow everywhere. Looking again at official frames showed the opposite:

| v1 assumption | What the source actually does | v2 rule |
|---|---|---|
| Dark, neon, boxed | Mostly pale grey studio sets with soft fog; dark only for night or broadcast footage | **Survey** (light) is the default theme; **Night** is for the 3D room and footage |
| UI is the hero | The picture (character, world) is the hero; UI is thin overlay | Hairlines, 10px mono, empty air. The scene leads |
| Yellow accents on many things | Yellow is one big diagonal slab, a few slashes, a small tab | Yellow as a fill only, about 8% of a screen |
| One condensed display font | Three voices: a heavy high-contrast serif for title cards, a heavy geometric sans for bracket titles, a thin sans for names and UI | Bodoni Moda + DM Sans + JetBrains Mono |
| Hard cuts and flicker | Cuts, then long soft settles with depth, focus pulls, letterbox | Shot choreography (section 7) |

## 2. Research notes
**Seen first-hand (official images):** YouTube thumbnails for the gameplay preview, operator footage, the year-end promo and a version trailer; the character-screen frames shown in community uploads of the in-game menus; the Steam store trailer frame.
- Character screen: light grey studio with a plus/dot lattice and faint sketch line art behind the character; translucent dark-grey panels on the left (thin large name, a stats grid with square glyphs, round skill badges, small tags); a signal-yellow slab on the right cut at a steep angle, holding huge vertical studio lettering and big level numerals.
- Title treatments: a light-weight eyebrow line with a small coloured glyph, then a heavy title held in thick square brackets, a thin red line under it, and a wide-tracked tiny tagline. Promo art uses a heavy Didone-style serif for the main title over a hatched, outlined ghost word, white fog rising from the bottom, yellow diagonal slashes at the corners and crosshair tags on hairline leaders.
- Broadcast frames: letterbox bars, a LIVE dot, scanlines, chromatic fringing, subtitle line, ruler ticks numbered 01 to 07 on the right edge, concentric circles, barcodes, plus-mark grids.
- Per-release accent colours change (yellow, red, blue) while the neutral set stays.

**Read (press and players):** reviewers single out the character-screen transitions ("eye candy") and fluid camera work, a restrained palette ("the right amount of colour against a hundred shades of grey"), menus that feel like a control panel, and screens that each get their own transition shot.

**Not seen:** I could not play the trailers or gameplay videos from my environment (playback is blocked), and the official site would not render there. The motion spec is reconstructed from stills, frame-by-frame-looking thumbnails and written descriptions. Treat timings as a strong starting point to tune against the real footage.

## 3. Colour
Two themes share token names.
- **Survey** (default): `bg-000` #e9eaeb studio grey, `bg-100` paper, `ink-100` near-black. Hairlines `line-100`, meaningful borders `line-200` (3:1).
- **Night**: the room at night and any footage. Same roles, inverted.
- **Signal** #f2e205 is a fill: the slab, slashes, the tab, the progress tip. On survey never as text; use `signal-ink` if yellow must be a line or text.
- **Flare** red is broadcast: LIVE, the underline under a bracket title, the cut. **Band** blue is an optional per-project family strip. **Valid** cyan means live or sent.
- **Panel** is translucent grey over imagery (no blur); `panel-solid` is its contrast reference and fallback.
- **Fog** is the one allowed fade: atmosphere over imagery so titles sit in clean air. Never on UI.

All text pairs meet 4.5:1 (ink-300 is for 24px+ or 12px on `bg-100` only; micro text is decorative).

## 4. Type
- **Bodoni Moda 800 to 900** (`cine-hero`, `cine-l`, `cine-s`): chapter cards and the loader line. Upper case for hero and small caps lines. The serif is what makes it feel like a film title, not a dashboard.
- **DM Sans** carries everything else: 800 tight for bracket titles (`title-xl`, `title-l`), 300 for roster names (`name`), 400 for body, 600 tracked caps for `label`, 700 for big numerals (`data-xl`). You picked DM Sans before; it now spans from thin to heavy instead of pairing with Syne. Syne is dropped: its quirky wide shapes fight the serif.
- **JetBrains Mono** for `data` (timecodes, counters) and `micro` (HUD texture).
Rule: one heavy thing per shot. If the serif hero is on screen, no bracket title, and the other way round.

## 5. Layout and framing
- Think in shots, 16:9 first. Keep a safe area inset of `space-7` (desktop) or `space-5` (phone) for the HUD.
- Titles live in the lower-left third; the slab lives on the right edge; the ruler on the right edge.
- Inside the monitor: 12-column grid, max `layout-max`, 24px gutters.
- Diagonals all use `slab-angle` (62deg). Hatches run at the same angle.
- Corners: hard edges, with notches (`cut-s`, `cut-l`) on buttons and panels via clip-path.

## 6. Components
Shots: **ChapterCard**, **TitleCard**, **Broadcast**, **Loader**. Motion: **ShotCut**, **MotionSpec**. HUD: **HudFrame**, **RulerNav**, **SceneLabel**. Panels: **Slab**, **StatPanel**, **DossierCard**, **ContactPanel**. Device: **PhoneDeck**. Controls: **Button**, **KeyPrompt**. Foundations: **Patterns**. Each card's README covers anatomy, timing and rules. All previews replay on click.

## 7. Motion: edited like film
1. **Cut, then settle.** Moving between places starts with a hard cut: one `bg-200` frame and a 7px red/cyan split that settles in `dur-cut`. Then a long `ease-settle` (expo out).
2. **Depth by speed.** Background layers start at 1.06 to 1.2 scale and settle over `dur-camera`; titles over `dur-shot`; hairlines over `dur-line`, 24ms apart. That difference in speed is the camera push.
3. **Focus is motion.** Titles and cards rack from 10px blur to sharp as they arrive and go soft as they leave. In Three.js, pair it with a depth-of-field pass whose focus distance animates to the target over `dur-camera`.
4. **Letterbox for moments.** Bars slide in for the intro, chapter cards and demo playback, and out when the visitor takes control.
5. **Exits are short.** 360ms with `ease-exit`.
6. **Stillness after landing.** Nothing loops except the clock, the LIVE dot, and an idle camera drift under one degree over `dur-drift`.

Durations: frame 42ms, cut 120ms, ui 240ms, line 640ms, shot 1000ms, title 1600ms, camera 1800ms, drift 9000ms. Eases: settle (expo.out), pan (expo.inOut), exit (expo.in), ui (power3.out), drift (sine.inOut). GSAP recipe in MotionSpec. GSAP 3.13+ makes SplitText and ScrambleText free to use.

**Reduced motion:** no flash, split, blur, parallax or drift; 200ms fades; the camera cuts instead of flying.

## 8. The 3D scene
- **Set dressing:** pale grey room by day (survey), dark room at night; the user chooses or it follows the local clock. Fog in the scene matches `fog`.
- **Wall glow:** the RGB strip samples the monitor's average colour but is clamped to low saturation in survey, so yellow and red remain UI colours.
- **Camera path:** intro is a letterboxed dolly toward the desk (Broadcast), then a chapter card, then the sit-down (`dur-camera`, `ease-pan`), HUD fades in.
- **Hotspots:** SceneLabel on the monitor and phone; RulerNav stops map to camera positions.
- **Monitor:** DossierCards; opening one cuts to TitleCard over the live iframe in a Broadcast frame with LIVE.
- **Phone:** flips face-up in `dur-camera`, screen lights after it faces the camera, then PhoneDeck.

## 9. Voice
Short, concrete, slightly technical, never fake military. Labels are verbs ("Open live demo", "Skip intro"). HUD flavour (coordinates, camera codes) is decoration and never the only place a fact appears.

## 10. Accessibility
Visible focus ring on everything, keyboard paths for the ruler and phone, Skip on the intro, mute toggle, subtitles for every video, reduced-motion branch, 44px+ targets, no information in `micro` alone.

## 11. Open questions
- Your wordmark: `DESK/01` is a placeholder.
- Day and night: should the theme follow your clock (UTC+8) or be a toggle?
- Project accents: keep everything yellow, or give client work the blue band?
