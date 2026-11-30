#!/usr/bin/env bash
# ==============================================================================
# pre_invocation_state_sniffer.sh
# ------------------------------------------------------------------------------
# Antigravity PreInvocation Lifecycle Hook: Deterministic State Sniffer
#
# Runs before EVERY model turn. Deterministically inspects filesystem and VCS
# state to detect active git merges, rebases, cherry-picks, reverts, or unmerged conflicts.
# Injects high-priority ephemeral instructions at the prompt tail to neutralize
# compaction amnesia while preserving the static prompt prefix cache.
# ==============================================================================
set -euo pipefail

# 1. Ingest stdin payload safely
RAW_INPUT=$(cat || true)
if [ -z "$RAW_INPUT" ]; then
  RAW_INPUT="{}"
fi

# 2. Extract workspace path with robust fallbacks
WORKSPACE=$(echo "$RAW_INPUT" | jq -r '.workspacePaths[0] // empty' 2>/dev/null || true)
if [ -z "$WORKSPACE" ] || [ ! -d "$WORKSPACE" ]; then
  WORKSPACE="${PWD}"
fi

# 3. Check if workspace is a git worktree
if ! git -C "$WORKSPACE" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo '{"injectSteps": [], "terminationBehavior": ""}'
  exit 0
fi

GIT_DIR=$(git -C "$WORKSPACE" rev-parse --git-dir 2>/dev/null || true)
if [ -z "$GIT_DIR" ]; then
  echo '{"injectSteps": [], "terminationBehavior": ""}'
  exit 0
fi

# Make GIT_DIR absolute if relative
if [[ "$GIT_DIR" != /* ]]; then
  GIT_DIR="$WORKSPACE/$GIT_DIR"
fi

# 4. State Sniffing
ALERT_MSG=""

# Check merge state
IS_MERGE=false
if [ -f "$GIT_DIR/MERGE_HEAD" ] || git -C "$WORKSPACE" rev-parse -q --verify MERGE_HEAD >/dev/null 2>&1; then
  IS_MERGE=true
fi

# Extract unmerged / conflicted files, preserving spaces and unquoting porcelain output
UNMERGED_FILES=$(git -C "$WORKSPACE" status --porcelain 2>/dev/null | grep -E '^(DD|AU|UD|UA|DU|AA|UU)' | sed -E 's/^.. //; s/^"//; s/"$//' || true)

# Condition A: Active Git Rebase (takes precedence over generic unmerged files)
if [ -d "$GIT_DIR/rebase-merge" ] || [ -d "$GIT_DIR/rebase-apply" ]; then
  REBASE_STEP=""
  if [ -f "$GIT_DIR/rebase-merge/msg" ]; then
    REBASE_STEP=$(head -n 1 "$GIT_DIR/rebase-merge/msg" 2>/dev/null || true)
  fi
  ALERT_MSG="[CRITICAL WORKFLOW ALERT: GIT REBASE IN PROGRESS]
Repository: $WORKSPACE
A git rebase operation is currently paused.
Current step: ${REBASE_STEP:-Unknown commit}

MANDATORY PROCEDURE:
0. Read and follow ~/.gemini/config/skills/git-vcs/subskills/resolving-merge-conflicts/SKILL.md immediately.
1. Check 'git status' for conflicted files.
2. Resolve conflicts and stage resolved files with 'git add'.
3. Continue rebase using 'git rebase --continue', or abort cleanly with 'git rebase --abort'.
4. Do NOT execute standalone 'git commit'."

# Condition B: Active Cherry-Pick Conflict (takes precedence over generic unmerged files)
elif [ -f "$GIT_DIR/CHERRY_PICK_HEAD" ]; then
  CP_COMMIT=$(cat "$GIT_DIR/CHERRY_PICK_HEAD" 2>/dev/null | head -c 8 || true)
  ALERT_MSG="[CRITICAL WORKFLOW ALERT: GIT CHERRY-PICK CONFLICT IN PROGRESS]
Repository: $WORKSPACE
Cherry-picking commit $CP_COMMIT produced conflicts.
Read and follow ~/.gemini/config/skills/git-vcs/subskills/resolving-merge-conflicts/SKILL.md, resolve all conflict markers, stage files with 'git add', and run 'git cherry-pick --continue'."

# Condition C: Active Revert Conflict (takes precedence over generic unmerged files)
elif [ -f "$GIT_DIR/REVERT_HEAD" ]; then
  REV_COMMIT=$(cat "$GIT_DIR/REVERT_HEAD" 2>/dev/null | head -c 8 || true)
  ALERT_MSG="[CRITICAL WORKFLOW ALERT: GIT REVERT CONFLICT IN PROGRESS]
Repository: $WORKSPACE
Reverting commit $REV_COMMIT produced conflicts.
Read and follow ~/.gemini/config/skills/git-vcs/subskills/resolving-merge-conflicts/SKILL.md, resolve all conflict markers, stage files with 'git add', and run 'git revert --continue'."

# Condition D: Active Git Merge or Unresolved Conflict
elif [ "$IS_MERGE" = true ] || [ -n "$UNMERGED_FILES" ]; then
  FILES_LIST="${UNMERGED_FILES:-None listed in git status (MERGE_HEAD actively present)}"
  ALERT_MSG="[CRITICAL WORKFLOW ALERT: UNRESOLVED GIT MERGE CONFLICT DETECTED]
Repository: $WORKSPACE
An active git merge conflict is in progress. Compaction amnesia guard has triggered.
Conflicted / Unmerged Files:
$FILES_LIST

MANDATORY PROCEDURE ACROSS COMPACTION:
0. Read and follow ~/.gemini/config/skills/git-vcs/subskills/resolving-merge-conflicts/SKILL.md immediately.
1. Do NOT assume the repository is clean or that the merge is completed.
2. View each conflicted file above to examine conflict markers (<<<<<<<, =======, >>>>>>>).
3. Reconcile both sides cleanly and remove all conflict markers.
4. Run target compilation/lint and verification test suites to verify integration.
5. Stage resolved files with 'git add <path>'.
6. Conclude the merge with 'git commit' ONLY when all conflicts are resolved and verified."

# Condition E: Active Bisect Session
elif [ -f "$GIT_DIR/BISECT_LOG" ]; then
  ALERT_MSG="[WORKFLOW NOTICE: GIT BISECT SESSION ACTIVE]
Repository: $WORKSPACE
A git bisect session is underway. Evaluate the current commit and mark 'git bisect good' or 'git bisect bad'."
fi

# 5. Output Response
if [ -n "$ALERT_MSG" ]; then
  jq -n --arg msg "$ALERT_MSG" '{
    injectSteps: [
      {
        ephemeralMessage: $msg
      }
    ],
    terminationBehavior: ""
  }'
else
  echo '{"injectSteps": [], "terminationBehavior": ""}'
fi

exit 0
