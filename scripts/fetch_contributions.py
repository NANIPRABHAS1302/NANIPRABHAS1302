#!/usr/bin/env python3
"""Fetch 365-day GitHub contribution telemetry, repo stats, top languages & public daily activity.

Outputs:
  - assets/contributions.json   (calendar grid, streaks, 365d activity totals, top 6 languages)
  - assets/daily-activity.json  (per-day public-only repository breakdown: commits, prs, issues)

Privacy rule: Strictly filters repository.isPrivate == False. Never outputs private repo names or URLs.
In GitHub Actions (GITHUB_ACTIONS == "true"), missing tokens or GraphQL errors exit non-zero
so CI never commits fallback mock data. Locally, falls back deterministically for offline previews.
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
DAILY_OUT_PATH = ROOT / "assets" / "daily-activity.json"
IST = timezone(timedelta(hours=5, minutes=30))
GRAPHQL_URL = "https://api.github.com/graphql"

GRAPHQL_SUMMARY_QUERY = """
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

GRAPHQL_DAILY_WINDOW_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      commitContributionsByRepository(maxRepositories: 100) {
        repository {
          name
          nameWithOwner
          url
          isPrivate
        }
        contributions(first: 100) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            occurredAt
            commitCount
          }
        }
      }
      pullRequestContributionsByRepository(maxRepositories: 100) {
        repository {
          name
          nameWithOwner
          url
          isPrivate
        }
        contributions(first: 100) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            occurredAt
          }
        }
      }
      issueContributionsByRepository(maxRepositories: 100) {
        repository {
          name
          nameWithOwner
          url
          isPrivate
        }
        contributions(first: 100) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            occurredAt
          }
        }
      }
    }
  }
}
"""

GRAPHQL_DAILY_PAGED_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!, $after: String) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      pullRequestContributions(first: 100, after: $after) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          occurredAt
          pullRequest {
            repository {
              name
              nameWithOwner
              url
              isPrivate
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


def graphql_post(token: str, query: str, variables: dict[str, Any]) -> dict[str, Any]:
    resp = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": variables},
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "NANIPRABHAS1302-Alive-Profile",
        },
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("errors"):
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload["data"]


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


def iso_to_ist_date(iso_ts: str) -> str:
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00")).astimezone(IST)
    return dt.date().isoformat()


def _format_repo_label(repo: dict[str, Any]) -> str:
    owner_name = str(repo.get("nameWithOwner") or "")
    prefix = f"{USERNAME}/"
    if owner_name.lower().startswith(prefix.lower()):
        return owner_name[len(prefix):]
    return owner_name or str(repo.get("name") or "")


def fetch_daily_activity_from_github(
    token: str,
    flat_days: list[dict[str, Any]],
    now_ist: datetime,
) -> dict[str, Any]:
    """Fetch 365-day public-only per-repo commits, PRs, and issues aggregated by IST date.

    Splits the 365-day span into 4 quarterly windows (~92 days each) so daily commit
    buckets per repo never exceed GraphQL's first:100 page limit, and strictly excludes
    any repository where isPrivate is True.
    """
    ordered_days = sorted(flat_days, key=lambda d: d["date"])
    if not ordered_days:
        start_dt = (now_ist - timedelta(days=364)).astimezone(timezone.utc)
        end_dt = now_ist.astimezone(timezone.utc)
    else:
        start_d = date.fromisoformat(ordered_days[0]["date"])
        start_dt = datetime(start_d.year, start_d.month, start_d.day, tzinfo=IST).astimezone(timezone.utc)
        end_dt = now_ist.astimezone(timezone.utc)

    # Split [start_dt, end_dt] into 4 non-overlapping quarterly chunks
    windows: list[tuple[datetime, datetime]] = []
    chunk_days = 92
    cursor = start_dt
    while cursor < end_dt:
        nxt = min(end_dt, cursor + timedelta(days=chunk_days))
        windows.append((cursor, nxt))
        cursor = nxt + timedelta(seconds=1)

    # day_str -> repo_url -> {name, url, commits, prs, issues}
    by_day: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)

    def ensure_entry(day_str: str, repo: dict[str, Any]) -> dict[str, Any] | None:
        # STRICT PRIVACY FILTER: never store private repo names or URLs
        if repo.get("isPrivate", True) is not False:
            return None
        url = str(repo.get("url") or "").strip()
        name = _format_repo_label(repo)
        if not url or not name:
            return None
        day_map = by_day[day_str]
        if url not in day_map:
            day_map[url] = {"name": name, "url": url, "commits": 0, "prs": 0, "issues": 0}
        return day_map[url]

    for w_from, w_to in windows:
        data = graphql_post(
            token,
            GRAPHQL_DAILY_WINDOW_QUERY,
            {"login": USERNAME, "from": w_from.isoformat(), "to": w_to.isoformat()},
        )
        cc = data["user"]["contributionsCollection"]

        for repo_block in cc.get("commitContributionsByRepository") or []:
            repo = repo_block.get("repository") or {}
            if repo.get("isPrivate", True) is not False:
                continue
            for node in (repo_block.get("contributions") or {}).get("nodes") or []:
                day_str = iso_to_ist_date(node["occurredAt"])
                entry = ensure_entry(day_str, repo)
                if entry is not None:
                    entry["commits"] += int(node.get("commitCount") or 0)

        pr_needs_pagination = False
        for repo_block in cc.get("pullRequestContributionsByRepository") or []:
            repo = repo_block.get("repository") or {}
            if repo.get("isPrivate", True) is not False:
                continue
            contrib_conn = repo_block.get("contributions") or {}
            if (contrib_conn.get("pageInfo") or {}).get("hasNextPage"):
                pr_needs_pagination = True
            for node in contrib_conn.get("nodes") or []:
                day_str = iso_to_ist_date(node["occurredAt"])
                entry = ensure_entry(day_str, repo)
                if entry is not None:
                    entry["prs"] += 1

        # Paginate PRs across window if any repo hit the 100-item boundary
        if pr_needs_pagination:
            # Clear window PR counts and recount via full paginated pullRequestContributions
            win_start_date = w_from.astimezone(IST).date().isoformat()
            win_end_date = w_to.astimezone(IST).date().isoformat()
            for d_str, repo_map in by_day.items():
                if win_start_date <= d_str <= win_end_date:
                    for item in repo_map.values():
                        item["prs"] = 0
            after_cursor = None
            while True:
                p_data = graphql_post(
                    token,
                    GRAPHQL_DAILY_PAGED_QUERY,
                    {
                        "login": USERNAME,
                        "from": w_from.isoformat(),
                        "to": w_to.isoformat(),
                        "after": after_cursor,
                    },
                )
                pr_conn = p_data["user"]["contributionsCollection"]["pullRequestContributions"]
                for node in pr_conn.get("nodes") or []:
                    pr_repo = (node.get("pullRequest") or {}).get("repository") or {}
                    entry = ensure_entry(iso_to_ist_date(node["occurredAt"]), pr_repo)
                    if entry is not None:
                        entry["prs"] += 1
                page_info = pr_conn.get("pageInfo") or {}
                if not page_info.get("hasNextPage"):
                    break
                after_cursor = page_info.get("endCursor")

        for repo_block in cc.get("issueContributionsByRepository") or []:
            repo = repo_block.get("repository") or {}
            if repo.get("isPrivate", True) is not False:
                continue
            for node in (repo_block.get("contributions") or {}).get("nodes") or []:
                day_str = iso_to_ist_date(node["occurredAt"])
                entry = ensure_entry(day_str, repo)
                if entry is not None:
                    entry["issues"] += 1

    valid_dates = {d["date"] for d in ordered_days}
    active_days: list[dict[str, Any]] = []
    public_repo_names: set[str] = set()
    total_public = 0

    for day_str in sorted(by_day.keys()):
        if valid_dates and day_str not in valid_dates:
            continue
        repos_list = [
            r
            for r in by_day[day_str].values()
            if (r["commits"] + r["prs"] + r["issues"]) > 0
        ]
        if not repos_list:
            continue
        repos_list.sort(key=lambda r: (-(r["commits"] + r["prs"] + r["issues"]), r["name"].lower()))
        day_total = sum(r["commits"] + r["prs"] + r["issues"] for r in repos_list)
        total_public += day_total
        for r in repos_list:
            public_repo_names.add(r["name"])
        active_days.append(
            {
                "date": day_str,
                "total": day_total,
                "repos": repos_list,
            }
        )

    day_totals_by_date = {item["date"]: item["total"] for item in active_days}
    calendar_grid = [
        {
            "date": d["date"],
            "weekday": int(d["weekday"]),
            "count": int(day_totals_by_date.get(d["date"], 0)),
        }
        for d in ordered_days
    ]

    return {
        "username": USERNAME,
        "source": "github_graphql",
        "privacy": "public_only",
        "updated_at_ist": now_ist.strftime("%d %b %Y, %H:%M IST"),
        "updated_at_iso": now_ist.isoformat(timespec="seconds"),
        "range_start": ordered_days[0]["date"] if ordered_days else "",
        "range_end": ordered_days[-1]["date"] if ordered_days else "",
        "total_public_contributions": total_public,
        "active_days": len(active_days),
        "public_repos_touched": sorted(public_repo_names, key=str.lower),
        "calendar": calendar_grid,
        "days": active_days,
    }


def build_fallback_datasets(now_ist: datetime) -> tuple[dict[str, Any], dict[str, Any]]:
    """Generate realistic deterministic 365-day datasets for local offline previews only."""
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

    sample_repos = [
        ("TraceRecover", f"https://github.com/{USERNAME}/TraceRecover"),
        ("UrbanShield-AI", f"https://github.com/{USERNAME}/UrbanShield-AI"),
        ("agentheal", f"https://github.com/{USERNAME}/agentheal"),
        ("superr-selector-s2", f"https://github.com/{USERNAME}/superr-selector-s2"),
        ("rag-vs-ml-bench", f"https://github.com/{USERNAME}/rag-vs-ml-bench"),
        ("NANIPRABHAS1302.github.io", f"https://github.com/{USERNAME}/NANIPRABHAS1302.github.io"),
    ]

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    daily_active: list[dict[str, Any]] = []
    cursor = grid_start
    total = 0

    while cursor <= today:
        week: list[dict[str, Any]] = []
        for wd in range(7):
            if cursor > today:
                break
            days_ago = (today - cursor).days
            if days_ago < 8:
                count = rng.randint(2, 18)
            elif rng.random() < 0.35:
                count = rng.choices([1, 2, 4, 7, 12, 24], weights=[30, 24, 18, 12, 10, 6], k=1)[0]
            else:
                count = 0
            date_str = cursor.isoformat()
            entry = {"date": date_str, "weekday": wd, "contributionCount": count}
            week.append(entry)
            flat_days.append(entry)
            total += count

            if count > 0:
                repo_name, repo_url = rng.choice(sample_repos)
                prs = 1 if count >= 6 and rng.random() < 0.4 else 0
                issues = 1 if count >= 10 and rng.random() < 0.25 else 0
                commits = max(1, count - prs - issues)
                daily_active.append(
                    {
                        "date": date_str,
                        "total": commits + prs + issues,
                        "repos": [
                            {
                                "name": repo_name,
                                "url": repo_url,
                                "commits": commits,
                                "prs": prs,
                                "issues": issues,
                            }
                        ],
                    }
                )
            cursor += timedelta(days=1)
        if week:
            weeks.append(week)

    current_streak, longest_streak, best_day = compute_streaks(flat_days, today)
    summary = {
        "username": USERNAME,
        "source": "deterministic_fallback",
        "updated_at_ist": now_ist.strftime("%d %b %Y, %H:%M IST"),
        "updated_at_iso": now_ist.isoformat(timespec="seconds"),
        "total_contributions": total,
        "total_commit_contributions": int(total * 0.85),
        "total_pr_contributions": 18,
        "total_issue_contributions": 7,
        "contributed_repos": 6,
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
    daily = {
        "username": USERNAME,
        "source": "deterministic_fallback",
        "privacy": "public_only",
        "updated_at_ist": summary["updated_at_ist"],
        "updated_at_iso": summary["updated_at_iso"],
        "range_start": flat_days[0]["date"] if flat_days else "",
        "range_end": flat_days[-1]["date"] if flat_days else "",
        "total_public_contributions": sum(d["total"] for d in daily_active),
        "active_days": len(daily_active),
        "public_repos_touched": sorted({r["name"] for d in daily_active for r in d["repos"]}, key=str.lower),
        "calendar": [
            {"date": d["date"], "weekday": int(d["weekday"]), "count": int(d["contributionCount"])}
            for d in flat_days
        ],
        "days": daily_active,
    }
    return summary, daily


def fetch_from_github(token: str, now_ist: datetime) -> tuple[dict[str, Any], dict[str, Any]]:
    """Query GitHub GraphQL API for live 365-day telemetry, repo stats, languages, and public daily activity."""
    data = graphql_post(token, GRAPHQL_SUMMARY_QUERY, {"login": USERNAME})
    user = data["user"]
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

    summary = {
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
    daily = fetch_daily_activity_from_github(token, flat_days, now_ist)
    return summary, daily


def main() -> dict[str, Any]:
    now_ist = datetime.now(IST)
    token = resolve_token()
    if token:
        try:
            summary, daily = fetch_from_github(token, now_ist)
        except Exception as exc:  # noqa: BLE001
            if is_ci():
                print(
                    f"[ERROR] GitHub GraphQL request failed in CI ({exc}); refusing to emit fallback data.",
                    file=sys.stderr,
                )
                sys.exit(1)
            print(f"[WARN] GitHub GraphQL request failed ({exc}); using local fallback.", file=sys.stderr)
            summary, daily = build_fallback_datasets(now_ist)
    else:
        if is_ci():
            print(
                "[ERROR] Missing GitHub token in GitHub Actions; refusing to emit fallback data.",
                file=sys.stderr,
            )
            sys.exit(1)
        summary, daily = build_fallback_datasets(now_ist)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    DAILY_OUT_PATH.write_text(json.dumps(daily, indent=2) + "\n", encoding="utf-8")

    top_lang_summary = ", ".join(f"{lang['name']} {lang['percent']}%" for lang in summary["top_languages"][:3])
    print(
        f"[fetch_contributions] source={summary['source']} total={summary['total_contributions']} "
        f"commits={summary['total_commit_contributions']} prs={summary['total_pr_contributions']} "
        f"issues={summary['total_issue_contributions']} avg={summary['avg_per_day']}/d "
        f"streak={summary['current_streak']}d longest={summary['longest_streak']}d "
        f"repos={summary['public_repos']} releases={summary['total_releases']} "
        f"stars={summary['total_stars']} forks={summary['total_forks']} "
        f"langs=[{top_lang_summary}] -> {OUT_PATH.relative_to(ROOT)}"
    )
    print(
        f"[fetch_contributions] daily_activity: active_days={daily['active_days']} "
        f"public_repos_touched={len(daily['public_repos_touched'])} "
        f"public_total={daily['total_public_contributions']} -> {DAILY_OUT_PATH.relative_to(ROOT)}"
    )
    return summary


if __name__ == "__main__":
    main()
