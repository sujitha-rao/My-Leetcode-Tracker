"""Read public LeetCode data through its GraphQL endpoint. Standard library only."""
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

URL = "https://leetcode.com/graphql"
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (compatible; leetcode-tracker)",
    "Referer": "https://leetcode.com",
}

PROFILE = """
query($user: String!) {
  matchedUser(username: $user) {
    profile { ranking }
    submitStatsGlobal { acSubmissionNum { difficulty count } }
    userCalendar { activeYears streak totalActiveDays }
    badges { displayName creationDate }
    languageProblemCount { languageName problemsSolved }
    tagProblemCounts {
      fundamental { tagName problemsSolved }
      intermediate { tagName problemsSolved }
      advanced { tagName problemsSolved }
    }
  }
  recentAcSubmissionList(username: $user, limit: 20) { title titleSlug timestamp }
}
"""


def day(timestamp):
    return datetime.fromtimestamp(int(timestamp), tz=timezone.utc).strftime("%Y-%m-%d")


def graphql(query, variables=None, attempts=4):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(URL, data=body, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=20) as response:
                reply = json.load(response)
            if reply.get("errors") or not reply.get("data"):
                raise ValueError(f"LeetCode returned an error: {reply.get('errors')}")
            return reply["data"]
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            if attempt == attempts:
                raise
            print(f"Attempt {attempt} failed ({error}), retrying")
            time.sleep(5 * attempt)


def fetch_profile(user):
    data = graphql(PROFILE, {"user": user})
    found = data["matchedUser"]
    if not found:
        raise SystemExit(f"LeetCode user not found: {user}")
    solved = {row["difficulty"].lower(): row["count"]
              for row in found["submitStatsGlobal"]["acSubmissionNum"]}
    calendar = found["userCalendar"]
    tags = [tag for level in found["tagProblemCounts"].values() for tag in level]
    return {
        "easy": solved["easy"], "medium": solved["medium"], "hard": solved["hard"],
        "total": solved["all"],
        "ranking": found["profile"]["ranking"],
        "year_longest_streak": calendar["streak"],
        "year_active_days": calendar["totalActiveDays"],
        "active_years": calendar["activeYears"],
        "badges": [(b["displayName"], b["creationDate"] or "") for b in found["badges"]],
        "languages": ranked((r["languageName"], r["problemsSolved"])
                            for r in found["languageProblemCount"]),
        "topics": ranked((t["tagName"], t["problemsSolved"]) for t in tags),
        "recent": [{"date": day(s["timestamp"]), "title": s["title"], "slug": s["titleSlug"]}
                   for s in data["recentAcSubmissionList"]],
    }


def ranked(pairs):
    return sorted((p for p in pairs if p[1]), key=lambda p: (-p[1], p[0]))


def fetch_calendar(user, years):
    """Submissions per day. LeetCode serves one calendar year at a time."""
    if not years:
        return {}
    parts = " ".join(f"y{int(y)}: userCalendar(year: {int(y)}) {{ submissionCalendar }}"
                     for y in years)
    data = graphql("query($user: String!) { matchedUser(username: $user) { %s } }" % parts,
                   {"user": user})["matchedUser"]
    return {day(ts): count
            for year in data.values()
            for ts, count in json.loads(year["submissionCalendar"]).items()}


def fetch_problems(slugs):
    """Difficulty and topics for each problem slug."""
    details, slugs = {}, list(slugs)
    for start in range(0, len(slugs), 20):
        batch = slugs[start:start + 20]
        parts = " ".join(
            f"q{i}: question(titleSlug: {json.dumps(slug)}) {{ difficulty topicTags {{ name }} }}"
            for i, slug in enumerate(batch))
        data = graphql("query { %s }" % parts)
        for i, slug in enumerate(batch):
            if data.get(f"q{i}"):
                details[slug] = {
                    "difficulty": data[f"q{i}"]["difficulty"],
                    "topics": "; ".join(t["name"] for t in data[f"q{i}"]["topicTags"]),
                }
    return details
