#!/usr/bin/env python3
"""Fetch whole-account GitHub stats via GraphQL and write Shields.io endpoint JSON files."""

import datetime
import json
import os
import urllib.request

USERNAME = os.environ.get("GH_USERNAME", "fusenning119")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.environ.get("OUT_DIR", "assets/badges")

GRAPHQL_URL = "https://api.github.com/graphql"


def gql(query: str, variables: dict) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "fusenning119-profile-badges",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body["data"]


def fetch_github_stats(username: str) -> dict:
    base_query = """
    query($login: String!) {
      user(login: $login) {
        pullRequests(states: MERGED) { totalCount }
        contributionsCollection {
          contributionYears
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    user = gql(base_query, {"login": username})["user"]
    merged_prs = user["pullRequests"]["totalCount"]
    cc = user["contributionsCollection"]
    years = sorted(cc["contributionYears"])

    year_query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """

    all_time_contribs = 0
    all_time_commits = 0
    day_map = {}

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    for y in years:
        dt_from = f"{y}-01-01T00:00:00Z"
        dt_to = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ") if y == now_utc.year else f"{y}-12-31T23:59:59Z"
        ydata = gql(year_query, {"login": username, "from": dt_from, "to": dt_to})["user"]["contributionsCollection"]
        all_time_contribs += ydata["contributionCalendar"]["totalContributions"]
        all_time_commits += ydata["totalCommitContributions"] + ydata["restrictedContributionsCount"]
        for w in ydata["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                day_map[d["date"]] = d["contributionCount"]

    for w in cc["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            day_map[d["date"]] = max(day_map.get(d["date"], 0), d["contributionCount"])

    today_str = now_utc.strftime("%Y-%m-%d")
    sorted_days = sorted((dt, cnt) for dt, cnt in day_map.items() if dt <= today_str)

    current_streak = 0
    idx = len(sorted_days) - 1
    if idx >= 0 and sorted_days[idx][0] == today_str and sorted_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and sorted_days[idx][1] > 0:
        current_streak += 1
        idx -= 1

    return {
        "contributions": all_time_contribs,
        "commits": all_time_commits,
        "merged_prs": merged_prs,
        "streak": current_streak,
    }


def write_badges(stats: dict) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    streak_label = f"{stats['streak']} day" if stats["streak"] == 1 else f"{stats['streak']} days"
    badges = {
        "contributions.json": {
            "schemaVersion": 1,
            "label": "Contributions",
            "message": f"{stats['contributions']:,}",
            "color": "1f883d",
            "labelColor": "1f2937",
            "namedLogo": "github",
            "logoColor": "white",
            "style": "flat-square",
        },
        "commits.json": {
            "schemaVersion": 1,
            "label": "Commits",
            "message": f"{stats['commits']:,}",
            "color": "0969da",
            "labelColor": "1f2937",
            "namedLogo": "git",
            "logoColor": "white",
            "style": "flat-square",
        },
        "prs.json": {
            "schemaVersion": 1,
            "label": "Merged PRs",
            "message": f"{stats['merged_prs']:,}",
            "color": "8250df",
            "labelColor": "1f2937",
            "namedLogo": "github",
            "logoColor": "white",
            "style": "flat-square",
        },
        "streak.json": {
            "schemaVersion": 1,
            "label": "Streak",
            "message": streak_label,
            "color": "ea580c",
            "labelColor": "1f2937",
            "namedLogo": "githubactions",
            "logoColor": "white",
            "style": "flat-square",
        },
    }
    for filename, payload in badges.items():
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.write("\n")
        print("Wrote", path)


def main() -> None:
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN is required")
    stats = fetch_github_stats(USERNAME)
    write_badges(stats)


if __name__ == "__main__":
    main()
