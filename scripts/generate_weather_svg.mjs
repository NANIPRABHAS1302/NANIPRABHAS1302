#!/usr/bin/env node
/**
 * Phase 4: Animated Bengaluru Weather SVG Generator for GitHub Profile README
 * Zero external dependencies. Fetches live Open-Meteo data and outputs pure CSS/SMIL SVG
 * (zero <script> tags so GitHub README renders animation safely).
 */
import fs from "node:fs";
import path from "node:path";

const LAT = 12.9716;
const LON = 77.5946;
const CITY = "Bengaluru, IN";
const API_URL =
  `https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}` +
  `&current=temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day` +
  `&daily=temperature_2m_max,temperature_2m_min&forecast_days=1&timezone=Asia%2FKolkata`;

function mapWmo(code, isDay) {
  const c = Number(code);
  const day = Number(isDay) !== 0;
  if (c === 0 || c === 1) return { label: day ? "Clear Sky" : "Clear Night", scene: day ? "clear" : "night" };
  if (c === 2) return { label: "Partly Cloudy", scene: day ? "clouds" : "night" };
  if (c === 3 || c === 45 || c === 48) return { label: c === 3 ? "Overcast" : "Fog & Mist", scene: "clouds" };
  if ((c >= 51 && c <= 67) || (c >= 80 && c <= 82)) return { label: "Rain Showers", scene: "rain" };
  if ((c >= 71 && c <= 77) || c === 85 || c === 86) return { label: "Snowfall", scene: "clouds" };
  if (c >= 95 && c <= 99) return { label: "Thunderstorm", scene: "storm" };
  return { label: day ? "Fair" : "Clear Night", scene: day ? "clear" : "night" };
}

function esc(s) {
  return String(s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function buildSceneElements(scene) {
  if (scene === "rain" || scene === "storm") {
    const drops = Array.from({ length: 18 }, (_, i) => {
      const x = 40 + ((i * 27) % 450);
      const dur = (0.9 + (i % 4) * 0.2).toFixed(2);
      const delay = ((i * 0.17) % 1.4).toFixed(2);
      return `<line x1="${x}" y1="-12" x2="${x - 8}" y2="10" stroke="#7DD3FC" stroke-width="1.5" stroke-linecap="round" opacity="0.55">
        <animateTransform attributeName="transform" type="translate" from="0 0" to="-24 195" dur="${dur}s" begin="-${delay}s" repeatCount="indefinite"/>
      </line>`;
    }).join("");
    const flash =
      scene === "storm"
        ? `<rect x="0" y="0" width="520" height="176" rx="16" fill="#F8FAFC" opacity="0">
            <animate attributeName="opacity" values="0;0;0.24;0;0.32;0;0" keyTimes="0;0.86;0.88;0.9;0.92;0.95;1" dur="6s" repeatCount="indefinite"/>
          </rect>`
        : "";
    return `${drops}${flash}`;
  }

  if (scene === "night") {
    const stars = Array.from({ length: 24 }, (_, i) => {
      const x = 24 + ((i * 43) % 472);
      const y = 18 + ((i * 29) % 118);
      const r = (0.9 + (i % 3) * 0.45).toFixed(1);
      const dur = (2.2 + (i % 4) * 0.8).toFixed(1);
      return `<circle cx="${x}" cy="${y}" r="${r}" fill="#F8FAFC">
        <animate attributeName="opacity" values="0.2;0.95;0.2" dur="${dur}s" begin="-${(i * 0.3).toFixed(1)}s" repeatCount="indefinite"/>
      </circle>`;
    }).join("");
    const moon = `<g transform="translate(442, 46)">
      <path d="M12 20A15 15 0 0 1-3 5c0-2.8.8-5.4 2.1-7.6A16 16 0 1 0 19.6 17.9c-2.2 1.3-4.8 2.1-7.6 2.1Z" fill="#E2E8F0" opacity="0.92"/>
    </g>`;
    return `${stars}${moon}`;
  }

  if (scene === "clear") {
    return `
    <g transform="translate(450, 48)">
      <circle r="38" fill="#FBBF24" opacity="0.16">
        <animate attributeName="r" values="34;42;34" dur="5s" repeatCount="indefinite"/>
      </circle>
      <circle r="20" fill="#FBBF24" opacity="0.9"/>
      <g stroke="#FDE047" stroke-width="2.2" stroke-linecap="round" opacity="0.7">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
        <line x1="0" y1="-30" x2="0" y2="-24"/><line x1="0" y1="24" x2="0" y2="30"/>
        <line x1="-30" y1="0" x2="-24" y2="0"/><line x1="24" y1="0" x2="30" y2="0"/>
        <line x1="-21" y1="-21" x2="-17" y2="-17"/><line x1="17" y1="17" x2="21" y2="21"/>
        <line x1="21" y1="-21" x2="17" y2="-17"/><line x1="-17" y1="17" x2="-21" y2="21"/>
      </g>
    </g>`;
  }

  /* Drifting clouds / mist */
  return `
    <g opacity="0.22" fill="#CBD5E1">
      <ellipse cx="140" cy="46" rx="74" ry="18">
        <animateTransform attributeName="transform" type="translate" values="-28 0;28 0;-28 0" dur="16s" repeatCount="indefinite"/>
      </ellipse>
      <ellipse cx="380" cy="64" rx="86" ry="20">
        <animateTransform attributeName="transform" type="translate" values="26 0;-26 0;26 0" dur="20s" repeatCount="indefinite"/>
      </ellipse>
    </g>`;
}

function buildWeatherSvg(metrics) {
  const sceneFx = buildSceneElements(metrics.scene);
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="520" height="176" viewBox="0 0 520 176" role="img" aria-label="${esc(CITY)} Live Weather: ${metrics.temp}°C ${esc(metrics.label)}">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="60%" stop-color="#151b26"/>
      <stop offset="100%" stop-color="#1f1014"/>
    </linearGradient>
    <linearGradient id="accentTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#DC2626"/>
      <stop offset="60%" stop-color="#EF4444"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="518" height="174" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="1" y="1" width="518" height="174" rx="16" fill="url(#bgGrad)"/>
    ${sceneFx}
    <rect x="1" y="1" width="518" height="3.5" fill="url(#accentTop)"/>

    <!-- Header: City + Live Dot -->
    <circle cx="28" cy="30" r="4.5" fill="#34D399">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <text x="41" y="34" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="14" font-weight="700" fill="#F8FAFC">${esc(CITY)}</text>
    <text x="496" y="34" text-anchor="end" font-family="'Fira Code', ui-monospace, monospace" font-size="11" fill="#94A3B8">Updated ${esc(metrics.updatedIst)}</text>

    <!-- Main Temperature + Condition -->
    <text x="24" y="106" font-family="Inter, -apple-system, sans-serif" font-size="54" font-weight="800" fill="#FFFFFF" letter-spacing="-2">${metrics.temp}°C</text>
    <text x="166" y="82" font-family="Inter, -apple-system, sans-serif" font-size="17" font-weight="700" fill="#FCA5A5">${esc(metrics.label)}</text>
    <text x="166" y="103" font-family="'Fira Code', ui-monospace, monospace" font-size="12" fill="#CBD5E1">↑${metrics.high}° / ↓${metrics.low}° · Feels like ${metrics.feels}°C</text>

    <!-- Bottom Telemetry Chips -->
    <rect x="24" y="128" width="142" height="28" rx="8" fill="#0d1117" fill-opacity="0.72" stroke="#30363d"/>
    <text x="36" y="146" font-family="'Fira Code', ui-monospace, monospace" font-size="11" fill="#CBD5E1">Humidity: <tspan fill="#FFFFFF" font-weight="700">${metrics.humidity}%</tspan></text>

    <rect x="176" y="128" width="150" height="28" rx="8" fill="#0d1117" fill-opacity="0.72" stroke="#30363d"/>
    <text x="188" y="146" font-family="'Fira Code', ui-monospace, monospace" font-size="11" fill="#CBD5E1">Wind: <tspan fill="#FFFFFF" font-weight="700">${metrics.wind} km/h</tspan></text>

    <rect x="336" y="128" width="160" height="28" rx="8" fill="#0d1117" fill-opacity="0.72" stroke="#30363d"/>
    <text x="348" y="146" font-family="'Fira Code', ui-monospace, monospace" font-size="11" fill="#94A3B8">Open-Meteo · <tspan fill="#F87171" font-weight="700">IST</tspan></text>
  </g>
  <rect x="1" y="1" width="518" height="174" rx="16" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
`;
}

async function run() {
  const nowIst = new Intl.DateTimeFormat("en-IN", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
    timeZone: "Asia/Kolkata"
  }).format(new Date()) + " IST";

  let metrics = {
    temp: 24,
    feels: 25,
    high: 28,
    low: 19,
    humidity: 58,
    wind: 11,
    label: "Partly Cloudy",
    scene: "clouds",
    updatedIst: nowIst
  };

  try {
    const res = await fetch(API_URL);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const cur = data.current || {};
    const daily = data.daily || {};
    const mapped = mapWmo(cur.weather_code, cur.is_day);
    metrics = {
      temp: Math.round(Number(cur.temperature_2m) || 24),
      feels: Math.round(Number(cur.apparent_temperature) || 24),
      high: Math.round(Number(daily.temperature_2m_max && daily.temperature_2m_max[0]) || 28),
      low: Math.round(Number(daily.temperature_2m_min && daily.temperature_2m_min[0]) || 19),
      humidity: Math.round(Number(cur.relative_humidity_2m) || 55),
      wind: Math.round(Number(cur.wind_speed_10m) || 10),
      label: mapped.label,
      scene: mapped.scene,
      updatedIst: nowIst
    };
  } catch (err) {
    console.warn("Open-Meteo fetch failed, using fallback weather:", err.message);
  }

  const outPath = path.resolve(process.cwd(), "assets", "weather.svg");
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, buildWeatherSvg(metrics), "utf8");
  console.log(`Generated ${outPath} (${metrics.temp}°C · ${metrics.label})`);
}

run();
