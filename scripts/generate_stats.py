#!/usr/bin/env python3
"""Generate dark & light GitHub profile stats + 52-week contribution heatmap SVGs."""

import datetime
import json
import os
import sys
import urllib.request

USERNAME = os.environ.get("GH_USERNAME", "fusenning119")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.environ.get("OUT_DIR", "assets")

GRAPHQL_URL = "https://api.github.com/graphql"


def gql(query: str, variables: dict) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "fusenning119-profile-stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body["data"]


def fetch_github_data(username: str) -> dict:
    base_query = """
    query($login: String!) {
      user(login: $login) {
        pullRequests(states: MERGED) { totalCount }
        allPRs: pullRequests { totalCount }
        contributionsCollection {
          contributionYears
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                weekday
              }
            }
          }
        }
      }
    }
    """
    data = gql(base_query, {"login": username})["user"]
    merged_prs = data["pullRequests"]["totalCount"]
    total_prs = data["allPRs"]["totalCount"]
    cc = data["contributionsCollection"]
    years = sorted(cc["contributionYears"])
    rolling_cal = cc["contributionCalendar"]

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
        if y == now_utc.year:
            dt_to = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            dt_to = f"{y}-12-31T23:59:59Z"
        ydata = gql(year_query, {"login": username, "from": dt_from, "to": dt_to})["user"]["contributionsCollection"]
        all_time_contribs += ydata["contributionCalendar"]["totalContributions"]
        all_time_commits += ydata["totalCommitContributions"] + ydata["restrictedContributionsCount"]
        for w in ydata["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                day_map[d["date"]] = d["contributionCount"]

    # Ensure rolling calendar days are included in streak calculation
    for w in rolling_cal["weeks"]:
        for d in w["contributionDays"]:
            day_map[d["date"]] = max(day_map.get(d["date"], 0), d["contributionCount"])

    today_str = now_utc.strftime("%Y-%m-%d")
    sorted_days = sorted((dt, cnt) for dt, cnt in day_map.items() if dt <= today_str)

    longest_streak = 0
    cur = 0
    for _, cnt in sorted_days:
        if cnt > 0:
            cur += 1
            if cur > longest_streak:
                longest_streak = cur
        else:
            cur = 0

    # Current streak: if today is 0, allow continuing from yesterday
    current_streak = 0
    idx = len(sorted_days) - 1
    if idx >= 0 and sorted_days[idx][0] == today_str and sorted_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and sorted_days[idx][1] > 0:
        current_streak += 1
        idx -= 1

    return {
        "all_time_contribs": all_time_contribs,
        "all_time_commits": all_time_commits,
        "merged_prs": merged_prs,
        "total_prs": total_prs,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "rolling_total": rolling_cal["totalContributions"],
        "weeks": rolling_cal["weeks"][-52:],
    }


def make_demo_data() -> dict:
    today = datetime.date.today()
    start = today - datetime.timedelta(days=52 * 7 - 1)
    # align to Sunday
    start -= datetime.timedelta(days=(start.weekday() + 1) % 7)
    weeks = []
    for w in range(52):
        days = []
        for wd in range(7):
            d = start + datetime.timedelta(days=w * 7 + wd)
            cnt = ((w * 3 + wd * 5) % 9) if (w > 28 or (w + wd) % 4 == 0) else 0
            days.append({"date": d.isoformat(), "contributionCount": cnt, "weekday": wd})
        weeks.append({"contributionDays": days})
    return {
        "all_time_contribs": 412,
        "all_time_commits": 328,
        "merged_prs": 12,
        "total_prs": 15,
        "current_streak": 9,
        "longest_streak": 24,
        "rolling_total": 389,
        "weeks": weeks,
    }


def fmt_num(n: int) -> str:
    return f"{n:,}"


def level_for(count: int, max_c: int) -> int:
    if count <= 0:
        return 0
    if max_c <= 4:
        return min(count, 4)
    ratio = count / max_c
    if ratio <= 0.25:
        return 1
    if ratio <= 0.5:
        return 2
    if ratio <= 0.75:
        return 3
    return 4


def render_svg(stats: dict, mode: str) -> str:
    dark = mode == "dark"
    if dark:
        bg1, bg2 = "#0D1117", "#111824"
        border = "#30363D"
        dot = "#30363D"
        divider = "#21262D"
        label_col = "#8B949E"
        num_col = "#F0F6FC"
        sub_col = "#6E7681"
        accent_blue = "#79C0FF"
        accent_orange = "#FF7B39"
        accent_green = "#3FB950"
        ramp = ["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"]
        cell_stroke = "#1B222C"
    else:
        bg1, bg2 = "#FFFFFF", "#F8FAFC"
        border = "#D0D7DE"
        dot = "#CBD5E1"
        divider = "#E5E7EB"
        label_col = "#57606A"
        num_col = "#111827"
        sub_col = "#6E7781"
        accent_blue = "#0969DA"
        accent_orange = "#EA580C"
        accent_green = "#1A7F37"
        ramp = ["#EBEDF0", "#9BE9A8", "#40C463", "#30A14E", "#216E39"]
        cell_stroke = "#E5E7EB"

    weeks = stats["weeks"]
    all_counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    max_c = max(all_counts) if all_counts else 1

    # Heatmap layout: 52 cols x 7 rows
    cell = 11.2
    gap = 3.6
    step = cell + gap  # 14.8
    grid_w = len(weeks) * step - gap
    x0 = round((860 - grid_w) / 2, 1)  # ~46.6px left margin
    y0 = 132.0

    months_abbr = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_labels = []
    last_m = None
    last_x = -999.0
    cells_svg = []

    for wi, week in enumerate(weeks):
        x = x0 + wi * step
        days = week["contributionDays"]
        if days:
            first_date = days[0]["date"]
            m = int(first_date[5:7])
            if m != last_m and (x - last_x) >= 34:
                month_labels.append(
                    f'<text x="{x:.1f}" y="{y0 - 7:.1f}" class="mono" font-size="9.5" fill="{sub_col}">{months_abbr[m - 1]}</text>'
                )
                last_m = m
                last_x = x
        for d in days:
            wd = d.get("weekday", 0)
            y = y0 + wd * step
            lvl = level_for(d["contributionCount"], max_c)
            fill = ramp[lvl]
            stroke_attr = f' stroke="{cell_stroke}" stroke-width="0.6"' if lvl == 0 else ""
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="{fill}"{stroke_attr}/>'
            )

    # Legend on top-right of heatmap header
    legend_x = x0 + grid_w - 118
    legend_y = 107.5
    legend_rects = []
    for i, c in enumerate(ramp):
        rx = legend_x + 30 + i * 13
        s_attr = f' stroke="{cell_stroke}" stroke-width="0.6"' if i == 0 else ""
        legend_rects.append(
            f'<rect x="{rx:.1f}" y="{legend_y - 8.5:.1f}" width="9.5" height="9.5" rx="2" fill="{c}"{s_attr}/>'
        )

    metrics = [
        ("CONTRIBUTIONS", fmt_num(stats["all_time_contribs"]), "all-time total", accent_green),
        ("COMMITS", fmt_num(stats["all_time_commits"]), "across all repos", accent_blue),
        ("MERGED PRS", fmt_num(stats["merged_prs"]), f'{fmt_num(stats["total_prs"])} total PRs', accent_orange),
        ("CURRENT STREAK", f'{stats["current_streak"]}d', f'longest {stats["longest_streak"]}d', num_col),
    ]

    col_w = (860 - 2 * x0) / 4
    metrics_svg = []
    for i, (title, val, sub, accent) in enumerate(metrics):
        mx = x0 + i * col_w
        if i > 0:
            metrics_svg.append(
                f'<line x1="{mx - 12:.1f}" y1="24" x2="{mx - 12:.1f}" y2="74" stroke="{divider}" stroke-width="1"/>'
            )
        metrics_svg.append(
            f'<circle cx="{mx + 3.5:.1f}" cy="29.5" r="2.8" fill="{accent}"/>'
            f'<text x="{mx + 11:.1f}" y="33" class="mono" font-size="9.5" fill="{label_col}" letter-spacing="0.6">{title}</text>'
            f'<text x="{mx:.1f}" y="61" class="sans" font-size="25" font-weight="700" fill="{num_col}">{val}</text>'
            f'<text x="{mx:.1f}" y="77" class="mono" font-size="9.8" fill="{sub_col}">{sub}</text>'
        )

    grid_id = f"dotStats_{mode}"
    bg_id = f"bgStats_{mode}"
    height = 250

    return f'''<svg width="860" height="{height}" viewBox="0 0 860 {height}" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="GitHub Stats and Contributions">
  <defs>
    <pattern id="{grid_id}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="{dot}" opacity="0.45"/>
    </pattern>
    <linearGradient id="{bg_id}" x1="0" y1="0" x2="860" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="65%" stop-color="{bg2}"/>
      <stop offset="100%" stop-color="{bg1}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", sans-serif; }}
      .mono {{ font-family: "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="858.5" height="{height - 1.5}" rx="12" fill="url(#{bg_id})" stroke="{border}" stroke-width="1.2"/>
  <rect x="1" y="1" width="858" height="{height - 2}" rx="12" fill="url(#{grid_id})"/>

  <!-- Top KPI Row -->
  {"".join(metrics_svg)}

  <!-- Section Divider -->
  <line x1="{x0:.1f}" y1="90" x2="{x0 + grid_w:.1f}" y2="90" stroke="{divider}" stroke-width="1"/>

  <!-- Heatmap Header -->
  <text x="{x0:.1f}" y="108" class="mono" font-size="10" fill="{label_col}" letter-spacing="0.5">CONTRIBUTION GRAPH · LAST 12 MONTHS</text>
  <text x="{x0 + 236:.1f}" y="108" class="mono" font-size="10" fill="{sub_col}">({fmt_num(stats["rolling_total"])} contributions)</text>

  <text x="{legend_x:.1f}" y="108" class="mono" font-size="9.2" fill="{sub_col}">Less</text>
  {"".join(legend_rects)}
  <text x="{legend_x + 97:.1f}" y="108" class="mono" font-size="9.2" fill="{sub_col}">More</text>

  <!-- Month Labels -->
  {"".join(month_labels)}

  <!-- 52-Week Contribution Heatmap -->
  {"".join(cells_svg)}
</svg>
'''


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    if "--demo" in sys.argv:
        stats = make_demo_data()
    else:
        if not TOKEN:
            raise SystemExit("GITHUB_TOKEN is required (or pass --demo)")
        stats = fetch_github_data(USERNAME)

    for mode in ("dark", "light"):
        out_path = os.path.join(OUT_DIR, f"stats-{mode}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_svg(stats, mode))
        print("Wrote", out_path)


if __name__ == "__main__":
    main()
