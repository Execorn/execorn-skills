#!/usr/bin/env bash
# ==============================================================================
# stop_completion_veto.sh
# ------------------------------------------------------------------------------
# Antigravity Stop Lifecycle Hook: Deterministic Completion Veto Gate
#
# Intercepts agent loop completion (e.g. terminationReason == "NO_TOOL_CALL").
# Deterministically checks if the workspace is in an incomplete git merge,
# rebase, or contains unresolved conflict markers.
#
# If violations exist, returns decision: "continue" with the exact failure reason,
# forcing the agent back into the execution loop to finish the task.
# ==============================================================================
set -euo pipefail

# 1. Read input payload
RAW_INPUT=$(cat || true)
if [ -z "$RAW_INPUT" ]; then
  RAW_INPUT="{}"
fi

TERM_REASON=$(echo "$RAW_INPUT" | jq -r '.terminationReason // empty' 2>/dev/null || true)
WORKSPACE=$(echo "$RAW_INPUT" | jq -r '.workspacePaths[0] // empty' 2>/dev/null || true)
FULLY_IDLE=$(echo "$RAW_INPUT" | jq -r 'if has("fullyIdle") then (.fullyIdle | tostring) else "true" end' 2>/dev/null || echo "true")
LAST_USER_INPUT=$(echo "$RAW_INPUT" | jq -r '.lastUserInput // empty' 2>/dev/null || true)

# If stopped due to user cancellation or max invocations, let it stop
if [ "$TERM_REASON" = "USER_CANCELED" ] || [ "$TERM_REASON" = "MAX_INVOCATIONS" ] || [ "$TERM_REASON" = "MAX_FORCED_INVOCATIONS" ]; then
  echo '{"decision": "allow", "reason": "Execution terminated by user or hard budget limits."}'
  exit 0
fi

if [ -z "$WORKSPACE" ] || [ ! -d "$WORKSPACE" ]; then
  WORKSPACE="${PWD}"
fi

# If not a git repository, allow completion
if ! git -C "$WORKSPACE" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo '{"decision": "allow", "reason": "Not a git repository."}'
  exit 0
fi

GIT_DIR=$(git -C "$WORKSPACE" rev-parse --git-dir 2>/dev/null || true)
if [[ "$GIT_DIR" != /* ]]; then
  GIT_DIR="$WORKSPACE/$GIT_DIR"
fi

# 2. Veto Condition 1: Active MERGE_HEAD
if [ -f "$GIT_DIR/MERGE_HEAD" ]; then
  UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
  VETO_REASON="VETO: Cannot declare task complete. Git merge operation is actively unresolved (MERGE_HEAD present).
Unmerged conflict files:
${UNMERGED:-All conflict files staged but merge commit not yet finalized.}
You must resolve any remaining conflicts, run verification tests, and execute 'git commit' before concluding."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 3. Veto Condition 2: Active Rebase
if [ -d "$GIT_DIR/rebase-merge" ] || [ -d "$GIT_DIR/rebase-apply" ]; then
  VETO_REASON="VETO: Cannot declare task complete. Git rebase is currently paused. Complete or abort rebase before concluding."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 4. Veto Condition 3: Active Cherry-Pick
if [ -f "$GIT_DIR/CHERRY_PICK_HEAD" ]; then
  UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
  VETO_REASON="VETO: Cannot declare task complete. Git cherry-pick is actively in progress (CHERRY_PICK_HEAD present).
Unmerged conflict files:
${UNMERGED:-All conflict files staged but cherry-pick commit not yet finalized.}
Complete the cherry-pick with 'git cherry-pick --continue' or abort with 'git cherry-pick --abort' before concluding."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 5. Veto Condition 4: Active Revert
if [ -f "$GIT_DIR/REVERT_HEAD" ]; then
  UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
  VETO_REASON="VETO: Cannot declare task complete. Git revert is actively in progress (REVERT_HEAD present).
Unmerged conflict files:
${UNMERGED:-All conflict files staged but revert commit not yet finalized.}
Complete the revert with 'git revert --continue' or abort with 'git revert --abort' before concluding."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 6. Veto Condition 5: Unmerged files in status
UNMERGED=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' || true)
if [ -n "$UNMERGED" ]; then
  VETO_REASON="VETO: Cannot declare task complete. Unmerged files remain in repository:
$UNMERGED
Resolve conflicts, stage files, and complete the workflow."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 7. Veto Condition 6: Conflict markers in tracked repository files
CONFLICT_FILES=$(git -C "$WORKSPACE" grep -l -E '^[<]{7}[[:space:]]|^[>]{7}[[:space:]]' 2>/dev/null || true)
if [ -n "$CONFLICT_FILES" ]; then
  VETO_REASON="VETO: Cannot declare task complete. Unresolved git conflict markers (<<<<<<<, =======, >>>>>>>) found in tracked files:
$CONFLICT_FILES
Clean all conflict markers from code before finishing."
  jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
  exit 0
fi

# 8. Veto Condition 7: Remote CI must finish and pass when CI is configured
if [ "$FULLY_IDLE" = "true" ]; then
  HAS_CI=false
  if compgen -G "$WORKSPACE/.github/workflows/*.yml" >/dev/null ||
     compgen -G "$WORKSPACE/.github/workflows/*.yaml" >/dev/null ||
     [ -f "$WORKSPACE/.gitlab-ci.yml" ] ||
     [ -f "$WORKSPACE/.circleci/config.yml" ] ||
     [ -f "$WORKSPACE/.woodpecker.yml" ] ||
     compgen -G "$WORKSPACE/.woodpecker/*.yml" >/dev/null ||
     compgen -G "$WORKSPACE/.gitea/workflows/*.yml" >/dev/null ||
     compgen -G "$WORKSPACE/.forgejo/workflows/*.yml" >/dev/null; then
    HAS_CI=true
  fi

  if [ "$HAS_CI" = true ]; then
    HEAD_SHA=$(git -C "$WORKSPACE" rev-parse HEAD 2>/dev/null || true)
    UPSTREAM_REF=$(git -C "$WORKSPACE" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null || true)
    REMOTE_CONTAINS=""
    if [ -n "$HEAD_SHA" ]; then
      REMOTE_CONTAINS=$(git -C "$WORKSPACE" branch -r --contains "$HEAD_SHA" 2>/dev/null || true)
    fi

    if [ -n "$UPSTREAM_REF" ] && [ -n "$HEAD_SHA" ] && [ -z "$REMOTE_CONTAINS" ]; then
      UPSTREAM_SHA=$(git -C "$WORKSPACE" rev-parse "$UPSTREAM_REF" 2>/dev/null || true)
      if [ -n "$UPSTREAM_SHA" ] && [ "$HEAD_SHA" != "$UPSTREAM_SHA" ]; then
        if ! echo "$LAST_USER_INPUT" | grep -qiE '(do not push|don'\''t push|no push|local[- ]only)'; then
          VETO_REASON="VETO: Cannot declare task complete. Repository defines CI, and local HEAD (${HEAD_SHA:0:7}) has not been pushed to ${UPSTREAM_REF}. Push to trigger CI and wait until all CI runs pass."
          jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
          exit 0
        fi
      fi
    fi

    if [ -n "$REMOTE_CONTAINS" ] && { compgen -G "$WORKSPACE/.github/workflows/*.yml" >/dev/null || compgen -G "$WORKSPACE/.github/workflows/*.yaml" >/dev/null; } && command -v gh >/dev/null 2>&1; then
      RUNS_JSON=$(cd "$WORKSPACE" && timeout 10 gh run list --commit "$HEAD_SHA" --limit 10 --json databaseId,workflowName,status,conclusion 2>/dev/null || true)
      if [ "$RUNS_JSON" = "[]" ]; then
        COMMIT_TS=$(git -C "$WORKSPACE" log -1 --format=%ct "$HEAD_SHA" 2>/dev/null || echo 0)
        NOW_TS=$(date +%s)
        if [ $((NOW_TS - COMMIT_TS)) -lt 25 ]; then
          if git -C "$WORKSPACE" show --name-only --pretty="" "$HEAD_SHA" 2>/dev/null | grep -qvE '^(\.md$|.*\.md$|LICENSE$|assets/)'; then
            sleep 3
            RUNS_JSON=$(cd "$WORKSPACE" && timeout 10 gh run list --commit "$HEAD_SHA" --limit 10 --json databaseId,workflowName,status,conclusion 2>/dev/null || true)
          fi
        fi
      fi

      if [ -n "$RUNS_JSON" ] && echo "$RUNS_JSON" | jq -e 'type == "array"' >/dev/null 2>&1; then
        PENDING_RUNS=$(echo "$RUNS_JSON" | jq -r '.[] | select(.status != "completed") | "\(.workflowName) (#\(.databaseId): \(.status))"' 2>/dev/null || true)
        if [ -n "$PENDING_RUNS" ]; then
          VETO_REASON="VETO: Remote CI run(s) for HEAD ${HEAD_SHA:0:7} are still in progress:
${PENDING_RUNS}
Wait with 'gh run watch <id> --exit-status' until all CI jobs pass."
          jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
          exit 0
        fi

        FAILED_RUNS=$(echo "$RUNS_JSON" | jq -r '.[] | select(.status == "completed" and (.conclusion != "success" and .conclusion != "skipped" and .conclusion != "neutral")) | "\(.workflowName) (#\(.databaseId): \(.conclusion // "unknown"))"' 2>/dev/null || true)
        if [ -n "$FAILED_RUNS" ]; then
          VETO_REASON="VETO: Remote CI run(s) for HEAD ${HEAD_SHA:0:7} FAILED:
${FAILED_RUNS}
Inspect 'gh run view <id> --log-failed', fix root causes locally, commit, push, and wait until all CI jobs pass."
          jq -n --arg r "$VETO_REASON" '{"decision": "continue", "reason": $r}'
          exit 0
        fi
      fi
    fi
  fi
fi

# All validation gates passed: allow clean stop
echo '{"decision": "allow", "reason": "All git integrity, push, and CI verification gates passed cleanly."}'
exit 0
