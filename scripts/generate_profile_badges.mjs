#!/usr/bin/env node
/**
 * Zero-Dependency Cinematic GitHub Profile SVG Badge Generator
 * Generates pure CSS/SMIL SVGs (zero <script>, zero external font @imports) for GitHub READMEs:
 *  - assets/badges/hero-title.svg
 *  - assets/badges/link-portfolio.svg
 *  - assets/badges/link-linkedin.svg
 *  - assets/badges/link-orcid.svg
 *  - assets/badges/link-email.svg
 *  - assets/badges/live-stats.svg (fetches live followers & public_repos from GitHub API)
 */
import fs from "node:fs";
import path from "node:path";

const USERNAME = "NANIPRABHAS1302";
const BADGES_DIR = path.resolve(process.cwd(), "assets", "badges");

function esc(s) {
  return String(s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function buildHeroTitleSvg() {
  const lines = [
    "AI & ML Engineer · LLM Agent Reliability",
    "Multi-Agent RL Researcher · AIR 2026 (Springer LNNS)",
    "Full-Stack Systems Builder · MERN & FastAPI"
  ];

  /* Staggered 12s SMIL typing/wipe cycle across 3 subtitles */
  const animatedLines = lines
    .map((text, idx) => {
      const start = idx * 4;
      const t1 = (start / 12).toFixed(4);
      const t2 = ((start + 0.5) / 12).toFixed(4);
      const t3 = ((start + 3.4) / 12).toFixed(4);
      const t4 = ((start + 3.8) / 12).toFixed(4);
      const keyTimes = idx === 0
        ? `0;${t2};${t3};${t4};1`
        : `0;${t1};${t2};${t3};${t4};1`;
      const opacityVals = idx === 0
        ? "1;1;1;0;0"
        : "0;0;1;1;0;0";
      const clipVals = idx === 0
        ? "0;660;660;0;0"
        : "0;0;660;660;0;0";

      return `
      <clipPath id="typeClip${idx}">
        <rect x="22" y="54" width="0" height="28">
          <animate attributeName="width" values="${clipVals}" keyTimes="${keyTimes}" dur="12s" repeatCount="indefinite"/>
        </rect>
      </clipPath>
      <g clip-path="url(#typeClip${idx})">
        <text x="24" y="73" class="subtitle" opacity="0">
          ${esc(text)}
          <animate attributeName="opacity" values="${opacityVals}" keyTimes="${keyTimes}" dur="12s" repeatCount="indefinite"/>
        </text>
      </g>`;
    })
    .join("");

  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="700" height="126" viewBox="0 0 700 126" role="img" aria-label="Pyadhindi Lakshmi Narasimha Reddy (Nani) — AI &amp; ML Engineer, Researcher, Full-Stack Developer">
  <defs>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="65%" stop-color="#141923"/>
      <stop offset="100%" stop-color="#1F0D12"/>
    </linearGradient>
    <linearGradient id="crimsonBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF2A2A"/>
      <stop offset="55%" stop-color="#DC2626"/>
      <stop offset="100%" stop-color="#7F1D1D"/>
    </linearGradient>
    <linearGradient id="sweepGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FF2A2A" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="heroCardClip">
      <rect x="1" y="1" width="698" height="124" rx="14"/>
    </clipPath>
    <style>
      .name {
        font-family: 'Segoe UI', 'Orbitron', system-ui, -apple-system, sans-serif;
        font-size: 20px;
        font-weight: 800;
        letter-spacing: 1.4px;
        fill: #F8FAFC;
      }
      .subtitle {
        font-family: 'Fira Code', 'Consolas', 'Courier New', monospace;
        font-size: 14.5px;
        font-weight: 600;
        letter-spacing: 0.4px;
        fill: #FF4D4D;
      }
      .degree {
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        font-size: 11.2px;
        font-weight: 500;
        letter-spacing: 0.35px;
        fill: #94A3B8;
      }
    </style>
  </defs>

  <g clip-path="url(#heroCardClip)">
    <rect x="1" y="1" width="698" height="124" rx="14" fill="url(#heroBg)"/>

    <!-- Diagonal Shimmer Sweep -->
    <polygon points="-140,0 -40,0 -110,126 -210,126" fill="url(#sweepGrad)">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="980 0" dur="6.5s" repeatCount="indefinite"/>
    </polygon>

    <!-- Left Crimson Accent Spine -->
    <rect x="1" y="1" width="4.5" height="124" fill="url(#crimsonBar)"/>
    <rect x="1" y="1" width="698" height="2.5" fill="url(#crimsonBar)" opacity="0.85"/>

    <!-- Name Title -->
    <text x="24" y="40" class="name">PYADHINDI LAKSHMI NARASIMHA REDDY (NANI)</text>

    <!-- Subtle Prompt Caret + Animated Subtitle -->
    <rect x="14" y="60" width="4" height="16" rx="1.5" fill="#FF2A2A">
      <animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
    ${animatedLines}

    <!-- Divider + Degree -->
    <line x1="24" y1="88" x2="676" y2="88" stroke="#30363D" stroke-width="1"/>
    <text x="24" y="108" class="degree">B.Tech Computer Science &amp; Engineering (AI &amp; ML) · CHRIST (Deemed to be University), Bengaluru · Expected April 2027</text>
  </g>

  <!-- Breathing Crimson Glass Border -->
  <rect x="1" y="1" width="698" height="124" rx="14" fill="none" stroke="#DC2626" stroke-width="1.4" stroke-opacity="0.65">
    <animate attributeName="stroke-opacity" values="0.38;0.9;0.38" dur="4s" repeatCount="indefinite"/>
  </rect>
</svg>
`;
}

function buildLinkBadgeSvg({ width, label, accent = "#DC2626", iconPath, delaySec = "0" }) {
  const h = 38;
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${h}" viewBox="0 0 ${width} ${h}" role="img" aria-label="${esc(label)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#161B22"/>
    </linearGradient>
    <linearGradient id="shimmer" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="1" y="1" width="${width - 2}" height="${h - 2}" rx="9"/>
    </clipPath>
    <style>
      .txt {
        font-family: 'Fira Code', 'Consolas', monospace;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.9px;
        fill: #F8FAFC;
      }
    </style>
  </defs>

  <g clip-path="url(#clip)">
    <rect x="1" y="1" width="${width - 2}" height="${h - 2}" rx="9" fill="url(#bg)"/>
    <rect x="1" y="1" width="4" height="${h - 2}" fill="${accent}"/>

    <!-- Staggered Diagonal Light-Sweep Shimmer -->
    <polygon points="-80,0 -25,0 -55,${h} -110,${h}" fill="url(#shimmer)">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="${width + 160} 0" dur="4.8s" begin="${delaySec}s" repeatCount="indefinite"/>
    </polygon>

    <!-- Icon -->
    <g transform="translate(15, 11)" fill="${accent}">
      ${iconPath}
    </g>

    <!-- Label -->
    <text x="39" y="23" class="txt">${esc(label)}</text>
  </g>

  <!-- Breathing Border -->
  <rect x="1" y="1" width="${width - 2}" height="${h - 2}" rx="9" fill="none" stroke="${accent}" stroke-width="1.3" stroke-opacity="0.6">
    <animate attributeName="stroke-opacity" values="0.35;0.92;0.35" dur="3.6s" begin="${delaySec}s" repeatCount="indefinite"/>
  </rect>
</svg>
`;
}

function buildLiveStatsSvg({ followers, publicRepos }) {
  const width = 340;
  const height = 38;
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Followers: ${followers} · Public Repos: ${publicRepos}">
  <defs>
    <linearGradient id="sbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#161B22"/>
    </linearGradient>
    <linearGradient id="sshim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FF2A2A" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="sclip">
      <rect x="1" y="1" width="${width - 2}" height="${height - 2}" rx="9"/>
    </clipPath>
    <style>
      .lbl {
        font-family: 'Fira Code', 'Consolas', monospace;
        font-size: 10.5px;
        font-weight: 600;
        letter-spacing: 0.7px;
        fill: #94A3B8;
      }
      .val {
        font-family: 'Fira Code', 'Consolas', monospace;
        font-size: 12.5px;
        font-weight: 800;
        fill: #FFFFFF;
      }
    </style>
  </defs>

  <g clip-path="url(#sclip)">
    <rect x="1" y="1" width="${width - 2}" height="${height - 2}" rx="9" fill="url(#sbg)"/>
    <polygon points="-80,0 -24,0 -54,${height} -110,${height}" fill="url(#sshim)">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="${width + 160} 0" dur="5.2s" repeatCount="indefinite"/>
    </polygon>

    <!-- Left Metric: Followers -->
    <circle cx="16" cy="19" r="3.8" fill="#FF2A2A">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="27" y="23" class="lbl">FOLLOWERS</text>
    <text x="148" y="23" text-anchor="end" class="val">${esc(followers)}</text>

    <!-- Divider -->
    <line x1="166" y1="8" x2="166" y2="30" stroke="#30363D" stroke-width="1.2"/>

    <!-- Right Metric: Public Repos -->
    <circle cx="182" cy="19" r="3.8" fill="#FF2A2A">
      <animate attributeName="opacity" values="0.3;1;0.3" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="193" y="23" class="lbl">PUBLIC REPOS</text>
    <text x="326" y="23" text-anchor="end" class="val">${esc(publicRepos)}</text>
  </g>

  <rect x="1" y="1" width="${width - 2}" height="${height - 2}" rx="9" fill="none" stroke="#DC2626" stroke-width="1.3" stroke-opacity="0.65">
    <animate attributeName="stroke-opacity" values="0.38;0.92;0.38" dur="3.8s" repeatCount="indefinite"/>
  </rect>
</svg>
`;
}

async function fetchLiveStats() {
  const fallback = { followers: 0, publicRepos: 6 };
  const headers = {
    Accept: "application/vnd.github+json",
    "User-Agent": "NANIPRABHAS1302-profile-badge-generator"
  };
  if (process.env.GITHUB_TOKEN) {
    headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;
  }

  try {
    const res = await fetch(`https://api.github.com/users/${USERNAME}`, { headers });
    if (!res.ok) throw new Error(`GitHub API HTTP ${res.status}`);
    const data = await res.json();
    const followers = typeof data.followers === "number" ? data.followers : fallback.followers;
    const publicRepos = typeof data.public_repos === "number" ? data.public_repos : fallback.publicRepos;
    return { followers, publicRepos, live: true };
  } catch (err) {
    console.warn("GitHub API fetch failed, using fallback stats:", err.message);
    return { ...fallback, live: false };
  }
}

async function main() {
  fs.mkdirSync(BADGES_DIR, { recursive: true });

  /* 1. Hero Title SVG */
  fs.writeFileSync(path.join(BADGES_DIR, "hero-title.svg"), buildHeroTitleSvg(), "utf8");

  /* 2. Four Clickable Interactive Link SVGs */
  const linkConfigs = [
    {
      file: "link-portfolio.svg",
      width: 312,
      label: "PORTFOLIO · NANIPRABHAS1302.GITHUB.IO",
      accent: "#FF2A2A",
      delaySec: "0",
      iconPath: '<circle cx="8" cy="8" r="6.5" fill="none" stroke="#FF2A2A" stroke-width="1.5"/><path d="M1.5 8h13M8 1.5c2 2.2 2 10.8 0 13M8 1.5c-2 2.2-2 10.8 0 13" fill="none" stroke="#FF2A2A" stroke-width="1.2"/>'
    },
    {
      file: "link-linkedin.svg",
      width: 196,
      label: "LINKEDIN · CONNECT",
      accent: "#DC2626",
      delaySec: "1.1",
      iconPath: '<path d="M2 1.5A1.5 1.5 0 1 1 2 4.5 1.5 1.5 0 0 1 2 1.5ZM.7 5.8h2.6v8.7H.7V5.8Zm4.4 0h2.5v1.2h.04c.35-.66 1.2-1.36 2.47-1.36 2.64 0 3.13 1.74 3.13 4v4.86h-2.6v-4.3c0-1.03-.02-2.35-1.43-2.35-1.44 0-1.66 1.12-1.66 2.28v4.37H5.1V5.8Z"/>'
    },
    {
      file: "link-orcid.svg",
      width: 248,
      label: "ORCID · 0009-0001-6721-2855",
      accent: "#EF4444",
      delaySec: "2.2",
      iconPath: '<circle cx="8" cy="8" r="7" fill="none" stroke="#EF4444" stroke-width="1.5"/><text x="8" y="11.2" text-anchor="middle" font-family="Segoe UI,sans-serif" font-size="8.5" font-weight="800" fill="#EF4444">iD</text>'
    },
    {
      file: "link-email.svg",
      width: 294,
      label: "EMAIL · NANIPRABHAS1302@GMAIL.COM",
      accent: "#DC2626",
      delaySec: "3.3",
      iconPath: '<rect x="1" y="3" width="14" height="10" rx="1.8" fill="none" stroke="#DC2626" stroke-width="1.5"/><path d="M1.5 4l6.5 4.8L14.5 4" fill="none" stroke="#DC2626" stroke-width="1.4"/>'
    }
  ];

  for (const cfg of linkConfigs) {
    fs.writeFileSync(path.join(BADGES_DIR, cfg.file), buildLinkBadgeSvg(cfg), "utf8");
  }

  /* 3. Live Stats SVG */
  const stats = await fetchLiveStats();
  fs.writeFileSync(path.join(BADGES_DIR, "live-stats.svg"), buildLiveStatsSvg(stats), "utf8");

  console.log(
    JSON.stringify({
      generated: [
        "hero-title.svg",
        ...linkConfigs.map((c) => c.file),
        "live-stats.svg"
      ],
      followers: stats.followers,
      publicRepos: stats.publicRepos,
      live: stats.live
    })
  );
}

main();
