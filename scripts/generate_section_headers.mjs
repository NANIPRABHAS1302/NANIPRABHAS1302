#!/usr/bin/env node
/** Generates assets/headers/<slug>.svg: consistent animated section headings. Edit TITLES and re-run. */
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const ACCENT = "#ef4444";
const TITLES = [
  ["metrics", "LIVE METRICS", "what the code says"],
  ["where", "LOCATION & LOCAL TIME", "where I build from"],
  ["research", "RESEARCH", "papers and publications"],
  ["projects", "PROJECTS", "systems I have shipped"],
  ["stack", "TECH STACK", "tools I work with"],
  ["experience", "EXPERIENCE", "internships and roles"],
  ["more", "MORE", "interests and extras"],
];
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

mkdirSync(join(ROOT, "assets/headers"), { recursive: true });
for (const [slug, title, sub] of TITLES) {
  const w = 900, h = 64;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${esc(title)}">
  <title>${esc(title)}</title>
  <defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="${ACCENT}"/><stop offset="1" stop-color="${ACCENT}" stop-opacity="0"/></linearGradient></defs>
  <rect x="0" y="14" width="5" height="30" rx="2.5" fill="${ACCENT}"><animate attributeName="height" values="14;30;30" dur="0.9s" fill="freeze"/><animate attributeName="y" values="30;14;14" dur="0.9s" fill="freeze"/></rect>
  <text x="20" y="34" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="22" font-weight="700" letter-spacing="3" fill="#e6edf3">${esc(title)}
    <animate attributeName="opacity" values="0;1" dur="0.7s" fill="freeze"/></text>
  <text x="20" y="54" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11" letter-spacing="2" fill="#8b949e">${esc(sub.toUpperCase())}</text>
  <rect x="0" y="60" width="${w}" height="2" fill="url(#g)"><animate attributeName="width" values="0;${w}" dur="1.2s" fill="freeze"/></rect>
</svg>
`;
  writeFileSync(join(ROOT, "assets/headers", `${slug}.svg`), svg, "utf8");
}
console.log(`Wrote ${TITLES.length} section headers`);
