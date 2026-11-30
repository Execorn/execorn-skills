---
name: software-engineering
description: >-
  Core software, systems, and ML engineering workflows: system design (highload/distributed),
  deep codebase design & refactoring, bug diagnosis, TDD, domain modeling (ADRs),
  code review, pre-coding think, Karpathy ML guidelines, Jupyter notebooks, GitHub
  research, and AST/semantic knowledge graphs (graphify).
---

# Software, Systems & ML Engineering Router (`software-engineering`)

Read the specific sub-skill matching your current engineering task before proceeding (paths relative to `~/.gemini/config/skills/software-engineering/`):

<!-- SUBSKILLS_START -->
| Sub-Skill | Path | When to Activate |
| :--- | :--- | :--- |
| **`codebase-design`** | [`subskills/codebase-design/SKILL.md`](./subskills/codebase-design/SKILL.md) | Design deep modules and clean seams based on Ousterhout's philosophy. Maximizes interface leverage, hides implementation complexity, and ensures testability. |
| **`diagnosing-bugs`** | [`subskills/diagnosing-bugs/SKILL.md`](./subskills/diagnosing-bugs/SKILL.md) | Systematic 6-phase diagnosis loop for complex bugs, race conditions, and performance regressions. Emphasizes tight feedback loops, minimal repros, and hypothesis ranking. |
| **`domain-modeling`** | [`subskills/domain-modeling/SKILL.md`](./subskills/domain-modeling/SKILL.md) | Build and sharpen domain models, ubiquitous language, and architectural decision records. Challenges contradictory terms, enforces invariants, and records ADRs. |
| **`github-deep-research`** | [`subskills/github-deep-research/SKILL.md`](./subskills/github-deep-research/SKILL.md) | Conduct multi-round deep research on any GitHub repository or open-source project. Combines GitHub API inspection, web search, commit/issue/PR history, and architectural analysis to produce cited markdown reports with timelines and Mermaid diagrams. |
| **`graphify`** | [`subskills/graphify/SKILL.md`](./subskills/graphify/SKILL.md) | Build or query a persistent AST and semantic knowledge graph (`graphify-out/`) over code, docs, papers, and diagrams with community detection, god nodes, and path/explain queries via the `graphify` CLI and lazy `graphify` MCP server. |
| **`improve-codebase-architecture`** | [`subskills/improve-codebase-architecture/SKILL.md`](./subskills/improve-codebase-architecture/SKILL.md) | Scans a codebase for module-deepening opportunities (turning shallow wrappers into deep modules with clean seams), generates a visual HTML architecture report, and guides systematic refactoring. |
| **`jupyter-notebook`** | [`subskills/jupyter-notebook/SKILL.md`](./subskills/jupyter-notebook/SKILL.md) | Creates, scaffolds, edits, and executes reproducible Jupyter notebooks (`.ipynb`) using `uv` and Python 3.12+. Activate when creating ML experiments, exploratory data analysis notebooks, or step-by-step technical tutorials. |
| **`karpathy-guidelines`** | [`subskills/karpathy-guidelines/SKILL.md`](./subskills/karpathy-guidelines/SKILL.md) | Andrej Karpathy's behavioral guidelines for LLM coding and ML engineering: think before coding, simplicity first, surgical diffs, goal-driven verification, and ML training sanity checks. |
| **`review-code`** | [`subskills/review-code/SKILL.md`](./subskills/review-code/SKILL.md) | Google Engineering Practices code review rubric. Use when reviewing code changes, PRs, diffs, or commits across design, functionality, complexity, concurrency, tests, naming, comments, and security. |
| **`sota-phase-pipeline`** | [`subskills/sota-phase-pipeline/SKILL.md`](./subskills/sota-phase-pipeline/SKILL.md) | Enforces a strict 6-Gate Autonomous SOTA Multi-Agent Engineering Pipeline (1: Pre-Task SOTA Literature/Web Research Swarm -> 2: Production Implementation -> 3: Deep Adversarial Code Audit Swarm -> 4: Post-Audit Thorough Remediation -> 5: Victory Audit & Telemetry Confirmation -> 6: Next Phase Loop). Activate when executing multi-phase roadmaps, heavy math/CS tasks, or SOTA systems engineering. |
| **`system-design`** | [`subskills/system-design/SKILL.md`](./subskills/system-design/SKILL.md) | Architect scalable distributed systems, load balancing, caching tiers, database sharding, and capacity estimation. Use when designing high-throughput services or evaluating microservice tradeoffs. |
| **`tdd`** | [`subskills/tdd/SKILL.md`](./subskills/tdd/SKILL.md) | Test-driven development (TDD): red-green-refactor cycles, tracer bullets, and behavioral verification through public interfaces. |
| **`think`** | [`subskills/think/SKILL.md`](./subskills/think/SKILL.md) | Turns rough ideas into decision-complete plans, value judgments (Kill/Keep/Pivot), or multi-item issue triages before writing code. Activate when asked to evaluate whether a feature is worth building, compare architectural approaches, or triage a batch of requests. |
<!-- SUBSKILLS_END -->
