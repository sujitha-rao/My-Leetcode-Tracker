# My LeetCode Tracker

My LeetCode progress, updated every day by GitHub Actions. I solve algorithm problems in Java, and data problems in MySQL and Pandas.

[LeetCode profile](https://leetcode.com/u/sujitharao93/) · [Problem log](leetcode/problems.md) · [Weekly progress](leetcode/reports/README.md) · [![Daily update status](https://github.com/sujitha-rao/My-Leetcode-Tracker/actions/workflows/leetcode-tracker.yml/badge.svg)](https://github.com/sujitha-rao/My-Leetcode-Tracker/actions/workflows/leetcode-tracker.yml)

<!-- stats:start -->
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/solved-dark.svg"><img src="leetcode/charts/solved-light.svg" width="410" alt="110 problems solved: 65 easy, 36 medium, 9 hard"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/progress-dark.svg"><img src="leetcode/charts/progress-light.svg" width="410" alt="Line chart of problems solved over time"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/activity-dark.svg"><img src="leetcode/charts/activity-light.svg" width="410" alt="Calendar of active days in the last 12 months"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/topics-dark.svg"><img src="leetcode/charts/topics-light.svg" width="410" alt="Top topics: Array 43, Database 21, String 20, Hash Table 15, Sorting 10, Stack 9"></picture>

| Stat | Now |
|---|---|
| **Languages** | Java 74 · MySQL 21 · Pandas 15 |
| **Current streak** | 2 days |
| **Longest streak** | 13 days |
| **Active in the last 30 days** | 7 days |
| **LeetCode rank** | 1,688,946 |
| **Badges** | 50 Days Badge 2026 · Introduction to Pandas |

## Recently solved

| Solved | Problem | Difficulty | Topics |
|---|---|---|---|
| Dec&nbsp;28,&nbsp;2026 | [User Activity for the Past 30 Days I](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/) | Easy | Database |
| Dec&nbsp;28,&nbsp;2026 | [Tree Node](https://leetcode.com/problems/tree-node/) | Medium | Database |
| Dec&nbsp;28,&nbsp;2026 | [Students and Examinations](https://leetcode.com/problems/students-and-examinations/) | Easy | Database |
| Dec&nbsp;28,&nbsp;2026 | [Movie Rating](https://leetcode.com/problems/movie-rating/) | Medium | Database |
| Dec&nbsp;28,&nbsp;2026 | [Customers Who Bought All Products](https://leetcode.com/problems/customers-who-bought-all-products/) | Medium | Database |
| Dec&nbsp;28,&nbsp;2026 | [Classes With at Least 5 Students](https://leetcode.com/problems/classes-with-at-least-5-students/) | Easy | Database |
| Dec&nbsp;27,&nbsp;2026 | [Process Restricted Friend Requests](https://leetcode.com/problems/process-restricted-friend-requests/) | Hard | Union-Find, Graph Theory |
| Dec&nbsp;27,&nbsp;2026 | [Minimum Number of Vertices to Reach All Nodes](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/) | Medium | Graph Theory, Directed Acyclic Graph |

[See the full problem log](leetcode/problems.md)

<sub>Last updated December 28, 2026</sub>
<!-- stats:end -->

## How it works

Once a day, a GitHub Actions workflow runs a small Python program that:

1. Reads my public stats from LeetCode, and tries again if a request fails.
2. Checks the numbers, and stops before saving if my total has dropped sharply.
3. Updates the data files, problem log and weekly reports.
4. Redraws the charts above and refreshes this page.

It uses only Python's standard library, needs no login or API key, and draws its own charts, so nothing here depends on an outside badge service.

| Where | What's there |
|---|---|
| [`leetcode/logs/daily.csv`](leetcode/logs/daily.csv) | One row a day: solved counts, active days and rank |
| [`leetcode/logs/problems.csv`](leetcode/logs/problems.csv) | Logged problems with date, difficulty and topics |
| [`leetcode/logs/heatmap.json`](leetcode/logs/heatmap.json) | Submissions per day |
| [`leetcode/reports/`](leetcode/reports) | Weekly progress and a report for each week |
| [`tracker/`](tracker) | The Python code |
| [`tests/`](tests) | Tests, run whenever the code changes |

## Use it for your own profile

1. Fork this repo, then open the **Actions** tab and enable workflows.
2. Change `LEETCODE_USERNAME` in [`leetcode-tracker.yml`](.github/workflows/leetcode-tracker.yml), and the names and links at the top of this README.
3. Delete everything inside the `leetcode` folder, so you start with your own data.
4. In **Actions**, choose **LeetCode Tracker**, then **Run workflow**.

To run it on your computer with Python 3.9 or later:

```bash
LEETCODE_USERNAME=your-username python3 -m tracker
```

```bash
python3 -m unittest discover -s tests
```
