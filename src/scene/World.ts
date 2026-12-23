import * as THREE from "three";

/** The lens for everything but the opening, which borrows the photo's. */
export const FOV = 42;

/** Renderer, scene, camera and the frame loop. */
export class World {
  readonly renderer: THREE.WebGLRenderer;
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  readonly loading = new THREE.LoadingManager();
  private readonly tickers = new Set<(dt: number, t: number) => void>();
  private readonly timer = new THREE.Timer();
  /** True while a full-screen overlay hides the scene: no ticks, no draws. */
  paused = false;

  constructor(readonly canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    // The desk's pictures and screens are already in final colours (Desk.ts): no tone mapping, lights or shadows.
    this.scene.background = new THREE.Color("#0b0d10");

    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.05, 40);
    this.scene.add(this.camera);

    this.resize();
    window.addEventListener("resize", () => this.resize());
    this.timer.connect(document);

    this.renderer.setAnimationLoop((time) => {
      this.timer.update(time);
      if (this.paused) return;
      const dt = Math.min(this.timer.getDelta(), 0.1);
      const t = this.timer.getElapsed();
      for (const fn of this.tickers) fn(dt, t);
      this.renderer.render(this.scene, this.camera);
    });
  }

  onTick(fn: (dt: number, t: number) => void) {
    this.tickers.add(fn);
    return () => this.tickers.delete(fn);
  }

  get aspect() {
    return this.camera.aspect;
  }

  resize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    window.dispatchEvent(new CustomEvent("world:resize"));
  }
}
