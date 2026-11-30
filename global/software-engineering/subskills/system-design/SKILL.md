---
name: system-design
description: >-
  Architect scalable distributed systems, load balancing, caching tiers, database
  sharding, and capacity estimation. Use when designing high-throughput services
  or evaluating microservice tradeoffs.
---

# System Design Framework

A structured methodology for architecting large-scale, highload distributed systems.

## Core Principle
**Start with requirements and scale, not premature solutions.** Establish throughput (QPS), latency SLA (p99), storage requirements, and read/write ratios before selecting database engines or topology.

## The 4-Step Design Process
1. **Scope & Clarify (Step 1)**: Define functional APIs, non-functional SLAs, and constraints.
2. **High-Level Topology (Step 2)**: Propose clients, load balancers, caching layers, application services, and persistent stores.
3. **Deep Dive (Step 3)**: Deepen critical bottlenecks (partitioning schemes, consensus, replication, backpressure, lock-free queues).
4. **Wrap-up & Operational Tradeoffs (Step 4)**: Identify single points of failure (SPOFs), failure modes, metrics, and disaster recovery.

## Hardware & Estimation Benchmarks
- L1 cache reference: ~0.5 ns
- Main memory reference: ~100 ns
- NVMe SSD read: ~10–100 µs
- Datacenter roundtrip: ~0.5 ms
- WAN / cross-region roundtrip: ~50–150 ms

## Modular Architecture References
- 4-step design walkthrough: `references/four-step-process.md`
- Database sharding, partitioning & replication: `references/database-scaling.md`
- Capacity estimation formulas: `references/estimation-numbers.md`
- Circuit breakers, bulkheads & operational resilience: `references/reliability-operations.md`
- Common architectural patterns (URL shortener, rate limiter, chat): `references/common-designs.md`
- Distributed primitives (load balancers, CDNs, caches): `references/building-blocks.md`
