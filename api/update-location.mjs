import { createHash, timingSafeEqual } from "node:crypto";

const DEFAULT_REPO = "NANIPRABHAS1302/NANIPRABHAS1302";
const DEFAULT_BRANCH = "main";
const LOCATION_FILE_PATH = "location.json";
const KV_KEY = "where-i-am:location";
const USER_AGENT =
  "NANIPRABHAS1302-where-i-am/1.0 (https://github.com/NANIPRABHAS1302/NANIPRABHAS1302)";
const UPSTREAM_TIMEOUT_MS = 5000;

export function roundCoord(value) {
  return Math.round(Number(value) * 100) / 100;
}

function getHeader(headers, name) {
  if (!headers || typeof headers !== "object") return "";
  const target = name.toLowerCase();
  for (const [key, val] of Object.entries(headers)) {
    if (key.toLowerCase() === target) {
      return Array.isArray(val) ? String(val[0] || "") : String(val || "");
    }
  }
  return "";
}

function constantTimeEquals(a, b) {
  const hashA = createHash("sha256").update(String(a)).digest();
  const hashB = createHash("sha256").update(String(b)).digest();
  return timingSafeEqual(hashA, hashB);
}

export function extractSecret(req) {
  const secretHeader = getHeader(req?.headers, "x-location-secret").trim();
  if (secretHeader) return secretHeader;
  const authHeader = getHeader(req?.headers, "authorization").trim();
  if (authHeader.toLowerCase().startsWith("bearer ")) {
    return authHeader.slice(7).trim();
  }
  return "";
}

export function verifySecret(req, expectedSecret) {
  if (!expectedSecret) return false;
  const provided = extractSecret(req);
  if (!provided) return false;
  return constantTimeEquals(provided, expectedSecret);
}

async function parseJsonBody(req) {
  if (req?.body && typeof req.body === "object" && !Buffer.isBuffer(req.body)) {
    return req.body;
  }
  if (typeof req?.body === "string") {
    return JSON.parse(req.body);
  }
  if (Buffer.isBuffer(req?.body)) {
    return JSON.parse(req.body.toString("utf8"));
  }
  if (req && typeof req[Symbol.asyncIterator] === "function") {
    const chunks = [];
    for await (const chunk of req) {
      chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
    }
    const raw = Buffer.concat(chunks).toString("utf8").trim();
    return raw ? JSON.parse(raw) : {};
  }
  return {};
}

async function fetchJson(url, options = {}, timeoutMs = UPSTREAM_TIMEOUT_MS) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    const text = await res.text();
    let json = null;
    try {
      json = text ? JSON.parse(text) : null;
    } catch {
      json = null;
    }
    return { ok: res.ok, status: res.status, json, text };
  } finally {
    clearTimeout(timer);
  }
}

export async function reverseGeocode(lat, lon) {
  const url =
    `https://nominatim.openstreetmap.org/reverse?format=jsonv2` +
    `&lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}` +
    `&zoom=10&accept-language=en`;
  const res = await fetchJson(url, {
    headers: {
      "User-Agent": USER_AGENT,
      Accept: "application/json"
    }
  });
  if (!res.ok || !res.json) {
    return { city: "", country: "" };
  }
  const addr = res.json.address || {};
  const city =
    addr.city ||
    addr.town ||
    addr.village ||
    addr.municipality ||
    addr.state_district ||
    addr.county ||
    addr.state ||
    "";
  const country = addr.country || "";
  return { city: String(city).trim(), country: String(country).trim() };
}

function isValidTimeZone(tz) {
  if (!tz || typeof tz !== "string") return false;
  try {
    new Intl.DateTimeFormat("en-GB", { timeZone: tz });
    return true;
  } catch {
    return false;
  }
}

async function resolveTimeZone(lat, lon, country, requestedTz) {
  if (isValidTimeZone(requestedTz)) return requestedTz;
  if (country && country.toLowerCase() === "india") return "Asia/Kolkata";
  try {
    const url =
      `https://api.open-meteo.com/v1/forecast?latitude=${encodeURIComponent(lat)}` +
      `&longitude=${encodeURIComponent(lon)}&timezone=auto&forecast_days=1`;
    const res = await fetchJson(url, { headers: { "User-Agent": USER_AGENT } }, 3000);
    if (res.ok && res.json && isValidTimeZone(res.json.timezone)) {
      return res.json.timezone;
    }
  } catch {
    return "Asia/Kolkata";
  }
  return "UTC";
}

async function saveToVercelKv(payload) {
  const kvUrl = process.env.KV_REST_API_URL;
  const kvToken = process.env.KV_REST_API_TOKEN;
  if (!kvUrl || !kvToken) return false;
  const res = await fetchJson(kvUrl.replace(/\/+$/, ""), {
    method: "POST",
    headers: {
      Authorization: `Bearer ${kvToken}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify(["SET", KV_KEY, JSON.stringify(payload)])
  });
  if (!res.ok) {
    throw new Error(`KV update failed with HTTP ${res.status}`);
  }
  return true;
}

async function saveToGitHub(payload) {
  const token = process.env.GITHUB_TOKEN || process.env.METRICS_TOKEN;
  if (!token) return false;
  const repo = process.env.GITHUB_REPOSITORY || DEFAULT_REPO;
  const branch = process.env.LOCATION_BRANCH || DEFAULT_BRANCH;
  const apiUrl = `https://api.github.com/repos/${repo}/contents/${LOCATION_FILE_PATH}`;
  const headers = {
    Authorization: `Bearer ${token}`,
    Accept: "application/vnd.github+json",
    "User-Agent": USER_AGENT,
    "Content-Type": "application/json"
  };

  const existing = await fetchJson(`${apiUrl}?ref=${encodeURIComponent(branch)}`, {
    method: "GET",
    headers
  });
  const sha = existing.ok && existing.json?.sha ? existing.json.sha : undefined;
  const content = Buffer.from(
    `${JSON.stringify(payload, null, 2)}\n`,
    "utf8"
  ).toString("base64");

  const putBody = {
    message: `chore(location): update live location to ${payload.city}, ${payload.country} [skip ci]`,
    content,
    branch
  };
  if (sha) putBody.sha = sha;

  const updated = await fetchJson(apiUrl, {
    method: "PUT",
    headers,
    body: JSON.stringify(putBody)
  });
  if (!updated.ok) {
    throw new Error(`GitHub Contents API failed with HTTP ${updated.status}`);
  }
  return true;
}

function resolveTimestamp(body) {
  if (body && body.tst !== undefined && body.tst !== null && body.tst !== "") {
    const unixSec = Number(body.tst);
    if (Number.isFinite(unixSec) && unixSec > 0) {
      const d = new Date(unixSec * 1000);
      if (!Number.isNaN(d.getTime())) return d.toISOString();
    }
  }
  if (body && typeof body.updated_at === "string" && body.updated_at.trim()) {
    const d = new Date(body.updated_at);
    if (!Number.isNaN(d.getTime())) return d.toISOString();
  }
  return new Date().toISOString();
}

export default async function handler(req, res) {
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Content-Type-Options", "nosniff");

  if (req?.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ ok: false, error: "Method not allowed" });
  }

  const expectedSecret = process.env.LOCATION_UPDATE_SECRET || "";
  if (!expectedSecret) {
    return res
      .status(500)
      .json({ ok: false, error: "LOCATION_UPDATE_SECRET is not configured" });
  }

  if (!verifySecret(req, expectedSecret)) {
    return res.status(401).json({ ok: false, error: "Unauthorized" });
  }

  let body;
  try {
    body = await parseJsonBody(req);
  } catch {
    return res.status(400).json({ ok: false, error: "Invalid JSON payload" });
  }

  if (
    body &&
    typeof body._type === "string" &&
    body._type !== "location" &&
    (body.lat === undefined || body.lon === undefined)
  ) {
    return res.status(200).json({ ok: true, ignored: true, type: body._type });
  }

  const rawLat = Number(body?.lat);
  const rawLon = Number(body?.lon);
  if (
    !Number.isFinite(rawLat) ||
    !Number.isFinite(rawLon) ||
    rawLat < -90 ||
    rawLat > 90 ||
    rawLon < -180 ||
    rawLon > 180
  ) {
    return res
      .status(400)
      .json({ ok: false, error: "Valid lat and lon numbers are required" });
  }

  const lat = roundCoord(rawLat);
  const lon = roundCoord(rawLon);

  let city = typeof body?.city === "string" ? body.city.trim() : "";
  let country = typeof body?.country === "string" ? body.country.trim() : "";

  if (!city || !country) {
    try {
      const geo = await reverseGeocode(lat, lon);
      if (!city) city = geo.city;
      if (!country) country = geo.country;
    } catch {
      if (!city) city = "Unknown";
      if (!country) country = "Unknown";
    }
  }

  if (!city) city = "Unknown";
  if (!country) country = "Unknown";

  const timezone = await resolveTimeZone(lat, lon, country, body?.timezone);
  const updated_at = resolveTimestamp(body);

  const locationPayload = {
    city,
    country,
    lat,
    lon,
    timezone,
    updated_at
  };

  try {
    const [kvSaved, ghSaved] = await Promise.all([
      saveToVercelKv(locationPayload),
      saveToGitHub(locationPayload)
    ]);
    if (!kvSaved && !ghSaved) {
      return res.status(500).json({
        ok: false,
        error: "Configure GITHUB_TOKEN or Vercel KV to persist location updates"
      });
    }
    return res.status(200).json({
      ok: true,
      city,
      country,
      lat,
      lon,
      timezone,
      updated_at
    });
  } catch (err) {
    return res.status(502).json({
      ok: false,
      error: err instanceof Error ? err.message : "Failed to persist location"
    });
  }
}
