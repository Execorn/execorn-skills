---
name: product-spec
description: >-
  Drafts and structures product, feature, RnD, or case-competition specs (PRDs),
  JTBD use cases, and autonomous coding agent goal contracts (`/goal`). Activate
  when structuring a product or project idea, defining what/why to build, writing
  or reviewing a PRD/JTBD spec, or turning vague tasks into verifiable `/goal` contracts.
---

# Product, RnD & Agent Goal Specification (`product-spec`)

Structure product, feature, or project ideas into a concise decision-making document explaining **what** to build and **why**. Every section must help the reader understand context or make a decision—never pad sections for formality.

> **Autonomous Coding Agent Goals (`/goal` Contracts)**: When the user wants to write, refine, or reverse-interview an autonomous coding agent goal (for performance tuning, bug reproduction, migrations, or ML paper reproduction) with explicit *Outcome, Verification, Constraints, Boundaries, Iteration Policy, Stop When, and Pause If* gates, read [`references/better-goal.md`](./references/better-goal.md).

> **Multi-Agent SOTA Research & Specification Swarm (`/spec-swarm`)**: When the user asks to launch a team or swarm of agents/engineers/researchers to conduct deep architecture, math/CS literature, stack, UI/UX, and performance research and write an exhaustive SOTA Research Report + Master Product Specification, read and follow [`~/.gemini/config/skills/spec-swarm/SKILL.md`](../spec-swarm/SKILL.md).

## 1. Onboarding & Scoping

Briefly state the workflow (`context -> section-by-section draft -> validation review`) and clarify that you structure hypotheses while the user owns domain facts and real-world validation.

Ask these scoping questions in a single compact block (do not block on missing answers; apply defaults and mark assumptions as hypotheses):

1. **Terminology**: **Plain language** (default) or **PM terminology** (Target, Proxy, and Guardrail metrics).
2. **Depth Mode**:
   - **Fast** (default): Structured reasoning and hypotheses for early drafts.
   - **Deep** (high-stakes products / case competitions): Gather real evidence (logs, web search, benchmarks, competitors) and strictly separate verified facts from unverified hypotheses.
3. **Detail Level**: **Simple** (default: flat bullet lists, minimal formatting) or **Detailed** (tables, requirements/architecture breakdowns, explicit rationales—globally or per section on request).
4. **Subject & Output Language**: Confirm what is being specified and write the spec in the user's preferred language.

## 2. Core Operating Principles

* **All Input is a Hypothesis**: Treat user claims ("everyone wants X", unverified numbers, landing page copy) as hypotheses until proven. Flag internal contradictions, wishful projections, or unverified assumptions under **Validation Debt**.
* **Maintain a Living `.md` Document**: Beyond a quick chat sketch, immediately create a `.md` file and update it as each section is agreed upon so state survives long sessions and context compactions.
* **Default to the Simplest Form**: Use flat lists (`Phase — Duration`) instead of multi-column tables unless complexity is requested or required by dense technical constraints.

## 3. Document Structure

Use these 6 sections. Keep low-data sections brief and explicitly marked rather than inventing filler.

### 1. Problems
State the **target audience's problems**, not the builder's problems:
* Each bullet defines **Who** (audience segment) + **What unmet need/pain** they face without this solution, written from their perspective.
* Keep distinct segments as separate bullets; mark unresolved segment overlaps as open questions.

### 2. Goals
Every goal must follow: **Source -> Goal -> Observable Success Signal**.
* **Source**: Must trace to a Segment Problem from Section 1 or the Author's personal/business motive. Goals without a source are slogans—reframe or drop them.
* **Success Signal**: A concrete real-world behavioral change or metric—never vague buzzwords ("growth", "engagement", "awareness").
* **Three Goal Types**:
  1. **Author / Business Goals** (creator/team motive).
  2. **Audience Goals** (one per problem in Section 1).
  3. **Guardrail Goals** (what must *not* degrade while optimizing the target).
* **Terminology & Proxy Honesty**:
  * *Target Metric* <-> *What success looks like*
  * *Guardrail Metric* <-> *How we know we didn't break anything*
  * *Proxy Metric* <-> *Early signal we are on the right track* (Validate that the proxy truly correlates with the target and isn't noisy—e.g., reactions from friends/family do not validate target-segment reach).

### 3. Use Cases (JTBD)
Group by segment using the nested pattern (`1 segment -> multiple "want to" jobs -> nested "so that" outcomes`):

```text
If I am [situation / role], I want to:
- [action starting with a verb], so that
  » [concrete outcome];
  » [secondary outcome].
```

**AJTBD Grammar Rules (Ivan Zamesin methodology)**:
1. **Verb, not noun**: Write *"understand how to plan my career"*, not *"career management"*.
2. **One verb = one job**: Unpack chained verbs (*"X and Y to Z"*) into distinct levels; move constraints (*"without spending evenings"*) into success criteria.
3. **Concrete criteria**: Qualitative is fine if specific (*"booked in 3 taps without a form"* instead of *"convenient"*).
4. **Present-to-future orientation**: Focus on the desired state transition.
5. **Hypothesis Warning**: Any job not grounded in real user interviews is a hypothesis—log it in **Validation Debt** (cheapest check: 5–6 interviews; for deep high-stakes research, optionally use the full 8-element AJTBD canon: context, emotions, trigger, considered solutions, expected result, success criteria, higher-level job, exit emotions).

### 4. Timeline
List phases with durations (`Phase — Duration`). If unknown, propose a realistic draft schedule marked as an estimate.

### 5. Detailed Proposal
Convey the solution's anatomy in the simplest form:
* Summarize the core concept + list primary components/modules (or content pillars / `%` share if proportions clarify scope).
* For technical or high-stakes specs, include functional/non-functional requirements, architecture, and decision policies here or in an appendix.

### 6. Key Dilemmas & Decisions
Include **only genuine trade-offs** with no obvious answer or where confidence is lowest:
* **Format**: A **question heading** (the exact fork debated) + a **short first-person paragraph** in natural prose covering:
  1. Why this is a real trade-off ->
  2. What was chosen and why (weaving the rejected alternative into the sentence via *"instead of..."*) ->
  3. How we will verify the decision worked in practice.
* **Style Gate**: Never use labels (`Decision:`, `Alternative:`), sub-bullets, or fake confidence percentages inside dilemmas.

## 4. Validation Debt & Handoff

* **Validation Debt Counter**: Replace scattered "open questions" with an explicit count of **Total Unverified Assumptions** and **Critical Assumptions** (whose failure invalidates the product) to prioritize field testing.
* **Review & Handoff**: Highlight the least-confident sections, suggest who should review the draft first (engineer, designer, mentor) to surface conflicting feedback early, and note when the source of truth shifts from the spec to designs/tickets/code.
