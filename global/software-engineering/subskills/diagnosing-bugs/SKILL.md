---
name: diagnosing-bugs
description: >-
  Systematic 6-phase diagnosis loop for complex bugs, race conditions, and performance
  regressions. Emphasizes tight feedback loops, minimal repros, and hypothesis ranking.
---

# Diagnosing Bugs: Empirical 6-Phase Discipline

A rigorous methodology for hard bugs, concurrency race conditions, and performance regressions.

## Phase 1 — Build a Tight Feedback Loop
Construct a deterministic pass/fail signal before hypothesizing:
1. **Failing automated test** at the relevant module seam (`pytest`, `ctest`).
2. **Deterministic CLI invocation** diffing output against expected snapshots.
3. **Trace replay** isolating a captured network/IPC event payload.
4. **Throwaway harness** exercising the specific code path in isolation.
5. **HITL bash script** driving interactive steps via `scripts/hitl-loop.template.sh`.

**Criteria**: Must be fast (seconds), deterministic, red-capable (fails on the bug, green when fixed), and agent-runnable.

## Phase 2 — Reproduce & Minimize
- Confirm the loop catches the user's specific symptom, not adjacent artifacts.
- Cut away inputs, data, and configuration one variable at a time until reaching the minimal red state.

## Phase 3 — Rank Falsifiable Hypotheses
Generate **3–5 ranked falsifiable hypotheses** before touching production code.
- Format: *"If X is the cause, then changing Y will make the bug disappear / changing Z will make it worse."*

## Phase 4 — Instrument with Surgical Probes
- In Linux systems: prefer targeted assertions, sanitizers (ASan/TSan), GDB backtraces, or `perf`/`bpftrace` probes over random print statements.
- Tag temporary debug logs with unique prefixes (e.g. `[DEBUG-trace1]`) for single-command cleanup.

## Phase 5 — Fix & Regression Test
1. Turn the minimal reproduction into a permanent automated regression test.
2. Verify the test is red.
3. Apply the minimal root-cause fix.
4. Verify the test passes green.

## Phase 6 — Cleanup & Post-Mortem
- Confirm original repro passes.
- Remove all `[DEBUG-...]` instrumentation.
- Record the validated root cause and preventive measures in the commit documentation.
