#!/usr/bin/env node
/**
 * build_tech_stack_svg.mjs
 * Builds assets/tech/stack.svg from the Simple Icons set (CC0) so your tech
 * stack is ONE local, animated SVG instead of dozens of third-party badge requests.
 *
 * One-time setup:  npm install simple-icons
 * Run:             node scripts/build_tech_stack_svg.mjs
 *
 * Edit ROWS below. "si:<Name>" uses a Simple Icons logo (e.g. si:Python);
 * "t:<Label>" makes a text chip for things that have no logo (AWS, LightGBM...).
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import * as icons from "simple-icons";

const ROOT = process.env.PROFILE_ROOT ?? resolve(dirname(fileURLToPath(import.meta.url)), "..");
const ROWS = [
  ["LANGUAGES", ["si:Python", "si:Javascript", "si:Typescript", "si:C", "si:Cplusplus", "t:Java", "si:Html5", "si:Css3"]],
  ["AI / ML", ["si:Pytorch", "si:Tensorflow", "si:Keras", "si:Scikitlearn", "si:Opencv", "si:Huggingface", "t:LightGBM", "t:MARL · PPO", "t:LLM · RAG"]],
  ["FULL-STACK", ["si:React", "si:Nodedotjs", "si:Express", "si:Fastapi", "si:Flask", "si:Streamlit", "si:Tailwindcss", "si:Vite"]],
  ["DATA & MAPS", ["si:Pandas", "si:Numpy", "si:Mongodb", "si:Sqlite", "si:Postgresql", "si:Leaflet", "t:NetworkX", "t:SUMO"]],
  ["CLOUD & TOOLS", ["t:AWS", "si:Googlecloud", "si:Vercel", "si:Docker", "si:Git", "si:Github", "si:Githubactions", "si:Linux", "si:Jupyter", "si:Googlecolab"]],
];
const ACCENT = "#ef4444";
const mono = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace";
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const lum = (hex) => { const n = parseInt(hex, 16); const r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255; return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255; };

const W = 900, LABEL = 150, ROW_H = 74, TOP = 16;
let body = "", delay = 0;
ROWS.forEach(([label, items], r) => {
  const y = TOP + r * ROW_H;
  body += `<text x="0" y="${y + 36}" font-family="${mono}" font-size="11" letter-spacing="2" fill="#8b949e">${esc(label)}</text>`;
  body += `<line x1="0" y1="${y + 62}" x2="${W}" y2="${y + 62}" stroke="#21262d"/>`;
  let x = LABEL;
  for (const item of items) {
    const [kind, name] = item.split(":");
    let chip, width;
    if (kind === "si") {
      const icon = icons["si" + name];
      if (!icon) { console.warn("missing icon:", name); continue; }
      const color = lum(icon.hex) < 0.28 ? "#e6edf3" : "#" + icon.hex;
      width = 52;
      chip = `<title>${esc(icon.title)}</title><rect width="44" height="44" rx="11" fill="#161b22" stroke="#30363d"/>` +
        `<g transform="translate(10,10) scale(1)"><path d="${icon.path}" fill="${color}"/></g>`;
    } else {
      width = Math.max(64, name.length * 8.4 + 28);
      chip = `<title>${esc(name)}</title><rect width="${(width - 8).toFixed(0)}" height="44" rx="11" fill="#161b22" stroke="#30363d"/>` +
        `<text x="${((width - 8) / 2).toFixed(0)}" y="27" text-anchor="middle" font-family="${mono}" font-size="12" font-weight="700" fill="${ACCENT}">${esc(name)}</text>`;
    }
    const d = (delay++ * 0.05).toFixed(2);
    // CSS animation with backwards fill: chips are visible by default, so viewers
    // without animation support still see everything.
    body += `<g transform="translate(${x.toFixed(0)},${y + 8})"><g class="c" style="animation-delay:${d}s">` + chip + `</g></g>`;
    x += width;
  }
});

const H = TOP + ROWS.length * ROW_H;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Technical stack">
<title>Technical stack</title>
<style>.c{animation:chipin .45s ease-out both}@keyframes chipin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}@media (prefers-reduced-motion:reduce){.c{animation:none}}</style>
${body}
</svg>
`;
mkdirSync(join(ROOT, "assets/tech"), { recursive: true });
writeFileSync(join(ROOT, "assets/tech/stack.svg"), svg, "utf8");
console.log(`Wrote assets/tech/stack.svg (${svg.length} bytes)`);
