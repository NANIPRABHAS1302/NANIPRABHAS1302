import {
  loadConfig,
  loadFixtureData,
  loadLiveData,
  loadWorldData,
  renderWhereCard,
  roundCoord
} from "../scripts/generate_where_card.mjs";

const UPSTREAM_TIMEOUT_MS = 5000;
const KV_TIMEOUT_MS = 1500;
const KV_KEY = "where-i-am:location";
let lastGoodSnapshot = null;

async function loadKvLocationOverlay(cfg) {
  const kvUrl = process.env.KV_REST_API_URL;
  const kvToken = process.env.KV_REST_API_TOKEN;
  if (!kvUrl || !kvToken) return cfg;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), KV_TIMEOUT_MS);
  try {
    const endpoint = `${kvUrl.replace(/\/+$/, "")}/get/${encodeURIComponent(KV_KEY)}`;
    const res = await fetch(endpoint, {
      headers: { Authorization: `Bearer ${kvToken}` },
      signal: controller.signal
    });
    if (!res.ok) return cfg;
    const payload = await res.json();
    if (!payload || !payload.result) return cfg;
    const parsed =
      typeof payload.result === "string"
        ? JSON.parse(payload.result)
        : payload.result;
    if (!parsed || typeof parsed !== "object") return cfg;

    const lat = Number.isFinite(Number(parsed.lat))
      ? roundCoord(parsed.lat)
      : cfg.lat;
    const lon = Number.isFinite(Number(parsed.lon))
      ? roundCoord(parsed.lon)
      : cfg.lon;
    const countryName = parsed.country || cfg.countryName;
    const timezone = parsed.timezone || cfg.timezone;

    return {
      ...cfg,
      city: parsed.city || cfg.city,
      country: countryName,
      countryName,
      lat,
      lon,
      timezone,
      updatedAt: parsed.updated_at || cfg.updatedAt
    };
  } catch {
    return cfg;
  } finally {
    clearTimeout(timer);
  }
}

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

    const cfg = await loadKvLocationOverlay(loadConfig());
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
  } catch {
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
    res.setHeader(
      "Cache-Control",
      "public, max-age=0, s-maxage=30, stale-while-revalidate=120"
    );
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.status(200).send(svg);
  }
}
