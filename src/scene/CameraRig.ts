import * as THREE from "three";
import gsap from "gsap";
import { DUR, EASE, motion } from "../motion";

export interface Shot {
  position: THREE.Vector3;
  target: THREE.Vector3;
}

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Named camera setups. Monitor and phone are computed from the scene. The desk is only painted as seen from about here: a new viewpoint also goes in EYES in blender/web.py. */
export const SHOTS = {
  /** Where the desk photo was taken from (blender/photo.py prints it). */
  photo: { position: v(0, 1.1161, 0.5261), target: v(0.01897, 0.8688, -0.4427) },
  seated: { position: v(0.03, 1.26, 0.84), target: v(0.09, 0.925, -0.25) },
  contact: { position: v(-0.12, 1.24, 0.62), target: v(-0.22, 0.8, -0.16) },
} satisfies Record<string, Shot>;

/**
 * The camera director's rig: a base position and look-at target that GSAP
 * tweens, plus small layers on top (cursor parallax, idle drift).
 */
/** Seated view, pulled back on narrow (portrait) screens so the phone stays in frame. */
export function seatedShot(aspect: number): Shot {
  const k = THREE.MathUtils.clamp((1.3 - aspect) / 0.8, 0, 1);
  return {
    position: SHOTS.seated.position.clone().lerp(v(0.05, 1.74, 2.4), k),
    target: SHOTS.seated.target.clone().lerp(v(0.02, 0.95, -0.2), k),
  };
}

export class CameraRig {
  readonly position = new THREE.Vector3();
  readonly target = new THREE.Vector3();
  /** Cursor parallax offset in metres, driven by quickTo. */
  private readonly parallax = { x: 0, y: 0 };
  private readonly px: gsap.QuickToFunc;
  private readonly py: gsap.QuickToFunc;
  /** 0..1 scales how much parallax and drift apply (0 while inside a screen). */
  readonly life = { amount: 0, sway: 1 };
  private tl?: gsap.core.Timeline;

  constructor(readonly camera: THREE.PerspectiveCamera) {
    this.set(SHOTS.seated);
    this.px = gsap.quickTo(this.parallax, "x", { duration: 0.9, ease: EASE.ui });
    this.py = gsap.quickTo(this.parallax, "y", { duration: 0.9, ease: EASE.ui });
    window.addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      const nx = e.clientX / window.innerWidth - 0.5;
      const ny = e.clientY / window.innerHeight - 0.5;
      this.px(nx * 0.05);
      this.py(-ny * 0.03);
    });
  }

  set(shot: Shot) {
    this.tl?.kill();
    this.position.copy(shot.position);
    this.target.copy(shot.target);
  }

  /** Fly to a shot. Reduced motion: cut (the caller covers it with a fade). */
  flyTo(shot: Shot, opts: { duration?: number; ease?: string } = {}) {
    this.tl?.kill();
    if (motion.reduced) {
      this.set(shot);
      return Promise.resolve();
    }
    const duration = opts.duration ?? DUR.camera;
    const ease = opts.ease ?? EASE.pan;
    const tl = gsap.timeline();
    tl.to(this.position, { x: shot.position.x, y: shot.position.y, z: shot.position.z, duration, ease }, 0);
    tl.to(this.target, { x: shot.target.x, y: shot.target.y, z: shot.target.z, duration, ease }, 0);
    this.tl = tl;
    return tl.then(() => undefined);
  }

  /** Camera setup that fills the viewport with a plane of the given size, facing +z of `mesh`. */
  fitTo(mesh: THREE.Object3D, size: { w: number; h: number }, fill = 1.0): Shot {
    const center = new THREE.Vector3();
    mesh.getWorldPosition(center);
    const normal = new THREE.Vector3(0, 0, 1).applyQuaternion(mesh.getWorldQuaternion(new THREE.Quaternion()));
    const tan = Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2));
    const dh = size.h / 2 / tan;
    const dw = size.w / 2 / (tan * this.camera.aspect);
    const d = Math.max(dh, dw) / fill;
    return { position: center.clone().addScaledVector(normal, d), target: center };
  }

  update(t: number) {
    const a = this.life.amount;
    // Idle drift: well under a degree, one loop per dur-drift.
    const w = (Math.PI * 2) / DUR.drift;
    const sway = motion.reduced ? 0 : a * this.life.sway;
    const dx = Math.sin(t * w) * 0.006 * sway;
    const dy = Math.sin(t * w * 2 + 1.3) * 0.003 * sway;
    const px = motion.reduced ? 0 : this.parallax.x * a;
    const py = motion.reduced ? 0 : this.parallax.y * a;
    this.camera.position.set(this.position.x + px + dx, this.position.y + py + dy, this.position.z);
    this.camera.lookAt(this.target.x + px * 0.3, this.target.y + py * 0.3, this.target.z);
  }
}
