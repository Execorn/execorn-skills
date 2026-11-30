---
name: review-code
description: >-
  Google Engineering Practices code review rubric. Use when reviewing code
  changes, PRs, diffs, or commits across design, functionality, complexity,
  concurrency, tests, naming, comments, and security.
---

# Code Review (`review-code`)

Code review methodology grounded in Google Engineering Practices. **Primary objective: ensure the overall code health of the codebase improves over time.** Do not block changes for perfection; approve when a change demonstrably improves system health, while rejecting any change that degrades it.

## 1. Three Governing Principles

1. **Technical facts and empirical data overrule opinions and personal preferences.**
2. **On style matters, the project/language style guide is the absolute authority.** Any purely stylistic point not in the style guide is personal preference—defer to consistency with existing code.
3. **Software design is never a pure style issue.** Evaluate architecture and module boundaries on underlying engineering principles, not personal taste.

## 2. The 10 Review Dimensions

Evaluate every change across these 10 dimensions:

| Dimension | Core Question |
| :--- | :--- |
| **1. Design** | Are module boundaries deep, clean, and well-integrated with the rest of the system? |
| **2. Functionality** | Does the code behave as intended? Are edge cases, race conditions, and concurrency hazards handled? |
| **3. Complexity** | Can any line, function, or class be understood quickly without introducing bugs on modification? Is there speculative over-engineering? |
| **4. Tests** | Are automated unit/integration/E2E tests included in the same change, and will they actually fail when the code breaks? |
| **5. Naming** | Do identifiers clearly convey what the entity is/does without being unreadably verbose? |
| **6. Comments** | Do comments explain **why** rather than **what**? (Apply `~/.gemini/config/skills/writing-code-comments/SKILL.md`.) |
| **7. Style** | Does the change adhere to the language/repo style guide without mixing mass formatting into logic changes? |
| **8. Documentation** | Were `README.md`, architecture docs, or CLI help strings updated if user-facing or build behavior changed? |
| **9. Every Line** | Inspect every human-written line of code and test logic (skip generated data/lockfiles). |
| **10. System Context** | Read the surrounding file and call graph—never evaluate a diff in a 5-line vacuum. |

## 3. Three-Step Review Walkthrough

1. **Step 1 — Broad View**: Read the commit/PR description and check whether the change should exist at all. If the fundamental approach is flawed, halt immediately and propose a concrete alternative.
2. **Step 2 — Core Logic Files First**: Identify the primary files containing the largest architectural or algorithmic shifts. Review these first so design flaws are caught before nitpicking peripheral files.
3. **Step 3 — Supporting Files & Tests**: Read the tests alongside the remaining implementation files to verify behavioral guarantees and boundary conditions.

## 4. Critical Review Gates

* **Ban Speculative Over-Engineering**: Reject generic frameworks, unused configuration hooks, or abstractions built for hypothetical future requirements. Solve the concrete problem known right now.
* **Reject "We Will Clean This Up Later"**: Deferred cleanup almost never happens. Require new complexity or tech debt introduced by the diff to be cleaned up before merge. If the diff exposes pre-existing unrelated bugs, track them explicitly rather than mixing unrelated refactors into the same commit.
* **Enforce Small, Self-Contained Changes**: A single change should address one cohesive concern (~100–300 lines). If a diff mixes large-scale formatting/refactoring with feature logic or spans >1,000 lines, recommend splitting by vertical slice, stacked commits, or separate refactor vs. feature commits.
* **Highload / C++ / Python / Security Red Flags**:
  * **C++23/26**: Dangling references/views (`std::string_view`, `std::span` lifetime), unguarded shared state, lock-order inversions, hidden heap allocations or copies in hot loops, missing `noexcept` or bounds checks.
  * **Python 3.12+ / ML**: Unparameterized SQL/shell calls (`subprocess.run(..., shell=True)`), silent exception swallowing (`except Exception: pass`), accidental CPU<->GPU synchronization in training loops, unseeded RNGs in benchmarks, or missing type annotations.
  * **Secrets & Paths**: Hardcoded API keys/tokens, unvalidated file path traversal, or leftover debug prints.

## 5. Comment Etiquette & Severity Prefixes

If a developer needs to explain a piece of code in review, the code itself should usually be rewritten to be clearer (or given a concise *why* comment). Prefix non-blocking comments clearly:
* **`Nit:`** Minor polish or non-mandatory style improvement that does not block approval.
* **`Optional:` / `Consider:`** A potentially cleaner alternative left to the author's judgment.
* **`FYI:`** Contextual information for future work; no action expected in this change.

## 6. Review Output Template

When asked to review a diff (`git diff --cached` or `git diff HEAD~1 HEAD`), structure findings as:

```markdown
## Review Summary
[1–2 sentence assessment of overall code health impact and verdict: Approve / Approve with Nits / Request Changes]

## Critical Issues (Must Fix)
- **`path/to/file:line`** — [Issue description, root cause, and concrete fix]

## Design & Architecture
- [Evaluation of module boundaries, complexity, or over-engineering]

## Suggestions & Nits (Non-Blocking)
- **Nit (`path/to/file:line`):** [Suggestion]
- **Optional (`path/to/file:line`):** [Suggestion]

## Verification & Tests
- [Assessment of test coverage, missing edge cases, or concurrency checks]
```
