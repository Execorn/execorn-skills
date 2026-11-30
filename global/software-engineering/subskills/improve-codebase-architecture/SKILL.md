---
name: improve-codebase-architecture
description: >-
  Scans a codebase for module-deepening opportunities (turning shallow wrappers
  into deep modules with clean seams), generates a visual HTML architecture
  report, and guides systematic refactoring.
---

# Improve Codebase Architecture (`improve-codebase-architecture`)

Surface architectural friction and propose **deepening opportunities**—refactors that replace shallow, pass-through modules with deep modules behind clean testable seams.

## 1. Prerequisite Vocabulary & Grounding

Before scanning, align on:
* **Architecture Vocabulary** ([`../codebase-design/SKILL.md`](../codebase-design/SKILL.md)): Use the exact terms **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality**. Apply the **deletion test** (would deleting a boundary concentrate complexity rather than merely moving it?).
* **Domain Model & ADRs** ([`../domain-modeling/SKILL.md`](../domain-modeling/SKILL.md)): Read `CONTEXT.md` and `docs/adr/` if present so you use the project's ubiquitous language and do not re-litigate settled ADRs unless current friction justifies reopening one.

## 2. Step-by-Step Workflow

### Step 1: Organic Codebase Exploration
For broad multi-file exploration, either delegate to a `research` subagent (`invoke_subagent` with `TypeName: "research"`) or inspect the target subsystem using `rg` and `fd`. Look for concrete friction points:
* Where does understanding a single concept require jumping across 4+ tiny files/classes/headers?
* Where is an interface nearly as complex as its implementation (**shallow module**)?
* Where were helper functions extracted solely for unit testing while the real integration bugs hide in caller orchestration (poor **locality**)?
* Where do internal implementation details leak across module boundaries?

### Step 2: Generate a Self-Contained Visual HTML Report
Write a standalone HTML report to `/tmp/architecture-review-<timestamp>.html` (following [`references/HTML-REPORT.md`](./references/HTML-REPORT.md)) so the repository stays clean, and provide the clickable `file://` link to the user.

For each candidate refactoring opportunity, include a card with:
* **Files Involved**: Exact file paths / headers / modules.
* **Problem**: Why the current boundary creates cognitive load or brittle tests.
* **Proposed Deepening**: Plain-English description of how modules merge or where the new seam sits.
* **Benefits (Leverage & Locality)**: How interface surface shrinks and how testing improves.
* **Before / After Diagram**: Side-by-side Mermaid or inline SVG diagram illustrating the shallow vs. deepened topology.
* **Strength Badge**: `Strong`, `Worth exploring`, or `Speculative`.

Conclude the report with a **Top Recommendation** naming which candidate to tackle first and why.

### Step 3: Interactive Refinement & Domain Sync
Once the user selects a candidate:
1. Walk the design decisions with the user (constraints, callers, deepened interface shape, surviving tests).
2. Keep `CONTEXT.md` and `docs/adr/` synchronized ([`../domain-modeling/SKILL.md`](../domain-modeling/SKILL.md)):
   * Add newly crystallized domain terms to `CONTEXT.md`.
   * If a candidate is rejected for a load-bearing architectural reason, offer to record a concise ADR in `docs/adr/`.
   * If multiple interface designs compete, use the **Design It Twice** pattern from [`../codebase-design/references/DESIGN-IT-TWICE.md`](../codebase-design/references/DESIGN-IT-TWICE.md).
