"""Draw the README charts as SVG files, in light and dark versions."""
from datetime import date, timedelta
from html import escape

W, H = 420, 270
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": {"bg": "#ffffff", "edge": "#d8dee4", "ink": "#191919", "muted": "#59636e",
              "grid": "#e6e6e6", "empty": "#ebedf0", "easy": "#00b894", "medium": "#257de0",
              "hard": "#f47230", "accent": "#257de0",
              "scale": ["#b6d5f8", "#6aabf1", "#257de0", "#0f4a96"]},
    "dark": {"bg": "#191919", "edge": "#363b42", "ink": "#efefef", "muted": "#a5adb6",
             "grid": "#333333", "empty": "#2b2b2b", "easy": "#00a888", "medium": "#338ced",
             "hard": "#e76624", "accent": "#338ced",
             "scale": ["#0f4a96", "#2370cd", "#519ced", "#b6d5f8"]},
}


def text(x, y, value, size, fill, weight=400, anchor="start"):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(value))}</text>')


def card(title, body, c, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" font-family="{FONT}"><title>{escape(label)}</title>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{c["bg"]}" '
            f'stroke="{c["edge"]}"/>{text(22, 36, title, 17, c["ink"], 600)}{body}</svg>\n')


def solved(s, c):
    body = text(22, 112, s["total"], 60, c["ink"], 700)
    x, span = 22, W - 44
    shown = [k for k in ("easy", "medium", "hard") if s[k]]
    usable = span - 2 * (len(shown) - 1)
    for k in shown:
        width = usable * s[k] / s["total"]
        body += f'<rect x="{x:.1f}" y="138" width="{width:.1f}" height="16" rx="4" fill="{c[k]}"/>'
        x += width + 2
    for i, k in enumerate(("easy", "medium", "hard")):
        left = 22 + i * 130
        body += f'<rect x="{left}" y="184" width="12" height="12" rx="3" fill="{c[k]}"/>'
        body += text(left + 19, 195, k.title(), 15, c["muted"])
        body += text(left, 228, s[k], 24, c["ink"], 600)
    return card("Problems solved", body, c,
                f'{s["total"]} problems solved: {s["easy"]} easy, {s["medium"]} medium, {s["hard"]} hard')


def progress(rows, c):
    left, right, top, bottom = 48, W - 52, 62, 224
    days = [date.fromisoformat(r["date"]) for r in rows]
    totals = [int(r["total"]) for r in rows]
    span = max((days[-1] - days[0]).days, 1)
    step = next(n for n in (10, 25, 50, 100, 250, 500, 1000) if totals[-1] / n <= 5)
    ceiling = step * -(-max(totals[-1], 1) // step)
    px = lambda d: left + (right - left) * (d - days[0]).days / span
    py = lambda v: bottom - (bottom - top) * v / ceiling
    body = ""
    for v in range(0, ceiling + 1, step):
        body += f'<path d="M{left} {py(v):.1f}H{right}" stroke="{c["grid"]}"/>'
        body += text(left - 9, py(v) + 5, f"{v:,}", 13, c["muted"], anchor="end")
    path = f"M{px(days[0]):.1f} {py(totals[0]):.1f}"
    for d, before, now in zip(days[1:], totals, totals[1:]):
        if now != before:
            path += f"H{px(d):.1f}V{py(now):.1f}"
    path += f"H{right}"
    body += (f'<path d="{path}V{bottom}H{left}Z" fill="{c["accent"]}" fill-opacity=".1"/>'
             f'<path d="{path}" fill="none" stroke="{c["accent"]}" stroke-width="2" '
             f'stroke-linejoin="round"/><circle cx="{right}" cy="{py(totals[-1]):.1f}" r="5" '
             f'fill="{c["accent"]}" stroke="{c["bg"]}" stroke-width="2"/>')
    body += text(right + 11, py(totals[-1]) + 5, totals[-1], 15, c["ink"], 600)
    body += text(left, 247, f"{days[0]:%b %Y}", 13, c["muted"])
    body += text(right, 247, f"{days[-1]:%b %Y}", 13, c["muted"], anchor="end")
    return card("Progress", body, c, f"Problems solved over time, from {totals[0]} on {days[0]} "
                                     f"to {totals[-1]} on {days[-1]}")


def activity(calendar, today, c):
    cell, gap = 5.3, 1.7
    pitch = cell + gap
    start = today - timedelta(days=364)
    start -= timedelta(days=start.isoweekday() % 7)
    recent = {d: n for d, n in calendar.items() if start.isoformat() <= d <= today.isoformat()}
    body, month = "", None
    d = start
    while d <= today:
        week, row = divmod((d - start).days, 7)
        x, y = 24 + week * pitch, 88 + row * 13
        count = recent.get(d.isoformat(), 0)
        level = 0 if not count else 1 + sum(count > n for n in (2, 4, 7))
        fill = c["empty"] if not level else c["scale"][level - 1]
        body += f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="11" rx="1.5" fill="{fill}"/>'
        if row == 0 and d.month != month:
            if d.day <= 7 and d.month % 2 == 1 and week < 50:
                body += text(x, 78, f"{d:%b}", 13, c["muted"])
            month = d.month
        d += timedelta(days=1)
    body += text(22, 216, len(recent), 24, c["ink"], 600) + text(22, 240, "active days", 14, c["muted"])
    x = W - 22
    body += text(x, 240, "submissions a day", 14, c["muted"], anchor="end")
    for i, (fill, name) in enumerate(zip(c["scale"], ("1–2", "3–4", "5–7", "8+"))):
        left = 208 + i * 50
        body += f'<rect x="{left}" y="204" width="11" height="11" rx="2" fill="{fill}"/>'
        body += text(left + 15, 215, name, 13, c["muted"])
    return card("Activity, last 12 months", body, c,
                f"{len(recent)} active days in the last 12 months")


def topics(pairs, c):
    top, body = pairs[:6], ""
    for i, (name, count) in enumerate(top):
        y, width = 60 + i * 33, 190 * count / top[0][1]
        body += text(22, y + 14, name, 15, c["ink"])
        body += (f'<path d="M160 {y}h{max(width - 4, 0):.1f}a4 4 0 0 1 4 4v10a4 4 0 0 1 -4 4'
                 f'h-{max(width - 4, 0):.1f}z" fill="{c["accent"]}"/>')
        body += text(160 + width + 9, y + 14, count, 15, c["ink"], 600)
    return card("Top topics", body, c, "Top topics: " + ", ".join(f"{n} {k}" for n, k in top))


def draw_all(stats, rows, calendar, today):
    for theme, c in THEMES.items():
        yield f"solved-{theme}.svg", solved(stats, c)
        yield f"progress-{theme}.svg", progress(rows, c)
        yield f"activity-{theme}.svg", activity(calendar, today, c)
        yield f"topics-{theme}.svg", topics(stats["topics"], c)
