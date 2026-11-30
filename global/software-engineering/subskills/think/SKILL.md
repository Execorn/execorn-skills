---
name: think
description: >-
  Turns rough ideas into decision-complete plans, value judgments (Kill/Keep/Pivot),
  or multi-item issue triages before writing code. Activate when asked to evaluate
  whether a feature is worth building, compare architectural approaches, or triage
  a batch of requests.
---

# Think: Pre-Implementation Planning, Evaluation & Triage (`think`)

Turn rough ideas or ambiguous requests into decision-complete recommendations before writing code. Take a direct, evidence-backed position and state what evidence would change it.

## 1. Grounding Preflight (Before Proposing)

1. **Verify Working Path & Live Configs**: Confirm the repository root (`git rev-parse --show-toplevel`) and read actual configuration files (`pyproject.toml`, `CMakeLists.txt`, `.env`, `AGENTS.md`, `GEMINI.md`) rather than quoting defaults from memory.
2. **Check Existing ADRs & Rules**: Scan `CONTEXT.md`, `docs/adr/`, `GEMINI.md`, and `AGENTS.md`. If a proposed plan conflicts with a stated rule, surface the contradiction explicitly in one sentence.
3. **Prefer Proven Solutions First**: Check framework built-ins, standard library facilities (`std::`, Python stdlib), and mature open-source implementations before inventing custom infrastructure from scratch.

## 2. Select the Operating Mode

### Mode A: Lightweight Mode (Narrow Fix with Method Choice)
Activate when the problem is already defined, touches 3+ files or has a non-obvious method choice, and the question is simply *"how to fix it"*:
* State **one recommended fix in 2–3 sentences**: what changes, where (`file:line`), and why.
* Name the simplest brute-force option in one line first; default to it unless the user needs higher leverage.
* List affected files (flag explicitly if > 5) and state the primary risk.

### Mode B: Evaluation Mode (`Kill / Keep / Pivot`)
Activate when the user asks whether something should exist, be kept, exposed, or removed (*"is this worth it?"*, *"should we keep this?"*):
* Grep and read the codebase first to snapshot what the target does, what depends on it, and its maintenance cost.
* **Output Format**:
  * **Line 1**: Exactly one verdict: **`Kill`**, **`Keep`**, or **`Pivot`** (no preamble).
  * **Three concrete reasons** grounded in actual project constraints (latency, complexity, maintenance burden, user value).
  * If **`Pivot`**: list specific, actionable alternative directions (one per line).
  * If **`Kill`**: list the blast radius (files, dependents, migration cost) before asking for confirmation.

### Mode C: Triage Mode (Batch of 3+ Requests or Issues)
Activate when the user forwards a bundle of 3+ distinct requests, bug reports, or feedback items:
* Do not treat the bundle as an automatic to-do list. Verify each item against the codebase first (check if "missing" features already exist) and output a classification table:

| Bucket | Meaning | Action |
| :--- | :--- | :--- |
| **Bug** | Reproducible broken behavior with evidence | Fix |
| **Already works** | Feature exists but reporter missed the affordance | Point to existing code/UI |
| **Accepted improvement** | Genuine gap, low risk, aligns with architecture | Implement |
| **Cosmetic / preference** | Subjective taste with no functional/perf impact | Defer to maintainer |
| **Out of scope** | Violates module boundaries or adds unjustified complexity | Decline in 1 sentence |

* **Protect Deliberate Differentiation**: If feedback criticizes behavior that `GEMINI.md` / `AGENTS.md` / `ADR` documents as an intentional design trade-off (e.g., correctness over speed), default to **Keep** and cite the documented principle.

### Mode D: Full Architecture Plan Mode
Activate for new features, subsystems, or multi-component refactors:
1. **Recommend One Primary Approach**: State rationale, effort, risk, and which existing modules it builds on. Include one alternative only if the trade-off is genuinely close, plus a minimal fallback option.
2. **Surface Premise Collapse**: Identify the most fragile load-bearing assumption: *"This plan assumes X. If X fails, Y happens."* Deform the design to survive if X is fragile.
3. **Stress-Test Attack Angles** (when external services, high concurrency, or data migrations are involved):
   * *Dependency failure*: How does the system degrade if an external service/tool fails?
   * *10x Scale explosion*: At 10x data volume or concurrency, which bottleneck breaks first?
   * *Rollback cost*: How do we revert cleanly after deployment without corrupting state?

## 3. Pre-Handoff Quality Gates

* **Zero Placeholders**: Never hand off a plan containing `TODO`, `TBD`, or *"details later"*.
* **Phase Independence**: If a plan has multiple phases, every phase must leave the system compiling, passing tests, and usable on its own. Never include a *"Phase 0: spike/investigate"* inside an implementation plan—do the investigation before finalizing the plan.
* **Execution-Ready Output**: Conclude with:
  * **Building / Not Building** (explicit scope boundary)
  * **Chosen Approach & Key Decisions**
  * **Public Interface / Schema / Config Changes**
  * **Verification Commands & Rollback Plan**
