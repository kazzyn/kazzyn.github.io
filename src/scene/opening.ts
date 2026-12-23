import * as THREE from "three";

/*
  The opening: a photo of the real desk, wiped away to the 3D one. The camera stands exactly
  where the photo was taken (SHOTS.photo), so the two line up through the moving edge.
  blender/photo.py makes the picture and prints both the camera and FOCAL.
*/
export const PHOTO_SRC = "about/desk-photo.webp";
/** Focal length over picture height. */
const FOCAL = 1.014;
/** Narrow screens show this much of the photo's width, so the whole monitor is in it. */
const SHARE = 0.62;
/** How far down the photo the light bar is. It sits just under the upper letterbox bar (8vh). */
const LIGHT_BAR = 0.125;
/** The mark leans 10 across for every 22 down; so does the edge. */
const LEAN = 10 / 22;

/**
 * Size the photo and set the lens to match it. `zoom` is how close both start, `wipe` (0 to 1) moves the
 * edge across, `leave` (0 to 1) opens the lens to the site's own `fov` once the photo is gone.
 */
export function frameOpening(camera: THREE.PerspectiveCamera, fov: number, photo: HTMLElement, edge: HTMLElement, { zoom = 1, wipe = 0, leave = 0 }) {
  const w = window.innerWidth, h = window.innerHeight;
  const tall = (w / Math.max(SHARE, Math.min(1, ((w / h) * 3) / 4))) * 0.75 * zoom; // the photo is 4:3
  const lens = THREE.MathUtils.radToDeg(2 * Math.atan(h / 2 / (FOCAL * tall)));
  camera.fov = THREE.MathUtils.lerp(lens, fov, leave);
  const over = Math.max(0, (tall - h) / 2); // hidden above and below
  const down = Math.min(over, Math.max(0, over + h * 0.08 - tall * LIGHT_BAR));
  camera.setViewOffset(w, h, 0, -down * (1 - leave), w, h); // also applies the lens
  photo.style.setProperty("--tall", `${tall}px`);
  photo.style.setProperty("--down", `${down}px`);
  const lean = h * LEAN, x = -lean - 4 + wipe * (w + lean + 4);
  photo.style.clipPath = `polygon(${x + lean}px 0, 200% 0, 200% 100%, ${x}px 100%)`;
  edge.style.transform = `translateX(${x + lean / 2}px) skewX(${-Math.atan(LEAN)}rad)`;
}
