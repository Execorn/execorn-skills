---
name: gpu-kernel-fusion-cudagraphs
description: >-
  Best practices for GPU optimization, Triton kernel fusion with torch.compile(mode="reduce-overhead"),
  Structure of Arrays (SoA) layout, warp-aligned block-tiled quasi-random simulation,
  and preventing CUDAGraphs static buffer memory corruption.
---

# GPU Kernel Fusion & CUDAGraphs Guardrails

This skill specifies high-performance GPU optimization strategies for Monte Carlo path simulation, FNO surrogate evaluation, and differentiable calibration on NVIDIA hardware.

---

## 1. The CUDAGraphs Static Buffer Invariant (CRITICAL)

### The Defect
Compiling functions with `@torch.compile(mode="reduce-overhead")` creates static memory buffers. In iterative loops or backward autograd passes, PyTorch reuses these static addresses before dependent operations finish, causing silent data corruption and `NaN` gradients.

### The Guardrail
Always return `.clone()` from compiled functions that run iteratively or inside autograd:

```python
import torch

@torch.compile(mode="reduce-overhead")
def _fused_euler_maruyama_step(S: torch.Tensor, V: torch.Tensor, dW_S: torch.Tensor, dW_V: torch.Tensor, dt: float, kappa: float, theta: float, xi: float):
    V_next = torch.clamp(V + kappa * (theta - V) * dt + xi * torch.sqrt(torch.clamp(V, min=1e-8)) * dW_V, min=0.0)
    S_next = S * torch.exp((-0.5 * V) * dt + torch.sqrt(torch.clamp(V, min=1e-8)) * dW_S)
    
    # MANDATORY: Prevent CUDAGraph static buffer overwrite
    return S_next.clone(), V_next.clone()
```

---

## 2. Structure of Arrays (SoA) vs Array of Structures (AoS)

- **Do NOT** store paths as interleaved multi-column tensors `[Paths, 3]` containing `(S, V, D)`.
- **DO** store states as separate contiguous 1D/2D tensors:
  ```python
  # SoA Layout (Coalesced 128-byte memory access across warps)
  spot = torch.empty(N_paths, dtype=torch.float32, device="cuda")
  var  = torch.empty(N_paths, dtype=torch.float32, device="cuda")
  disc = torch.empty(N_paths, dtype=torch.float32, device="cuda")
  ```

---

## 3. Block-Tiled Quasi-Random Buffer Alignment

For multi-factor Monte Carlo simulation:
- Reorder quasi-random Sobol sequences from dimension-major `[d, PATHS]` to block-tiled buffers `[N, B]` with `B = 4096`.
- Ensures warp threads access contiguous memory segments simultaneously without bank conflicts.

---

## 4. Pairwise Distance Acceleration via GEMM

When computing distances $(S_i - K_j)^2$ in Nadaraya-Watson kernel density estimators or particle filters:
- **Do NOT** use broadcast subtraction `(S[:, None] - K[None, :]) ** 2` ($O(N \cdot M)$ memory allocations).
- **DO** expand $(S_i - K_j)^2 = S_i^2 + K_j^2 - 2 S_i K_j$ and use `torch.addmm` to execute on cuBLAS Tensor Cores.
