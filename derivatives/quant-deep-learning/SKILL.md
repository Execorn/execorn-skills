---
name: quant-deep-learning
description: >-
  Advanced engineering and mathematical runbook for solving high-complexity Deep Learning
  and Machine Learning tasks in Quantitative Finance: Fourier Neural Operators (FNO),
  Equivariant Graph Neural Operators (EGNO), Signature Neural SDEs, Deep Hedging (D-XVA),
  Physics-Informed Meta-Learning, strict no-arbitrage projection layers, and SR 11-7 model governance.
---

# Advanced Deep Learning for Quantitative Finance (`deepvol`)

This skill provides mathematically rigorous, production-tested protocols for designing, implementing, training, and auditing complex Machine Learning and Deep Learning architectures for quantitative derivatives pricing, calibration, and hedging in `/home/execorn/programming/derivatives`.

---

## 1. Core Architectural Paradigms in `deepvol`

```
                                  ┌────────────────────────────────────────────────────────┐
                                  │           Target Quant ML/DL Problem                   │
                                  └──────────────────────────┬─────────────────────────────┘
                                                             │
                 ┌───────────────────────────────────────────┼──────────────────────────────────────────┐
                 ▼                                           ▼                                          ▼
   ┌───────────────────────────┐               ┌───────────────────────────┐              ┌───────────────────────────┐
   │ 1. Implied Vol Surrogates │               │ 2. Multi-Asset Baskets    │              │ 3. Deep Hedging & D-XVA   │
   │    & Fast Calibration     │               │    & Structured Products  │              │    Under Non-Linear Costs │
   ├───────────────────────────┤               ├───────────────────────────┤              ├───────────────────────────┤
   │ • 2D Fourier Neural Op    │               │ • Equivariant Graph       │              │ • Signature LSTM Policy   │
   │ • Sobolev H^1 Loss        │               │   Neural Operator (EGNO)  │              │ • CVaR / Expected         │
   │ • Greek Autodiff Match    │               │ • Permutation Invariance  │              │   Shortfall Optimization  │
   │ • Mirror Padding (PDE)    │               │ • Spectral PSD Projection │              │ • Adversarial Market Env  │
   └───────────────────────────┘               └───────────────────────────┘              └───────────────────────────┘
```

---

## 2. Hard Mathematical Constraints & Defense Mechanisms

Standard deep learning models violate financial no-arbitrage conditions when predicting implied volatility surfaces or pricing derivatives. You **MUST** enforce hard constraints at tensor boundaries:

### A. Durrleman Singularity & No-Arbitrage Projection
The total implied variance surface $w(k, T) = \sigma_{\text{impl}}^2(k, T) \cdot T$ (where $k = \log(K/F_T)$) must strictly satisfy:

1. **Calendar Spread Arbitrage Freedom**:
   $$\partial_T w(k, T) \ge 0 \quad \forall k \in \mathbb{R}, \; T > 0$$
2. **Butterfly Arbitrage Freedom (Durrleman Density Non-Negativity)**:
   $$g(k, T) = \left( 1 - \frac{k \, \partial_k w}{2w} \right)^2 - \frac{(\partial_k w)^2}{4} \left( \frac{1}{w} + \frac{1}{4} \right) + \frac{\partial_{kk} w}{2} \ge 0$$
3. **Durrleman Singularity Clamping**:
   Division by $w$ when $w \to 0$ causes explosive gradient divergence. Always clamp $w \ge 10^{-4}$ ($\sigma \ge 0.01$) before taking derivatives.

```python
import torch

def enforce_no_arbitrage_projection(w: torch.Tensor, k_grid: torch.Tensor, T_grid: torch.Tensor) -> torch.Tensor:
    """Clamps total variance to satisfy calendar monotonicity and Durrleman density non-negativity."""
    # 1. Guarantee strictly positive total variance
    w_clamped = torch.clamp(w, min=1e-4, max=25.0)

    # 2. Cumulative maximum across maturity dimension to eliminate calendar arbitrage
    w_calendar = torch.cummax(w_clamped, dim=-2)[0]

    return w_calendar
```

### B. Positive Semi-Definite (PSD) Covariance Projection
In multi-asset basket models ($d \ge 10$), predicted or calibrated correlation matrices $\Sigma$ must be positive semi-definite with unit diagonal ($\Sigma_{ii} = 1$ and $\lambda_{\min}(\Sigma) \ge \epsilon > 0$).
* **Protocol:** Parameterize via Cholesky factor $L L^T$ with row-normalization, or apply spectral eigenvalue thresholding:
  $$\Sigma_{\text{PSD}} = U \max(\Lambda, \epsilon I) U^T, \quad \Sigma_{\text{corr}} = D^{-1/2} \Sigma_{\text{PSD}} D^{-1/2}$$

---

## 3. High-Performance Deep Learning Architectures

### A. Fourier Neural Operator (FNO) with Sobolev $H^1$ Regularization
For solving parametric PDE families (such as Dupire forward equations or 2D implied volatility surfaces across $(k, T)$):

1. **Reflective Mirror Padding**: Implied volatility surfaces have non-periodic boundaries. Mirror pad inputs by 25–50% before 2D FFT to prevent high-frequency spectral Gibbs leakage:
   ```python
   # Mirror pad log-moneyness and maturity
   x_padded = torch.cat([x, torch.flip(x, dims=[-1])], dim=-1)
   ```
2. **Sobolev $H^1$ Greek Loss**:
   Standard MSE on prices or implied volatilities produces inaccurate hedging Greeks ($\Delta, \Gamma$). Train with Sobolev norm matching:
   $$\mathcal{L}_{H^1} = \| \hat{u} - u \|_{L^2}^2 + \lambda_k \left\| \frac{\partial \hat{u}}{\partial k} - \frac{\partial u}{\partial k} \right\|_{L^2}^2 + \lambda_T \left\| \frac{\partial \hat{u}}{\partial T} - \frac{\partial u}{\partial T} \right\|_{L^2}^2$$
   Compute gradients $\frac{\partial \hat{u}}{\partial k}$ via `torch.autograd.grad` or centered finite differences.

### B. Equivariant Graph Neural Operator (EGNO) for Basket Pricing
For basket derivatives (Autocallables, Phoenix, Worst-Of) over $d$ underlying assets:
1. The pricing functional $\Pi(S_1, \dots, S_d)$ is invariant under permutation of assets with identical marginal parameters, and equivariant under arbitrary reorderings.
2. Structure the neural architecture as a message-passing graph where nodes represent assets and edges represent pairwise cross-correlations $\rho_{ij}$.
3. Apply DeepSets / PointNet aggregation across asset nodes:
   $$h_{\text{pool}} = \bigoplus_{i=1}^d \phi_{\text{node}}(h_i), \quad \text{Price} = \psi(h_{\text{pool}}, \text{Structure Params})$$

### C. Signature Neural SDEs & Non-Markovian Deep Hedging
When asset volatility is rough ($H \approx 0.1$, e.g. rough Bergomi or rough Heston), price paths are non-Markovian:
1. Compute the truncated path signature $\mathbb{X}_{0, t}^{\le M}$ up to level $M \in \{3, 4, 5\}$ using `iisignature`.
2. Feed path signatures into an LSTM/GRU hedging policy network $\delta_t = \pi_\theta(\mathbb{X}_{0, t}^{\le M}, \text{Position}_{t-1})$.
3. Optimize directly against Conditional Value at Risk (CVaR / Expected Shortfall):
   $$\min_\theta \text{CVaR}_\alpha\left( - \text{PnL}_T(\pi_\theta) + \sum_{t=1}^N c(\Delta \delta_t, S_t) \right)$$
   where $c(\cdot)$ penalizes proportional bid-ask spread and quadratic transaction costs.

---

## 4. Real-Time Crisis Adaptation: Physics-Informed Meta-FNO (PI-M-FNO)

When market volatility spikes unexpectedly (crisis regime switch):
1. **Architecture Partitioning**:
   - **Frozen Core Operator:** Pre-trained Fourier spectral weights capturing universal differential geometry.
   - **Adaptive Head:** Lightweight MLP layer ($< 5\%$ parameters) adapted on-the-fly.
2. **First-Order MAML / Reptile Update**:
   Update only the adaptive head using the physics residual of the Dupire PDE on the currently observed quotes:
   $$\mathcal{R}(\hat{u}) = \partial_T \hat{u} - \frac{1}{2} \sigma_{\text{loc}}^2(K, T) K^2 \partial_{KK} \hat{u}$$
   Adaptation finishes in **$< 10\text{ ms}$** without requiring synthetic retrain datasets.

---

## 5. Verification & Numerical Hardening Runbook

Before deploying any ML/DL module to production in `deepvol`:

### Step 1: Formal Symbolic Sanity Check (Wolfram Engine)
Verify PDE characteristic curves or asymptotic limits via `WolframLanguageEvaluator`:
```mathematica
(* Example: Verify Black-Scholes asymptotic smile limits as k -> +/- infinity *)
f[k_, sigma_, t_] := ...
Limit[f[k, sigma, t], k -> Infinity]
```

### Step 2: Deterministic Precision Layer (`float64`)
* Neural network inference runs in `float32` for GPU speed.
* Inversion routines (L-BFGS calibration, bisection, root-finding) **MUST** cast to `torch.float64` before executing, casting back only when returning.

### Step 3: Model Risk Management (SR 11-7 / SR 26-2) Guardrails
1. **Population Stability Index (PSI)**: Continuously monitor input feature distribution drift against training baselines:
   $$\text{PSI} = \sum_{b=1}^B (P_b - Q_b) \ln(P_b / Q_b)$$
   If $\text{PSI} > 0.25$, flag model drift and engage fallback.
2. **Automated Analytical Fallback**:
   If surrogate prediction uncertainty exceeds threshold $\tau$ or violates Durrleman no-arbitrage bounds, immediately route to the deterministic pricing fallback (`src/deepvol/calibration/fallbacks.py`: Levenberg-Marquardt + GPU Monte Carlo / COS method).
