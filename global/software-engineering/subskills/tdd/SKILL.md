---
name: tdd
description: >-
  Test-driven development (TDD): red-green-refactor cycles, tracer bullets,
  and behavioral verification through public interfaces.
---

# Test-Driven Development (TDD)

## Philosophy: Verify Public Behavior, Not Private Machinery
- **Core Principle**: Tests verify behavior through public interfaces. Code implementation can change entirely; behavioral tests remain invariant.
- **Good Tests**: Exercise end-to-end paths across public APIs. They survive internal refactoring because they assert outcomes, not call stacks.
- **Anti-Pattern: Horizontal Slicing**: DO NOT write all tests first and then all implementation. That produces brittle tests that test imagined shapes.
- **Vertical Tracer Bullets**: Write ONE failing test for ONE behavior -> write minimal code to pass -> refactor -> repeat.

## TDD Workflow for Python 3.12 (`pytest`) & C++23 (`GoogleTest` / `Catch2`)

### 1. Plan Behavior & Interfaces
- Define public function/class contracts before coding.
- Align terminology with domain models (`CONTEXT.md`).
- Ensure dependencies are injected via interfaces/protocols.

### 2. Tracer Bullet (First Red-Green Step)
```
RED:   Write minimal test for first core behavior -> test fails
GREEN: Write minimal code to satisfy test -> test passes
```

### 3. Incremental Expansion
- One test at a time.
- Write only enough code to turn the current test green.
- Never anticipate speculative future requirements.

### 4. Refactoring Gate
- **Never refactor while RED.** Always reach GREEN first.
- Extract duplicated logic.
- Deepen module boundaries (hide complexity behind clean seams).
- Re-run test suite after every refactoring step:
  ```bash
  # Python
  uv run pytest tests/
  # C++
  ninja -C build && ctest --test-dir build
  ```

## Reference Guides
- Test writing patterns & assertions: `references/tests.md`
- Seams and mock/fake guidelines: `references/mocking.md`
