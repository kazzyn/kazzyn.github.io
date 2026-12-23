import { defineConfig, type Plugin } from "vite";
import { webProjects, mobileProjects, me, contact } from "./src/content/projects";

/** Writes the plain version for visitors (and crawlers) that run no scripts, from the same content as the site. */
const plainVersion = (): Plugin => ({
  name: "plain-version",
  transformIndexHtml(html) {
    const link = (href: string, text: string) => `<a href="${href}">${text}</a>`;
    const work = [...webProjects, ...mobileProjects.filter((m) => !webProjects.some((w) => w.name === m.name))];
    const list = work.map((p) => `<li><h2>${link(p.url, p.name)}</h2><p>${p.story.join(" ")}</p></li>`).join("");
    const links = [link(`mailto:${contact.email}`, contact.email), ...contact.links.map((l) => link(l.href, l.label))].join(" ");
    return html.replace("<!-- plain version -->", `<noscript><div class="plain"><h1>${me.name}</h1><p>${me.role}. ${me.bio}</p><p>${links}</p><ul>${list}</ul></div></noscript>`);
  },
});

export default defineConfig({
  plugins: [plainVersion()],
  build: { target: "es2022", chunkSizeWarningLimit: 900 },
});
