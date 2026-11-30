---
name: domain-modeling
description: >-
  Build and sharpen domain models, ubiquitous language, and architectural decision records.
  Challenges contradictory terms, enforces invariants, and records ADRs.
---

# Domain Modeling & Ubiquitous Language

Actively build and sharpen the project's domain model as code evolves. Establish crisp terminology, challenge ambiguous language, and record architectural decisions.

## Workspace Conventions

- **Single Context**:
  ```
  ├── CONTEXT.md
  └── docs/adr/
      ├── 0001-event-bus-choice.md
      └── 0002-memory-allocator.md
  ```
- **Multiple Bounded Contexts**: Documented via `CONTEXT-MAP.md` pointing to sub-modules.

## Active Modeling Rules

1. **Challenge Against the Glossary**:
   When terminology conflicts with `CONTEXT.md`, resolve it immediately before writing code.
2. **Sharpen Overloaded Concepts**:
   Distinguish subtly different entities (e.g. `ClientConnection` vs `SessionSession` in networking; `TensorBuffer` vs `ArrayView` in ML).
3. **Cross-Reference Code with Model**:
   Check if data structures enforce the stated invariants. If a domain concept allows partial states, reflect that in `std::expected` / `Result` types.
4. **Maintain `CONTEXT.md`**:
   Keep `CONTEXT.md` strictly focused on ubiquitous language and business invariants without cluttering it with transient implementation scratchpads.
5. **Architectural Decision Records (ADRs)**:
   Offer ADRs only when decisions are:
   - Hard to reverse (high migration cost).
   - Non-obvious without context (future engineers would question the choice).
   - The result of concrete engineering trade-offs.

## Reference Formats
- Glossary structure: `references/CONTEXT-FORMAT.md`
- ADR structure: `references/ADR-FORMAT.md`
