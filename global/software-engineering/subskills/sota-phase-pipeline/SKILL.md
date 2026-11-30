---
name: sota-phase-pipeline
description: >-
  Enforces a strict 6-Gate Autonomous SOTA Multi-Agent Engineering Pipeline
  (1: Pre-Task SOTA Literature/Web Research Swarm -> 2: Production Implementation ->
  3: Deep Adversarial Code Audit Swarm -> 4: Post-Audit Thorough Remediation ->
  5: Victory Audit & Telemetry Confirmation -> 6: Next Phase Loop). Activate when
  executing multi-phase roadmaps, heavy math/CS tasks, or SOTA systems engineering.
---

# SOTA Phase Pipeline (`sota-phase-pipeline`)

When activated, execute every stage or phase of the roadmap strictly through the following **6-Gate Autonomous Loop**. Never skip a gate, never leave stubs/placeholders, and never advance to the next phase until Gate 5 (Victory Audit Confirmation) passes with zero remaining defects.

```mermaid
flowchart LR
    G1["Gate 1: Deep SOTA Research Swarm\n(Web + arXiv/Scholar/Crossref + Codebase)"]
    G2["Gate 2: Production Implementation\n(Disjoint Workers + Tests + Build Gate)"]
    G3["Gate 3: Adversarial Code Audit Swarm\n(Parallel Line-by-Line Review)"]
    G4["Gate 4: Post-Audit Remediation\n(Fix 100% of Bugs & Bottlenecks)"]
    G5["Gate 5: Victory Audit Confirmation\n(Zero Bugs + All Tests Pass + Live Telemetry)"]
    G6["Gate 6: Phase Transition\n(Update Roadmap & Loop to Gate 1)"]

    G1 --> G2 --> G3 --> G4 --> G5 --> G6
    G6 -->|Next Phase| G1
```

---

## Gate 1 — Pre-Task SOTA Team Research
Before writing or modifying code (or specifications) for a phase:
1. Launch parallel research subagents to investigate **both** the existing codebase interfaces and external SOTA literature/implementations (using `search_web`, `arxiv`, `scholar`, `crossref`, `paper-search` MCPs, and open-source reference architectures).
2. Identify:
   - Exact binary format specifications, protocol invariants, mathematical formulations, and edge cases.
   - SOTA algorithmic designs (zero-copy `mmap`, SIMD AVX2/AVX-512/NEON SoA kernels, GPU compute/FBO pipelines, lock-free/single-issuer `io_uring` patterns, RAM/VRAM minimization).
   - Potential failure modes across OS kernels, GPU drivers, network boundaries, and security sandboxes (`Landlock`/`Seccomp`).

## Gate 2 — Production Implementation
1. Delegate the concrete implementation of the phase to strictly disjoint parallel workers.
2. Enforce strict engineering invariants:
   - Complete, production-grade code — **zero** mock stubs, `TODO` placeholders, or silent error swallowing.
   - Dedicated unit, integration, benchmark, and fuzz tests covering the new phase.
   - Full build and test suite execution.

## Gate 3 — Deep Adversarial Code / Specification Audit Swarm
Immediately after Gate 2 compiles and passes initial tests, deploy a parallel swarm of adversarial auditors (partitioned by subsystem) to perform a ruthless line-by-line review:
1. Hunt for:
   - Memory, file descriptor, GPU handle, and concurrency leaks or races.
   - Buffer overflows, integer overflows, unvalidated inputs, stack overflows on large structs, and Use-After-Free hazards.
   - Missing synchronization fences, schema/trigger mismatches, and CPU/GPU/VRAM bottlenecks.
   - Missed SOTA optimization opportunities.
2. Consolidate all findings into a structured audit report.

## Gate 4 — Post-Audit Thorough Remediation
1. Remediate 100% of the verified bugs, edge cases, inconsistencies, and SOTA optimizations from Gate 3.
2. Every P0, P1, and P2 finding must be resolved completely — no deferrals or partial workarounds.
3. Re-run all compilers, linters, and test suites.

## Gate 5 — Victory Audit Confirmation
1. Run an independent verification pass and empirical telemetry checks to confirm:
   - Every single item from the Gate 3 audit report is verifiably fixed (`0` remaining defects).
   - Build compiles cleanly and 100% of test suites pass.
   - Live runtime telemetry confirms zero leaks and strict adherence to memory/latency budgets.

## Gate 6 — Phase Advancement (Loop Back to Gate 1)
1. Update the roadmap artifact marking the completed phase as **COMPLETED** with verified telemetry metrics.
2. Loop back to **Gate 1** for the next phase in the roadmap until all phases are 100% complete.
