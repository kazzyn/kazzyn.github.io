// The 3D desk: loaded by main.ts only when WebGL works. Throws on import if the renderer cannot start.

import * as THREE from "three";
import gsap from "gsap";
import { World, FOV } from "./scene/World";
import { buildDesk, previewsReady } from "./scene/Desk";
import { CameraRig, SHOTS, seatedShot, type Shot } from "./scene/CameraRig";
import { Picker, type Hotspot } from "./scene/Picker";
import { frameOpening, PHOTO_SRC } from "./scene/opening";
import { Machine, PARENT, type StateId } from "./state/machine";
import { DUR, EASE, motion, wait, playShot, exitShot, fireCut } from "./motion";
import { buildRoster, buildDeck, buildAbout, buildContact, startClock } from "./ui/overlays";
import { me } from "./content/projects";

const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const ui = {
  loader: $("loader"),
  loaderCount: $("loaderCount"),
  loaderStatus: $("loaderStatus"),
  loaderFill: $("loaderFill"),
  cinema: $("cinema"),
  boss: $("boss"),
  photo: $("photo"),
  photoImg: $<HTMLImageElement>("photoImg"),
  photoEdge: $("photoEdge"),
  say: $("say"),
  hud: $("hud"),
  labels: $("labels"),
  labelMonitor: $("label-monitor"),
  labelPhone: $("label-phone"),
  labelAbout: $("label-about"),
  web: $("web"),
  phoneUI: $("phoneUI"),
  about: $("about"),
  contact: $("contact"),
  back: $("back"),
  skip: $("skip"),
  flash: $("flash"),
  cover: $("cover"),
  announce: $("announce"),
  ruler: $("ruler"),
  tabsOn: $("tabsOn"),
};

// ---------------------------------------------------------------- world
const world = new World(document.querySelector<HTMLCanvasElement>("canvas.webgl")!);
const rig = new CameraRig(world.camera);
const picker = new Picker(world.camera, world.canvas);
let desk!: Awaited<ReturnType<typeof buildDesk>>;

const announce = (msg: string) => (ui.announce.textContent = msg);

/** Reduced-motion stand-in for a camera move: fade to the set, cut, fade back. */
async function coverCut(fn: () => void) {
  await gsap.to(ui.cover, { opacity: 1, duration: DUR.reduced, ease: "none" });
  fn();
  await gsap.to(ui.cover, { opacity: 0, duration: DUR.reduced, ease: "none" });
}

async function moveTo(shot: Shot, opts?: { duration?: number; ease?: string }) {
  if (motion.reduced) return coverCut(() => rig.set(shot));
  return rig.flyTo(shot, opts);
}

const seated = () => seatedShot(world.aspect);

// ---------------------------------------------------------------- loader
async function runLoader() {
  playShot(ui.loader);
  const shown = { v: 0 };
  const target = { v: 0 };
  const render = () => {
    const n = String(Math.round(shown.v));
    ui.loaderCount.textContent = n;
    ui.loaderFill.style.width = `${shown.v}%`;
  };
  // The counter follows real progress, smoothed so it never jumps.
  const follow = () => gsap.to(shown, { v: target.v, duration: 0.6, ease: "power2.inOut", onUpdate: render, overwrite: true });
  const stage = (label: string, pct: number) => {
    ui.loaderStatus.textContent = label;
    target.v = pct;
    follow();
  };
  const started = performance.now();

  if (!skipIntro) ui.photoImg.src = PHOTO_SRC;
  stage("Loading fonts", 10);
  await Promise.all([
    document.fonts.load('800 32px "DM Sans Variable"'),
    document.fonts.load('300 32px "DM Sans Variable"'),
    previewsReady(), // drawn onto the 3D screen
  ]).catch(() => undefined);
  stage("Building the set", 45);
  world.loading.onProgress = (_url, done, total) => {
    target.v = 45 + (35 * done) / total;
    follow();
  };
  try {
    desk = await buildDesk(world.scene, world.loading);
  } catch (err) {
    // A file did not arrive: show the work as a plain page instead of a stuck loader.
    console.error(err);
    location.replace("?view=list");
    return new Promise<never>(() => {});
  }
  stage("Drawing the screens", 80);
  desk.redrawMonitor();
  desk.redrawPhone(window.innerHeight * 0.8);
  desk.redrawTablet();
  // Compile shaders now so the first camera move does not stutter.
  world.renderer.compile(world.scene, world.camera);
  if (!skipIntro) await ui.photoImg.decode().catch(() => (skipIntro = true)); // no photo, no opening
  stage("Ready", 100);

  if (skipIntro) return wait(0.6); // let the counter land, then straight to the desk
  // Even a fast load holds the counter for 1.2s, then 400ms at 100.
  const elapsed = (performance.now() - started) / 1000;
  await wait(Math.max(0, 1.2 - elapsed) + 0.6);
  await wait(0.4);
}

// ---------------------------------------------------------------- welcome title card
/*
  Plays once the camera has leaned back from the desk:
  hard cut in, hold, then a short exit. No entrance animation by request.
*/
let bossTl: gsap.core.Timeline | null = null;
function playBoss(): Promise<void> {
  // No entrance: the card is simply there.
  ui.boss.hidden = false;
  return new Promise((resolve) => {
    bossTl = gsap.timeline({
      onComplete: () => {
        ui.boss.hidden = true;
        bossTl = null;
        resolve();
      },
    });
    bossTl.set(ui.boss, { opacity: 1, y: 0, filter: "blur(0px)" });
    // hard in, hold, then the original exit: lift, blur and fade (360ms, ease-exit)
    bossTl.to(ui.boss, { opacity: 0, y: -14, filter: "blur(6px)", duration: DUR.exit, ease: EASE.exit }, 2.6);
  });
}

// ---------------------------------------------------------------- hotspots
function setupHotspots() {
  picker.add("monitor", desk.monitor);
  picker.add("phone", desk.phone);
  picker.add("about", desk.tablet);
  picker.add("lamp", desk.lamp);
  picker.onHover = (id) => hover(id);
  picker.onPick = (id) => {
    if (id === "lamp") desk.setLamp(!desk.lampOn(), 0.25);
    else open(id);
  };
  for (const el of labels) {
    const id = el.dataset.hotspot as Place;
    el.addEventListener("click", () => open(id));
    el.addEventListener("mouseenter", () => hover(id));
    el.addEventListener("mouseleave", () => hover(picker.hovered));
    el.addEventListener("focus", () => hover(id));
    el.addEventListener("blur", () => hover(null));
  }
}

const labels = [ui.labelMonitor, ui.labelPhone, ui.labelAbout];
type Place = Exclude<Hotspot, "lamp">;
let hot: Hotspot | null = null;
function hover(id: Hotspot | null) {
  if (hot === id) return;
  hot = id;
  // Brighten the screen you point at and slow the idle sway.
  for (const el of labels) {
    el.classList.toggle("is-hot", el.dataset.hotspot === id);
    desk.wake(el.dataset.hotspot as Place, el.dataset.hotspot === id);
  }
  gsap.to(rig.life, { sway: id ? 0.3 : 1, duration: DUR.shot, ease: EASE.ui });
}

const anchor = new THREE.Vector3();
function placeLabels() {
  if (!desk || !ui.labels.classList.contains("is-on")) return;
  const w = window.innerWidth, h = window.innerHeight;
  const pin = (el: HTMLElement, world: THREE.Vector3, up: boolean) => {
    anchor.copy(world).project(rig.camera);
    const x = (anchor.x * 0.5 + 0.5) * w - 11; // 11: half the pin
    const y = (-anchor.y * 0.5 + 0.5) * h;
    el.classList.toggle("scene-label--up", up);
    // Keep the tag inside the frame; the pin stays on its object.
    const edge = 16;
    const lx = Math.min(Math.max(x, edge), w - el.offsetWidth - edge);
    el.style.setProperty("--pin", `${up ? Math.round(x - lx) : 0}px`);
    el.style.transform = `translate3d(${Math.round(lx)}px, ${Math.round(up ? y - el.offsetHeight + 11 : y)}px, 0)`;
  };
  pin(ui.labelMonitor, new THREE.Vector3(-0.27, 1.17, -0.44), true);
  pin(ui.labelAbout, desk.tablet.position.clone().add(new THREE.Vector3(-0.045, 0.009, -0.08)), true);
  pin(ui.labelPhone, desk.phone.position.clone().add(new THREE.Vector3(0.03, 0.009, 0)), w <= 720);
}

function showLabels(on: boolean) {
  ui.labels.classList.toggle("is-on", on);
  for (const el of labels) {
    el.tabIndex = on ? 0 : -1;
    el.setAttribute("aria-hidden", String(!on));
  }
  picker.enabled = on;
  if (!on) hover(null);
}

// The phone buzzes now and then while the visitor is choosing.
let buzzTimer = 0;
function scheduleBuzz() {
  clearTimeout(buzzTimer);
  buzzTimer = window.setTimeout(() => {
    if (machine.current === "choose" && !machine.isBusy && !motion.reduced && hot !== "phone") {
      const base = desk.phone.position.x;
      desk.wake("phone", true);
      gsap.delayedCall(1.2, () => machine.current === "choose" && hot !== "phone" && desk.wake("phone", false));
      gsap.timeline()
        .to(desk.phone.position, { x: base + 0.0016, duration: 0.03, repeat: 9, yoyo: true, ease: "none" })
        .set(desk.phone.position, { x: base });
    }
    scheduleBuzz();
  }, 7000);
}

// ---------------------------------------------------------------- picking up the phone and the tablet
type Pose = { position: THREE.Vector3; quaternion: THREE.Quaternion };
/**
 * Where a thing sits in the hand: centred in view, its screen facing you, `size` metres of it
 * filling `px` pixels. `thick` is how far its face is above its origin. On its side, its top edge points left.
 * `drop` moves it that many pixels below the centre.
 */
function inHand(size: number, px: number, thick = 0, onSide = false, drop = 0): Pose {
  const fwd = rig.target.clone().sub(rig.position).normalize();
  const away = (size * window.innerHeight) / px / 2 / Math.tan(THREE.MathUtils.degToRad(FOV / 2));
  const face = fwd.clone().negate();
  const up = new THREE.Vector3(0, 1, 0);
  up.addScaledVector(face, -up.dot(face)).normalize();
  const right = up.clone().cross(face);
  const axes = new THREE.Matrix4();
  if (onSide) axes.makeBasis(up, face, right);
  else axes.makeBasis(right, face, up.clone().negate());
  return {
    position: rig.position.clone().addScaledVector(fwd, away + thick).addScaledVector(up, (-drop * size) / px),
    quaternion: new THREE.Quaternion().setFromRotationMatrix(axes),
  };
}

const cssVar = (name: string, px: number) => document.documentElement.style.setProperty(name, `${px}px`);

function phoneInHand() {
  const hFrac = window.innerWidth < 720 ? 0.64 : 0.8; // leave room for the back chip on phones
  const px = Math.min(window.innerHeight * hFrac, (window.innerWidth * 0.86) / 0.502);
  cssVar("--ph", px);
  desk.redrawPhone(px);
  return inHand(0.1509, px, 0.008);
}

/** The tablet turns on its side when there is room. 146 x 211 mm with its case; --t is one of those in pixels. */
function tabletInHand() {
  const w = window.innerWidth, h = window.innerHeight, wide = w > h;
  // Upright, or on a tiny screen: centred. Otherwise as big as fits under the menu, which ends 80px down.
  const tiny = h < 480, under = wide && !tiny;
  const tall = tiny ? h * 0.96 : wide ? Math.min(Math.max(h * 0.78, 612), h - 108) : Math.max(h * 0.7, Math.min(h * 0.78, h - 184));
  const t = Math.min((w * 0.94) / (wide ? 211 : 146), tall / (wide ? 146 : 211));
  const drop = under ? Math.max(0, 92 + (t * 146 - h) / 2) : 0;
  cssVar("--t", t);
  cssVar("--drop", drop);
  return inHand(0.1, t * 100, 0.008, wide, drop);
}

const put = (obj: THREE.Object3D, to: Pose) => {
  obj.position.copy(to.position);
  obj.quaternion.copy(to.quaternion);
};

/** Carry something to a pose in an arc: it rises off the desk first, then travels. */
function carry(obj: THREE.Object3D, to: Pose, duration: number) {
  const from = { position: obj.position.clone(), quaternion: obj.quaternion.clone() };
  const mid = from.position.clone().lerp(to.position, 0.5);
  mid.y = Math.max(from.position.y, to.position.y) + 0.08;
  const curve = new THREE.QuadraticBezierCurve3(from.position, mid, to.position);
  const s = { t: 0 };
  return gsap.to(s, {
    t: 1,
    duration,
    ease: EASE.pan,
    onUpdate: () => {
      curve.getPoint(s.t, obj.position);
      obj.quaternion.slerpQuaternions(from.quaternion, to.quaternion, s.t);
    },
  });
}

// ---------------------------------------------------------------- deck + overlays
let deck!: ReturnType<typeof buildDeck>;
let roster!: ReturnType<typeof buildRoster>;

/**
 * Whatever an overlay covers must leave the tab order and the accessibility tree.
 * The monitor covers everything; the phone, the tablet and the contact note leave the HUD usable.
 */
function setBackdropInert(el: HTMLElement | null) {
  const full = el === ui.web;
  ui.labels.inert = el !== null;
  ui.hud.inert = full;
  world.canvas.inert = el !== null;
}

async function showOverlay(el: HTMLElement) {
  setBackdropInert(el);
  el.hidden = false;
  void el.offsetWidth;
  el.classList.add("is-on");
  if (el.classList.contains("dp-shot")) playShot(el);
  // The monitor has its own back control in the rail.
  ui.back.hidden = el === ui.web;
}
async function hideOverlay(el: HTMLElement) {
  ui.back.hidden = true;
  el.classList.remove("is-on");
  if (el.classList.contains("dp-shot")) await exitShot(el);
  else await wait(motion.reduced ? DUR.reduced : DUR.ui);
  el.hidden = true;
  setBackdropInert(null);
}

// ---------------------------------------------------------------- states
// The opening plays once. Returning visitors and deep links (#monitor) go straight to the desk; ?intro replays it.
const SEEN = "desk-seen";
const seenBefore = () => {
  try {
    return localStorage.getItem(SEEN) !== null;
  } catch {
    return false; // storage blocked: treat as a first visit
  }
};
let skipIntro = !new URLSearchParams(location.search).has("intro") && (location.hash.length > 1 || seenBefore());
let introTl: gsap.core.Timeline | null = null;
let litBefore = true;
let resolveIntro: (() => void) | null = null;

const opening = { zoom: 1.07, wipe: 0, leave: 0 };
const reframe = () => frameOpening(world.camera, FOV, ui.photo, ui.photoEdge, opening);
function stageOpening() {
  rig.set(SHOTS.photo);
  desk.setLamp(false);
  desk.wake("about", "off");
  ui.photo.hidden = ui.photoEdge.hidden = false;
  reframe();
}
/** One line in the lower letterbox bar. */
function say(line: string) {
  gsap.timeline().to(ui.say, { opacity: 0, duration: DUR.cut, ease: "none" }).call(() => (ui.say.textContent = line)).to(ui.say, { opacity: 1, duration: DUR.ui, ease: "none" });
}

const machine = new Machine({
  loading: {
    async enter() {
      await runLoader();
    },
    async exit() {
      if (!skipIntro && !motion.reduced) stageOpening(); // behind the loader, so it is there when the loader goes
      await exitShot(ui.loader);
      ui.loader.hidden = true;
    },
  },

  intro: {
    enter() {
      if (ui.photo.hidden) {
        rig.set(seated());
        return;
      }
      playShot(ui.cinema);
      return new Promise<void>((resolve) => {
        resolveIntro = resolve;
        const tl = gsap.timeline({
          onComplete: () => {
            introTl = null; // from here Esc finishes the title card instead
            void playBoss().then(resolve);
          },
          onUpdate: reframe,
        });
        // The real desk, drifting back; an edge crosses it and leaves the 3D one, still dark;
        // then the light bar and the tablet come on and you lean back in the chair.
        tl.call(say, ["This is my real desk."], 0.5);
        tl.to(opening, { zoom: 1, duration: 4.3, ease: "sine.out" }, 0);
        tl.to(opening, { wipe: 1, duration: 1.7, ease: "power2.inOut" }, 1.9);
        tl.call(say, ["This is the one I built."], 2.5);
        tl.call(() => desk.setLamp(true, 0.5), undefined, 3.9);
        tl.call(() => desk.wake("about", false), undefined, 4.2);
        tl.call(() => void rig.flyTo(seated(), { duration: 2, ease: "power2.inOut" }), undefined, 4.3);
        tl.to(opening, { leave: 1, duration: 2, ease: "power2.inOut" }, 4.3);
        tl.call(say, [""], 5.4);
        introTl = tl;
      });
    },
    async exit() {
      introTl = null;
      resolveIntro = null;
      if (!desk.lampOn()) desk.setLamp(true, 0.3); // skipped before it came on
      desk.wake("about", false);
      ui.photo.hidden = ui.photoEdge.hidden = true;
      world.camera.fov = FOV;
      world.camera.clearViewOffset(); // also applies the lens
      say("");
      ui.skip.hidden = true;
      ui.cinema.classList.remove("is-on"); // bars slide out as the visitor takes control
    },
  },

  choose: {
    async enter(from) {
      rig.life.amount = 1;
      if (from === "intro" || from === "loading") {
        playShot(ui.hud);
        await wait(0.4);
      }
      showLabels(true);
      announce("At the desk. Choose the monitor for web work, the phone for mobile work or the tablet for about me.");
    },
    exit() {
      showLabels(false);
    },
  },

  monitor: {
    async enter() {
      rig.life.amount = 0;
      desk.wake("monitor", true); // full brightness by the time the page takes over
      await moveTo(rig.fitTo(desk.monitorScreen, desk.screenSize, 1.0), { duration: DUR.camera, ease: EASE.pan });
      await showOverlay(ui.web);
      // The overlay covers the whole frame: stop drawing the scene behind it.
      gsap.delayedCall(DUR.ui, () => {
        if (machine.current === "monitor") world.paused = true;
      });
      roster.open();
      roster.focus();
      announce(`Web work, project 1 of ${document.querySelectorAll(".web__row").length}. Up and down arrows switch project. Escape goes back to the desk.`);
    },
    async exit(to) {
      world.paused = false;
      await hideOverlay(ui.web);
      desk.wake("monitor", false);
      if (to === "choose") await moveTo(seated(), { duration: DUR.camera * 0.8, ease: EASE.pan });
      else {
        // A long move: cut instead of flying (ShotCut).
        fireCut(ui.flash);
        rig.set(seated());
      }
    },
  },

  phone: {
    async enter() {
      rig.life.amount = 0;
      await wait(0.05);
      const held = phoneInHand();
      if (motion.reduced) {
        await coverCut(() => {
          put(desk.phone, held);
          desk.wake("phone", true);
        });
      } else {
        // 1. lift, 2. wake, 3. the deck takes over
        await carry(desk.phone, held, DUR.camera);
        await wait(0.12);
        desk.wake("phone", true);
        await wait(0.3);
      }
      const shown = showOverlay(ui.phoneUI);
      deck.reset(); // after it is in the page: a hidden card ignores scrollTop
      await shown;
      await wait(DUR.ui);
      desk.phone.visible = false;
      deck.focus();
      announce("Mobile work. Use the arrow keys or swipe to change app. Press Escape to put the phone down.");
    },
    async exit(to) {
      desk.phone.visible = true;
      await hideOverlay(ui.phoneUI);
      desk.wake("phone", false);
      if (motion.reduced || to !== "choose") {
        if (to !== "choose") fireCut(ui.flash);
        put(desk.phone, desk.phone.rest);
      } else {
        await carry(desk.phone, desk.phone.rest, DUR.camera * 0.7);
      }
    },
  },

  about: {
    async enter() {
      rig.life.amount = 0;
      await wait(0.05);
      const held = tabletInHand();
      // Its screen goes dark while it turns; the page lands on the dark glass and lights it again.
      // The frame around it stays the 3D one, so nothing may move the camera meanwhile.
      desk.wake("about", "off");
      if (motion.reduced) await coverCut(() => put(desk.tablet, held));
      else await carry(desk.tablet, held, DUR.camera);
      await showOverlay(ui.about);
      $("aboutScreen").focus({ preventScroll: true });
      announce("About me. Press Escape to put the tablet down.");
    },
    async exit(to) {
      await hideOverlay(ui.about);
      if (motion.reduced || to !== "choose") {
        if (to !== "choose") fireCut(ui.flash);
        put(desk.tablet, desk.tablet.rest);
      } else {
        await carry(desk.tablet, desk.tablet.rest, DUR.camera * 0.7);
      }
      desk.wake("about", false);
    },
  },

  contact: {
    async enter() {
      rig.life.amount = 0.5;
      litBefore = desk.lampOn();
      desk.setLamp(false, 1.4); // the day is over: the note is the last thing lit
      await moveTo(SHOTS.contact, { duration: DUR.camera, ease: EASE.pan });
      await showOverlay(ui.contact);
      $("contactEmail").focus({ preventScroll: true });
      announce("Contact. Press Escape to go back to the desk.");
    },
    async exit(to) {
      await hideOverlay(ui.contact);
      if (litBefore) desk.setLamp(true, 0.5);
      if (to === "choose") await moveTo(seated(), { duration: DUR.camera * 0.8, ease: EASE.pan });
      else {
        fireCut(ui.flash);
        rig.set(seated());
      }
    },
  },
});

/** Slide the yellow tab to a stop. */
function markTab(to: StateId | null) {
  const b = ui.ruler.querySelector<HTMLElement>(`[data-go="${to}"]`);
  if (!b) return;
  ui.tabsOn.style.clipPath = `inset(4px ${ui.ruler.clientWidth - b.offsetLeft - b.offsetWidth}px 4px ${b.offsetLeft}px round 22px)`;
}
window.addEventListener("resize", () => markTab(machine.current));

machine.onChange((to) => {
  document.body.dataset.state = to;
  markTab(to);
  for (const b of ui.ruler.querySelectorAll<HTMLButtonElement>("button")) {
    b.setAttribute("aria-current", String(b.dataset.go === to));
  }
});

// ---------------------------------------------------------------- navigation + history
const isPlace = (s: string | null | undefined): s is StateId => s === "monitor" || s === "phone" || s === "about" || s === "contact";
const ready = () => machine.current !== null && machine.current !== "loading" && machine.current !== "intro";

function open(to: StateId) {
  if (!ready() || to === machine.current) return;
  if (to === "choose") return back();
  markTab(to); // at once, while the camera is still on its way
  if (isPlace(machine.current)) history.replaceState({ s: to }, "", `#${to}`);
  else history.pushState({ s: to }, "", `#${to}`);
  void machine.go(to);
}

function back() {
  if (!ready() || !PARENT[machine.current!]) return;
  markTab("choose");
  if (history.state?.s) history.back(); // popstate does the move
  else {
    history.replaceState(null, "", location.pathname + location.search);
    void machine.go("choose");
  }
}

window.addEventListener("popstate", (e) => {
  if (!ready()) return;
  const s = (e.state?.s as StateId | undefined) ?? "choose";
  void machine.go(isPlace(s) ? s : "choose");
});

ui.back.addEventListener("click", back);
$("wordmark").addEventListener("click", (e) => {
  e.preventDefault();
  back();
});
for (const b of ui.ruler.querySelectorAll<HTMLButtonElement>("button")) {
  b.addEventListener("click", () => open(b.dataset.go as StateId));
}
ui.ruler.addEventListener("keydown", (e) => {
  if (e.key !== "ArrowDown" && e.key !== "ArrowUp" && e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
  const ticks = [...ui.ruler.querySelectorAll<HTMLButtonElement>("button")];
  const i = ticks.indexOf(document.activeElement as HTMLButtonElement);
  if (i < 0) return;
  e.preventDefault();
  const step = e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : -1;
  ticks[(i + step + ticks.length) % ticks.length].focus();
});

function skip() {
  skipIntro = true;
  ui.skip.hidden = true;
  if (machine.current === "intro" && introTl) {
    introTl.kill();
    introTl = null;
    fireCut(ui.flash);
    rig.set(seated());
    resolveIntro?.();
  } else if (machine.current === "intro" && bossTl) {
    bossTl.progress(1); // finish the title card now; its onComplete resolves the intro
  }
}
ui.skip.addEventListener("click", skip);

const KEYCAPS: Record<string, string> = { Escape: "Esc", ArrowUp: "↑", ArrowDown: "↓", ArrowLeft: "←", ArrowRight: "→" };
for (const type of ["keydown", "keyup"] as const) {
  window.addEventListener(type, (e) => {
    const cap = KEYCAPS[e.key] ?? e.key;
    for (const k of document.querySelectorAll("kbd")) if (k.textContent === cap) k.classList.toggle("is-down", type === "keydown");
  });
}
window.addEventListener("blur", () => document.querySelectorAll("kbd.is-down").forEach((k) => k.classList.remove("is-down"))); // no keyup arrives after Alt+Tab

window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (machine.current === "intro" || machine.current === "loading") skip();
    else back();
    return;
  }
  if (machine.current === "monitor" && !machine.isBusy && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
    e.preventDefault();
    roster.step(e.key === "ArrowDown" ? 1 : -1);
  }
  if (machine.current === "phone" && !machine.isBusy) {
    if (e.key === "ArrowRight") deck.next();
    if (e.key === "ArrowLeft") deck.prev();
  }
});

window.addEventListener("world:resize", () => {
  if (!ready() || machine.isBusy) return;
  if (machine.current === "choose") rig.set(seated());
  if (machine.current === "monitor") rig.set(rig.fitTo(desk.monitorScreen, desk.screenSize, 1.0));
  if (machine.current === "phone") {
    put(desk.phone, phoneInHand());
  }
  if (machine.current === "about") put(desk.tablet, tabletInHand());
});

// ---------------------------------------------------------------- frame loop
world.onTick((_dt, t) => {
  rig.update(t);
  picker.update();
  placeLabels();
});

// ---------------------------------------------------------------- boot
async function boot() {
  roster = buildRoster({ announce, onBack: back });
  $("bossName").textContent = me.name;
  $("bossRole").textContent = me.role;
  ui.tabsOn.innerHTML = [...ui.ruler.querySelectorAll("button")].map((b) => `<span>${b.innerHTML}</span>`).join("");
  deck = buildDeck();
  buildAbout();
  $("aboutHi").addEventListener("click", (e) => {
    e.preventDefault();
    open("contact");
  });
  buildContact();
  startClock();
  ui.skip.hidden = skipIntro;
  showLabels(false);
  for (const el of [ui.web, ui.phoneUI, ui.about, ui.contact]) el.hidden = true;

  await machine.go("loading");
  setupHotspots();
  await machine.go("intro");
  await machine.go("choose");
  try {
    localStorage.setItem(SEEN, "1");
  } catch {
    // storage blocked: the intro simply plays again next time
  }
  scheduleBuzz();

  // Deep link (#monitor, #phone, #about, #contact): open it once seated.
  const hash = location.hash.slice(1);
  if (isPlace(hash)) {
    history.replaceState(null, "", location.pathname + location.search);
    open(hash);
  }
}
void boot();

// Dev handle for poking at the scene from the console.
if (import.meta.env.DEV) Object.assign(window, { __desk: { world, rig, machine, open, back } });
