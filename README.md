# My LeetCode Tracker

My LeetCode progress, updated every day by GitHub Actions. I solve algorithm problems in Java, and data problems in MySQL and Pandas.

[LeetCode profile](https://leetcode.com/u/sujitharao93/) · [Problem log](leetcode/problems.md) · [Weekly progress](leetcode/reports/README.md) · [![Daily update status](https://github.com/sujitha-rao/My-Leetcode-Tracker/actions/workflows/leetcode-tracker.yml/badge.svg)](https://github.com/sujitha-rao/My-Leetcode-Tracker/actions/workflows/leetcode-tracker.yml)

<!-- stats:start -->
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/solved-dark.svg"><img src="leetcode/charts/solved-light.svg" width="410" alt="121 problems solved: 66 easy, 42 medium, 13 hard"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/progress-dark.svg"><img src="leetcode/charts/progress-light.svg" width="410" alt="Line chart of problems solved over time"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/activity-dark.svg"><img src="leetcode/charts/activity-light.svg" width="410" alt="Calendar of active days in the last 12 months"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="leetcode/charts/topics-dark.svg"><img src="leetcode/charts/topics-light.svg" width="410" alt="Top topics: Array 44, Database 28, String 20, Hash Table 16, Sorting 10, Stack 9"></picture>

| Stat | Now |
|---|---|
| **Languages** | Java 78 · MySQL 28 · Pandas 15 |
| **Current streak** | 4 days |
| **Longest streak** | 13 days |
| **Active in the last 30 days** | 9 days |
| **LeetCode rank** | 1,485,041 |
| **Badges** | 50 Days Badge 2026 · Data Navigator Badge · Introduction to Pandas |

## Recently solved

| Solved | Problem | Difficulty | Topics |
|---|---|---|---|
| Dec&nbsp;30,&nbsp;2026 | [Maximum Path Quality of a Graph](https://leetcode.com/problems/maximum-path-quality-of-a-graph/) | Hard | Array, Backtracking, Graph Theory |
| Dec&nbsp;30,&nbsp;2026 | [Find if Path Exists in Graph](https://leetcode.com/problems/find-if-path-exists-in-graph/) | Easy | Depth-First Search, Breadth-First Search, Union-Find, Graph Theory |
| Dec&nbsp;30,&nbsp;2026 | [All Paths From Source to Target](https://leetcode.com/problems/all-paths-from-source-to-target/) | Medium | Backtracking, Depth-First Search, Breadth-First Search, Graph Theory, Directed Acyclic Graph |
| Dec&nbsp;30,&nbsp;2026 | [Add Edges to Make Degrees of All Nodes Even](https://leetcode.com/problems/add-edges-to-make-degrees-of-all-nodes-even/) | Hard | Hash Table, Graph Theory |
| Dec&nbsp;29,&nbsp;2026 | [Product Sales Analysis III](https://leetcode.com/problems/product-sales-analysis-iii/) | Medium | Database |
| Dec&nbsp;29,&nbsp;2026 | [Investments in 2016](https://leetcode.com/problems/investments-in-2016/) | Medium | Database |
| Dec&nbsp;29,&nbsp;2026 | [Human Traffic of Stadium](https://leetcode.com/problems/human-traffic-of-stadium/) | Hard | Database |
| Dec&nbsp;29,&nbsp;2026 | [Department Highest Salary](https://leetcode.com/problems/department-highest-salary/) | Medium | Database |

[See the full problem log](leetcode/problems.md)

<sub>Last updated December 31, 2026</sub>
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
