---
name: skill-install
description: >-
  Installs, migrates, audits, and organizes skills into the local Google Antigravity
  setup (`~/.gemini/config/skills/`). Activate whenever the user asks to install,
  add, import, convert, or organize a skill or skill repository (from GitHub URLs,
  local paths, Claude Code `.claude/skills/`, Cursor rules, or `.skill` archives).
---

# Antigravity Skill Installer & Architect (`skill-install`)

Use this skill whenever the user asks to install, import, migrate, consolidate, or audit skills in their Google Antigravity environment. It enforces strict context-window hygiene, Two-Tier Domain Routing for 100+ skill scalability, foreign-platform migration (Claude Code / Cursor -> Antigravity), and deterministic Lifecycle Hook wiring for compaction-critical workflows.

---

## 1. Local Environment Architecture & Laws

### 1.1 Key Paths on This System
* **Global Skills Root**: `/home/execorn/.gemini/config/skills/`
* **Global Lifecycle Hooks Config**: `/home/execorn/.gemini/config/hooks.json`
* **Global Hook Scripts**: `/home/execorn/.gemini/config/hooks/`
* **Workspace-Scoped Configs**: `.agents/skills.json` and `.agents/hooks.json`
* **Architecture & Hook Reference Suite**: `/home/execorn/teamwork_projects/context_and_skills_management/` (contains SOTA context research, host token audit, and verified Tri-Hook scripts in `configs/hooks/`).

### 1.2 The 1-Level Scan Rule & Token Economics
1. **Level-1 Discovery (`~/.gemini/config/skills/<name>/SKILL.md`)**:
   * Antigravity scans `skills/` **exactly one folder deep**.
   * For every Level-1 skill, Antigravity extracts `name` and `description` from the YAML frontmatter and injects `- <name> (<path>): <description>` into the `<skills>` block of the system prompt on **every turn**.
   * The body of `SKILL.md`, `references/`, `scripts/`, and `data/` are **not** loaded until the agent calls `read_file`.
2. **Level-2+ Invisibility (`~/.gemini/config/skills/<domain>/subskills/<leaf>/SKILL.md`)**:
   * Anything nested 2+ levels deep is **completely invisible** to the system prompt scanner and costs **0 tokens** on every turn until read on demand.
3. **Hard System Budgets & Targets**:
   * **Top-Level Skill Count Ceiling**: Keep Level-1 folders in `~/.gemini/config/skills/` at **<= 12–15 total entries**. Beyond ~15–20 flat skills, LLM self-attention suffers from "Lost in the Middle" routing degradation and baseline prompt bloat.
   * **Per-Skill Frontmatter Budget**: Each Level-1 `description:` MUST be **40–100 tokens** (`cl100k_base`) and written in **English**. Non-Latin / Cyrillic text in frontmatter incurs a **2.15x BPE token penalty** (e.g., 770 Russian characters = ~380 tokens vs. ~85 tokens in English).
   * **KV-Prefix Cache Preservation**: Never dynamically mutate the static system prompt prefix per turn. Any dynamic state injection MUST occur at the **prompt tail** via `PreInvocation` `ephemeralMessage` hooks.

---

## 2. Placement Decision Tree: Where Does a New Skill Go?

Before copying files into `~/.gemini/config/skills/`, classify the incoming skill(s):

```text
Incoming Skill / Repository
 │
 ├─► Contains MULTIPLE related skills (e.g., 2–20 skills in one repo)?
 │     └─► PATTERN A: Install as 1 Top-Level Domain Router (`skills/<bundle>/SKILL.md`)
 │         and nest all companion skills under `skills/<bundle>/subskills/<subskill>/SKILL.md`.
 │
 ├─► Single skill, and a matching Domain Router already exists (or Level-1 count > 12)?
 │     └─► PATTERN B: Install under `skills/<domain>/subskills/<skill>/SKILL.md`
 │         and add 1 row to `<domain>/SKILL.md` routing table.
 │
 └─► Single cross-cutting skill, no matching Domain Router, and Level-1 count <= 12?
       └─► PATTERN C: Install at Level 1 (`skills/<skill>/SKILL.md`).
           (When a 2nd/3rd skill in that same domain arrives later, merge them into a Domain Router.)
```

### Standard Domain Router Buckets (for 100+ Skill Scaling)
When grouping skills into Level-1 Domain Routers, use these canonical domain buckets:
1. `software-engineering` — Architecture (`system-design`, `codebase-design`, `domain-modeling`, `improve-codebase-architecture`), debugging (`diagnosing-bugs`), testing (`tdd`), code review (`review-code`), trade-off reasoning (`think`), ML/Python coding discipline (`karpathy-guidelines`), and notebooks (`jupyter-notebook`).
2. `ui-ux-pro-max` — UI/UX design intelligence, Tailwind/shadcn (`ui-styling`, `baseline-ui`), visual polish (`ui-polish`), accessibility/UX audit (`web-design-guidelines`), HTML/SVG schematics (`diagram-design`), design tokens (`design-system`), `brand`, `design` (logos/CIP/icons), `banner-design`, `slides`, `html-to-pptx`.
3. `git-vcs` — Pre-commit & CI gate (`commit`), merge/rebase conflict resolution (`resolving-merge-conflicts`), wired to the deterministic Tri-Hook State Guard in `~/.gemini/config/hooks.json`.
4. `systems-cpp-rust` — C++23/C++26, Rust, CMake/Ninja, SIMD, sanitizers, memory/perf profiling (`benchmark`).
5. `devops-linux` — Arch Linux, Hyprland/Wayland, Quickshell, Docker/K8s, CI/CD pipelines, security.
6. `testing-architecture` — Adversarial verification (`battle`, `owl`), context `compaction`.
7. `docs-product` — Product & `/goal` specs (`product-spec`), `readme-writer`, `humanize-writing`, `writing-code-comments`.

### Authoring & Pruning Reference (`writing-great-skills`)
When authoring a new skill from scratch, refactoring a sprawling skill, or tuning trigger descriptions and completion criteria for higher predictability, read:
* [`references/writing-great-skills.md`](./references/writing-great-skills.md) — Core principles on *Invocation*, *Information Hierarchy* (*steps* vs. *in-skill reference* vs. *disclosed reference*), *Progressive Disclosure*, *Leading Words*, and *Failure Modes* (*Premature Completion, Duplication, Sediment, Sprawl, No-Op*).
* [`references/GLOSSARY.md`](./references/GLOSSARY.md) — Canonical domain vocabulary for skill architecture.

---

## 3. Mandatory 6-Step Installation Pipeline

Execute these 6 steps in order every time you install or migrate a skill.

### Step 1: Stage & Inspect in Scratch
Never clone or unpack directly into `~/.gemini/config/skills/`.
1. Stage into the conversation scratch directory (or `/tmp/agy-skill-stage`):
   ```bash
   git clone --depth 1 <repo-url> /tmp/agy-skill-stage
   ```
2. Discover all skill definitions and assets:
   ```bash
   fd -HI "SKILL\.md|skill\.json|\.cursorrules" /tmp/agy-skill-stage
   ```
3. Check if the repo uses symlinks (common in multi-platform skill repos like `ui-ux-pro-max-skill` where `.claude/skills/` symlinks to `src/`). Always copy with `cp -rL` (dereference symlinks) so the installed skill is self-contained.

### Step 2: De-Bloat, Translate & Deduplicate `SKILL.md`
Evaluate the upstream `SKILL.md` and `references/` critically before installing:
1. **Frontmatter Cleanup**:
   * Keep **only** `name:` and `description:` in the YAML frontmatter. Strip foreign keys (`argument-hint`, `license`, `metadata`, `allowed-tools`, `model`) that waste tokens.
   * Rewrite `description:` into **concise English (40–90 tokens)**: state clearly *what* the skill does and *when* to activate it. Remove verbose conversational quote lists.
2. **English Translation**:
   * If `SKILL.md` or `references/` is written in Russian or another non-Latin script, translate the instructions into concise English (cutting token usage by >50%) while adding a note to match the user's preferred language in final user-facing outputs.
3. **Deduplicate `references/` vs. `SKILL.md`**:
   * Read every file in `references/`.
   * **Fold & Delete**: If a reference file is small (< 40 lines) or repeats > 60% of `SKILL.md`, fold its unique lines directly into `SKILL.md` and delete the reference file to save extra `read_file` tool calls.
   * **Keep**: Retain `references/` files only when they contain dense lookup tables, large templates, or specialized guides (> 100 lines) that are only needed conditionally.
4. **Strip Prose Fluff & Repo Bloat**:
   * Delete motivational lectures (*"why documentation matters"*, *"the journey is more important than the destination"*), change-history notes, and repeated admonitions.
   * Do **not** copy upstream repo clutter: `.git/`, `.github/`, `scripts/tests/`, `validate_data.py`, `screenshots/`, demo `projects/`, `package-lock.json`, or `LICENSE.txt`.

### Step 3: Migrate Foreign Platform Constructs (Claude Code / Cursor -> Antigravity)
Many community skills target Claude Code (`.claude/skills/`). You **MUST** rewrite these constructs:

| Foreign Construct (Broken in Antigravity) | Antigravity Replacement |
| :--- | :--- |
| `${CLAUDE_PLUGIN_ROOT}/.claude/skills/<skill>/scripts/...` | `~/.gemini/config/skills/<skill>/scripts/...` (or `.../subskills/<skill>/scripts/...`) |
| `.claude/skills/<skill>/...` | `~/.gemini/config/skills/<skill>/...` |
| `$ARGUMENTS` / `$1` slash-command placeholders | Extract parameters naturally from the user's request; ask via `ask_question` if missing |
| `AskUserQuestion` tool references | `ask_question` tool |
| `Bash` / `Read` / `Write` / `Edit` tool names | `run_command` / `read_file` / `write_file` / `edit_file` |
| `python ` (on Arch Linux) | `python3 ` or `uv run python3 ` |

### Step 4: Install & Wire Two-Tier Routing
1. **Copy runtime assets with `-rL` (dereferencing symlinks)**:
   * For a single skill or top-level router:
     `~/.gemini/config/skills/<name>/{SKILL.md,scripts,references,data}`
   * For nested sub-skills:
     `~/.gemini/config/skills/<domain>/subskills/<subskill>/{SKILL.md,scripts,references,data}`
2. **Preserve Sibling Relative Script Paths**:
   * If sub-skills reference `../<sibling>/scripts/...`, keep all sibling sub-skills inside `<domain>/subskills/` and create a symlink for the parent domain:
     ```bash
     ln -sfn .. ~/.gemini/config/skills/<domain>/subskills/<domain>
     ```
3. **Update the Domain Router Table**:
   * Run the bundled router sync tool to generate or update the sub-skill routing table in `<domain>/SKILL.md`:
     ```bash
     uv run python3 ~/.gemini/config/skills/skill-install/scripts/sync_router.py ~/.gemini/config/skills/<domain>
     ```

### Step 5: Wire Deterministic Lifecycle Hooks (For State-Mandatory Skills Only)
Ask: **"Must this skill ALWAYS fire when a specific repository or OS state occurs (e.g., merge conflict, pre-commit check, failing test gate), even after `/compact`?"**

If **YES**, probabilistic `<skills>` discovery is insufficient because context compaction erases prior working turns. Wire it into `/home/execorn/.gemini/config/hooks.json` using the **Tri-Hook State Guard** pattern:

1. **`PreInvocation` State Sniffer (`< 15ms` execution budget)**:
   * Checks deterministic filesystem/VCS state (e.g., `.git/MERGE_HEAD`, `rebase-merge`, `CHERRY_PICK_HEAD`, `git ls-files -u`, or prompt keywords).
   * When active, prints JSON to `stdout` injecting an `ephemeralMessage` at the prompt tail (which automatically drops after the turn and preserves static prefix caching):
     ```json
     {
       "injectSteps": [
         {
           "ephemeralMessage": "MANDATORY SKILL TRIGGER: [State] detected. You MUST immediately read and follow ~/.gemini/config/skills/<path>/SKILL.md before taking any other action."
         }
       ]
     }
     ```
2. **`PreToolUse` Hard Gate (`matcher: "run_command"`)**:
   * Intercepts dangerous/premature commands (e.g., `git commit` or `git rebase --continue` while conflict markers `<<<<<<<` exist) and outputs `{"decision": "deny", "reason": "..."}`.
3. **`Stop` Completion Veto**:
   * Runs when `terminationReason == "NO_TOOL_CALL"` and blocks premature agent exit (`{"decision": "continue", "reason": "..."}`) if the mandatory state is still unresolved.

*(Reference production implementations are available in `/home/execorn/teamwork_projects/context_and_skills_management/configs/hooks/`.)*

### Step 6: Empirical Verification & Token Audit
Never conclude an installation without running these two verification steps:

1. **Smoke-Test Bundled Scripts**:
   * If the installed skill includes Python/Bash/Node scripts in `scripts/`, execute at least one real read-only command to confirm dependencies and file paths work on Arch Linux.
2. **Run the Global Skill & Token Auditor**:
   ```bash
   uv run ~/.gemini/config/skills/skill-install/scripts/audit_skills.py
   ```
   Verify that:
   * Every skill has valid YAML frontmatter (`name` and `description`).
   * Injected `<skills>` line token count is **<= 110 tokens** per skill.
   * Zero unmigrated `${CLAUDE_PLUGIN_ROOT}`, `.claude/skills`, or broken symlinks exist.
   * Clean up `/tmp/agy-skill-stage` (or the scratch clone folder).

---

## 4. Template: Creating a New Top-Level Domain Router `SKILL.md`

When creating a new Domain Router bucket to house multiple sub-skills, use this exact template:

```markdown
---
name: <domain-slug>
description: >-
  <Concise 40-80 token summary listing the domain and key capabilities/triggers
  across all nested sub-skills so the primary agent routes matching tasks here.>
---

# <Domain Title> Router (`<domain-slug>`)

Read the specific sub-skill matching your current task before proceeding (paths relative to `~/.gemini/config/skills/<domain-slug>/`):

<!-- SUBSKILLS_START -->
| Sub-Skill | Path | When to Activate |
| :--- | :--- | :--- |
| **`<subskill-name>`** | [`subskills/<subskill-name>/SKILL.md`](./subskills/<subskill-name>/SKILL.md) | <Concise trigger description> |
<!-- SUBSKILLS_END -->
```
