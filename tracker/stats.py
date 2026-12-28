"""Calculations on the saved data. Nothing here touches the network or disk."""
from datetime import date, timedelta

DAY = timedelta(days=1)


def streaks(days, today):
    """(current, longest) runs of consecutive active days.

    The current streak still counts if today has no submission yet.
    """
    active = {date.fromisoformat(d) for d in days}
    longest = 0
    for start in (d for d in active if d - DAY not in active):
        end = start
        while end + DAY in active:
            end += DAY
        longest = max(longest, (end - start).days + 1)
    cursor = today if today in active else today - DAY
    current = 0
    while cursor in active:
        current += 1
        cursor -= DAY
    return current, longest


def iso_week(d):
    """ISO week label. Uses the ISO year, so 2027-01-03 is 2026-W53."""
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def weekly(rows, calendar, today):
    """Problems solved in each ISO week, newest first, from the daily snapshots."""
    if not rows:
        return []
    first = date.fromisoformat(rows[0]["date"])
    sunday = first + timedelta(days=7 - first.isoweekday())
    before, position, weeks = rows[0], 0, []
    while sunday - 6 * DAY <= today:
        last = before
        while position < len(rows) and date.fromisoformat(rows[position]["date"]) <= sunday:
            last = rows[position]
            position += 1
        days = [(sunday - n * DAY).isoformat() for n in range(7)]
        weeks.append({
            "week": iso_week(sunday), "start": sunday - 6 * DAY, "end": sunday,
            **{k: int(last[k]) - int(before[k]) for k in ("easy", "medium", "hard", "total")},
            "cumulative": int(last["total"]),
            "active_days": sum(1 for d in days if calendar.get(d)),
        })
        before = last
        sunday += 7 * DAY
    return weeks[::-1]


def merge_problems(saved, recent):
    """Add newly solved problems. Keeps the earliest date seen for each one."""
    merged = {p["slug"]: dict(p) for p in saved}
    for p in recent:
        known = merged.setdefault(p["slug"], {**p, "difficulty": "", "topics": ""})
        known["date"] = min(known["date"], p["date"])
    return sorted(merged.values(), key=lambda p: (p["date"], p["title"]), reverse=True)
