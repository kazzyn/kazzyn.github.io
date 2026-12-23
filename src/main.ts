import "@fontsource-variable/dm-sans/opsz.css";
import "./styles/tokens.css";
import "./styles/ds.css";
import "./styles/app.css";

/*
  Entry point. The 3D desk needs WebGL; without it (hardened browsers, blocked GPUs)
  the same overlays are shown as a plain scrolling page instead of a frozen loader.
  ?view=list opens that page on purpose ("View all work").
*/
function hasWebGL() {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") ?? c.getContext("webgl"));
  } catch {
    return false;
  }
}

async function start() {
  if (new URLSearchParams(location.search).get("view") === "list") {
    const { runFlat } = await import("./flat");
    return runFlat();
  }
  if (hasWebGL()) {
    try {
      await import("./desk");
      return;
    } catch (err) {
      // The context test passed but three.js still could not start a renderer.
      const { runFlat } = await import("./flat");
      return runFlat(err);
    }
  }
  const { runFlat } = await import("./flat");
  runFlat("WebGL is not available");
}
void start();
