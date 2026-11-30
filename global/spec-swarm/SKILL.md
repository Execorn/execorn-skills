---
name: spec-swarm
description: >-
  Deploys a multi-agent research and engineering swarm to author a SOTA Architecture
  Research Report and 7-section Master Product Specification (/product-spec), combining
  /sota-phase-pipeline (math/CS literature & adversarial gates), /software-engineering
  (architecture & system design), and /ui-ux-pro-max (UI/UX). Activate when launching
  a team or swarm to research and write a full product or phase spec.
---

# SOTA Research & Master Product Specification Swarm (`spec-swarm`)

Orchestrate a direct swarm of native subagents (`invoke_subagent` with `research` and `self`) to produce two publication-grade artifacts in `<appDataDir>/brain/<conversation-id>/`:
1. **`<PROJECT_OR_PHASE>_ARCH_AND_TECH_RESEARCH.md`** — Deep SOTA Architecture, Math/CS Literature & Performance Research Report.
2. **`<PROJECT_OR_PHASE>_PRODUCT_SPEC.md`** — Exhaustive 7-Section Master Product Specification following `/product-spec`.

> **Planning Boundary Invariant**: All waves operate in strict read-only planning mode with respect to the production repository. No tracked repository files may be modified, created, or deleted (`git status --porcelain` must remain empty). Scratch verification tests (`-fsyntax-only`, SQLite `:memory:`, schema checks) must run in `/tmp` or `<appDataDir>/brain/<conversation-id>/scratch/`.

```mermaid
flowchart LR
    W0["Wave 0: Architecture & Stack Discovery\n(/software-engineering + /ui-ux-pro-max)"]
    W1["Wave 1: SOTA Math/CS & Perf Research Swarm\n(/sota-phase-pipeline Gate 1 + Literature)"]
    W2["Wave 2: Master Spec & Report Synthesis\n(/product-spec 7-Section Blueprint)"]
    W3["Wave 3: Adversarial Audit & Empirical Proof\n(Syntax/DDL/Math Challengers + Remediation)"]
    W4["Wave 4: Victory Gate & Kickoff Prompt\n(Clean Git Tree + Zero Placeholders)"]

    W0 --> W1 --> W2 --> W3 --> W4
```

---

## Skill Integration Matrix (Mandatory Reading for Swarm Agents)

Every subagent prompt must explicitly instruct the subagent to read and apply the relevant skill files:

| Domain | Skill Path | What Subagents Must Extract & Apply |
| :--- | :--- | :--- |
| **Product Spec & AJTBD** | `~/.gemini/config/skills/product-spec/SKILL.md` | **Deep + Detailed** mode: 1. Problems -> 2. Goals (`Source -> Goal -> Signal` + Guardrails) -> 3. Use Cases (strict Ivan Zamesin AJTBD grammar) -> 4. Timeline & Milestones (`M1..Mn` DAG) -> 5. Detailed Technical Proposal -> 6. Dilemmas & Decisions (question heading + 1st-person *"instead of..."* prose + verification plan) -> 7. Validation Debt Counter & Audit Checklist. |
| **SOTA Math/CS & Gate Loop** | `~/.gemini/config/skills/software-engineering/subskills/sota-phase-pipeline/SKILL.md` *(or `.agents/skills/sota-phase-pipeline/SKILL.md`)* | Gate 1 academic/industry literature mining (`arxiv`, `scholar`, `crossref`, `paper-search` MCPs + `search_web`), formal complexity/memory/latency bounds, and Gates 3–5 adversarial audit -> remediation -> victory verification loop. |
| **Architecture & Stack** | `~/.gemini/config/skills/software-engineering/SKILL.md` | Read `subskills/codebase-design/SKILL.md` (Ousterhout deep modules, *Design It Twice*), `subskills/system-design/SKILL.md` (capacity, caching, queues, backpressure, resilience), `subskills/domain-modeling/SKILL.md` (invariants & ADRs), and `subskills/think/SKILL.md` (attack-angle stress testing). |
| **UI/UX & Design Systems** *(when UI is in scope)* | `~/.gemini/config/skills/ui-ux-pro-max/SKILL.md` | Run `python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<query>" --design-system` (and `--domain ux/style/color/typography`, `--stack`), plus read `subskills/design-system/SKILL.md` and `subskills/diagram-design/SKILL.md` for 3-layer tokens, WCAG contrast, interaction timing (`<= 16.6ms` / `6.94ms`), and layout specs. |

---

## Wave 0 — Codebase Architecture & Stack Discovery (`2–3 Parallel Explorers`)

Before proposing any architecture or technology stack, launch 2–3 parallel `research` subagents to map the ground truth:

1. **`Explorer-Codebase-Anatomy` (`/software-engineering` -> `codebase-design`, `domain-modeling`)**:
   - Inspect build files (`meson.build`, `CMakeLists.txt`, `Cargo.toml`, `pyproject.toml`, `package.json`), module boundaries, public headers/interfaces, threading/IPC models, and `.agents/rules/*.md` invariants.
   - Produce a factual inventory of existing components, reusable libraries, ABI/wire constraints, and technical debt.
2. **`Explorer-Systems-And-Perf-Baseline` (`/software-engineering` -> `system-design`)**:
   - Measure or extract current binary/runtime telemetry baselines (RSS/VRAM footprint, `DT_NEEDED` dynamic libraries, frame/request latency budgets, hardware target constraints).
3. **`Explorer-UI-And-Workflow-Baseline` (`/ui-ux-pro-max`, if task involves UI/UX)**:
   - Inspect existing UI toolkit/widget hierarchy, layout persistence, rendering viewport pipeline, and run `ui-ux-pro-max/scripts/search.py --design-system` to establish the visual and interaction baseline.

**Wave 0 Completion Criterion**: Every existing module, build target, invariant file, and baseline performance metric is documented with exact file paths before Wave 1 begins.

---

## Wave 1 — Deep SOTA Literature, Math/CS & Stack Research Swarm (`2–4 Parallel Researchers`)

Launch 2–4 parallel subagents (`self` or `research` with MCP/web access) partitioned by technical pillar:

1. **Academic & Industry Literature Mining (`/sota-phase-pipeline` Gate 1)**:
   - Query `arxiv`, `scholar`, `crossref`, `paper-search`, RFC specs, and `search_web` for state-of-the-art algorithms, data structures, cryptographic primitives, GPU/SIMD kernels, and protocol specifications relevant to each pillar.
2. **Design It Twice Stack & Algorithm Evaluation (`/software-engineering` -> `codebase-design`)**:
   - For every major subsystem (e.g., storage/indexing engine, IPC/network transport, synchronization primitive, parser/compiler, UI virtualization), evaluate at least **3 competing approaches** across latency, throughput, memory overhead, security, and failure recovery.
3. **Mathematical & Hardware Telemetry Formulation**:
   - Derive explicit mathematical equations (e.g., spatial virtualization bounds, easing/physics solvers, rate-limiting token buckets, hash/Merkle constructions, memory pool sizing) and strict hardware budgets (RAM MB, VRAM MB, P99 latency $\mu\text{s}$/ms, throughput GB/s).

**Wave 1 Completion Criterion**: Each researcher returns a cited technical dossier containing candidate comparisons, formal equations, protocol/schema designs, and empirical budgets.

---

## Wave 2 — Authoring the Research Report & Master Product Spec (`2 Parallel Authors`)

Dispatch 2 parallel `self` worker agents to synthesize Wave 0 and Wave 1 findings into the two master artifacts in `<appDataDir>/brain/<conversation-id>/`:

### Worker A: `Author-Architecture-Research-Report`
Writes **`<PROJECT_OR_PHASE>_ARCH_AND_TECH_RESEARCH.md`** covering:
1. **Executive Summary & Codebase Baseline Anatomy** (verified LOC, build flags, existing module graph, non-negotiable invariants).
2. **Deep-Dive Architectural Blueprints per Subsystem** (state machines, dataflow diagrams, concurrency/memory hierarchy, failure-mode recovery).
3. **Technology & Algorithm Trade-Off Matrices** (comparative tables with quantitative metrics justifying every chosen stack/library/algorithm).
4. **Formal Mathematical Models, Cryptographic/Wire Protocols & GPU/SIMD Pipelines**.
5. **Hardware Performance & Memory Budgets** (exact RSS, VRAM, P99 latency, and I/O ceilings).
6. **Academic & Industry References** (numbered citations to papers, RFCs, kernel docs, and upstream specs).

### Worker B: `Author-Master-Product-Spec`
Writes **`<PROJECT_OR_PHASE>_PRODUCT_SPEC.md`** strictly adhering to `/product-spec` (`~/.gemini/config/skills/product-spec/SKILL.md`):
1. **Section 1: Problems** — Distinct target user/creator/system segments and their concrete unmet pains without this phase.
2. **Section 2: Goals & Success Metrics** — Traceable `Source -> Goal -> Observable Success Signal` tables for Author/Business Goals, Audience Goals, and Guardrail Goals (`GR1..GRn`), distinguishing Target, Proxy, and Guardrail metrics.
3. **Section 3: Use Cases (AJTBD)** — Nested Ivan Zamesin AJTBD flows (`If I am [context], I want to [verb] so that » [concrete outcome]`) with explicit state transitions and measurable acceptance criteria.
4. **Section 4: Timeline & Milestones** — Dependency DAG (`M1..Mn`) with duration estimates, concrete file deliverables, and verifiable exit criteria per milestone.
5. **Section 5: Detailed Technical Proposal & SOTA Architecture**:
   - System architecture diagrams (ASCII/Mermaid).
   - **Complete, compilable code contracts**: exact C23/C++23/Rust/Python/TS headers, struct layouts with explicit padding and `static_assert(sizeof(...) == ...)`, class signatures, IPC/network wire formats, SQLite/DB DDL schemas with indices/triggers, and JSON schemas.
   - **UI/UX Specification** (when UI is in scope): layout tree, interaction state machines, dwell/animation timings, design tokens, and WCAG accessibility gates per `/ui-ux-pro-max`.
6. **Section 6: Key Dilemmas & Trade-offs** — 5–8 genuine architectural forks. Each entry MUST use a **question heading** followed by a **first-person paragraph** weaving the rejected alternative via *"instead of..."* and stating how the choice will be verified in practice (**never** use `Decision:`/`Alternative:` labels, sub-bullets, or fake confidence percentages).
7. **Section 7: Validation Debt & Verification Checklist**:
   - Explicit **Validation Debt Counter** (`Total Unverified Assumptions` and `Critical Assumptions`).
   - Comprehensive automated test & benchmark matrix (`Test Suite | Scope | Command | Pass Threshold`).
   - Repository invariant checklist and copy-pasteable verification runbook.

**Wave 2 Completion Criterion**: Both `.md` files exist on disk, are written in complete English prose/code, and contain zero `TODO`, `FIXME`, `TBD`, `XXX`, or placeholder stubs.

---

## Wave 3 — Adversarial Review, Empirical Schema/Syntax Testing & Remediation (`3–4 Parallel Challengers`)

Immediately after Wave 2 completes, deploy 3–4 parallel adversarial `self` subagents (`/sota-phase-pipeline` Gate 3 + `/software-engineering` `review-code` & `think`) to attack both documents:

1. **`Challenger-Compiler-And-Schemas` (Empirical Syntax & Schema Proof)**:
   - Extract all C/C++/Rust/Python headers, structs, SQLite DDL schemas, and JSON schemas from Section 5 of the Product Spec into `/tmp/spec_verify_*`.
   - Compile headers with `-fsyntax-only -Wall -Wextra -Werror` (`cc -std=gnu2x`, `g++ -std=c++23`, etc.) to prove `static_assert` struct sizes, field alignments, and header self-containment.
   - Execute all SQL DDL statements and triggers in an in-memory SQLite3 harness (`INSERT`, `UPDATE`, `DELETE`, `MATCH`) to prove zero syntax or trigger bugs.
2. **`Challenger-Systems-Resilience-And-Perf` (Edge-Case & Bottleneck Attack)**:
   - Hunt for kernel permission traps (e.g., unprivileged `fanotify` `EPERM`), thread-stack overflows on large structs, integer/buffer overflows, lock contention, network truncation/retry storms (`HTTP 200` vs `206`, `HTTP 429` jitter), and cryptographic pre-image/domain-separation flaws.
3. **`Auditor-Product-Spec-And-Invariants` (Rubric & Forensic Boundary Check)**:
   - Verify 100% adherence to `/product-spec` rules (all 7 sections present, strict AJTBD verb grammar, Section 6 first-person dilemma format with zero banned labels, Validation Debt Counter present).
   - Run `rg -i "\b(TODO|FIXME|TBD|XXX|placeholder|mock stub)\b"` across both deliverables (must return `0` matches).
   - Verify `git status --porcelain` in the workspace is 100% clean.

### Wave 3.1 — Mandatory Remediation & Re-Verification Loop (`/sota-phase-pipeline` Gates 4–5)
- If any Challenger or Auditor reports a defect, dispatch a remediation worker to patch both documents and re-run the failing empirical compiler/SQLite/rubric checks until **100% of checks pass (`VICTORY CONFIRMED`)**.

---

## Wave 4 — Deliverable Registration & Optional Kickoff Prompt

1. Register both `<PROJECT_OR_PHASE>_ARCH_AND_TECH_RESEARCH.md` and `<PROJECT_OR_PHASE>_PRODUCT_SPEC.md` in `<appDataDir>/brain/<conversation-id>/` with `ArtifactMetadata` (`UserFacing: true`, `RequestFeedback: true`).
2. Confirm `git status --porcelain` is clean and delete any temporary files in `/tmp/spec_verify_*`.
3. Present a concise executive summary linking the artifacts and offer to generate the multi-wave disjoint execution kickoff prompt (`<PROJECT_OR_PHASE>_KICKOFF_PROMPT.md`).
