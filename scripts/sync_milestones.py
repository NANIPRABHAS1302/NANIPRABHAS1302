#!/usr/bin/env python3
"""Sync live GitHub Achievement unlock progress in README.md.

Uses only the Python standard library to:
1. Query GitHub's GraphQL API (via GITHUB_TOKEN) for live progress metrics:
   - Starstruck: max stars on any non-fork owned public repository (target: 16)
   - Galaxy Brain: accepted GitHub Discussion answers (target: 2)
   - Public Sponsor: active GitHub Sponsors sponsorships (target: 1)
   - Pair Extraordinaire: merged PRs containing co-authored commits (target: 1)
2. Inspect https://github.com/<USER>?tab=achievements to detect unlocked badges.
3. Rewrite the block between <!-- TARGET-MILESTONES:START --> and
   <!-- TARGET-MILESTONES:END --> using matching dark-crimson shields.io pills.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "NANIPRABHAS1302")
README_PATH = Path(__file__).resolve().parent.parent / "README.md"
START_MARKER = "<!-- TARGET-MILESTONES:START -->"
END_MARKER = "<!-- TARGET-MILESTONES:END -->"

GRAPHQL_URL = "https://api.github.com/graphql"
ACHIEVEMENTS_URL = f"https://github.com/{USERNAME}?tab=achievements"
USER_AGENT = "NANIPRABHAS1302-milestone-sync/1.0"

# Dark-crimson palette matching README.md
LABEL_BG = "18181b"
CRIMSON_LOGO = "dc2626"
COLOR_ZERO = "7f1d1d"
COLOR_ACTIVE = "991b1b"


def graphql_query(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    """Execute a GitHub GraphQL query and return the parsed JSON payload."""
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_unlocked_achievements() -> set[str]:
    """Return unlocked achievement slugs from the public GitHub achievements tab."""
    req = urllib.request.Request(
        ACHIEVEMENTS_URL,
        headers={"User-Agent": USER_AGENT},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        return set(re.findall(r"achievement=([a-z0-9-]+)", html))
    except urllib.error.URLError as exc:
        print(f"Warning: could not fetch achievements page: {exc}", file=sys.stderr)
        return set()


def fetch_metrics(token: str) -> dict[str, int]:
    """Fetch live progress metrics via GitHub GraphQL with resilient fallbacks."""
    metrics = {
        "max_stars": 0,
        "accepted_answers": 0,
        "sponsoring_count": 0,
        "coauthored_prs": 0,
    }

    # 1. Core public metrics (repos + accepted discussion answers)
    core_query = """
    query($login: String!) {
      user(login: $login) {
        repositories(
          first: 100
          ownerAffiliations: OWNER
          privacy: PUBLIC
          isFork: false
          orderBy: {field: STARGAZERS, direction: DESC}
        ) {
          nodes {
            stargazerCount
          }
        }
        repositoryDiscussionComments(first: 1, onlyAnswers: true) {
          totalCount
        }
      }
    }
    """
    core_resp = graphql_query(core_query, {"login": USERNAME}, token)
    user = (core_resp.get("data") or {}).get("user") or {}
    repo_nodes = (user.get("repositories") or {}).get("nodes") or []
    if repo_nodes:
        metrics["max_stars"] = max(int(r.get("stargazerCount", 0)) for r in repo_nodes)
    metrics["accepted_answers"] = int(
        (user.get("repositoryDiscussionComments") or {}).get("totalCount", 0)
    )

    # 2. Sponsoring count (queried separately so scoped GITHUB_TOKEN never fails core query)
    sponsor_query = """
    query($login: String!) {
      user(login: $login) {
        sponsoring(first: 1) {
          totalCount
        }
      }
    }
    """
    try:
        sp_resp = graphql_query(sponsor_query, {"login": USERNAME}, token)
        if not sp_resp.get("errors"):
            sp_user = (sp_resp.get("data") or {}).get("user") or {}
            metrics["sponsoring_count"] = int(
                (sp_user.get("sponsoring") or {}).get("totalCount", 0)
            )
    except urllib.error.URLError as exc:
        print(f"Warning: sponsoring query skipped: {exc}", file=sys.stderr)

    # 3. Co-authored merged PRs (public PRs)
    pr_query = """
    query($login: String!) {
      user(login: $login) {
        pullRequests(first: 100, states: MERGED, orderBy: {field: UPDATED_AT, direction: DESC}) {
          nodes {
            commits(first: 20) {
              nodes {
                commit {
                  authors(first: 5) {
                    totalCount
                  }
                }
              }
            }
          }
        }
      }
    }
    """
    try:
        pr_resp = graphql_query(pr_query, {"login": USERNAME}, token)
        if not pr_resp.get("errors"):
            pr_nodes = (
                ((pr_resp.get("data") or {}).get("user") or {})
                .get("pullRequests", {})
                .get("nodes")
                or []
            )
            co_count = 0
            for pr in pr_nodes:
                commits = (pr.get("commits") or {}).get("nodes") or []
                if any(
                    int(((c.get("commit") or {}).get("authors") or {}).get("totalCount", 0))
                    > 1
                    for c in commits
                ):
                    co_count += 1
            metrics["coauthored_prs"] = co_count
    except urllib.error.URLError as exc:
        print(f"Warning: co-authored PR query skipped: {exc}", file=sys.stderr)

    return metrics


def shields_encode(text: str) -> str:
    """Encode label/message segments using shields.io escaping rules."""
    escaped = text.replace("-", "--").replace("_", "__").replace(" ", "_")
    return urllib.parse.quote(escaped, safe="_-")


def make_pill(label: str, message: str, color: str, logo: str, alt: str) -> str:
    """Build a dark-crimson flat-square shields.io <img> tag."""
    src = (
        f"https://img.shields.io/badge/"
        f"{shields_encode(label)}-{shields_encode(message)}-{color}"
        f"?style=flat-square&labelColor={LABEL_BG}&logo={logo}&logoColor={CRIMSON_LOGO}"
    )
    return f'  <img src="{src}" alt="{alt}" />'


def build_milestones_block(metrics: dict[str, int], unlocked: set[str]) -> str:
    """Render the TARGET MILESTONES HTML block."""
    pills: list[str] = []

    if "pair-extraordinaire" not in unlocked:
        co_prs = metrics["coauthored_prs"]
        if co_prs >= 1:
            pills.append(
                make_pill(
                    "Pair Extraordinaire",
                    "1/1 Pending Sync",
                    COLOR_ACTIVE,
                    "git",
                    "Target Milestone: Pair Extraordinaire (1/1 Co-Authored PR Pending GitHub Sync)",
                )
            )
        else:
            pills.append(
                make_pill(
                    "Pair Extraordinaire",
                    "0/1 Co-Authored PR",
                    COLOR_ZERO,
                    "git",
                    "Target Milestone: Pair Extraordinaire (0/1 Co-Authored PR)",
                )
            )

    if "galaxy-brain" not in unlocked:
        answers = metrics["accepted_answers"]
        pills.append(
            make_pill(
                "Galaxy Brain",
                f"{answers}/2 Answers",
                COLOR_ACTIVE if answers > 0 else COLOR_ZERO,
                "github",
                f"Target Milestone: Galaxy Brain ({answers}/2 Accepted Discussion Answers)",
            )
        )

    if "starstruck" not in unlocked:
        stars = metrics["max_stars"]
        pills.append(
            make_pill(
                "Starstruck",
                f"{stars}/16 Repo Stars",
                COLOR_ACTIVE if stars > 0 else COLOR_ZERO,
                "github",
                f"Target Milestone: Starstruck ({stars}/16 Stars on Top Repository)",
            )
        )

    if "public-sponsor" not in unlocked:
        sponsors = metrics["sponsoring_count"]
        pills.append(
            make_pill(
                "Public Sponsor",
                f"{sponsors}/1 Sponsor",
                COLOR_ACTIVE if sponsors > 0 else COLOR_ZERO,
                "githubsponsors",
                f"Target Milestone: Public Sponsor ({sponsors}/1 Active Sponsorship)",
            )
        )

    if not pills:
        pills.append(
            make_pill(
                "Obtainable Milestones",
                "All Unlocked",
                CRIMSON_LOGO,
                "github",
                "All obtainable GitHub Achievements unlocked",
            )
        )

    lines = [
        START_MARKER,
        '<p align="left">',
        "  <sub><strong>TARGET MILESTONES</strong> · LIVE UNLOCK PROGRESS (REMAINING OBTAINABLE GITHUB ACHIEVEMENTS)</sub><br />",
        *pills,
        "</p>",
        END_MARKER,
    ]
    return "\n".join(lines)


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN environment variable is required.", file=sys.stderr)
        return 1

    if not README_PATH.exists():
        print(f"Error: README not found at {README_PATH}", file=sys.stderr)
        return 1

    readme_bytes = README_PATH.read_bytes()
    newline = "\r\n" if b"\r\n" in readme_bytes else "\n"
    content = readme_bytes.decode("utf-8").replace("\r\n", "\n")

    if START_MARKER not in content or END_MARKER not in content:
        print(
            f"Error: missing {START_MARKER} / {END_MARKER} markers in README.md",
            file=sys.stderr,
        )
        return 1

    unlocked = fetch_unlocked_achievements()
    metrics = fetch_metrics(token)
    new_block = build_milestones_block(metrics, unlocked)

    pattern = re.compile(
        re.escape(START_MARKER) + r"[\s\S]*?" + re.escape(END_MARKER)
    )
    updated, count = pattern.subn(new_block, content, count=1)
    if count != 1:
        print("Error: failed to replace TARGET-MILESTONES block.", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "username": USERNAME,
                "unlocked": sorted(unlocked),
                "metrics": metrics,
                "changed": updated != content,
            },
            indent=2,
        )
    )

    if updated != content:
        README_PATH.write_bytes(updated.replace("\n", newline).encode("utf-8"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
