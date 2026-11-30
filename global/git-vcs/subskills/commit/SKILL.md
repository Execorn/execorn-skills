---
name: commit
description: >-
  Enforces a strict, industry-grade pre-commit verification, repository hygiene, and
  mandatory post-commit CI verification gate. Use ALWAYS before creating or amending a git
  commit, pushing to a remote, or when the user invokes /commit. Verifies that README and
  all existing repository files are up-to-date, code compiles and runs without errors,
  applicable tests and formatters pass, zero references to temporary
  phases/milestones/artifacts exist in code or messages, the commit message is concise
  (at most 3 lines), and whenever CI is configured in the repository, pushes and waits
  until all remote CI pipelines finish and pass.
---

# Industry-Grade Pre-Commit & Commit Gate (`/commit`)

Never run `git commit` until every gate in this checklist has been executed and verified in the current turn.

---

## Gate 1: Full Repository Synchronization Check

Every tracked file in the repository affected by your changes must be up-to-date before staging (unless the user explicitly instructs otherwise):

1. **`README.md` & Core Documentation**:
   - Keep `README.md` and existing documentation synchronized with the current code (features, CLI flags/subcommands, configuration keys, usage examples, and architecture notes).
2. **Existing Companion Files & Distributable Tool Metadata (Context-Aware)**:
   - Update companion files **only if they already exist in the repository or the project is clearly a distributable software tool/library for others to use**:
     - **Build Graph & Feature Option Wiring**: When build definitions (`meson.build`, `meson_options.txt`, `CMakeLists.txt`, `Cargo.toml`, `pyproject.toml`) exist, verify that every declared build option/feature flag is actually wired to preprocessor defines or target sources (no dead options or unused `dependency()` checks), and avoid compiling shared translation units multiple times across targets when a `static_library` can be shared.
     - **Release & Version Consistency**: When version strings exist across build files (`meson.build`, `Cargo.toml`, `pyproject.toml`), CLI `--version` output, packaging recipes (`flake.nix`, `contrib/PKGBUILD`, `contrib/fedora/*.spec`, `contrib/debian/changelog`, `contrib/alpine/APKBUILD`, `contrib/void/template`), `CHANGELOG.md`, and man page headers, verify they remain consistent and single-sourced where possible.
     - **Man Pages (`docs/man/*`) & Shell Completions (`contrib/completions/*`)**: When CLI flags, subcommands, transition/scaling modes, or TOML configuration keys change in a repo that tracks man pages or shell completions (`bash`, `zsh`, `fish`), update both the `.scd` sources (and pre-rendered `.1`/`.5` man files if tracked) and all completion scripts together.
   - **Use common sense**: Never invent or force build definitions, packaging metadata, man pages, or completions onto personal projects where they are not needed (such as diplomas, theses, homework, coursework, LaTeX documents, or standalone scripts).

---

## Gate 2: Zero Ephemeral / Milestone / Artifact Contamination

Tracked files and commit messages must describe durable domain concepts only.

1. **Forbidden Ephemeral References**:
   - Code, comments, identifiers, test names, docs, and commit messages must **NEVER** mention temporary planning constructs, checkpoints, session artifacts, or task labels unless explicitly instructed by the user (or when a referenced doc is permanently tracked in git):
     - ❌ `Phase 1`, `Phase 2`, `Milestone 3`, `M1`, `M3`, `M1-M3`, `m6`, `Wave 2`, `Step 4`, `Checkpoint`, `Tier 1`
     - ❌ `PERF-01`, `ARCH-03`, `BUG-12`, `TODO`, `FIXME`, `HACK`, `XXX`
     - ❌ `roadmap.md`, `task.md`, `audit_report.md`, `scratch/`, `subagent`, `seam-fixer`, `AI:`, `per chat`
2. **Automated Diff Scan (Mandatory)**:
   Run a regex scan across the diff (or staged changes) and resolve every match before committing:
   ```bash
   git diff | rg -n '^\+.*(\b([Pp]hase|[Mm]ilestone|[Ww]ave|[Cc]heckpoint)\s+[0-9]+|\b(TODO|FIXME|HACK|XXX)\b|\b(PERF|ARCH|SEC|BUG)-[0-9]+\b|subagent|antigravity|task\.md|roadmap\.md)'
   ```
3. **Comment Hygiene**:
   - Apply the `writing-code-comments` skill to all added/modified comments: delete narration that restates the code, change-history notes ("previously did X"), and perishable measurements.

---

## Gate 3: Build, Format & Test Verification (Mandatory Where Applicable)

Never assume code compiles or works based on earlier turns—verify after your final code and documentation edits, using common sense for the project type:

1. **Compilation & Execution (Mandatory)**:
   - Everything in the repository must compile and run without errors.
   - If the project uses a build system (`ninja -C build`, `cargo build`, `cmake --build build`, `make`, etc.), run a full build and confirm **zero errors and zero new warnings**.
   - For scripts, coursework, or interpreted projects without a build system, verify that modified entrypoints/scripts execute cleanly without syntax or runtime errors.
2. **Test Suite Execution (When Present / Needed)**:
   - Whenever a test suite exists in the repository or tests are applicable to the change (`meson test -C build --print-errorlogs`, `pytest`, `cargo test`, `ctest`, etc.), you **MUST** run them and confirm a **100% pass rate**.
   - Use common sense: do not invent unnecessary test scaffolding for projects where tests are not applicable (e.g., static diplomas/homework docs), but never skip existing tests.
3. **Formatting & Linting (When Present / Needed)**:
   - If the project uses a formatter or linter (e.g., `.clang-format` / `clang-format`, `ruff`, `cargo fmt`, `prettier`), run it on all touched files before staging. Do not force unconfigured formatters onto projects that do not use them.

---

## Gate 4: Staging & Working-Tree Hygiene

1. **Inspect Untracked & Modified Files**:
   - Run `git status --short` and `git diff --stat`.
   - Remove any temporary build directories (`build_rel/`, `tmp/`), ad-hoc benchmark binaries, `.orig`/`.rej` files, or log dumps before staging.
2. **Secret & Local Agent Directory Check**:
   - Never stage `.env*`, `*.pem`, `*.key`, credentials, tokens, or local IDE/agent directories (`.agents/`, `.claude/`, `.gemini/`).
3. **Atomic Staging**:
   - Stage only the files belonging to the logical unit of change (`git add <files>` or `git add -u` after verifying `git status`).

---

## Gate 5: Commit Message Rules (Strict `<= 3` Lines)

1. **Hard Length Limit**:
   - The commit message must be **at most 3 lines total** (prefer a single-line subject, or a subject line + blank line + 1 concise body line; never exceed 3 lines).
2. **Format (Conventional Commits + Linux Kernel Imperative Mood)**:
   ```text
   <type>[optional scope]: <imperative summary in <= 72 chars>
   ```
   - **Allowed `<type>`**: `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `style`.
   - **Imperative mood**: Write `feat(shader): add GL_RGBA16F multi-pass ping-pong pipeline`, not `added` or `adds`.
   - **No trailing period** on the subject line; start the description after `: ` with a lowercase letter (unless it begins with an acronym like `GLES` or `VA-API`).
3. **Content Prohibitions & Stranger-Readability Rule (MANDATORY)**:
   - **Zero Milestone or Temporary Goal Mentions**: Commit messages **MUST NEVER** contain any milestone IDs, shorthand phase/goal codes, temporary agent/worker names, checkpoints, prompts, or session artifacts **unless the user explicitly tells you to include them**.
   - **The Stranger Test (Always Apply)**: *If someone who knows nothing about the project's internal milestones, roadmap, or current session looks at the commit message, will they understand what it does? If not, the commit message is wrong—rewrite it to describe the concrete technical change.*
   - **Examples of BAD commit messages (NEVER use)**:
     - ❌ `merge(M3): ...`
     - ❌ `M3: ...`
     - ❌ `merge(seam-fixer): land verified M1-M3 seam fixes c175f6c1` *(an outside reader has no idea what `M1-M3` or `seam-fixer` means)*
     - ❌ `feat(m6): ...`
     - ❌ `complete phase 1 and 2` / `implement roadmap items`
   - **Example of a GOOD commit message**:
     - ✅ `fix(ipc): validate message bounds and align shader uniform buffers`
   - **Never** add AI attribution trailers (`Co-authored-by: ...`, `Generated with ...`) unless explicitly requested by the user.

---

## Gate 6: Mandatory Post-Commit CI Verification (When CI Is Present)

Whenever CI is configured in the repository, **never** declare a commit or task finished until remote CI has executed on the commit and passed 100%:

1. **Detect CI Presence**:
   - Check whether the repository defines CI workflows/pipelines (e.g., `.github/workflows/*.yml`, `.github/workflows/*.yaml`, `.gitlab-ci.yml`, `.circleci/config.yml`, `.woodpecker.yml`, `.woodpecker/*.yml`, `.gitea/workflows/*.yml`, `.forgejo/workflows/*.yml`).
   - If **no CI configuration exists**, skip this gate immediately.
2. **Push and Trigger CI**:
   - Immediately after `git commit`, push the commit to the tracked remote (`git push`) so remote CI runs on `HEAD` — **except** when committing on an isolated temporary local subagent worktree branch prior to merge or when the user explicitly instructed not to push (`do not push` / `local-only`).
3. **Wait for CI Completion & Verify All Jobs Pass**:
   - After pushing, pause briefly if needed (e.g. `sleep 4`) for workflow registration, locate **every** triggered workflow/pipeline run for `HEAD` (`gh run list --commit "$(git rev-parse HEAD)" --limit 10` for GitHub Actions), and **always wait and check** until every run completes and **100% of jobs succeed**:
     - **GitHub Actions**: Run `gh run watch <run-id> --exit-status` for each run and confirm all matrix/job conclusions are green via `gh run view <run-id>`. If `0` runs triggered, verify every changed file in `git show --name-only --pretty="" HEAD` matches the workflow's `paths-ignore` filter (or that the current branch is excluded from triggers).
     - **GitLab CI**: Run `glab ci status --live` or `glab ci view` until the pipeline completes with `success`.
     - **Other CI Providers (Gitea / Forgejo / Woodpecker / CircleCI / Buildkite)**: Use the corresponding CLI or API/status endpoint to watch the pipeline until completion.
   - Never stop, conclude, or emit completion markers while any CI run for `HEAD` is queued, in progress, or failing.
4. **Self-Heal on CI Failure**:
   - If any CI job fails, **do not stop and report a broken build**. Immediately fetch the failing job logs (e.g., `gh run view <run-id> --log-failed` or `glab ci trace`), diagnose and fix the issue locally, re-run Gates 1–5, commit and push the fix, and repeat Gate 6 until every CI job is green.
