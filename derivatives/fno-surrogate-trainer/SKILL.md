---
name: fno-surrogate-trainer
description: >-
  Training procedures for Fourier Neural Operators (FNO) using Sobolev H1 norm loss,
  Greek sensitivity matching (Delta, Vega), reflective mirror padding, and active learning
  guided by ensemble variance.
---

# Fourier Neural Operator (FNO) Training & Active Learning

This skill details the exact training regimen required to produce high-accuracy, Greek-consistent neural surrogates for derivatives pricing.

---

## 1. Sobolev $H^1$ Regularized Loss

Standard $L^2$ MSE loss matches prices well on average, but leaves high-frequency spatial oscillations in implied volatility derivatives ($\Delta = \partial_K \sigma$ and $\mathcal{V} = \partial_T \sigma$).

### The Sobolev Loss Formulation
$$\mathcal{L}_{\text{Sobolev}} = \| \hat{\sigma} - \sigma \|^2_{L^2} + \lambda_k \left\| \frac{\partial \hat{\sigma}}{\partial k} - \frac{\partial \sigma}{\partial k} \right\|^2_{L^2} + \lambda_T \left\| \frac{\partial \hat{\sigma}}{\partial T} - \frac{\partial \sigma}{\partial T} \right\|^2_{L^2}$$

```python
import torch

def sobolev_h1_loss(pred_iv: torch.Tensor, target_iv: torch.Tensor, lambda_k: float = 0.1, lambda_T: float = 0.1):
    # L2 value error
    l2_err = torch.mean((pred_iv - target_iv) ** 2)
    
    # Finite differences along strike (k) and maturity (T)
    d_k_pred = pred_iv[:, :, 1:] - pred_iv[:, :, :-1]
    d_k_targ = target_iv[:, :, 1:] - target_iv[:, :, :-1]
    grad_k_err = torch.mean((d_k_pred - d_k_targ) ** 2)
    
    d_T_pred = pred_iv[:, 1:, :] - pred_iv[:, :-1, :]
    d_T_targ = target_iv[:, 1:, :] - target_iv[:, :-1, :]
    grad_T_err = torch.mean((d_T_pred - d_T_targ) ** 2)
    
    return l2_err + lambda_k * grad_k_err + lambda_T * grad_T_err
```

---

## 2. Uncertainty-Guided Active Learning

To minimize expensive Monte Carlo simulation calls in rough volatility spaces ($H < 0.1$):
1. Maintain an ensemble of 3-5 lightweight FNO models.
2. Generate candidate parameter vectors via Latin Hypercube Sampling (LHS).
3. Compute the variance of ensemble predictions across candidates:
   $$\text{Uncertainty}(\theta) = \frac{1}{M}\sum_{m=1}^M \left( \hat{\sigma}_m(\theta) - \bar{\sigma}(\theta) \right)^2$$
4. Query the ground-truth CUDA fractional Monte Carlo generator only for the top-K highest variance parameter samples.
5. Retrain the ensemble incrementally until validation MSE $< 10^{-4}$.
