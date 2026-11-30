---
name: codebase-design
description: >-
  Design deep modules and clean seams based on Ousterhout's philosophy.
  Maximizes interface leverage, hides implementation complexity, and ensures testability.
---

# Codebase Design: Deep Modules & Seams

Design **deep modules**: significant behavior behind a minimal, clean interface, placed at a rigorous seam, testable through that interface.

## Glossary

- **Module**: An interface and an implementation. Scale-agnostic: a function, class, template, or subsystem.
- **Interface**: Everything a caller must know to use the module correctly: type signatures, invariants, ordering constraints, error modes, and concurrency guarantees.
- **Implementation**: The hidden internal mechanism inside the module.
- **Depth**: Leverage at the interface: the amount of capability a caller gains per unit of interface complexity.
- **Seam**: A location where behavior can be altered without editing the call site (Michael Feathers).
- **Adapter**: A concrete implementation that satisfies an interface at a seam.
- **Leverage**: Caller benefit: maximum capability with minimal API surface area.
- **Locality**: Maintainer benefit: changes, bug fixes, and invariants are encapsulated in one place.

## Deep vs. Shallow Modules

```
┌─────────────────────────┐
│     Small Interface     │  ← Few methods, simple value parameters, clear contracts
├─────────────────────────┤
│                         │
│   Deep Implementation   │  ← Complex state, caching, concurrency, or algorithms hidden
│                         │
└─────────────────────────┘
```

When evaluating or refactoring an interface, ask:
1. Can methods be combined or eliminated?
2. Can callers be relieved of configuration details?
3. Can internal error handling and retry logic be contained rather than leaked?

## Designing for Testability in C++23 & Python 3.12

1. **Accept dependencies, don't instantiate them inside (Inversion of Control)**:
   ```cpp
   // C++23: Highly testable with template concept or std::function/abstract seam
   template <PaymentGateway Gateway>
   auto process_order(const Order& order, Gateway& gateway) -> std::expected<Receipt, OrderError>;
   ```
   ```python
   # Python 3.12: Testable with Protocol seam
   def process_order(order: Order, gateway: PaymentGatewayProtocol) -> Result[Receipt, OrderError]:
       ...
   ```

2. **Prefer pure transformations over in-place side effects**:
   ```cpp
   // C++23: Return new state instead of mutating caller state
   [[nodiscard]] auto calculate_discount(const Cart& cart) noexcept -> Discount;
   ```

3. **Seam Discipline**:
   - One adapter indicates a hypothetical seam (premature abstraction).
   - Two real adapters (e.g. Production client and In-memory test mock) justify a real seam.

## Reference Guides
- Detailed deepening strategies: `references/DEEPENING.md`
- Multi-variant interface exploration: `references/DESIGN-IT-TWICE.md`
