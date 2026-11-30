#!/usr/bin/env bash
# ==============================================================================
# pre_tool_commit_gate.sh
# ------------------------------------------------------------------------------
# Antigravity PreToolUse Lifecycle Hook: Deterministic Pre-Commit Gate
#
# Intercepts 'run_command' invocations. When git commit, rebase --continue, or
# push actions are attempted, it verifies:
# 1. No active MERGE_HEAD or unmerged conflict status codes exist.
# 2. No raw conflict markers (<<<<<<<, =======, >>>>>>>) remain in staged diffs.
# 3. Clean workspace validation before push.
#
# Blocks the tool execution immediately with decision: "deny" if violations exist.
# ==============================================================================
set -euo pipefail

# 1. Read input payload
RAW_INPUT=$(cat || true)
if [ -z "$RAW_INPUT" ]; then
  RAW_INPUT="{}"
fi

TOOL_NAME=$(echo "$RAW_INPUT" | jq -r '.toolCall.name // empty' 2>/dev/null || true)
CMD=$(echo "$RAW_INPUT" | jq -r '.toolCall.args.CommandLine // empty' 2>/dev/null || true)
WORKSPACE=$(echo "$RAW_INPUT" | jq -r '.workspacePaths[0] // empty' 2>/dev/null || true)

# If not running a command or command is empty, allow immediately
if [ "$TOOL_NAME" != "run_command" ] || [ -z "$CMD" ]; then
  echo '{"decision": "allow"}'
  exit 0
fi

if [ -z "$WORKSPACE" ] || [ ! -d "$WORKSPACE" ]; then
  WORKSPACE="${PWD}"
fi

# If not a git repo, allow
if ! git -C "$WORKSPACE" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo '{"decision": "allow"}'
  exit 0
fi

GIT_DIR=$(git -C "$WORKSPACE" rev-parse --git-dir 2>/dev/null || true)
if [[ "$GIT_DIR" != /* ]]; then
  GIT_DIR="$WORKSPACE/$GIT_DIR"
fi

# 2. Inspect command for VCS committing / continuing / pushing
# Regex matches global git flags (-C <path>, -c <k=v>, --no-pager, etc.) and continuation commands
GIT_OPT_ARG="(\"[^\"]*\"|'[^']*'|\\\\.|[^[:space:]\"'])+"
GIT_FLAG_WITH_ARG="(-C|-c|--git-dir|--work-tree|--namespace|--config-env|--exec-path)[[:space:]]+${GIT_OPT_ARG}"
GIT_OTHER_FLAG="-[a-zA-Z0-9_.-]+(=${GIT_OPT_ARG})?"
GIT_GLOBAL_OPTS="([[:space:]]+(${GIT_FLAG_WITH_ARG}|${GIT_OTHER_FLAG}))*"
VCS_COMMIT_VERBS="(commit|rebase[[:space:]]+--continue|merge[[:space:]]+--continue|cherry-pick[[:space:]]+--continue|revert[[:space:]]+--continue)"

IS_COMMIT_ACTION=false
if echo "$CMD" | grep -qE "\bgit${GIT_GLOBAL_OPTS}[[:space:]]+${VCS_COMMIT_VERBS}([[:space:]]|$)"; then
  IS_COMMIT_ACTION=true
fi

IS_PUSH_ACTION=false
if echo "$CMD" | grep -qE "\bgit${GIT_GLOBAL_OPTS}[[:space:]]+push([[:space:]]|$)"; then
  IS_PUSH_ACTION=true
fi

# 3. Commit / Rebase Checks
if [ "$IS_COMMIT_ACTION" = true ]; then
  # Check 1: Active MERGE_HEAD and unmerged files
  UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
  if [ -f "$GIT_DIR/MERGE_HEAD" ] && [ -n "$UNMERGED" ]; then
    DENIAL_REASON="BLOCKED: Pre-commit safety gate failed. Cannot commit while unresolved merge conflicts exist.
Unmerged files:
$UNMERGED
Resolve conflict markers in each file, stage with 'git add', and re-run commit."
    jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
    exit 0
  fi

  if [ -n "$UNMERGED" ]; then
    DENIAL_REASON="BLOCKED: Pre-commit safety gate failed. Unmerged conflict files remain in the index:
$UNMERGED"
    jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
    exit 0
  fi

  # Check 2: Conflict markers left inside staged changes
  STAGED_DIFF=$(git -C "$WORKSPACE" diff --cached -U0 2>/dev/null || true)
  if [ -n "$STAGED_DIFF" ]; then
    # In active merge/rebase/cherry-pick/revert, check ======= as well as <<<<<<< and >>>>>>>
    if [ -f "$GIT_DIR/MERGE_HEAD" ] || [ -f "$GIT_DIR/CHERRY_PICK_HEAD" ] || [ -f "$GIT_DIR/REVERT_HEAD" ] || [ -d "$GIT_DIR/rebase-merge" ] || [ -d "$GIT_DIR/rebase-apply" ]; then
      CONFLICT_LINES=$(echo "$STAGED_DIFF" | grep -E '^(\+[<]{7}[[:space:]]|\+[=]{7}$|\+[>]{7}[[:space:]])' || true)
    else
      CONFLICT_LINES=$(echo "$STAGED_DIFF" | grep -E '^(\+[<]{7}[[:space:]]|\+[>]{7}[[:space:]])' || true)
    fi
    if [ -n "$CONFLICT_LINES" ]; then
      DENIAL_REASON="BLOCKED: Pre-commit safety gate failed. Staged files contain raw git conflict markers (<<<<<<<, =======, >>>>>>>).
Inspect 'git diff --cached' and edit files to remove conflict markers before committing."
      jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
      exit 0
    fi
  fi

  # Check 3: Check for empty commits unless intentionally permitted
  if ! echo "$CMD" | grep -qE -e '--allow-empty'; then
    STAGED_COUNT=$(git -C "$WORKSPACE" diff --cached --name-only 2>/dev/null | wc -l || true)
    # If not a merge/cherry-pick/rebase completion, check if staged files exist
    if [ "$STAGED_COUNT" -eq 0 ] && [ ! -f "$GIT_DIR/MERGE_HEAD" ] && [ ! -f "$GIT_DIR/CHERRY_PICK_HEAD" ] && [ ! -f "$GIT_DIR/REVERT_HEAD" ] && [ ! -d "$GIT_DIR/rebase-merge" ] && [ ! -d "$GIT_DIR/rebase-apply" ] && ! echo "$CMD" | grep -qE '(^|[[:space:]])(--all|-[a-zA-Z0-9]*a[a-zA-Z0-9]*)([[:space:]]|$)'; then
      DENIAL_REASON="BLOCKED: No staged changes found for git commit. Stage files with 'git add' or pass appropriate flags."
      jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
      exit 0
    fi
  fi
fi

# 4. Push Checks
if [ "$IS_PUSH_ACTION" = true ]; then
  if [ -f "$GIT_DIR/MERGE_HEAD" ]; then
    DENIAL_REASON="BLOCKED: Pre-push safety gate failed. Active MERGE_HEAD detected in repository. Complete or abort merge before pushing."
    jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
    exit 0
  fi

  UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
  if [ -n "$UNMERGED" ]; then
    DENIAL_REASON="BLOCKED: Pre-push safety gate failed. Unmerged conflict files remain in workspace:\n$UNMERGED"
    jq -n --arg r "$DENIAL_REASON" '{"decision": "deny", "reason": $r}'
    exit 0
  fi
fi

# Default: Allow tool execution
echo '{"decision": "allow"}'
exit 0
