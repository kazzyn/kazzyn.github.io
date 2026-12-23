// Generates src/styles/tokens.css from design/tokens.json (the v2 design system).
// Run with `npm run tokens` after pulling a new tokens.json from the design system.
import { readFileSync, writeFileSync } from "node:fs";

const src = JSON.parse(readFileSync(new URL("../design/tokens.json", import.meta.url), "utf8"));
const themes = src.color.themes.map((t) => t.id); // first theme is the default
const perTheme = Object.fromEntries(themes.map((t) => [t, []]));
const shared = [];

const push = (name, value) => {
  if (value && typeof value === "object") {
    for (const t of themes) perTheme[t].push(`  --${name}: ${value[t] ?? value[themes[0]]};`);
  } else {
    shared.push(`  --${name}: ${value};`);
  }
};

for (const tok of src.color.tokens) push(tok.name, tok.value);
for (const [fam, stack] of Object.entries(src.type.families)) shared.push(`  --font-${fam}: ${stack};`);
for (const key of Object.keys(src)) {
  if (["name", "version", "color", "type"].includes(key)) continue;
  for (const tok of src[key].tokens ?? []) push(tok.name, tok.value);
}

let css = `/* ${src.name} — generated from tokens.json */\n`;
css += `:root {\n${shared.join("\n")}\n}\n`;
css += `:root, [data-theme="${themes[0]}"] {\n${perTheme[themes[0]].join("\n")}\n}\n`;
for (const t of themes.slice(1)) css += `[data-theme="${t}"] {\n${perTheme[t].join("\n")}\n}\n`;

// Type styles as utility classes (.cine-hero, .title-xl, .label, .micro …)
for (const group of src.type.groups) {
  for (const s of group.styles) {
    const lh = typeof s.lineHeight === "number" ? s.lineHeight : s.lineHeight;
    css += `.${s.name} { font-family: var(--font-${group.family}); font-size: ${s.fontSize}; line-height: ${lh}; font-weight: ${s.fontWeight};${s.letterSpacing ? ` letter-spacing: ${s.letterSpacing};` : ""} }\n`;
  }
}

writeFileSync(new URL("../src/styles/tokens.css", import.meta.url), css);
console.log("wrote src/styles/tokens.css");
