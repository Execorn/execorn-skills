# Writing Great Skills — Predictability & Information Hierarchy

A skill exists to wrangle determinism out of a stochastic system. **Predictability** — the agent taking the same *process* every run, not producing the same literal tokens — is the root virtue; every lever below serves it.

**Bold terms** are defined in [`GLOSSARY.md`](GLOSSARY.md); look them up there for the full domain definitions.

## 1. Invocation & Routing Economics

Two choices, trading different costs:

- **Top-Level Model-Invoked Skill (`~/.gemini/config/skills/<name>/SKILL.md`)**: Keeps a YAML `description` scanned into the system prompt on every turn. It contributes to permanent **context load**. In Antigravity, reserve top-level model-invoked slots for cross-cutting standalone skills or **Two-Tier Domain Routers** (`<= 12–15` total top-level folders).
- **Second-Tier Sub-Skill (`~/.gemini/config/skills/<domain>/subskills/<subskill>/SKILL.md`)**: Invisible to the top-level system prompt scanner (zero permanent **context load**), reached via a **context pointer** in its parent **router skill** (`<domain>/SKILL.md`) or injected deterministically via a `PreInvocation` lifecycle hook.

## 2. Writing the Description

A model-invoked **description** does two jobs — state what the skill is, and list the **branches** that should trigger it. Every word increases **context load**, so a description earns even harder pruning than the body:

- **Front-load the skill's leading word** — the description is where it does its invocation work.
- **One trigger per branch.** Synonyms that rename a single branch are **duplication** — *"build features using TDD … asks for test-first development"* is one branch written twice. Collapse them; keep only genuinely distinct branches.
- **Cut identity that's already in the body.** Keep the description to triggers, plus any *"when another skill needs…"* reach clause (target `40–90` tokens in English).

## 3. Information Hierarchy

A skill is built from two content types — **steps** and **reference** — that mix freely: a skill can be all steps, all reference, or both. The core decision is which to use and where each sits on the **information hierarchy**, a ladder ranked by how immediately the agent needs the material:

1. **In-skill step** — an ordered action in `SKILL.md`, the primary tier: what the agent does, in order. Each step ends on a **completion criterion**, the condition that tells the agent the work is done. Make it *checkable* (can the agent tell done from not-done?) and, where it matters, *exhaustive* (*"every modified model accounted for"*, not *"produce a change list"*) — a vague criterion invites **premature completion**.
2. **In-skill reference** — a definition, rule, or fact in `SKILL.md`, consulted on demand. Often a legitimately flat peer-set (every rule of a review on one rung) — a fine arrangement, not a smell.
3. **External / Disclosed reference** — reference pushed out of `SKILL.md` into `references/*.md`, reached by a **context pointer**, loaded only when the pointer fires.

A demanding completion criterion drives thorough **legwork** — the digging the agent does within the work — whether the skill has steps or not, since *"every rule applied"* binds flat reference just as *"every step done"* binds a sequence.

Push too little down and the top bloats; push too much and you hide material the agent actually needs. That tension is the whole decision.

**Progressive disclosure** is the move down the ladder — out of `SKILL.md` into a linked file in `references/` — so the top stays legible. Some skills are used in more than one way, and each distinct way is a **branch** — different runs taking different paths through the skill. Branching is the cleanest disclosure test: inline what every branch needs, and push behind a pointer what only some branches reach. A **context pointer**'s *wording*, not its target, decides when and how reliably the agent reaches the material.

Where the ladder decides *how far down* a piece sits, **co-location** decides *what sits beside it* once there: keep a concept's definition, rules, and caveats under one heading rather than scattered, so reading one part brings its neighbours with it.

## 4. When to Split

**Granularity** is how finely you divide skills, and each cut spends one of the two loads, so split only when the cut earns it. Two cuts:

- **By invocation** — split off a distinct skill or sub-skill when you have a distinct **leading word** that should trigger it on its own, or another skill must reach it.
- **By sequence** — split a run of **steps** when the steps still ahead (a step's **post-completion steps**) tempt the agent to rush the one in front of it (**premature completion**). Keeping them out of view (or across a subagent dispatch boundary) encourages the agent to do more **legwork** on the current task.

## 5. Pruning

Keep each meaning in a **single source of truth**: one authoritative place, so changing the behaviour is a one-place edit.

Check every line for **relevance**: does it still bear on what the skill does?

Then hunt **no-ops** sentence by sentence, not just line by line: run the no-op test on each sentence in isolation, and when one fails, delete the whole sentence rather than trim words from it. Be aggressive — most prose that fails should go, not be rewritten.

## 6. Leading Words

A **leading word** is a compact concept already living in the model's pretraining that the agent thinks with while running the skill (e.g. *lesson*, *fog of war*, *tracer bullets*). Repeated throughout the text, it accumulates a distributed definition and anchors a whole region of behaviour in the fewest tokens, by recruiting priors the model already holds.

It serves predictability twice. In the body it anchors *execution*: the agent reaches for the same behaviour every time the word appears. In the description it anchors *invocation*: when the same word lives in your prompts, docs, and code, the agent links that shared language to the skill and fires it more reliably.

Examples of collapsing verbose phrases into a single leading word:
- *"fast, deterministic, low-overhead"* -> *tight* (a *tight* loop).
- *"a loop you believe in"* -> *red* — converts a fuzzy gate into a binary observable state (the loop goes *red* on the bug, or it doesn't).

## 7. Failure Modes

Use these to diagnose issues with a skill:

- **Premature completion** — ending a step before it's genuinely done, attention slipping to *being done*. Defence, in order: sharpen the completion criterion first (cheap, local); only if it is irreducibly fuzzy *and* you observe the rush, hide the post-completion steps by splitting across a subagent or hook boundary.
- **Duplication** — the same meaning in more than one place. Costs maintenance and tokens, and inflates a meaning's prominence on the ladder past its real rank.
- **Sediment** — stale layers that settle because adding feels safe and removing feels risky. The default fate of any skill without a pruning discipline.
- **Sprawl** — a skill simply too long, even when every line is live and unique. Hurts readability and maintainability and wastes tokens. The cure is the ladder: disclose **reference** behind pointers, and split by **branch** or sequence so each path carries only what it needs.
- **No-op** — a line the model already obeys by default, so you pay load to say nothing. The test: does it change behaviour versus the default? A weak leading word (*be thorough* when the agent is already thorough-ish) is a no-op; the fix is a stronger word (*relentless*), not a different technique.
