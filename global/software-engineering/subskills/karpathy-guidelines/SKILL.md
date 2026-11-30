---
name: karpathy-guidelines
description: >-
  Andrej Karpathy's behavioral guidelines for LLM coding and ML engineering:
  think before coding, simplicity first, surgical diffs, goal-driven verification,
  and ML training sanity checks.
---

# Karpathy Coding & ML Engineering Guidelines (`karpathy-guidelines`)

Behavioral discipline to eliminate common LLM coding and ML engineering failure modes, synthesized from Andrej Karpathy's software and deep-learning practices.

## 1. Think Before Coding

**Do not assume. Do not hide confusion. Surface trade-offs early.**
* State assumptions explicitly before writing code.
* When multiple valid interpretations exist with different trade-offs, surface them instead of choosing silently.
* If a simpler approach exists than what was requested, point it out concisely.

## 2. Simplicity First

**Write the minimum code that solves the actual problem. Nothing speculative.**
* No unrequested features, configurability, or "future-proof" abstractions.
* No single-use wrapper classes or premature interface hierarchies.
* No defensive error handling for impossible internal states.
* **The Senior Engineer Test**: If 200 lines of code can be expressed clearly in 50 lines, rewrite it into 50 lines.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**
* Do not reformat, rename, or "improve" adjacent code that is orthogonal to the task.
* Match the surrounding module's idioms and conventions.
* Delete imports, variables, or helpers that **your** changes orphaned, but leave pre-existing unrelated dead code untouched (mention it briefly if noteworthy).
* **The Diff Traceability Test**: Every changed line in `git diff` must trace directly to the user's goal.

## 4. Goal-Driven Execution

**Convert imperative tasks into verifiable closed loops:**
* *"Fix bug X"* -> *"Write a reproducer test that fails on X, then apply the minimal fix until it passes."*
* *"Optimize Y"* -> *"Benchmark baseline latency/throughput of Y, apply optimization, verify correctness + speedup."*
* *"Refactor Z"* -> *"Verify all tests pass before and after, with cleaner module depth."*

## 5. ML & High-Performance Training Rules

When building or debugging machine learning pipelines (PyTorch, JAX, CUDA, custom C++ kernels):
1. **Inspect the Raw Data First**: Before touching model architecture, print/visualize actual input tensors, shapes, dtypes, masks, and target distributions to catch silent data corruption or padding bugs.
2. **Build an End-to-End Skeleton First**: Start with the simplest possible model (e.g., linear layer or tiny MLP) and a fixed random seed to verify the data loader, loss computation, evaluation metric, and checkpointing pipeline end to end.
3. **Overfit a Single Batch**: Verify the model can drive training loss to ~0 on a single batch (or 2–4 samples). If it cannot overfit one batch, gradient flow, loss sign, learning rate, or label alignment is broken.
4. **Toggle Regularization Last**: Enable dropout, weight decay, data augmentation, and complex lr schedules only **after** the unregularized model overfits cleanly.
5. **Measure Hardware Throughput Early**: Profile samples/sec, CPU data-loader bottlenecks, and accidental host<->device (`cudaStreamSynchronize` / `.item()`) stalls before launching long training runs.
