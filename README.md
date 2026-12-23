# Ethan Leones · Desk 01

Live at **https://noicetiful.github.io**

A 3D desk portfolio (Vite + TypeScript + Three.js + GSAP). It opens on the desk in the dark, and the light comes on. Then each thing on it is a chapter: the **monitor** for web projects, the **phone** for mobile projects, the **tablet** for about me.

The desk is a model of the real one, built in Blender (`blender/`), with its lighting painted into pictures so the browser has nothing to light.

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # type-check + production build into dist/
npm run tokens     # regenerate src/styles/tokens.css from design/tokens.json
```

`npm run deploy` builds the site and puts it live from the `gh-pages` branch. Pushing to `main` alone does not change the live site. The address used by link previews is set in `scripts/deploy.sh`.

## What phase 1 covers

| Plan beat | Status |
|---|---|
| Loader | Counter, progress bar and stage labels driven by the real load steps (fonts, set, screens). On a first visit the lit pictures download after it, while the desk is still dark. |
| Opening | The desk in the dark, letterboxed. The light bar and the tablet come on, the camera leans back, and WELCOME is simply there with the name and role under it. **Skip intro** from the first frame (or Esc), and any click or key skips it once the desk is showing. Plays once; `?intro` replays it. |
| Choose | Labels pinned to the monitor, phone and tablet. The pins send out a slow ring until you point at them; hover wipes the tag yellow, brightens that screen and slows the idle sway; cursor parallax uses `gsap.quickTo`. The phone buzzes now and then. Clicking the light bar on top of the monitor switches it. |
| Monitor | Camera dollies until the screen fills the view, then the DOM takes over with the web projects (DossierCards). The 3D screen texture shares the overlay's layout, so the handover lands on the same picture. |
| Phone | Phone lifts off the mat to face the camera, the screen wakes, then the PhoneDeck takes over (the cards follow your finger or mouse, or ← →). |
| Tablet | The tablet lifts and turns on its side (upright on phones) with its screen off, then the About me page lights up on it: picture, bio, facts, résumé. |
| Contact | Opened from the menu: the camera leans in, the light bar and the monitor go off, and the note is the last thing lit. |
| Navigation | State machine (`loading → intro → choose ⇄ monitor / phone / about / contact`), menu tabs (arrow keys), Esc and a back chip, browser Back/Forward via `#monitor` `#phone` `#about` `#contact`, deep links. |
| Access | Reduced motion: no opening, camera cuts under a 200ms fade, no drift or parallax. Keyboard: Tab between the labels, Enter opens, Esc backs out. Screen-reader announcements on each state. |
| Small motion | One gesture for everything you press: a colour wipes in at the angle of the logo mark. The yellow menu tab slides, and the key you press goes down on screen. No gradients. |

Not in phase 1 (by plan): live iframes on the monitor and the seamless zoom handover to them (phase 2), the phone unlock gesture (phase 2), screen-driven RGB light, bloom, depth of field and sound (phase 5), SplitText titles, custom cursor and 2D fallback (phase 6).

## Structure

```
design/                  v2 "Field broadcast" design system: tokens.json + README (source of truth)
blender/                 the desk itself, and web.sh which writes public/desk/
scripts/build-tokens.mjs tokens.json → src/styles/tokens.css
scripts/deploy.sh        builds and publishes the site
src/
  main.ts                the director: states, loader, labels, hover, keys, history
  motion.ts              duration and ease tokens for GSAP, reduced-motion flag, shot helpers
  state/machine.ts       the state machine (enter/exit per state, awaits timelines, queues requests)
  scene/World.ts         renderer, camera and frame loop
  scene/Desk.ts          loads public/desk/, fades the light bar, draws the three screens
  scene/CameraRig.ts     camera shots, flyTo, fit-to-screen, drift and parallax
  scene/Picker.ts        raycast hover and click
  ui/overlays.ts         monitor list, phone deck, about me, contact, clocks
  content/projects.ts    projects and their stories (problem, what I did, how it turned out), about me and contact links
  styles/                tokens.css (generated), ds.css (design system components), app.css (layout)
```

## Changing the desk

Edit the Blender scripts, then run `blender/web.sh /some/work/folder` (about 8 minutes, needs an NVIDIA card). It writes `public/desk/`: `desk.glb` (shapes only) and a light-on and light-off picture for the room, the things, the phone and the tablet. Only surfaces the camera can see are kept, so a new camera position in `CameraRig.ts` also has to go in `EYES` in `blender/web.py`.

## Notes on the design system

- Fonts are self-hosted with `@fontsource-variable` (Bodoni Moda, DM Sans, JetBrains Mono) instead of the Google Fonts `@import` in the design system's `bundle.css`.
- The two display fonts are in `public/fonts/`: Patriot Black by Hoang Le (WELCOME) and Danh Da Bold by Giang Nguyen (the sideways word), both from [Republish](https://republi.sh) by Behalf Studio, under the SIL Open Font License (`public/fonts/OFL.txt`).
- `ds.css` is the design system's `bundle.css` unchanged except for that import. Its reset `.dp-root button { font: inherit; padding: 0; background: none; color: inherit }` outranks the single-class `.dp-btn` rules, so `<button class="dp-btn">` loses its label font, padding and fill. `app.css` restores them at the end. Worth fixing in the design system itself.
- The clock shows UTC+8, as in the HUD spec.

## The résumé

Edit `resume/index.html`, then run `scripts/resume.sh` (needs Chrome) to print it to `public/about/`. Both are public, so keep the phone number out.
