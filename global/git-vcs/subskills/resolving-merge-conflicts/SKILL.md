---
name: resolving-merge-conflicts
description: >-
  Systematically resolve git merge, rebase, and cherry-pick conflicts.
  Inspects opposing branch intents, preserves non-conflicting logic, verifies via tests,
  and safely concludes merges without losing work.
---

# Git Merge & Rebase Conflict Resolution Protocol

A disciplined, non-destructive procedure for resolving active git conflicts.

## 1. Inspect VCS State & Identify Conflict Surfaces
1. Check repository status and list unmerged files:
   ```bash
   git status --short
   git diff --name-only --diff-filter=U
   ```
2. Inspect log history of both diverging branches to understand intent:
   ```bash
   git log --oneline --left-right HEAD...MERGE_HEAD
   ```

## 2. Reconcile Hunks Cleanly
1. For each conflicted file, locate all `<<<<<<<`, `=======`, `>>>>>>>` markers.
2. Reconcile logic to preserve both features where compatible. Where incompatible, select the branch matching the explicit task goal and document the tradeoff.
3. NEVER leave raw conflict markers or partial syntax errors in any file.

## 3. Verify Integration Before Staging
1. Execute the project's build and verification tests:
   ```bash
   # Python
   uv run pytest
   # C++
   ninja -C build && ctest --test-dir build --output-on-failure
   ```
2. Confirm zero regressions occurred from merging opposing logic.

## 4. Finalize VCS Operation
1. Stage verified files:
   ```bash
   git add <resolved-files>
   ```
2. Complete the in-progress operation:
   - For merge: `git commit --no-edit` (or if writing a custom merge commit message, follow [`subskills/commit/SKILL.md`](../commit/SKILL.md) Gate 5: **NEVER** mention milestone codes like `M1`/`M3`/`m6`, worker names like `seam-fixer`, or temporary goal labels unless explicitly instructed by the user)
   - For rebase: `git rebase --continue`
   - For cherry-pick: `git cherry-pick --continue`

## Deterministic Lifecycle Hooks (Tri-Hook Guard)
To survive context compaction during long resolution sessions, this skill is guarded by:
- **PreInvocation Hook** (`scripts/pre_invocation_state_sniffer.sh`): Detects `MERGE_HEAD` or unmerged status on each turn and injects emergency guidance.
- **PreToolUse Hook** (`scripts/pre_tool_commit_gate.sh`): Intercepts `run_command` and blocks premature commits while `<<<<<<<` markers exist.
- **Stop Hook** (`scripts/stop_completion_veto.sh`): Vetoes agent turn completion while git conflict state is unresolved.
