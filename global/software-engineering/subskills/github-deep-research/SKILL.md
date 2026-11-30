---
name: github-deep-research
description: >-
  Conduct multi-round deep research on any GitHub repository or open-source
  project. Combines GitHub API inspection, web search, commit/issue/PR history,
  and architectural analysis to produce cited markdown reports with timelines
  and Mermaid diagrams.
---

# GitHub Deep Research (`github-deep-research`)

Multi-round research combining the bundled GitHub API script, `search_web`, `gh` CLI (if available), and `read_file` / `ctx_index` to produce structured, evidence-backed markdown reports.

## Research Workflow

Run rounds broad-to-narrow:
1. **Round 1 — GitHub API Baseline**: Inspect repo metadata, README, tree, languages, releases, and activity.
2. **Round 2 — Discovery (3–5 `search_web` queries)**: Broad overview (`"{topic} overview"`, official docs, key competitors).
3. **Round 3 — Deep Investigation (5–10 `search_web` queries)**: Architecture (`"{topic} architecture"`), tradeoffs (`"{topic} vs alternatives"`), timelines, and community sentiment (`Reddit`, `HN`, technical blogs).
4. **Round 4 — Deep Dive**: Commit history, issues/PRs for evolution (`"{topic} issues"`, `"{topic} roadmap"`), contributor activity, and confidence verification.

### Source Prioritization
1. Official repository, releases, and documentation (highest weight)
2. Engineering blogs & postmortems
3. Reputable technical press
4. Community discussions (GitHub Discussions, Reddit, Hacker News)
5. Social posts (lowest weight, sentiment only)

---

## Round 1: GitHub API Script

Execute [`scripts/github_api.py`](./scripts/github_api.py) directly via `run_command` without reading the script source into context first:

```bash
uv run python3 ~/.gemini/config/skills/software-engineering/subskills/github-deep-research/scripts/github_api.py <owner> <repo> summary
uv run python3 ~/.gemini/config/skills/software-engineering/subskills/github-deep-research/scripts/github_api.py <owner> <repo> readme
uv run python3 ~/.gemini/config/skills/software-engineering/subskills/github-deep-research/scripts/github_api.py <owner> <repo> tree
```

**Available subcommands**: `summary`, `info`, `readme`, `tree`, `languages`, `contributors`, `commits`, `issues`, `prs`, `releases`.

- `issues` excludes pull requests and paginates automatically; use `prs` separately for pull requests.
- `tree` truncates very large trees; inspect subdirectories individually (or clone `--depth 1` into `/tmp` or use `ctx_execute`/`ctx_index` for massive source trees).
- Set `GITHUB_TOKEN` (or stay signed in via `gh auth login`) if you hit GitHub's 60 req/hr unauthenticated rate limit.

---

## Report Structure & Output

Follow [`assets/report_template.md`](./assets/report_template.md) (read only when drafting the final report):

1. **Metadata Block** — Date, confidence level, subject
2. **Executive Summary** — Concise overview with key metrics
3. **Chronological Timeline** — Phased breakdown with commit/release dates
4. **Key Analysis** — Architecture, design choices, and deep dives
5. **Metrics & Comparisons** — Feature matrices and growth tables
6. **Strengths & Weaknesses** — Balanced technical assessment
7. **Sources & Confidence Assessment** — Categorized links and evidence tiers
8. **Methodology** — Research rounds executed

Save persistent reports as artifacts (`<ArtifactDir>/research_<topic>_<YYYYMMDD>.md` with `ArtifactMetadata`) or inside the active workspace if requested, matching the user's language. Use valid Antigravity Mermaid blocks (`flowchart TD`, `sequenceDiagram`, `classDiagram`, `stateDiagram-v2`, `erDiagram`, `xychart-beta` — avoid unsupported `gantt` or `pie` blocks in Antigravity artifacts).

### Confidence Scoring & Citation Rules

| Confidence | Criteria |
| :--- | :--- |
| **High (90%+)** | Official docs, verified GitHub API/commit data, multiple corroborating sources |
| **Medium (70–89%)** | Single reliable technical source or recent article |
| **Low (50–69%)** | Forum/social claims, unverified statements, potentially stale info |

- **Triangulate claims** across 2+ independent sources and verify release/milestone dates directly from commits, tags, or PRs.
- **Label speculation vs. verified fact** explicitly; never hide conflicting data.
- **Cite inline** immediately after external claims using `[Title](URL)` markdown links extracted directly from verified tool outputs (`search_web` URLs or GitHub API output).
