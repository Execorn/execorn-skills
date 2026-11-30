---
name: differentiable-dxva-hedging
description: >-
  End-to-end differentiable pricing, calibration, and deep hedging (D-XVA) with LSTM policy networks,
  non-linear transaction cost penalties, and realized portfolio variance backpropagation.
---

# D-XVA: End-to-End Differentiable Calibration & Deep Hedging

This skill defines the architecture for unifying model calibration and multi-step portfolio hedging into a single end-to-end differentiable computational graph.

---

## 1. The D-XVA Concept

Traditional quantitative desks calibrate models solely to match option prices, then calculate Delta hedges separately. This leads to hedge instability when calibration fits noisy, illiquid strikes.

In **D-XVA**, we backpropagate the **realized portfolio hedging loss** directly into the calibration parameters $\theta$, forcing the calibrator to select parameters that yield minimal hedging variance and transaction slippage.

```
Market Quotes C_mkt ──► [Differentiable Calibrator] ──► θ_calib
                              │
                              ▼
                       [Pricing FNO Layer] ──► C_pred(K, T)
                              │
                              ▼
                       [PIVOT IV Layer] ──► σ_implied
                              │
                              ▼
                       [LSTM Hedging Policy] ──► δ_t
                              │
                              ▼
                   [Realized Portfolio P&L] ──► Var(Π_T) + Costs
                              │
      Gradients backpropagate through all layers (∂Var / ∂θ)
```

---

## 2. Non-Linear Transaction Cost Formulation

Real markets feature proportional bid-ask spreads and quadratic market impact:

$$\text{Cost}_t = c_{\text{prop}} |\Delta \delta_t| S_t + c_{\text{impact}} (\Delta \delta_t)^2 S_t$$

- $c_{\text{prop}}$: Linear half-spread (e.g. 5–10 bps).
- $c_{\text{impact}}$: Quadratic price impact coefficient penalizing sudden large volume rebalancing.

The realized portfolio value at maturity $T$ is:
$$\Pi_T = - \text{Payoff}(S_T) + \delta_0 S_0 + \sum_{t=0}^{T-1} \delta_t (S_{t+1} - S_t) - \sum_{t=0}^T \text{Cost}_t$$

---

## 3. Loss Function & Gradient Backpropagation

The combined objective minimizes both calibration pricing error and hedging risk:

$$\mathcal{L}_{\text{D-XVA}} = \mathcal{L}_{\text{price}}(\theta) + \lambda_{\text{hedge}} \left( \mathbb{E}[-\Pi_T] + \frac{\gamma}{2} \text{Var}(\Pi_T) \right)$$

where $\gamma$ is the risk-aversion coefficient and $\lambda_{\text{hedge}}$ controls the trade-off between market fit and hedging stability.
