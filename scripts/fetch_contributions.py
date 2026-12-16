#!/usr/bin/env python3
"""Fetch 365-day GitHub contribution telemetry, repo stats & top languages for NANIPRABHAS1302.

Outputs normalized JSON to assets/contributions.json.
Uses GITHUB_TOKEN, GH_TOKEN, or local `gh auth token`.
In GitHub Actions (GITHUB_ACTIONS == "true"), missing tokens or GraphQL errors exit
non-zero so CI never commits fallback mock data. Locally, falls back deterministically.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

USERNAME = os.environ.get("GITHUB_USERNAME", "NANIPRABHAS1302")
ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "contributions.json"
IST = timezone(timedelta(hours=5, minutes=30))

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            weekday
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        isFork
        stargazerCount
        forkCount
        releases {
          totalCount
        }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""


def is_ci() -> bool:
    return os.getenv("GITHUB_ACTIONS", "").lower() == "true"


def resolve_token() -> str | None:
    """Resolve GitHub token from env vars or local gh CLI."""
    for env_key in ("GITHUB_TOKEN", "GH_TOKEN", "METRICS_TOKEN"):
        val = os.environ.get(env_key, "").strip()
        if val:
            return val
    try:
        proc = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        token = proc.stdout.strip()
        if proc.returncode == 0 and token:
            return token
    except (FileNotFoundError, subprocess.SubprocessError):
        pass
    return None


def compute_streaks(days: list[dict[str, Any]], today_ist: date) -> tuple[int, int, dict[str, Any]]:
    """Compute (current_streak, longest_streak, best_day) from chronological days."""
    ordered = sorted(days, key=lambda d: d["date"])
    longest = 0
    running = 0
    best_day = {"date": ordered[0]["date"] if ordered else "", "contributionCount": 0}

    for day in ordered:
        count = int(day["contributionCount"])
        if count > best_day["contributionCount"]:
            best_day = {"date": day["date"], "contributionCount": count}
        if count > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    by_date = {d["date"]: int(d["contributionCount"]) for d in ordered}
    cursor = today_ist
    if by_date.get(cursor.isoformat(), 0) == 0:
        cursor = cursor - timedelta(days=1)

    current = 0
    while by_date.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor = cursor - timedelta(days=1)

    return current, longest, best_day


def build_fallback_dataset(now_ist: datetime) -> dict[str, Any]:
    """Generate a realistic deterministic 365-day dataset for local offline previews only."""
    print(
        "[WARN] No GitHub token available or GraphQL fetch failed; "
        "using deterministic fallback 365-day dataset (local preview only).",
        file=sys.stderr,
    )
    rng = random.Random(20261216)
    today = now_ist.date()
    start = today - timedelta(days=364)
    days_since_sun = (start.weekday() + 1) % 7
    grid_start = start - timedelta(days=days_since_sun)

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    cursor = grid_start
    total = 0

    while cursor <= today:
        week: list[dict[str, Any]] = []
        for wd in range(7):
            if cursor > today:
                break
            days_ago = (today - cursor).days
            if days_ago < 10:
                count = rng.randint(2, 18)
            elif rng.random() < 0.42:
                count = rng.choices(
                    [1, 2, 4, 7, 12, 24, 48],
                    weights=[30, 24, 18, 12, 9, 5, 2],
                    k=1,
                )[0]
            else:
                count = 0
            entry = {
                "date": cursor.isoformat(),
                "weekday": wd,
                "contributionCount": count,
            }
            week.append(entry)
            flat_days.append(entry)
            total += count
            cursor += timedelta(days=1)
        if week:
            weeks.append(week)

    current_streak, longest_streak, best_day = compute_streaks(flat_days, today)
    return {
        "username": USERNAME,
        "source": "deterministic_fallback",
        "updated_at_ist": now_ist.strftime("%d %b %Y, %H:%M IST"),
        "updated_at_iso": now_ist.isoformat(timespec="seconds"),
        "total_contributions": total,
        "total_commit_contributions": int(total * 0.86),
        "total_pr_contributions": 18,
        "total_issue_contributions": 7,
        "contributed_repos": 24,
        "avg_per_day": round(total / 365.0, 2),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": best_day,
        "public_repos": 42,
        "non_fork_repos": 38,
        "total_stars": 28,
        "total_forks": 4,
        "total_releases": 12,
        "top_languages": [
            {"name": "Python", "bytes": 520000, "percent": 52.0},
            {"name": "TypeScript", "bytes": 180000, "percent": 18.0},
            {"name": "JavaScript", "bytes": 140000, "percent": 14.0},
            {"name": "HTML", "bytes": 75000, "percent": 7.5},
            {"name": "CSS", "bytes": 55000, "percent": 5.5},
            {"name": "Shell", "bytes": 30000, "percent": 3.0},
        ],
        "weeks": weeks,
        "days": flat_days,
    }


def fetch_from_github(token: str, now_ist: datetime) -> dict[str, Any]:
    """Query GitHub GraphQL API for live 365-day telemetry, repo stats, and top languages."""
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}},
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "NANIPRABHAS1302-Alive-Profile",
        },
        timeout=25,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("errors"):
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")

    user = payload["data"]["user"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    raw_weeks = cal["weeks"]

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    for w in raw_weeks:
        week_days: list[dict[str, Any]] = []
        for d in w["contributionDays"]:
            entry = {
                "date": d["date"],
                "weekday": int(d["weekday"]),
                "contributionCount": int(d["contributionCount"]),
            }
            week_days.append(entry)
            flat_days.append(entry)
        if week_days:
            weeks.append(week_days)

    repos = user["repositories"]
    public_repos = int(repos["totalCount"])
    owned_non_forks = [node for node in repos["nodes"] if node and not node.get("isFork", False)]

    total_stars = sum(int(node["stargazerCount"]) for node in owned_non_forks)
    total_forks = sum(int(node["forkCount"]) for node in owned_non_forks)
    total_releases = sum(int(node["releases"]["totalCount"]) for node in owned_non_forks)

    lang_bytes: dict[str, int] = defaultdict(int)
    for node in owned_non_forks:
        edges = (node.get("languages") or {}).get("edges") or []
        for edge in edges:
            size = int(edge.get("size") or 0)
            name = (edge.get("node") or {}).get("name")
            if name and size > 0:
                lang_bytes[name] += size

    total_lang_bytes = sum(lang_bytes.values())
    top_languages: list[dict[str, Any]] = []
    if total_lang_bytes > 0:
        for name, size in sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]:
            top_languages.append(
                {
                    "name": name,
                    "bytes": size,
                    "percent": round((size / total_lang_bytes) * 100.0, 1),
                }
            )

    total_contributions = int(cal["totalContributions"])
    current_streak, longest_streak, best_day = compute_streaks(flat_days, now_ist.date())

    return {
        "username": USERNAME,
        "source": "github_graphql",
        "updated_at_ist": now_ist.strftime("%d %b %Y, %H:%M IST"),
        "updated_at_iso": now_ist.isoformat(timespec="seconds"),
        "total_contributions": total_contributions,
        "total_commit_contributions": int(contrib["totalCommitContributions"]),
        "total_pr_contributions": int(contrib["totalPullRequestContributions"]),
        "total_issue_contributions": int(contrib["totalIssueContributions"]),
        "contributed_repos": int(contrib["totalRepositoriesWithContributedCommits"]),
        "avg_per_day": round(total_contributions / 365.0, 2),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": best_day,
        "public_repos": public_repos,
        "non_fork_repos": len(owned_non_forks),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_releases": total_releases,
        "top_languages": top_languages,
        "weeks": weeks,
        "days": flat_days,
    }


def main() -> dict[str, Any]:
    now_ist = datetime.now(IST)
    token = resolve_token()
    if token:
        try:
            data = fetch_from_github(token, now_ist)
        except Exception as exc:  # noqa: BLE001
            if is_ci():
                print(
                    f"[ERROR] GitHub GraphQL request failed in CI ({exc}); refusing to emit fallback data.",
                    file=sys.stderr,
                )
                sys.exit(1)
            print(f"[WARN] GitHub GraphQL request failed ({exc}); using local fallback.", file=sys.stderr)
            data = build_fallback_dataset(now_ist)
    else:
        if is_ci():
            print(
                "[ERROR] Missing GitHub token in GitHub Actions; refusing to emit fallback data.",
                file=sys.stderr,
            )
            sys.exit(1)
        data = build_fallback_dataset(now_ist)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    top_lang_summary = ", ".join(f"{lang['name']} {lang['percent']}%" for lang in data["top_languages"][:3])
    print(
        f"[fetch_contributions] source={data['source']} total={data['total_contributions']} "
        f"commits={data['total_commit_contributions']} prs={data['total_pr_contributions']} "
        f"issues={data['total_issue_contributions']} avg={data['avg_per_day']}/d "
        f"streak={data['current_streak']}d longest={data['longest_streak']}d "
        f"repos={data['public_repos']} releases={data['total_releases']} "
        f"stars={data['total_stars']} forks={data['total_forks']} "
        f"langs=[{top_lang_summary}] -> {OUT_PATH.relative_to(ROOT)}"
    )
    return data


if __name__ == "__main__":
    main()
