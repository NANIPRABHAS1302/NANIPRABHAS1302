/**
 * Vercel Serverless Function: /api/where-i-am (also rewritten from /where-i-am.svg)
 * Renders live-on-load IST time, Open-Meteo Bengaluru weather, and GitHub stats
 * reusing the pure SVG renderer in scripts/generate_where_card.mjs.
 *
 * Query params:
 *   ?theme=dark  (default)
 *   ?theme=light
 */
import {
  loadConfig,
  loadFixtureData,
  loadLiveData,
  loadWorldData,
  renderWhereCard
} from "../scripts/generate_where_card.mjs";

const UPSTREAM_TIMEOUT_MS = 5000;
let lastGoodSnapshot = null;

export default async function handler(req, res) {
  try {
    const rawUrl = req?.url || "/";
    const parsedUrl = new URL(rawUrl, "https://localhost");
    const themeParam = (
      req?.query?.theme ||
      parsedUrl.searchParams.get("theme") ||
      "dark"
    )
      .toString()
      .toLowerCase();
    const mode = themeParam === "light" ? "light" : "dark";

    const cfg = loadConfig();
    const world = loadWorldData();
    const fallbackData = lastGoodSnapshot || loadFixtureData();

    const data = await loadLiveData(cfg, {
      timeoutMs: UPSTREAM_TIMEOUT_MS,
      token: process.env.GITHUB_TOKEN || process.env.METRICS_TOKEN,
      fallbackData
    });

    if (data.weatherLive || data.githubLive) {
      lastGoodSnapshot = {
        weather: data.weather,
        user: data.user,
        repos: data.repos
      };
    }

    const svg = renderWhereCard(data, {
      mode,
      live: true,
      cfg,
      world,
      now: new Date()
    });

    res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
    res.setHeader(
      "Cache-Control",
      "public, max-age=0, s-maxage=60, stale-while-revalidate=300"
    );
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.status(200).send(svg);
  } catch (err) {
    // Ultimate fail-safe: render live IST clock + fallback fixture snapshot
    const cfg = loadConfig();
    const world = loadWorldData();
    const fb = lastGoodSnapshot || loadFixtureData();
    const svg = renderWhereCard(fb, {
      mode: "dark",
      live: true,
      cfg,
      world,
      now: new Date()
    });
    res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
    res.setHeader("Cache-Control", "public, max-age=0, s-maxage=30, stale-while-revalidate=120");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.status(200).send(svg);
  }
}
