// Motion tokens from the design system, in seconds, plus their GSAP ease names.
import tokens from "../design/tokens.json";

const ms = (name: string) => {
  const tok = tokens.duration.tokens.find((t) => t.name === name);
  if (!tok) throw new Error(`missing token ${name}`);
  return parseFloat(tok.value) / 1000;
};

export const DUR = {
  frame: ms("dur-frame"),
  cut: ms("dur-cut"),
  ui: ms("dur-ui"),
  line: ms("dur-line"),
  shot: ms("dur-shot"),
  title: ms("dur-title"),
  camera: ms("dur-camera"),
  drift: ms("dur-drift"),
  exit: 0.36, // "Exits are short": 360ms with ease-exit
  reduced: 0.2, // reduced-motion crossfade
} as const;

export const EASE = {
  settle: "expo.out",
  pan: "expo.inOut",
  exit: "expo.in",
  ui: "power3.out",
  drift: "sine.inOut",
} as const;

const rmQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
export const motion = { reduced: rmQuery.matches };
rmQuery.addEventListener("change", (e) => (motion.reduced = e.matches));

/** Wait n seconds (used to hold a beat). */
export const wait = (s: number) => new Promise<void>((r) => setTimeout(r, s * 1000));

/** Restart a CSS-driven .dp-shot entrance (add .is-on on the next frame). */
export function playShot(el: HTMLElement) {
  el.classList.remove("is-on", "is-out");
  void el.offsetWidth;
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("is-on")));
}

/** Short exit for a .dp-shot, resolves when it has left. */
export async function exitShot(el: HTMLElement) {
  el.classList.add("is-out");
  el.classList.remove("is-on");
  await wait(motion.reduced ? DUR.reduced : DUR.exit);
}

/** The cut: one bright frame plus the red/cyan split on the given element. */
export function fireCut(flash: HTMLElement, chroma?: HTMLElement | null) {
  if (motion.reduced) return;
  for (const el of [flash, chroma]) {
    if (!el) continue;
    el.classList.remove("is-firing");
    void el.offsetWidth;
    el.classList.add("is-firing");
  }
}
