# Writing High-Quality Coding Agent Goals (`better-goal`)

**A Goal is not a prompt. A Goal is an acceptance contract.**

Traditional prompts tell a model *what to do*. Autonomous coding agents running multi-turn `/goal` loops need more: *how to verify completion*, *when to stop*, *when to pause for human judgment*, and *where the boundaries lie*. Without verification criteria, a `/goal` becomes a guessing game; without pause conditions, an agent burns tokens in dead-end loops.

---

## 1. One-Shot Task vs. Persistent Goal

| Dimension | One-Shot Task | Persistent Goal (`/goal`) |
| :--- | :--- | :--- |
| **Loop Pattern** | Request -> Work -> Output -> Wait | Work -> Verify -> Continue, Pause, or Complete |
| **Best For** | Single-turn, well-defined edits or answers | Multi-turn tasks with uncertain exploration paths |
| **Completion** | Steps executed | Empirical evidence satisfies the acceptance bar |

### When to Use a Persistent Goal
* **Use for**: Performance optimization (`benchmark`), flaky test diagnosis, dependency migrations, bug reproduction + root-cause investigation, multi-step architectural refactors, benchmark-driven tuning, and evidence-backed research reproductions.
* **Do NOT use for**: Single-line edits, brief explanations, routine code reviews, one-off Q&A, or slogan-level prompts (*"make the codebase better"*, *"refactor everything"*).

---

## 2. The 7 Elements of an Agent Outcome Contract

Every strong `/goal` contract specifies these 7 elements:

1. **Outcome**: The concrete state that must be true when the work is finished.
2. **Verification**: The exact test suite, benchmark command, artifact, or CLI output that proves the outcome.
3. **Constraints**: Guardrails that must *not* regress during the work (e.g., public API compatibility, existing test suite, memory ceiling).
4. **Boundaries**: Which files/modules may be modified, what is off-limits, and what compute/external resources are permitted.
5. **Iteration Policy**: How much to change per iteration, what check to run after each change, and how to pick the next experiment.
6. **Stop When (Completion Signal)**: The exact positive evidence required to declare `<!-- GOAL_COMPLETE -->`.
7. **Pause If (Human Decision Trigger)**: Conditions under which the agent must pause and ask the user rather than guessing blindly or declaring false completion.

### Canonical `/goal` Template

```text
/goal [Desired Outcome]

Verification: [Commands / tests / benchmarks / artifacts that prove completion]
Constraints: [What must not change or regress]
Boundaries: [Allowed write paths / forbidden paths / resource limits]
Iteration policy: [Scope per step, verification after each step, how to choose next step]
Stop when: [Empirical evidence that proves the goal is achieved]
Pause if: [Conditions requiring human architectural or trade-off decisions]
```

> **Distinguishing `Stop when` vs. `Pause if` vs. `Blocked`**:
> - **Stop when**: Positive completion signal (all tests green, benchmark target met across N runs).
> - **Pause if**: Decision fork requiring human judgment (two designs with major trade-offs, 5 consecutive experiments show zero improvement, or a public API change is required).
> - **Blocked**: External dependency or permission barrier that cannot be bypassed. Never disguise a pause or blocker as completion.

---

## 3. Examples: Weak vs. Strong Goals

### Example A: Performance Optimization
* **Weak**: `/goal Improve checkout performance`
* **Strong**:
  ```text
  /goal Reduce p95 checkout latency below 120 ms

  Verification: Checkout benchmark reports p95 < 120 ms AND the full correctness test suite passes
  Constraints: Zero regressions in correctness suite; do not modify public HTTP/gRPC API contracts
  Boundaries: Modify only checkout service internals, benchmark fixtures, and related unit tests
  Iteration policy: Log each change, its benchmark delta, and the next hypothesis before editing code
  Stop when: p95 is < 120 ms across 3 consecutive benchmark runs with all correctness tests green
  Pause if: Benchmark harness fails to run, 5 consecutive experiments yield no improvement, or hitting < 120 ms requires changing the public API
  ```

### Example B: ML / Research Paper Reproduction
* **Weak**: `/goal Reproduce Buehler et al., "Deep Hedging"`
* **Strong**:
  ```text
  /goal Produce an evidence-graded reproduction of Buehler et al., "Deep Hedging"

  Verification: Generate a reproduction report classifying every headline claim into 4 evidence tiers: confirmed / approximate / blocked / uncertain
  Constraints: Use only public paper materials, open datasets, and local compute; never overclaim unverified results
  Boundaries: Write code and results inside the reproduction workspace directory
  Iteration policy: Implement and run one headline experiment at a time, verify numerical outputs, and log evidence grade
  Stop when: Every headline result is empirically run and classified across the 4 evidence tiers in the final report
  Pause if: Required dataset is unavailable, local GPU/CPU compute cannot complete a baseline run within budget, or a mathematical ambiguity in the paper affects core results
  ```

---

## 4. Reverse-Interview Workflow (Turning a Vague Idea into a Strong `/goal`)

When a user has a broad or ambiguous objective, run a fast reverse-interview before launching autonomous execution:

1. **Identify Missing Contract Fields**: Check which of the 7 elements (*Outcome, Verification, Constraints, Boundaries, Iteration Policy, Stop When, Pause If*) are unspecified.
2. **Ask Targeted Questions**: Use `ask_question` (or a compact question block) to pin down measurable thresholds (e.g., *"What target latency in ms?"*, *"Which test command is the oracle?"*, *"How many failed optimization attempts before pausing?"*).
3. **Emit the Contract**: Synthesize the answers into a copy-ready `/goal` specification or lock it into the project's living specification document before executing.
