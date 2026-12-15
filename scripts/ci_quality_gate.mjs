#!/usr/bin/env node
/**
 * CI Quality Gate for NANIPRABHAS1302/NANIPRABHAS1302:
 *   1. Lints all .svg files as valid XML (no <script>, no bare '&', balanced svg root).
 *   2. Enforces 150 KB size budget for all non-collapsed SVGs in assets/.
 *   3. Validates README.md local links, image alt attributes, and URL syntax.
 *   4. Runs generate_where_card.mjs against tests/fixtures into a temp dir and verifies output.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = process.cwd();
const MAX_SVG_BYTES = 150 * 1024; // 150 KB budget
const COLLAPSED_EXEMPT = new Set([
  "github-metrics.svg",
  "assets/metrics/metrics-isocalendar.svg",
  "assets/metrics/skyline.svg"
]);

const errors = [];

function walkSvgs(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === ".git" || entry.name === "node_modules") continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walkSvgs(full, out);
    else if (entry.name.toLowerCase().endsWith(".svg")) out.push(full);
  }
  return out;
}

function lintSvgFile(filePath, enforceSize = true) {
  const rel = path.relative(ROOT, filePath).replace(/\\/g, "/");
  const content = fs.readFileSync(filePath, "utf8");
  const bytes = Buffer.byteLength(content, "utf8");

  if (!/<svg\b[^>]*>/i.test(content) || !/<\/svg>\s*$/i.test(content.trim())) {
    errors.push(`Invalid SVG root structure: ${rel}`);
  }
  if (/<script\b/i.test(content)) {
    errors.push(`Forbidden <script> tag inside SVG: ${rel}`);
  }
  // Check for unescaped ampersands outside XML entities
  const stripped = content.replace(/<!\[CDATA\[[\s\S]*?\]\]>/g, "");
  if (/&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)/.test(stripped)) {
    errors.push(`Unescaped '&' XML entity in SVG: ${rel}`);
  }
  if (enforceSize && !COLLAPSED_EXEMPT.has(rel) && bytes > MAX_SVG_BYTES) {
    errors.push(`SVG exceeds 150 KB budget (${bytes} bytes > ${MAX_SVG_BYTES}): ${rel}`);
  }
  return { rel, bytes };
}

// 1 & 2. Lint all repository SVGs and enforce 150 KB budget on non-collapsed SVGs
const svgs = walkSvgs(ROOT);
const svgReport = svgs.map((f) => lintSvgFile(f, true));

// 3. Check README.md links and alt text (ignoring HTML comments)
const readmePath = path.join(ROOT, "README.md");
const readmeRaw = fs.readFileSync(readmePath, "utf8");
const readme = readmeRaw.replace(/<!--[\s\S]*?-->/g, "");
let linksChecked = 0;

// Check every <img> tag has non-empty alt attribute
const imgTagRe = /<img\b[^>]*>/gi;
for (const match of readme.matchAll(imgTagRe)) {
  const tag = match[0];
  const altMatch = tag.match(/\balt\s*=\s*"([^"]*)"/i);
  if (!altMatch || !altMatch[1].trim()) {
    errors.push(`<img> missing non-empty alt text in README.md: ${tag.slice(0, 90)}`);
  }
}

// Validate src/srcset/href attributes in HTML tags
const attrRe = /\b(?:src|srcset|href)\s*=\s*"([^"]+)"/gi;
for (const match of readme.matchAll(attrRe)) {
  const target = match[1].trim();
  linksChecked++;
  if (target.startsWith("#") || target.startsWith("mailto:")) continue;
  if (/^https?:\/\//i.test(target)) {
    try {
      new URL(target);
    } catch {
      errors.push(`Malformed URL in README.md: ${target}`);
    }
    continue;
  }
  const cleanRel = target.split("#")[0].split("?")[0];
  const resolved = path.resolve(ROOT, cleanRel);
  if (!fs.existsSync(resolved)) {
    errors.push(`Broken local asset/link in README.md: ${target}`);
  }
}

// Validate Markdown links [label](target)
const mdLinkRe = /\[[^\]]+\]\(([^)\s]+)\)/g;
for (const match of readme.matchAll(mdLinkRe)) {
  const target = match[1].trim();
  linksChecked++;
  if (target.startsWith("#") || target.startsWith("mailto:")) continue;
  if (/^https?:\/\//i.test(target)) {
    try {
      new URL(target);
    } catch {
      errors.push(`Malformed markdown URL in README.md: ${target}`);
    }
    continue;
  }
  const cleanRel = target.split("#")[0].split("?")[0];
  if (!fs.existsSync(path.resolve(ROOT, cleanRel))) {
    errors.push(`Broken local markdown link in README.md: ${target}`);
  }
}

// 4. Run offline fixture generator check in a temporary directory
const tmpOut = fs.mkdtempSync(path.join(os.tmpdir(), "where-ci-"));
let fixtureResult = null;
try {
  const out = execFileSync(
    process.execPath,
    ["scripts/generate_where_card.mjs", "--fixtures", "tests/fixtures", "--out-dir", tmpOut],
    { cwd: ROOT, encoding: "utf8" }
  ).trim();
  fixtureResult = JSON.parse(out);
  lintSvgFile(fixtureResult.darkPath, true);
  lintSvgFile(fixtureResult.lightPath, true);
} catch (err) {
  errors.push(`Offline fixture generation failed: ${err.message}`);
} finally {
  fs.rmSync(tmpOut, { recursive: true, force: true });
}

if (errors.length) {
  console.error(JSON.stringify({ qualityGateOk: false, errors }, null, 2));
  process.exit(1);
}

console.log(
  JSON.stringify(
    {
      qualityGateOk: true,
      svgsLinted: svgReport.length,
      maxNonCollapsedBytes: Math.max(
        0,
        ...svgReport.filter((s) => !COLLAPSED_EXEMPT.has(s.rel)).map((s) => s.bytes)
      ),
      linksChecked,
      fixtureCheck: {
        darkBytes: fixtureResult.darkBytes,
        lightBytes: fixtureResult.lightBytes
      }
    },
    null,
    2
  )
);
