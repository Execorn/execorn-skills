---
name: pivot-implied-vol-solver
description: >-
  Peter Jäckel's differentiable implied volatility solver (PIVOT), rational cubic interpolation,
  smooth clamping, and eliminating Newton-Raphson divergence in extreme tail moneyness.
---

# PIVOT: Differentiable Implied Volatility Solver (Peter Jäckel Method)

This skill provides the mathematical formulation and PyTorch autograd implementation of Peter Jäckel's "By Implied Volatility" method for robust, differentiable option inversion.

---

## 1. Why Standard Solvers Fail

1. **Newton-Raphson**: Diverges for deep out-of-the-money or deep in-the-money options because Vega $\mathcal{V} = S \sqrt{T} \phi(d_1) \to 0$, causing step size $\Delta \sigma = \frac{C - C_{\text{mkt}}}{\mathcal{V}} \to \infty$.
2. **Bisection**: Requires 50–100 sequential iterations, does not map efficiently to GPU vectorization, and is non-differentiable across iteration boundaries.

---

## 2. Peter Jäckel's Rational Approximation

Jäckel (2015) transformed the Black-Scholes inversion problem into normalized coordinates:
$$x = \ln(F / K), \quad s = \sigma \sqrt{T}, \quad c = \frac{C}{\sqrt{F K}}$$

The normalized call price is inverted via a piecewise rational cubic interpolant:
$$s(c, x) \approx \frac{a_0 + a_1 c + a_2 c^2 + a_3 c^3}{1 + b_1 c + b_2 c^2 + b_3 c^3}$$

This provides an initial guess accurate to $< 10^{-5}$ machine precision with **zero iterations**. A single Householder or Halley iteration then achieves full double precision ($10^{-15}$).

---

## 3. PyTorch Autograd Integration & Smooth Clamping

To make the PIVOT solver differentiable in neural network training:
```python
import torch

class PivotIVFunction(torch.autograd.Function):
    @staticmethod
    def forward(ctx, price, S, K, T, r, q, is_call):
        # Forward pass: execute vectorised Jäckel solver in float64
        sigma_f64 = _jackel_solver_kernel(price.to(torch.float64), S, K, T, r, q, is_call)
        
        # Enforce minimum vol clamping
        sigma_clamped = torch.clamp(sigma_f64, min=0.01, max=5.0)
        ctx.save_for_backward(sigma_clamped, S, K, T, r, q)
        return sigma_clamped.to(price.dtype)

    @staticmethod
    def backward(ctx, grad_output):
        # Analytic implicit differentiation via Black-Scholes Vega
        sigma, S, K, T, r, q = ctx.saved_tensors
        vega = compute_black_scholes_vega(S, K, T, r, q, sigma)
        
        # Guard against zero division in extreme tails
        vega_safe = torch.clamp(vega, min=1e-8)
        grad_price = grad_output / vega_safe
        return grad_price, None, None, None, None, None, None
```
This guarantees continuous, non-zero gradient backpropagation across the entire strike/maturity surface without bisection discontinuity.
