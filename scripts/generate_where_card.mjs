#!/usr/bin/env node
/**
 * generate_where_card.mjs
 * Builds dark (assets/where-i-am.svg) and light (assets/where-i-am-light.svg)
 * Natural Earth world map cards with India highlighted, pulsing Bengaluru marker,
 * local IST time, live Open-Meteo weather (no API key), and live GitHub repo stats.
 *
 * Pure SVG + SMIL/CSS (zero <script>, respects prefers-reduced-motion, < 150 KB).
 * Fail-safe: preserves previous SVGs on API timeout/outage and exits 0.
 *
 * Usage:
 *   node scripts/generate_where_card.mjs
 *   node scripts/generate_where_card.mjs --fixtures tests/fixtures
 *   node scripts/generate_where_card.mjs --fixtures tests/fixtures --out-dir /tmp/preview
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "..");
const args = process.argv.slice(2);
const argVal = (n) => {
  const i = args.indexOf(`--${n}`);
  return i >= 0 ? args[i + 1] : undefined;
};
const fixturesDir = argVal("fixtures");
const outDirOverride = argVal("out-dir");
const configPath = resolve(argVal("config") ?? join(HERE, "where-i-am.config.json"));
const cfg = JSON.parse(readFileSync(configPath, "utf8"));
const world = JSON.parse(readFileSync(join(HERE, "data", "world-countries.json"), "utf8"));

const FETCH_TIMEOUT_MS = 8000;

// ---------------------------------------------------------------- data fetch
async function getJson(url, fixtureName, headers = {}) {
  if (fixturesDir) {
    return JSON.parse(readFileSync(join(resolve(fixturesDir), fixtureName), "utf8"));
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
  try {
    const res = await fetch(url, {
      headers: { "User-Agent": "where-i-am-card", ...headers },
      signal: controller.signal
    });
    if (!res.ok) throw new Error(`${res.status} ${res.statusText} for ${url}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

const ghHeaders = process.env.GITHUB_TOKEN
  ? { Authorization: `Bearer ${process.env.GITHUB_TOKEN}` }
  : {};

async function loadData() {
  const wUrl =
    `https://api.open-meteo.com/v1/forecast?latitude=${cfg.lat}&longitude=${cfg.lon}` +
    `&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,is_day` +
    `&daily=temperature_2m_max,temperature_2m_min&timezone=${encodeURIComponent(cfg.timezone)}&forecast_days=1`;
  const [weather, user, repos] = await Promise.all([
    getJson(wUrl, "weather.json"),
    getJson(`https://api.github.com/users/${cfg.owner}`, "user.json", ghHeaders),
    getJson(
      `https://api.github.com/users/${cfg.owner}/repos?per_page=100&type=owner&sort=pushed`,
      "repos.json",
      ghHeaders
    )
  ]);
  return { weather, user, repos };
}

// ---------------------------------------------------------------- helpers
const esc = (s) =>
  String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
const clip = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

function project(lon, lat) {
  const {
    scale: k,
    translate: [tx, ty]
  } = world.projection;
  const l = (lon * Math.PI) / 180;
  const p = (lat * Math.PI) / 180;
  const p2 = p * p;
  const p4 = p2 * p2;
  const rx = l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)));
  const ry = p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)));
  return [k * rx + tx, ty - k * ry];
}

function ago(iso, now) {
  const m = Math.max(0, Math.round((now - new Date(iso)) / 60000));
  if (m < 60) return `${Math.max(1, m)}m ago`;
  const h = Math.round(m / 60);
  if (h < 48) return `${h}h ago`;
  return `${Math.round(h / 24)}d ago`;
}

const WMO = (code) => {
  if (code === 0) return ["Clear sky", "clear"];
  if (code === 1) return ["Mostly clear", "clear"];
  if (code === 2) return ["Partly cloudy", "partly"];
  if (code === 3) return ["Overcast", "cloud"];
  if (code === 45 || code === 48) return ["Fog", "fog"];
  if (code >= 51 && code <= 57) return ["Drizzle", "rain"];
  if (code >= 61 && code <= 67) return ["Rain", "rain"];
  if (code >= 71 && code <= 77) return ["Snow", "snow"];
  if (code >= 80 && code <= 82) return ["Rain showers", "rain"];
  if (code >= 85 && code <= 86) return ["Snow showers", "snow"];
  if (code >= 95) return ["Thunderstorm", "storm"];
  return ["Unknown", "cloud"];
};

const THEMES = {
  dark: {
    bg: "#0d1117",
    land: "#1b222d",
    landStroke: "#0d1117",
    border: "#30363d",
    panelBg: "#0d1117",
    panelOpacity: ".88",
    chipBg: "#0d1117",
    textPrimary: "#ffffff",
    textBody: "#e6edf3",
    textMuted: "#8b949e",
    textChip: "#c9d1d9",
    accent: cfg.accent || "#ef4444",
    liveDot: "#3fb950",
    markerCenter: "#ffffff",
    cloudMain: "#8b949e",
    cloudLight: "#9aa4b0",
    cloudDark: "#6e7681",
    moonFill: "#e6edf3",
    rainColor: "#58a6ff",
    sunColor: "#f5b83d",
    auraOpacity: ".22",
    showNightStars: true
  },
  light: {
    bg: "#f8fafc",
    land: "#cbd5e1",
    landStroke: "#f8fafc",
    border: "#cbd5e1",
    panelBg: "#ffffff",
    panelOpacity: ".94",
    chipBg: "#ffffff",
    textPrimary: "#0f172a",
    textBody: "#1e293b",
    textMuted: "#475569",
    textChip: "#1e293b",
    accent: cfg.accentLight || "#dc2626",
    liveDot: "#059669",
    markerCenter: "#ffffff",
    cloudMain: "#64748b",
    cloudLight: "#94a3b8",
    cloudDark: "#475569",
    moonFill: "#334155",
    rainColor: "#0284c7",
    sunColor: "#d97706",
    auraOpacity: ".14",
    showNightStars: false
  }
};

// ---------------------------------------------------------------- weather icon
function weatherIcon(kind, isDay, t) {
  const cloud = (fill = t.cloudMain) =>
    `<g fill="${fill}"><circle cx="22" cy="34" r="12"/><circle cx="36" cy="28" r="15"/><circle cx="48" cy="36" r="10"/><rect x="14" y="34" width="42" height="12" rx="6"/></g>`;
  const drops = (n, color) =>
    Array.from(
      { length: n },
      (_, i) =>
        `<line x1="${22 + i * 10}" y1="50" x2="${19 + i * 10}" y2="58" stroke="${color}" stroke-width="2.5" stroke-linecap="round">` +
        `<animate attributeName="opacity" values="0;1;0" dur="1s" begin="${(i * 0.23).toFixed(2)}s" repeatCount="indefinite"/>` +
        `<animateTransform attributeName="transform" type="translate" values="0 -6;0 8" dur="1s" begin="${(i * 0.23).toFixed(2)}s" repeatCount="indefinite"/></line>`
    ).join("");
  const sun = (cx, cy, r) =>
    `<g><circle cx="${cx}" cy="${cy}" r="${r}" fill="${t.sunColor}"/>` +
    `<g stroke="${t.sunColor}" stroke-width="2.5" stroke-linecap="round">` +
    Array.from({ length: 8 }, (_, i) => {
      const a = (i * Math.PI) / 4;
      const r1 = r + 5;
      const r2 = r + 10;
      return `<line x1="${(cx + Math.cos(a) * r1).toFixed(1)}" y1="${(cy + Math.sin(a) * r1).toFixed(1)}" x2="${(cx + Math.cos(a) * r2).toFixed(1)}" y2="${(cy + Math.sin(a) * r2).toFixed(1)}"/>`;
    }).join("") +
    `<animateTransform attributeName="transform" type="rotate" from="0 ${cx} ${cy}" to="360 ${cx} ${cy}" dur="24s" repeatCount="indefinite"/></g></g>`;
  const moon = (cx, cy) =>
    `<g><circle cx="${cx}" cy="${cy}" r="14" fill="${t.moonFill}"/><circle cx="${cx + 7}" cy="${cy - 5}" r="12" fill="${t.panelBg}"/>` +
    `<circle cx="${cx + 20}" cy="${cy - 12}" r="1.6" fill="${t.moonFill}"><animate attributeName="opacity" values="1;.2;1" dur="2.4s" repeatCount="indefinite"/></circle></g>`;

  switch (kind) {
    case "clear":
      return isDay ? sun(30, 30, 11) : moon(28, 32);
    case "partly":
      return (
        (isDay ? sun(24, 24, 9) : moon(22, 24)) +
        `<g><animateTransform attributeName="transform" type="translate" values="-2 0;3 0;-2 0" dur="7s" repeatCount="indefinite"/>${cloud(t.cloudLight)}</g>`
      );
    case "cloud":
      return `<g><animateTransform attributeName="transform" type="translate" values="-2 0;3 0;-2 0" dur="7s" repeatCount="indefinite"/>${cloud()}</g>`;
    case "fog":
      return (
        cloud(t.cloudDark) +
        `<g stroke="${t.cloudMain}" stroke-width="3" stroke-linecap="round"><line x1="14" y1="52" x2="48" y2="52"><animate attributeName="opacity" values=".3;1;.3" dur="3s" repeatCount="indefinite"/></line><line x1="20" y1="58" x2="54" y2="58"><animate attributeName="opacity" values="1;.3;1" dur="3s" repeatCount="indefinite"/></line></g>`
      );
    case "rain":
      return cloud(t.cloudDark) + drops(4, t.rainColor);
    case "storm":
      return (
        cloud(t.cloudDark) +
        `<path d="M34 42 L26 56 H33 L30 66 L42 50 H35 Z" fill="${t.sunColor}"><animate attributeName="opacity" values="1;1;.15;1;.15;1" dur="2.4s" repeatCount="indefinite"/></path>`
      );
    case "snow":
      return (
        cloud(t.cloudMain) +
        Array.from(
          { length: 4 },
          (_, i) =>
            `<circle cx="${22 + i * 10}" cy="52" r="2.2" fill="${t.rainColor}"><animateTransform attributeName="transform" type="translate" values="0 -4;0 10" dur="2s" begin="${(i * 0.4).toFixed(1)}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="2s" begin="${(i * 0.4).toFixed(1)}s" repeatCount="indefinite"/></circle>`
        ).join("")
      );
    default:
      return cloud();
  }
}

// ---------------------------------------------------------------- build svg
function build({ weather, user, repos }, mode = "dark") {
  const t = THEMES[mode] || THEMES.dark;
  const now = new Date();
  const W = 960;
  const H = 540;
  const cur = weather.current;
  const day = weather.daily;
  const [label, kind] = WMO(cur.weather_code);
  const tz = cfg.timezone;
  const time = new Intl.DateTimeFormat("en-GB", {
    timeZone: tz,
    hour: "2-digit",
    minute: "2-digit",
    hour12: false
  }).format(now);
  const date = new Intl.DateTimeFormat("en-GB", {
    timeZone: tz,
    weekday: "short",
    day: "2-digit",
    month: "short"
  }).format(now);
  const [mx, my] = project(cfg.lon, cfg.lat);

  const own = repos.filter((r) => !r.fork);
  const stars = own.reduce((s, r) => s + (r.stargazers_count || 0), 0);
  const active = [...own]
    .filter((r) => r.name.toLowerCase() !== cfg.owner.toLowerCase())
    .sort((a, b) => new Date(b.pushed_at) - new Date(a.pushed_at))
    .slice(0, cfg.activeRepos ?? 3);

  const countries = world.countries
    .map((c) => {
      const hit = c.id === cfg.countryId;
      return hit
        ? `<path d="${c.d}" fill="${t.accent}" fill-opacity=".82" stroke="${t.accent}" stroke-width="1" filter="url(#glow-${mode})"/>`
        : `<path d="${c.d}" fill="${t.land}" stroke="${t.landStroke}" stroke-width=".6"/>`;
    })
    .join("");

  const starsBg =
    t.showNightStars && !cur.is_day
      ? Array.from({ length: 14 }, (_, i) => {
          const x = (i * 197) % W;
          const y = ((i * 83) % 330) + 10;
          return `<circle cx="${x}" cy="${y}" r="1" fill="#e6edf3" opacity=".45"/>`;
        }).join("")
      : "";

  const mono = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace";
  const sans = "'Segoe UI',Roboto,Helvetica,Arial,sans-serif";
  const stat = (x, num, lab) =>
    `<text x="${x}" y="476" font-family="${mono}" font-size="28" font-weight="700" fill="${t.textBody}">${num}</text>` +
    `<text x="${x}" y="496" font-family="${mono}" font-size="10" letter-spacing="1.5" fill="${t.textMuted}">${lab}</text>`;

  const repoRows = active
    .map(
      (r, i) =>
        `<text x="768" y="${462 + i * 19}" font-family="${mono}" font-size="11.5" fill="${t.textBody}">${esc(clip(r.name, 17))}</text>` +
        `<text x="928" y="${462 + i * 19}" text-anchor="end" font-family="${mono}" font-size="10" fill="${t.textMuted}">${esc(ago(r.pushed_at, now))}</text>`
    )
    .join("");

  const titleId = `whereTitle-${mode}`;
  const descId = `whereDesc-${mode}`;

  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="${titleId} ${descId}">
  <title id="${titleId}">${esc(cfg.city)}, ${esc(cfg.countryName)} · ${time} ${esc(cfg.timezoneLabel)} · ${Math.round(cur.temperature_2m)}°C ${esc(label)}</title>
  <desc id="${descId}">World map highlighting ${esc(cfg.countryName)} with a marker on ${esc(cfg.city)}, showing local ${esc(cfg.timezoneLabel)} time, Open-Meteo weather, and live GitHub repository statistics for ${esc(cfg.owner)}.</desc>
  <defs>
    <radialGradient id="aura-${mode}" cx="${((mx / W) * 100).toFixed(1)}%" cy="${((my / H) * 100).toFixed(1)}%" r="45%">
      <stop offset="0" stop-color="${t.accent}" stop-opacity="${t.auraOpacity}"/><stop offset="1" stop-color="${t.accent}" stop-opacity="0"/>
    </radialGradient>
    <filter id="glow-${mode}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <clipPath id="card-${mode}"><rect width="${W}" height="${H}" rx="18"/></clipPath>
    <style>
      .pulse-ring { transform-origin: ${mx.toFixed(1)}px ${my.toFixed(1)}px; }
      @media (prefers-reduced-motion: reduce) {
        .pulse-ring, .motion-only { display: none; }
      }
    </style>
  </defs>
  <g clip-path="url(#card-${mode})">
    <rect width="${W}" height="${H}" fill="${t.bg}"/>
    <rect width="${W}" height="${H}" fill="url(#aura-${mode})"/>
    ${starsBg}
    <g transform="translate(0,6)">${countries}</g>
    <g transform="translate(0,6)">
      <circle class="pulse-ring" cx="${mx.toFixed(1)}" cy="${my.toFixed(1)}" r="4" fill="none" stroke="${t.accent}" stroke-width="1.5"><animate attributeName="r" values="4;24" dur="2.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".85;0" dur="2.8s" repeatCount="indefinite"/></circle>
      <circle cx="${mx.toFixed(1)}" cy="${my.toFixed(1)}" r="4.2" fill="${t.markerCenter}" stroke="${t.accent}" stroke-width="2"/>
      <line x1="${(mx + 5).toFixed(1)}" y1="${(my + 4).toFixed(1)}" x2="${(mx + 34).toFixed(1)}" y2="${(my + 30).toFixed(1)}" stroke="${t.textBody}" stroke-opacity=".6" stroke-width="1"/>
      <rect x="${(mx + 34).toFixed(1)}" y="${(my + 20).toFixed(1)}" width="${Math.round(cfg.city.length * 8.2 + 20)}" height="22" rx="6" fill="${t.chipBg}" fill-opacity=".92" stroke="${t.accent}" stroke-opacity=".75"/>
      <text x="${(mx + 44).toFixed(1)}" y="${(my + 35).toFixed(1)}" font-family="${sans}" font-size="12" font-weight="600" fill="${t.textBody}">${esc(cfg.city)}</text>
    </g>

    <!-- header chip -->
    <rect x="20" y="18" width="268" height="30" rx="15" fill="${t.chipBg}" fill-opacity=".9" stroke="${t.border}"/>
    <circle cx="38" cy="33" r="4" fill="${t.liveDot}"/>
    <text x="50" y="37" font-family="${mono}" font-size="11" letter-spacing="1.4" fill="${t.textChip}">BUILDING FROM ${esc(cfg.countryName.toUpperCase())}</text>

    <!-- bottom overlay panel -->
    <rect x="16" y="404" width="928" height="120" rx="16" fill="${t.panelBg}" fill-opacity="${t.panelOpacity}" stroke="${t.border}"/>
    <rect x="16" y="404" width="928" height="2" fill="${t.accent}" fill-opacity=".8"/>

    <!-- time -->
    <text x="38" y="432" font-family="${mono}" font-size="10" letter-spacing="1.5" fill="${t.textMuted}">LOCAL TIME · ${esc(cfg.city.toUpperCase())}</text>
    <text x="38" y="478" font-family="${mono}" font-size="44" font-weight="700" fill="${t.textPrimary}">${time.slice(0, 2)}<tspan fill="${t.accent}">:</tspan>${time.slice(3)}</text>
    <text x="38" y="500" font-family="${mono}" font-size="11" fill="${t.textMuted}">${esc(date)} · ${esc(cfg.timezoneLabel)} · synced hourly</text>

    <!-- weather -->
    <line x1="232" y1="424" x2="232" y2="504" stroke="${t.border}"/>
    <g transform="translate(246,430) scale(1.05)">${weatherIcon(kind, !!cur.is_day, t)}</g>
    <text x="322" y="466" font-family="${mono}" font-size="38" font-weight="700" fill="${t.textPrimary}">${Math.round(cur.temperature_2m)}°<tspan font-size="18" fill="${t.textMuted}">C</tspan></text>
    <text x="322" y="486" font-family="${sans}" font-size="14" font-weight="600" fill="${t.accent}">${esc(label)}</text>
    <text x="322" y="504" font-family="${mono}" font-size="10.5" fill="${t.textMuted}">↑${Math.round(day.temperature_2m_max[0])}° ↓${Math.round(day.temperature_2m_min[0])}° · feels ${Math.round(cur.apparent_temperature)}°</text>
    <text x="442" y="486" font-family="${mono}" font-size="10.5" fill="${t.textMuted}">HUMIDITY ${Math.round(cur.relative_humidity_2m)}%</text>
    <text x="442" y="504" font-family="${mono}" font-size="10.5" fill="${t.textMuted}">WIND ${Math.round(cur.wind_speed_10m)} km/h</text>

    <!-- github stats -->
    <line x1="568" y1="424" x2="568" y2="504" stroke="${t.border}"/>
    ${stat(588, user.public_repos, "REPOS")}
    ${stat(660, stars, "STARS")}
    <text x="588" y="432" font-family="${mono}" font-size="10" letter-spacing="1.5" fill="${t.textMuted}">GITHUB</text>

    <!-- recently active repos -->
    <line x1="750" y1="424" x2="750" y2="504" stroke="${t.border}"/>
    <text x="768" y="432" font-family="${mono}" font-size="10" letter-spacing="1.5" fill="${t.textMuted}">RECENTLY ACTIVE</text>
    ${repoRows}
  </g>
  <rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="18" fill="none" stroke="${t.border}"/>
</svg>
`;
}

// ---------------------------------------------------------------- main
const darkOut = outDirOverride
  ? resolve(outDirOverride, basename(cfg.output))
  : resolve(ROOT, cfg.output);
const lightOut = outDirOverride
  ? resolve(outDirOverride, basename(cfg.outputLight || "where-i-am-light.svg"))
  : resolve(ROOT, cfg.outputLight || "assets/where-i-am-light.svg");

try {
  const data = await loadData();
  const darkSvg = build(data, "dark");
  const lightSvg = build(data, "light");

  mkdirSync(dirname(darkOut), { recursive: true });
  mkdirSync(dirname(lightOut), { recursive: true });
  writeFileSync(darkOut, darkSvg, "utf8");
  writeFileSync(lightOut, lightSvg, "utf8");

  console.log(
    JSON.stringify({
      whereCardOk: true,
      darkPath: darkOut,
      darkBytes: Buffer.byteLength(darkSvg, "utf8"),
      lightPath: lightOut,
      lightBytes: Buffer.byteLength(lightSvg, "utf8")
    })
  );
} catch (err) {
  // Fail-safe: preserve previous SVGs if an upstream API is temporarily down.
  console.warn("where-i-am card not updated (keeping previous SVGs):", err.message);
  if (!existsSync(darkOut) || !existsSync(lightOut)) {
    process.exitCode = 1;
  }
}
