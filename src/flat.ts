import { buildRoster, buildDeck, buildAbout, buildContact, startClock } from "./ui/overlays";

/**
 * The site without the 3D desk: monitor roster, phone deck, about me and contact note stacked as
 * one scrolling page. Same markup and builders as the desk, laid out by body.is-flat in app.css.
 * Called without a reason when the visitor asked for it (?view=list).
 */
export function runFlat(reason?: unknown) {
  if (reason) console.warn("3D desk unavailable, showing the flat site:", reason);
  const $ = (id: string) => document.getElementById(id)!;
  document.body.classList.add("is-flat");
  document.body.dataset.state = "flat";
  for (const id of ["loader", "cinema", "boss", "hud", "labels", "skip", "back", "cover", "flash", "webBack", "allWork"]) $(id).hidden = true;
  document.querySelector<HTMLElement>("canvas.webgl")!.hidden = true;
  $("webDesk").hidden = !!reason; // no way back to a desk that cannot run

  const announce = (msg: string) => ($("announce").textContent = msg);
  const roster = buildRoster({ announce, onBack: () => undefined });
  const deck = buildDeck();
  buildAbout();
  buildContact();
  startClock();

  for (const id of ["web", "phoneUI", "about", "contact"]) {
    const el = $(id);
    el.hidden = false;
    el.classList.add("is-on");
  }
  roster.open();

  // Arrow keys act on whichever section has focus.
  $("web").addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    roster.step(e.key === "ArrowDown" ? 1 : -1);
  });
  $("deck").addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") deck.next();
    if (e.key === "ArrowLeft") deck.prev();
  });
}
