import * as THREE from "three";

export type Hotspot = "monitor" | "phone" | "about" | "lamp";

/** Raycast hover and click for the interactive desk objects. */
export class Picker {
  private readonly ray = new THREE.Raycaster();
  /** Cursor in clip space; (9, 9) while there is none. */
  readonly ndc = new THREE.Vector2(9, 9);
  private readonly targets: { id: Hotspot; obj: THREE.Object3D }[] = [];
  hovered: Hotspot | null = null;
  enabled = false;
  onHover?: (id: Hotspot | null) => void;
  onPick?: (id: Hotspot) => void;

  constructor(private readonly camera: THREE.Camera, canvas: HTMLCanvasElement) {
    canvas.addEventListener("pointermove", (e) => {
      this.ndc.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
    });
    canvas.addEventListener("pointerleave", () => this.ndc.set(9, 9));
    canvas.addEventListener("click", (e) => {
      if (!this.enabled) return;
      this.ndc.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
      const hit = this.cast();
      if (hit) this.onPick?.(hit);
    });
  }

  add(id: Hotspot, obj: THREE.Object3D) {
    this.targets.push({ id, obj });
  }

  private cast(): Hotspot | null {
    this.ray.setFromCamera(this.ndc, this.camera);
    let best: { id: Hotspot; d: number } | null = null;
    for (const t of this.targets) {
      const hit = this.ray.intersectObject(t.obj, true)[0];
      if (hit && (!best || hit.distance < best.d)) best = { id: t.id, d: hit.distance };
    }
    return best?.id ?? null;
  }

  update() {
    const next = this.enabled ? this.cast() : null;
    if (next !== this.hovered) {
      this.hovered = next;
      document.body.style.cursor = next ? "pointer" : "";
      this.onHover?.(next);
    }
  }
}
