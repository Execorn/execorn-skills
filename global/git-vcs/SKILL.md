---
name: git-vcs
description: >-
  Git and version control workflows: pre-commit verification gates, atomic
  commits, pushing, CI verification, and deterministic merge/rebase/cherry-pick
  conflict resolution. Activate ALWAYS before committing, pushing, resolving
  conflicts, or when the user invokes /commit.
---

# Git & Version Control Router (`git-vcs`)

Read the specific sub-skill matching your current Git task before running commands (paths relative to `~/.gemini/config/skills/git-vcs/`):

<!-- SUBSKILLS_START -->
| Sub-Skill | Path | When to Activate |
| :--- | :--- | :--- |
| **`commit`** | [`subskills/commit/SKILL.md`](./subskills/commit/SKILL.md) | Enforces pre-commit verification, repository hygiene, concise <=3-line commit messages, and mandatory post-commit push & CI pass verification whenever CI is present. Use ALWAYS before `git commit`, `git push`, or `/commit`. |
| **`resolving-merge-conflicts`** | [`subskills/resolving-merge-conflicts/SKILL.md`](./subskills/resolving-merge-conflicts/SKILL.md) | 5-step non-destructive resolution of active Git merge, rebase, and cherry-pick conflicts (`MERGE_HEAD`, `rebase-merge`, `CHERRY_PICK_HEAD`, or unmerged files). |
<!-- SUBSKILLS_END -->

## Active Deterministic Lifecycle Hooks (`~/.gemini/config/hooks.json`)

This router is backed by the **Tri-Hook State Guard** in `/home/execorn/.gemini/config/hooks/`:
1. **`PreInvocation` (`pre_invocation_state_sniffer.sh`):** Detects `.git/MERGE_HEAD`, `rebase-merge`, `CHERRY_PICK_HEAD`, and unmerged index entries in `<10ms` before every turn and injects a tail `ephemeralMessage` so conflict awareness survives `/compact`.
2. **`PreToolUse` (`pre_tool_commit_gate.sh`):** Hard-blocks (`"decision": "deny"`) `git commit`, `git merge --continue`, and `git rebase --continue` if unmerged files or raw `<<<<<<<` markers remain.
3. **`Stop` (`stop_completion_veto.sh`):** Vetoes (`"decision": "continue"`) premature turn completion while a Git conflict remains unresolved, tracked remote commits remain unpushed in a CI repo, or remote CI is pending or failing.
