import * as THREE from "three";
import gsap from "gsap";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { webProjects, mobileProjects, me } from "../content/projects";
import { specRows, STORY } from "../ui/overlays";

/*
  The desk, in the evening: a model of the real one, made in Blender (see blender/README.md).
  Its light is painted into pictures, one set with the light bar on and one with it off, so
  nothing is lit here. This file loads it, fades between the two and draws the three screens.
  Units are metres; the desk mat sits at y = 0.763.
*/

const MAT_TOP = 0.763;
/** Screens are a little dimmer than the page until you point at them, so they sit in the evening light. */
const SCREEN_REST = 0.7;
/** Phones get half-size pictures: a quarter of the graphics memory. */
const HALF = Math.min(screen.width, screen.height) < 720 ? "-half" : "";

/** A canvas drawn in the design system's survey style, used as a screen texture. */
class ScreenCanvas {
  readonly canvas = document.createElement("canvas");
  readonly ctx: CanvasRenderingContext2D;
  readonly texture: THREE.CanvasTexture;
  constructor(w: number, h: number) {
    this.canvas.width = w;
    this.canvas.height = h;
    this.ctx = this.canvas.getContext("2d")!;
    this.texture = new THREE.CanvasTexture(this.canvas);
    this.texture.colorSpace = THREE.SRGBColorSpace;
    this.texture.flipY = false; // the model's texture coordinates start at the top
    this.texture.anisotropy = 8;
  }
}

/** The previews shown on the 3D screens (project 1 large, all web work in the rail). The loader waits for them. */
const previews = webProjects.map((p) => Object.assign(new Image(), { src: p.img }));
const phonePreview = Object.assign(new Image(), { src: mobileProjects[0].img });
const portrait = Object.assign(new Image(), { src: me.photo });
export const previewsReady = () => Promise.all([...previews, phonePreview, portrait].map((i) => i.decode()));

/** object-fit: cover, from the top. */
function fit(ctx: CanvasRenderingContext2D, img: HTMLImageElement, x: number, y: number, w: number, h: number) {
  if (!img.naturalWidth) return;
  const s = Math.max(w / img.naturalWidth, h / img.naturalHeight);
  ctx.drawImage(img, (img.naturalWidth - w / s) / 2, 0, w / s, h / s, x, y, w, h);
}

/** Breaks text into lines the way a paragraph does, in the font the context has now. */
function wrap(ctx: CanvasRenderingContext2D, text: string, width: number) {
  const lines = [""];
  for (const w of text.split(" ")) {
    const next = `${lines[lines.length - 1]} ${w}`.trim();
    if (ctx.measureText(next).width > width) lines.push(w);
    else lines[lines.length - 1] = next;
  }
  return lines;
}

function drawMonitor(sc: ScreenCanvas) {
  // Mirrors the monitor overlay (.screen-web in app.css, frame units of a 1440x810 frame)
  // settled on project 1, so the camera lands on the picture the DOM then takes over with.
  const { ctx, canvas } = sc;
  const H = canvas.height / (canvas.width / 1440);
  const font = (w: number, px: number) => (ctx.font = `${w} ${px}px "DM Sans Variable", sans-serif`);
  const text = (t: string, x: number, y: number, fill: string, align: CanvasTextAlign = "left") => {
    ctx.fillStyle = fill; ctx.textAlign = align; ctx.fillText(t, x, y); ctx.textAlign = "left";
  };
  const panel = (x: number, y: number, w: number, h: number, fill: string, r = 3) => {
    ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill();
  };
  const p = webProjects[0];
  const ink = "#16181a", yellow = "#f2e205", low = H - 282;

  ctx.save();
  ctx.setTransform(canvas.width / 1440, 0, 0, canvas.width / 1440, 0, 0);
  ctx.textBaseline = "alphabetic";
  ctx.letterSpacing = "0px";

  // studio
  ctx.fillStyle = "#dcdfe1"; ctx.fillRect(0, 0, 1440, H);
  ctx.fillStyle = "rgba(22,24,26,0.07)";
  for (let x = 380; x < 1440; x += 178) ctx.fillRect(x - 1, 0, 1, low - 14);
  ctx.fillRect(0, low - 14, 1440, 1);

  // wedge and vertical word
  const wx = 1040, ww = 400, wy = 56, wh = low - 28 - wy;
  ctx.fillStyle = yellow;
  ctx.beginPath(); ctx.moveTo(wx + ww * 0.38, wy); ctx.lineTo(1440, wy); ctx.lineTo(1440, wy + wh); ctx.lineTo(wx + ww * 0.08, wy + wh); ctx.fill();
  ctx.save(); ctx.clip();
  ctx.fillStyle = "rgba(22,24,26,0.16)";
  for (let x = wx + 3.5; x < 1440; x += 7) for (let y = wy + 3.5; y < wy + wh; y += 7) ctx.fillRect(x - 1, y - 1, 2, 2);
  ctx.restore();
  ctx.save();
  ctx.fontKerning = "none"; // the DOM sets these letters as separate spans
  ctx.translate(1274, low - 34); ctx.rotate(-Math.PI / 2);
  ctx.font = '700 196px "Danh Da", sans-serif';
  text((p.word ?? "").toUpperCase(), 0, 0, "#ffffff");
  ctx.restore();

  // preview
  const mh = low - 28 - 88;
  ctx.save(); ctx.shadowColor = "rgba(22,24,26,0.28)"; ctx.shadowBlur = 44; ctx.shadowOffsetY = 28; panel(380, 88, 712, mh, "#ffffff", 4); ctx.restore();
  ctx.fillStyle = "#cfd3d6"; ctx.fillRect(386, 94, 700, mh - 12);
  fit(ctx, previews[0], 386, 94, 700, mh - 12);

  // rail
  webProjects.forEach((q, i) => {
    const y = 88 + i * 102, on = i === 0, w = on ? 308 : 290;
    panel(40, y, w, 92, on ? yellow : "#2b2e31");
    ctx.save();
    ctx.beginPath(); ctx.roundRect(40, y, w, 92, 3); ctx.clip();
    const x = 40 + w - 104;
    ctx.beginPath(); ctx.moveTo(x + 25, y); ctx.lineTo(x + 104, y); ctx.lineTo(x + 104, y + 92); ctx.lineTo(x, y + 92); ctx.clip();
    fit(ctx, previews[i], x, y, 104, 92);
    ctx.restore();
    font(650, 19); text(q.name, 58, y + 41, on ? ink : "#ffffff");
    font(450, 14); text(q.kind ?? "", 58, y + 64, on ? ink : "#c6cacd");
  });

  // title block, under the rail
  font(600, 14);
  panel(40, low, ctx.measureText(p.kind ?? "").width + 24, 28, "#2b2e31"); text(p.kind ?? "", 52, low + 19, "#ffffff");
  font(750, 53); ctx.letterSpacing = "-1.59px"; ctx.fontKerning = "none";
  p.name.split(" ").forEach((w, i) => text(w, 40, low + 84.7 + i * 57.24, ink));
  ctx.fontKerning = "auto"; ctx.letterSpacing = "0px";
  if (p.url) {
    panel(40, low + 172, 308, 58, yellow);
    font(700, 18); text(p.cta ?? "Open live demo", 62, low + 207, ink);
    ctx.strokeStyle = ink; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(298, low + 201); ctx.lineTo(324, low + 201); ctx.moveTo(316, low + 193); ctx.lineTo(324, low + 201); ctx.lineTo(316, low + 209); ctx.stroke();
  }

  // story, with the rows under it
  p.story.forEach((part, i) => {
    const x = 380 + i * 348;
    font(700, 16); text(STORY[i], x, low + 15.9, ink);
    font(450, 16.5); wrap(ctx, part, 324).forEach((l, n) => text(l, x, low + 43.4 + n * 23.925, "#33373b"));
  });
  specRows(p).forEach(([a, b], i) => {
    const x = i ? 1076 : 380, w = i ? 324 : 672, y = low + 186;
    panel(x, y, w, 44, "#2b2e31");
    font(450, 15); text(a, x + 16, y + 27, "#b9bdc1");
    font(600, 15); text(b, x + w - 16, y + 27, "#ffffff", "right");
  });

  // header and footer bars
  ctx.fillStyle = "#1c1e20"; ctx.fillRect(0, 0, 1440, 56);
  ctx.fillStyle = yellow; ctx.beginPath(); ctx.moveTo(50, 17); ctx.lineTo(60, 17); ctx.lineTo(50, 39); ctx.lineTo(40, 39); ctx.fill();
  font(500, 17); text("Web work", 72, 34, "#b9bdc1");
  let cx = 72 + ctx.measureText("Web work").width + 10; text("/", cx, 34, "#b9bdc1");
  cx += ctx.measureText("/").width + 10; font(650, 17); text(p.name, cx, 34, "#ffffff");
  font(500, 16); text(`1 / ${webProjects.length}`, 1344, 34, "#ffffff", "right");
  ctx.fillStyle = "#ffffff"; ctx.beginPath(); ctx.arc(1382, 28, 18, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = ink; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(1376, 22); ctx.lineTo(1388, 34); ctx.moveTo(1388, 22); ctx.lineTo(1376, 34); ctx.stroke();
  ctx.fillStyle = "#1c1e20"; ctx.fillRect(0, H - 40, 1440, 40);
  ctx.restore();

  sc.texture.needsUpdate = true;
}

/**
 * The first app, laid out exactly like its card in the deck (.deck__card in app.css), which takes
 * over from this picture. `ph` is the height in CSS pixels the phone will have in the hand (--ph).
 */
function drawPhone(sc: ScreenCanvas, ph: number) {
  const { ctx, canvas } = sc;
  const u = canvas.height / (ph * 0.926); // canvas pixels per CSS pixel; the screen is 92.6% of the phone
  const W = canvas.width / u, H = canvas.height / u;
  const p = mobileProjects[0], img = phonePreview, name = Math.min(Math.max(ph * 0.04, 20), 28);
  const text = (t: string, x: number, y: number, weight: number, px: number, fill: string) => {
    ctx.font = `${weight} ${px}px "DM Sans Variable", sans-serif`; ctx.fillStyle = fill; ctx.fillText(t, x, y);
  };
  ctx.save();
  ctx.setTransform(u, 0, 0, u, 0, 0);
  ctx.font = '400 15px "DM Sans Variable", sans-serif';
  const lines = wrap(ctx, p.line ?? "", W - 36);
  const page = H - 67; // the first page; the story starts under it
  const low = page - (16 + name * 1.15 + 6 + lines.length * 21 + 6 + 18 + (p.url ? 58 : 0) + 16);
  ctx.fillStyle = "#1c1e20"; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#ffffff"; ctx.fillRect(0, 36, W, low - 36);
  fit(ctx, img, 0, 36, W, low - 36);
  ctx.fillStyle = "#2b2e31"; ctx.fillRect(0, low, W, H - low);
  let y = low + 16 + name * 0.93;
  text(p.name, 18, y, 750, name, "#ffffff");
  y += name * 0.22 + 21;
  for (const l of lines) { text(l, 18, y, 400, 15, "#ffffff"); y += 21; }
  text(p.stack.join(", "), 18, y + 4, 400, 13, "#b9bdc1");
  if (p.url) {
    ctx.fillStyle = "#f2e205"; ctx.beginPath(); ctx.roundRect(18, page - 62, W - 36, 46, 3); ctx.fill();
    text(p.cta ?? "Open live demo", 34, page - 33, 700, 16, "#16181a");
  }
  text(STORY[0], 18, page + 15, 700, 15, "#ffffff");
  ctx.restore();
  sc.texture.needsUpdate = true;
}

/** What the tablet shows while it lies on the desk. Picked up, it goes dark and the page (.screen-about) takes over. */
function drawTablet(sc: ScreenCanvas) {
  const { ctx, canvas } = sc;
  const low = canvas.height - 150;
  fit(ctx, portrait, 0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f2e205"; ctx.fillRect(0, low, canvas.width, 150);
  ctx.font = '800 66px "DM Sans Variable", sans-serif'; ctx.letterSpacing = "-2px"; ctx.fillStyle = "#16181a";
  ctx.fillText("Hi, I'm Ethan", 36, low + 98);
  sc.texture.needsUpdate = true;
}

/** Shows the light-on picture over the light-off one; `level` (0 to 1) is shared by the whole desk. */
const painted = (on: THREE.Texture, off: THREE.Texture, level: { value: number }) =>
  new THREE.ShaderMaterial({
    uniforms: { on: { value: on }, off: { value: off }, level },
    dithering: true, // dark walls band without it
    vertexShader: "varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `
      uniform sampler2D on, off; uniform float level; varying vec2 vUv;
      #include <common>
      #include <dithering_pars_fragment>
      void main() {
        gl_FragColor = vec4(mix(texture2D(off, vUv).rgb, texture2D(on, vUv).rgb, level), 1.0);
        #include <colorspace_fragment>
        #include <dithering_fragment>
      }`,
  });

/** `dark`: the opening starts with the light off, so the lit pictures are fetched after the rest (`lightReady` resolves with them). */
export async function buildDesk(scene: THREE.Scene, loading: THREE.LoadingManager, dark: boolean) {
  const url = (file: string) => `${import.meta.env.BASE_URL}desk/${file}`;
  const images = new THREE.ImageLoader(loading);
  const first: Promise<void>[] = [];
  const later: (() => Promise<void>)[] = [];
  /** An empty (black) texture that fills in when its file arrives. */
  const picture = (file: string, canWait = false) => {
    const t = new THREE.Texture();
    t.flipY = false;
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    const fetchIt = async () => {
      t.image = await images.loadAsync(url(`${file}.webp`));
      t.needsUpdate = true;
    };
    if (canWait && dark) later.push(fetchIt);
    else first.push(fetchIt());
    return t;
  };
  const roomOff = picture("room-off"), thingsOff = picture("things-off"), phoneOff = picture("phone-off"), tabletOff = picture("tablet-off"), keys = picture("keys");
  const roomOn = picture(`room-on${HALF}`, true), thingsOn = picture(`things-on${HALF}`, true), phoneOn = picture("phone-on", true), tabletOn = picture("tablet-on", true);
  const code = picture("asus", true);
  const [gltf] = await Promise.all([new GLTFLoader(loading).setMeshoptDecoder(MeshoptDecoder).loadAsync(url("desk.glb")), ...first]);
  const lightReady = Promise.all(later.map((fetchIt) => fetchIt()));
  lightReady.catch(() => undefined); // the opening handles it when it waits for the light

  const root = new THREE.Group();
  root.name = "desk_root";
  root.add(...gltf.scene.children);
  root.position.y = MAT_TOP;
  scene.add(root);
  const part = (name: string, material: THREE.Material) => {
    const mesh = root.getObjectByName(name) as THREE.Mesh;
    mesh.material = material;
    return mesh;
  };
  const screen = (map: THREE.Texture) => new THREE.MeshBasicMaterial({ map, color: new THREE.Color().setScalar(SCREEN_REST) });

  const level = { value: 1 };
  part("room_mesh", painted(roomOn, roomOff, level));
  part("things_mesh", painted(thingsOn, thingsOff, level));
  part("phone_mesh", painted(phoneOn, phoneOff, level));
  part("tablet_mesh", painted(tabletOn, tabletOff, level));
  part("kb_legends", new THREE.MeshBasicMaterial({ color: "#2b2d30", alphaMap: keys, transparent: true, depthWrite: false }));
  part("asus_screen", screen(code));

  // --- The three screens you can open
  const monitorCanvas = new ScreenCanvas(2048, 1152);
  const phoneCanvas = new ScreenCanvas(430, 930);
  const tabletCanvas = new ScreenCanvas(504, 756);
  const lit = { monitor: screen(monitorCanvas.texture), phone: screen(phoneCanvas.texture), about: screen(tabletCanvas.texture) };
  const monitorScreen = part("aoc_screen", lit.monitor);
  part("ph_screen", lit.phone);
  part("tab_screen", lit.about);
  const redrawPhone = (ph: number) => drawPhone(phoneCanvas, ph);
  /** Bring a screen up to full brightness, back to its resting level, or switch it off. */
  const wake = (id: keyof typeof lit, on: boolean | "off") => {
    const v = on === "off" ? 0 : on ? 1 : SCREEN_REST;
    gsap.to(lit[id].color, { r: v, g: v, b: v, duration: 0.3, overwrite: true });
  };

  // --- Things to click: plain boxes, never drawn (the raycaster still sees them)
  const target = (w: number, h: number, d: number) => {
    const box = new THREE.Mesh(new THREE.BoxGeometry(w, h, d));
    box.visible = false;
    return box;
  };
  const monitor = target(0.55, 0.33, 0.04);
  monitorScreen.add(monitor);
  const lamp = target(0.36, 0.08, 0.06); // taller than the bar, which is only a few pixels high on phones
  lamp.position.set(-0.076, 0.458, -0.42);
  root.add(lamp);

  // --- Phone and tablet, face up on the mat (local +y is the screen side, -z the top edge)
  const loose = (name: string) => {
    const obj = root.getObjectByName(name)!;
    scene.attach(obj);
    return Object.assign(obj, { rest: { position: obj.position.clone(), quaternion: obj.quaternion.clone() } });
  };
  const phone = loose("phone");
  const tablet = loose("tablet");

  let lampIsOn = true;
  /** Switch the light bar, fading over `seconds`. */
  const setLamp = (on: boolean, seconds = 0) => {
    lampIsOn = on;
    gsap.to(level, { value: on ? 1 : 0, duration: seconds, ease: on ? "power2.out" : "power2.in", overwrite: true });
  };

  return {
    lightReady, monitor, monitorScreen, phone, tablet, lamp, setLamp, lampOn: () => lampIsOn, wake, redrawPhone,
    redrawMonitor: () => drawMonitor(monitorCanvas),
    redrawTablet: () => drawTablet(tabletCanvas),
    /** Screen size in metres, for fitting the camera to it. */
    screenSize: { w: 0.527, h: 0.2965 },
  };
}
