---
name: quant-math-hardening
description: >-
  Enforce mathematical hardening, Durrleman singularity clamping (min vol >= 0.01),
  float64 precision layers for Riccati ODEs and Black-Scholes inversion, and deterministic
  no-arbitrage projections in quantitative derivative pricing models.
---

# Quant Math Hardening & Singularity Defense

This skill provides mandatory numerical safeguards for implementing, auditing, and debugging quantitative volatility models and derivative pricing engines.

---

## 1. Durrleman Singularity Clamping

### Problem
In implied volatility solvers (such as bisection, Newton-Raphson, or differentiable PIVOT), when total implied variance $w = \sigma^2 T \to 0$ or strike $K \to S$, derivative calculations like $\frac{\partial w}{\partial K}$ divide by near-zero quantities, generating `NaN` values that permanently corrupt neural network gradient updates.

### Protocol
Always clamp the output volatility tensor to a strict minimum threshold of $0.01$ (100 bps):
```python
import torch

def clamp_implied_vol(iv: torch.Tensor, min_vol: float = 0.01, max_vol: float = 5.0) -> torch.Tensor:
    """Clamps implied volatility to strictly positive, numerically safe bounds."""
    return torch.clamp(iv, min=min_vol, max=max_vol)
```

---

## 2. Double Precision (`float64`) Numerical Layers

### Problem
Cumulative operations such as numerical integration of Riccati ODEs (in rough Heston), Fourier-COS characteristic function integration, and Black-Scholes inversion accumulate rounding errors in single precision (`float32`), leading to artificial negative densities and arbitrage violations.

### Protocol
1. Cast input parameters to `torch.float64` before entering the numerical pricer.
2. Perform all inner Riccati / Fourier / PDE operations in double precision.
3. Cast output values back to `torch.float32` at the tensor boundary.

```python
def robust_riccati_solve(params: torch.Tensor, grid: torch.Tensor) -> torch.Tensor:
    params_d = params.to(torch.float64)
    grid_d = grid.to(torch.float64)
    
    # Internal high-precision integration
    result_d = _inner_fractional_ode(params_d, grid_d)
    
    return result_d.to(torch.float32)
```

---

## 3. Deterministic No-Arbitrage Projection

Every generated or calibrated implied volatility surface must satisfy:
1. **Calendar Arbitrage**: Monotonically non-decreasing total variance across maturities:
   $$\partial_T w(k, T) \ge 0 \implies w(k, T_2) \ge w(k, T_1) \quad \forall T_2 > T_1$$
2. **Butterfly Arbitrage**: Non-negative risk-neutral probability density (Durrleman condition):
   $$g(k) = \left(1 - \frac{k w'}{2w}\right)^2 - \frac{w'^2}{4}\left(\frac{1}{w} + \frac{1}{4}\right) + \frac{w''}{2} \ge 0$$
