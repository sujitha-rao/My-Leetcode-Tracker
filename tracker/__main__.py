"""Fetch today's LeetCode stats, then update the data, reports, charts and README."""
import csv
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import charts, leetcode, stats

ROOT = Path(__file__).resolve().parent.parent
LOGS, REPORTS, CHARTS = (ROOT / "leetcode" / n for n in ("logs", "reports", "charts"))
DAILY = ["date", "easy", "medium", "hard", "total",
         "year_longest_streak", "year_active_days", "ranking"]
PROBLEM = ["date", "title", "slug", "difficulty", "topics"]
START, END = "<!-- stats:start -->", "<!-- stats:end -->"


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def short_date(iso):
    """A date that tables won't wrap, such as Dec 28, 2026."""
    return f"{date.fromisoformat(iso):%b %d, %Y}".replace(" ", "&nbsp;")


def link(p):
    return f"[{p['title']}](https://leetcode.com/problems/{p['slug']}/)"


def problem_table(problems):
    lines = ["| Solved | Problem | Difficulty | Topics |", "|---|---|---|---|"]
    lines += [f"| {short_date(p['date'])} | {link(p)} | {p['difficulty']} | {p['topics'].replace(';', ',')} |"
              for p in problems]
    return "\n".join(lines)


def week_table(weeks):
    lines = ["| Week | Dates | Solved | Easy | Medium | Hard | Active days | Total |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for w in weeks:
        name = w["week"]
        if (REPORTS / f"week-{name}.md").exists():
            name = f"[{name}](week-{name}.md)"
        lines.append(f"| {name} | {w['start']:%b %d} – {w['end']:%b %d} | {w['total']} | {w['easy']} "
                     f"| {w['medium']} | {w['hard']} | {w['active_days']} | {w['cumulative']} |")
    return "\n".join(lines)


def week_report(w, problems):
    solved = [p for p in problems if w["start"].isoformat() <= p["date"] <= w["end"].isoformat()]
    body = problem_table(solved) if solved else "No newly logged problems this week."
    return (f"# LeetCode week {w['week']}\n\n{w['start']:%B %d, %Y} to {w['end']:%B %d, %Y}\n\n"
            f"| Solved | Easy | Medium | Hard | Active days | Total so far |\n"
            f"|---:|---:|---:|---:|---:|---:|\n"
            f"| {w['total']} | {w['easy']} | {w['medium']} | {w['hard']} | {w['active_days']} "
            f"| {w['cumulative']} |\n\n## Problems\n\n{body}\n")


def picture(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" '
            f'srcset="leetcode/charts/{name}-dark.svg"><img src="leetcode/charts/{name}-light.svg" '
            f'width="410" alt="{alt}"></picture>')


def readme_block(s, calendar, problems, today):
    current, longest = stats.streaks(calendar, today)
    month = (today - timedelta(days=29)).isoformat()
    active = sum(1 for d in calendar if d >= month)
    top = ", ".join(f"{n} {k}" for n, k in s["topics"][:6])
    languages = " · ".join(f"{n} {k}" for n, k in s["languages"])
    badges = " · ".join(n for n, _ in s["badges"]) or "None yet"
    images = "\n".join([
        picture("solved", f"{s['total']} problems solved: {s['easy']} easy, {s['medium']} medium, "
                          f"{s['hard']} hard"),
        picture("progress", "Line chart of problems solved over time"),
        picture("activity", "Calendar of active days in the last 12 months"),
        picture("topics", f"Top topics: {top}")])
    return f"""{START}
{images}

| Stat | Now |
|---|---|
| **Languages** | {languages} |
| **Current streak** | {current} {'day' if current == 1 else 'days'} |
| **Longest streak** | {longest} days |
| **Active in the last 30 days** | {active} {'day' if active == 1 else 'days'} |
| **LeetCode rank** | {s['ranking']:,} |
| **Badges** | {badges} |

## Recently solved

{problem_table(problems[:8])}

[See the full problem log](leetcode/problems.md)

<sub>Last updated {today:%B %d, %Y}</sub>
{END}"""


def replace_block(readme, block):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise SystemExit("README.md must contain one stats:start and one stats:end marker")
    return readme[:readme.index(START)] + block + readme[readme.index(END) + len(END):]


def main():
    user = os.environ.get("LEETCODE_USERNAME") or "sujitharao93"
    today = datetime.now(timezone.utc).date()

    # Fetch and check everything first, so a bad response never damages saved data.
    s = leetcode.fetch_profile(user)
    rows = read_csv(LOGS / "daily.csv")
    if rows and s["total"] < int(rows[-1]["total"]) * 0.9:
        raise SystemExit(f"Total fell from {rows[-1]['total']} to {s['total']}; not saving")
    heatmap = LOGS / "heatmap.json"
    calendar = json.loads(heatmap.read_text()) if heatmap.exists() else {}
    calendar.update(leetcode.fetch_calendar(user, s["active_years"]))
    calendar = dict(sorted(calendar.items()))
    problems = stats.merge_problems(read_csv(LOGS / "problems.csv"), s["recent"])
    details = leetcode.fetch_problems(p["slug"] for p in problems if not p["difficulty"])
    for p in problems:
        p.update(details.get(p["slug"], {}))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = replace_block(readme, readme_block(s, calendar, problems, today))

    rows = [r for r in rows if r["date"] != today.isoformat()] + [{"date": today.isoformat(), **s}]
    weeks = stats.weekly(rows, calendar, today)

    for folder in (LOGS, REPORTS, CHARTS):
        folder.mkdir(parents=True, exist_ok=True)
    write_csv(LOGS / "daily.csv", DAILY, rows)
    write_csv(LOGS / "problems.csv", PROBLEM, problems)
    heatmap.write_text(json.dumps(calendar, indent=2) + "\n")
    for w in weeks[:2]:  # this week when it ends today, or last week if Sunday was missed
        report = REPORTS / f"week-{w['week']}.md"
        if w["end"] == today or (w["end"] < today and not report.exists()):
            report.write_text(week_report(w, problems), encoding="utf-8")
    (REPORTS / "README.md").write_text(
        "# Weekly progress\n\nCounted from each day's snapshot, so a problem solved late on a Sunday "
        f"can land in the next week.\n\n{week_table(weeks)}\n", encoding="utf-8")
    (ROOT / "leetcode" / "problems.md").write_text(
        f"# Problem log\n\n{len(problems)} of {s['total']} solved problems, newest first. LeetCode only "
        "shares the 20 most recent, so some older ones are missing.\n\n"
        f"{problem_table(problems)}\n", encoding="utf-8")
    for name, svg in charts.draw_all(s, rows, calendar, today):
        (CHARTS / name).write_text(svg, encoding="utf-8")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"Saved {today}: {s['total']} solved, {len(calendar)} active days, {len(problems)} logged")


if __name__ == "__main__":
    main()
