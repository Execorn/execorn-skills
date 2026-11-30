# Glossary — Building Great Skills

The domain model for what makes a skill great. A skill exists to wrangle determinism out of a stochastic system; every term below is a lever on that goal. This is the disclosed reference for [`writing-great-skills.md`](writing-great-skills.md).

**Bold terms** in any definition are themselves defined in this glossary; find them by their heading.

## Language

### Predictability

The degree to which a skill makes the agent behave the same *way* on every run — the same process, not the same output (a brainstorming skill should *predictably* diverge; its tokens vary, its behaviour doesn't). The root virtue every other term serves — cost and maintainability are symptoms of it, not rivals.

_Avoid_: consistency, reliability, robustness, output-determinism

### Model-Invoked

A skill that keeps its **description** field, so the agent can see it and fire it autonomously — and the human can still type its name, so model-invocation always *includes* user reach. Pays a permanent **context load** on every turn in exchange for that discoverability. Reachable by other skills, because the description that makes it agent-discoverable makes it invocable. Pick model-invocation at the top level only when the agent must reach the skill on its own (or via a **router skill**).

_Avoid_: ability, tool, capability

### User-Invoked

A skill with its **description** stripped from the global system prompt (or nested as a sub-skill behind a router) — trading permanent **context load** for explicit or routed invocation.

_Avoid_: procedure, workflow, command

### Description

The skill's machine-readable trigger, and the one **context pointer** a top-level **model-invoked** skill is forced to keep loaded at all times. The source of a model-invoked skill's **context load**.

_Avoid_: frontmatter, summary

### Context Pointer

A reference held in the agent's context that names some out-of-context material and encodes the condition for reaching it. The **description** is the top-level context pointer (context window -> skill); pointers to sub-skills or disclosed files in `references/` are the same object one level down. Its wording, not the target, decides *when* the agent reaches — and *how reliably*. A must-have target behind a weakly worded pointer is a variance bug: fix the wording first, and inline the material only if sharpening fails.

_Avoid_: link, reference, import

### Context Load

The cost a top-level **model-invoked** skill imposes on the agent's context window — its **description**, always loaded, spending both tokens and attention.

_Avoid_: token cost, context bloat

### Cognitive Load

The cost a **user-invoked** skill imposes on the human — what they must hold in their head: which skills exist and when to reach for each (the human is the index).

_Avoid_: human index, burden, overhead

### Granularity

How finely you divide skills. Finer division spends one of the two loads: more top-level **model-invoked** skills spend **context load** (more descriptions crowding the window and competing for attention); more **user-invoked** skills spend **cognitive load**. Two cuts guide the division: by **invocation** (distinct **leading word**) and by **sequence** (hiding **post-completion steps** to prevent **premature completion**).

_Avoid_: chunking, modularity

### Router Skill

A top-level skill whose job is to point at nested sub-skills (`subskills/<name>/SKILL.md`) — naming each and when to reach for it — so the system prompt carries one domain entry instead of dozens.

_Avoid_: dispatcher, menu, registry, index, router procedure

### Information Hierarchy

A skill's content ranked by how immediately the agent needs it — a single ladder, produced by two cuts: in-file or behind a pointer, and step or reference. The rungs:

- **Steps** — in-file, primary
- **Reference**, in-file — secondary
- **Reference**, disclosed — behind a **context pointer**

When a skill has steps, in-file reference that should be disclosed buries them and turns attending to them into a coin-flip — a variance lever, not just a legibility one. Keep the top of the ladder legible; push down it whatever you can.

_Avoid_: structure, organization, layout

### Co-location

Keeping the material an agent needs at once in one place — a concept's definition, rules, and caveats under a single heading, not scattered across the file — so reading one part brings its neighbours with it. The within-file companion to the **Information Hierarchy**: the hierarchy ranks *how far down* a piece sits; co-location decides *what sits beside it* once there.

_Avoid_: grouping, clustering, cohesion

### Branch

A distinct way a skill can be invoked — a case the skill handles — so different runs take different paths through it. A skill with many steps may carry many branches; a linear one has none.

_Avoid_: path, case, fork

### Progressive Disclosure

Moving **reference** down the ladder — out of `SKILL.md` and behind a **context pointer** — so the top stays legible. Not primarily a token optimisation; it is how the **information hierarchy** is protected. Licensed by **branching**: disclose what only some branches need, inline what every path needs.

_Avoid_: lazy loading, chunking

### Steps

The ordered actions the agent performs — when a skill has them, the primary tier of its content, and the part that earns its place in `SKILL.md`. Every step ends on a **completion criterion**, clear or vague.

_Avoid_: workflow, instructions, choreography

### Completion Criterion

The condition that tells the agent a unit of work is done — the target it judges against. Two properties make it a lever, not just a quality: its **clarity** (resists **premature completion**) and its **demand** (sets **legwork**). The strongest criteria are both checkable and exhaustive.

_Avoid_: done condition, exit condition, stopping rule

### Post-Completion Steps

The **steps** that follow the current step. Visible, they pull the agent forward into **premature completion** — the more it sees, the stronger the tug; the defence is to hide them by splitting the sequence of steps into two.

_Avoid_: horizon, fog of war, lookahead

### Legwork

The work an agent does behind the scenes within a single step — reading files, exploring the codebase, making changes, digging up what it needs rather than offloading to the user. Raised by a **leading word** (*comprehensive*, *thorough*) or a **completion criterion** that demands the work be exhaustive.

_Avoid_: scope, effort, diligence, coverage

### Reference

Material the agent refers to on demand — definitions, facts, parameters, examples, conditional instructions. When a skill has **steps** it is secondary to them; when a skill has none it is the entire content; or it lives outside any skill entirely — see **External Reference**. Reached via **context pointers**, and the prime candidate for **progressive disclosure**.

_Avoid_: supporting material, docs, background

### External Reference

**Reference** that lives outside `SKILL.md` — a plain markdown file in `references/`, no YAML **description**, not scanned into the system prompt — that any skill can point at.

_Avoid_: doc, resource, knowledge base

### Leading Word

A compact concept — also called a *Leitwort* — already living in the model's pretraining, that the agent thinks with while running the skill. It encodes a behavioural principle in the fewest possible tokens by invoking priors the model already holds (e.g. *lesson*, *proximal zone of development*, *fog of war*, *tracer bullets*).

_Avoid_: keyword, term, motif

### Single Source of Truth

The desired state where each meaning lives in exactly one authoritative place, so a change to the skill's behaviour is a change in one place. **Duplication** is its violation.

_Avoid_: home, canonical location

### Relevance

Whether a line still bears on what the skill does — the lens for what to keep. Distinct from **no-op**: relevance asks whether a line bears on the task, not whether it changes behaviour.

_Avoid_: load-bearing, staleness, freshness

## Failure Modes

### Premature Completion

Ending the current step before it is genuinely done, because the agent's attention slips to being done rather than to the work. Two levers hold a step that rushes, in order: **sharpen the bound first** (local and cheap); only when the criterion is irreducibly fuzzy *and* you actually observe the rush do you **hide the later steps** across a context boundary (subagent dispatch or hook gate).

_Avoid_: premature closure, the rush, rushing, shortcutting

### Duplication

The same meaning given more than one **single source of truth**. It costs maintenance, costs tokens, and inflates prominence.

_Avoid_: repetition, redundancy

### Sediment

Layers of old content that settle in a skill and are never cleared, because adding feels safe and removing feels risky. The default fate of any skill without a pruning discipline.

_Avoid_: accretion, bloat, cruft, rot

### Sprawl

A skill that is simply too long — too many lines in `SKILL.md` — independent of whether they are stale or repeated. The cure is the **information hierarchy**: push **reference** down behind **context pointers**, and split by **branch** or sequence so each path carries only what it needs.

_Avoid_: bloat, length, size, verbosity

### No-Op

An instruction that changes nothing because the model already does it by default — you pay load to tell the agent what it would do anyway. The test: does a line change behaviour versus the default?

_Avoid_: redundant instruction, restating the obvious, belaboring
