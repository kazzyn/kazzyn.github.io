import gsap from "gsap";
import { webProjects, mobileProjects, contact, me, type Project } from "../content/projects";
import { DUR, EASE, motion } from "../motion";

const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

const linkButton = (p: Project) =>
  p.url
    ? `<a class="dp-btn dp-btn--primary" href="${esc(p.url)}" target="_blank" rel="noopener" draggable="false">${esc(p.cta ?? "Open live demo")}<span class="dp-btn__arrow"></span></a>`
    : "";

/** Letters as spans, so the vertical word can type on and the title can rise letter by letter. */
const letters = (t: string) => [...t].map((c) => `<span>${c === " " ? "&nbsp;" : esc(c)}</span>`).join("");

/** Label and value rows under the story. Shared with the 3D screen's drawing (scene/Desk.ts), like STORY. */
export const specRows = (p: Project): [string, string][] => [
  ["Built with", p.stack.join(", ")],
  ["Year", p.year],
];

/** Headings for the three parts of a project's story. */
export const STORY = ["The problem", "What I did", "How it turned out"];
const storyHtml = (p: Project) => p.story.map((t, i) => `<div><h4>${STORY[i]}</h4><p>${esc(t)}</p></div>`).join("");

const rowsHtml = (rows: [string, string][]) => rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("");

/**
 * Monitor: the project menu. A rail of cards that never moves, and a stage that rebuilds
 * for each project: preview resolves from grey through a block dropout, the wedge wipes in,
 * the vertical word types on, then title, rows and button settle.
 */
export function buildRoster(opts: { announce: (msg: string) => void; onBack: () => void }) {
  const total = webProjects.length;
  const rows = $("webRows");
  rows.innerHTML = webProjects
    .map(
      (p, i) => `<li><button class="web__row" type="button" data-i="${i}" aria-current="false">
        <img class="web__thumb" src="${esc(p.img)}" alt="" /><span class="web__row-name">${esc(p.name)}</span><span class="web__row-kind">${esc(p.kind ?? "")}</span>
      </button></li>`,
    )
    .join("");
  const rowEls = [...rows.querySelectorAll<HTMLButtonElement>(".web__row")];
  $("webTiles").innerHTML = "<i></i>".repeat(40);
  const tiles = [...$("webTiles").children] as HTMLElement[];
  $("webBack").addEventListener("click", opts.onBack);

  let cur = 0;
  let tl: gsap.core.Timeline | null = null;

  const fill = (i: number) => {
    const p = webProjects[i];
    rowEls.forEach((r, j) => r.setAttribute("aria-current", String(j === i)));
    rows.scrollLeft = rowEls[i].offsetLeft - rows.offsetLeft; // narrow layout: keep the active tab in view
    const img = $<HTMLImageElement>("webImg");
    img.src = p.img;
    img.alt = `Screenshot of ${p.name}`;
    $("webHere").textContent = p.name;
    $("webPos").textContent = `${i + 1} / ${total}`;
    $("webWord").innerHTML = letters(p.word ?? "");
    $("webKind").textContent = p.kind ?? "";
    $("webNameSr").textContent = p.name;
    $("webName").innerHTML = p.name.split(" ").map((w) => `<span class="web__w">${letters(w)}</span>`).join("");
    $("webStory").innerHTML = storyHtml(p);
    $("webSpec").innerHTML = rowsHtml(specRows(p));
    $("webActions").innerHTML = linkButton(p);
  };

  /** full: first open (about 1.5s). Otherwise a project-to-project swap (about 900ms). */
  const play = (full: boolean) => {
    tl?.kill();
    const stage = $("webStage");
    if (motion.reduced) {
      tl = gsap.timeline().fromTo(stage, { opacity: 0 }, { opacity: 1, duration: DUR.reduced, ease: "none" });
      return;
    }
    const k = full ? 1.6 : 1;
    const out = EASE.settle;
    tl = gsap.timeline();
    // media: grey duotone, blur and push settle, then colour through the block dropout
    tl.fromTo("#webShot", { filter: "grayscale(1)" }, { filter: "grayscale(0)", duration: 0.62 * k, ease: "steps(6)" }, 0);
    tl.fromTo("#webMedia", { scale: 1.06, filter: "blur(8px)" }, { scale: 1, filter: "blur(0px)", duration: DUR.shot * k, ease: out }, 0);
    tl.set(tiles, { opacity: 1 }, 0);
    tiles.forEach((t) => tl!.set(t, { opacity: 0 }, (0.16 + Math.random() * 0.26) * k));
    // the vertical word types on from its foot
    tl.fromTo("#webWord > span", { opacity: 0 }, { opacity: 1, duration: 0.001, stagger: full ? 0.09 : 0.05 }, 0.14 * k);
    // the wedge wipes in from the right edge
    tl.fromTo("#webSlab", { clipPath: "polygon(100% 0%, 100% 0%, 100% 100%, 100% 100%)" }, { clipPath: "polygon(38% 0%, 100% 0%, 100% 100%, 8% 100%)", duration: DUR.shot * k, ease: EASE.pan }, 0.06 * k);
    // title rises behind its mask, then the story part by part, the button, and the rows
    tl.fromTo("#webKind", { opacity: 0 }, { opacity: 1, duration: DUR.ui * k, ease: EASE.ui }, 0.12 * k);
    tl.fromTo("#webName .web__w > span", { yPercent: 105 }, { yPercent: 0, duration: DUR.shot * k, ease: out, stagger: 0.02 * k }, 0.16 * k);
    tl.fromTo("#webStory > div", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: DUR.shot * k, ease: out, stagger: 0.14 * k }, 0.28 * k);
    tl.fromTo("#webSpec > div", { opacity: 0, x: 28 }, { opacity: 1, x: 0, duration: DUR.line * k, ease: out, stagger: 0.06 * k }, 0.6 * k);
    tl.fromTo("#webActions", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: DUR.line * k, ease: out }, 0.44 * k);
  };

  const go = (i: number, full = false) => {
    cur = (i + total) % total;
    fill(cur);
    play(full);
  };

  rowEls.forEach((r) =>
    r.addEventListener("click", () => {
      const i = Number(r.dataset.i);
      if (i === cur) return;
      go(i);
      opts.announce(`Project ${i + 1} of ${total}: ${webProjects[i].name}`);
    }),
  );

  fill(0);
  return {
    /** Called when the monitor opens: settle on project 1 with the full reveal. */
    open: () => go(0, true),
    step: (d: number) => {
      go(cur + d);
      rowEls[cur].focus({ preventScroll: true });
      opts.announce(`Project ${cur + 1} of ${total}: ${webProjects[cur].name}`);
    },
    focus: () => rowEls[cur].focus({ preventScroll: true }),
  };
}

/** Phone: PhoneDeck cards with swipe, arrow keys and segment dots. Each card scrolls down to its story. */
export function buildDeck() {
  const wrap = $("deckCards");
  const dots = $("deckDots");
  const screen = $("deck");
  const total = mobileProjects.length;
  $("deckN").nextElementSibling!.textContent = `/ ${total}`;
  wrap.innerHTML = mobileProjects
    .map(
      (p, i) => `
      <div class="deck__card" data-i="${i}" role="group" aria-roledescription="slide" aria-label="${i + 1} of ${total}: ${esc(p.name)}">
        <div class="deck__page">
          <div class="deck__media"><img src="${esc(p.img)}" alt="${esc(p.name)} on a phone" draggable="false" /></div>
          <div class="deck__info">
            <h3 class="deck__name">${esc(p.name)}</h3>
            <p class="deck__line">${esc(p.line ?? "")}</p>
            <p class="deck__stack">${p.stack.map(esc).join(", ")}</p>
            ${linkButton(p)}
          </div>
        </div>
        <div class="story deck__story">${storyHtml(p)}</div>
      </div>`,
    )
    .join("");
  dots.innerHTML = mobileProjects.map(() => "<span></span>").join("");
  const cards = [...wrap.children] as HTMLElement[];
  let i = 0;

  /** Put the cards in place. `drag` is how far the finger has pulled them, in card widths. */
  const place = (drag = 0) => {
    const half = Math.floor(total / 2);
    cards.forEach((c, j) => {
      const o = ((j - i + total + half) % total) - half + drag; // a ring: the last card sits left of the first
      const away = Math.min(Math.abs(o), 1);
      c.style.transform = `translateX(${o * 104}%) scale(${1 - 0.08 * away})`;
      c.style.opacity = away < 1 ? "1" : "0";
    });
  };
  const render = () => {
    place();
    cards.forEach((c, j) => (c.inert = j !== i)); // hidden cards hold links: keep them out of the tab order too
    [...dots.children].forEach((d, j) => d.classList.toggle("is-on", j === i));
    $("deckN").textContent = String(i + 1);
  };
  const go = (n: number) => {
    i = (n + total) % total;
    cards[i].scrollTop = 0;
    render();
  };

  // The cards follow the finger, then settle on whichever one you let go at.
  let sx: number | null = null;
  let held = false;
  screen.addEventListener("pointerdown", (e) => {
    sx = e.clientX;
    held = false;
  });
  screen.addEventListener("pointermove", (e) => {
    if (sx === null) return;
    const dx = e.clientX - sx;
    if (!held && Math.abs(dx) < 12) return; // a click can slip a little
    if (!held) screen.setPointerCapture(e.pointerId);
    held = true;
    wrap.classList.add("is-held");
    place(Math.max(-1, Math.min(1, dx / screen.clientWidth)));
  });
  const release = (e: PointerEvent) => {
    if (sx === null) return;
    const dx = e.type === "pointerup" ? e.clientX - sx : 0;
    sx = null;
    setTimeout(() => (held = false)); // after the click this release may cause
    wrap.classList.remove("is-held");
    if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1));
    else place();
  };
  screen.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    cards[i].scrollBy({ top: e.key === "ArrowDown" ? 120 : -120, behavior: motion.reduced ? "auto" : "smooth" });
  });
  screen.addEventListener("pointerup", release);
  screen.addEventListener("pointercancel", release);
  // A swipe that ends on the button is not a click on it.
  screen.addEventListener("click", (e) => held && e.preventDefault(), true);
  render();
  return {
    next: () => go(i + 1),
    prev: () => go(i - 1),
    reset: () => go(0),
    focus: () => screen.focus({ preventScroll: true }),
  };
}

/** Tablet: who made all this. */
export function buildAbout() {
  $<HTMLImageElement>("aboutImg").src = me.photo;
  $("aboutName").textContent = me.name;
  $("aboutRole").textContent = me.role;
  $("aboutBio").textContent = me.bio;
  $("aboutFacts").innerHTML = rowsHtml(me.facts);
  $<HTMLAnchorElement>("aboutResume").href = me.resume;
}

export function buildContact() {
  const email = $<HTMLAnchorElement>("contactEmail");
  email.href = `mailto:${contact.email}`;
  email.firstChild!.textContent = contact.email;
  $("contactLinks").innerHTML = contact.links
    .map((l) => `<li><a href="${esc(l.href)}" target="_blank" rel="noopener">${esc(l.label)}</a></li>`)
    .join("");
}

/** Local clock for the phone status bar (UTC+8). */
export function startClock() {
  const phone = $("phoneClock");
  const tick = () => {
    phone.textContent = new Date(Date.now() + 8 * 3600e3).toISOString().slice(11, 16);
  };
  tick();
  setInterval(tick, 1000);
}
