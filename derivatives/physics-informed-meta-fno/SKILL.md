---
name: physics-informed-meta-fno
description: >-
  Physics-Informed Meta-Learning FNO (PI-M-FNO) for real-time crisis adaptation (<10ms),
  GPU finite difference Dupire PDE residuals, frozen core + adaptive output head,
  and Reptile / FOMAML meta-learning.
---

# Physics-Informed Meta-Learning FNO (PI-M-FNO)

This skill covers the implementation of meta-learning architectures that adapt neural volatility surrogates to stressed, unseen market regimes in $< 10\text{ ms}$ (1–2 gradient steps) while enforcing the Dupire Local Volatility PDE.

---

## 1. Fast Crisis Adaptation Architecture

When severe shocks hit (e.g. market crash, flash crashes), static offline surrogates collapse due to Out-Of-Distribution (OOD) shift. Full retraining takes hours.

**PI-M-FNO Solution**:
1. **Frozen Spectral Core**: The heavy 2D Fourier convolution layers act as a pre-trained dictionary of option surface basis shapes and remain completely frozen during online adaptation.
2. **Adaptive Output Head**: Only the final projection MLP weights and coordinate scaling layers ($\sim 5\%$ of parameters) are updated online.
3. **Execution Speed**: 1–2 gradient steps on GPU take $< 8\text{ ms}$, enabling real-time intra-day adaptation.

---

## 2. GPU-Fused Finite Difference Dupire PDE Loss

Rather than using slow, memory-intensive Automatic Differentiation (which explodes VRAM across thousands of grid points), evaluate the Dupire Local Volatility PDE using high-order finite differences:

$$\mathcal{L}_{\text{PDE}} = \frac{1}{N_K N_T} \sum_{i,j} \left| \frac{\partial C}{\partial T} - \frac{1}{2} \sigma_{\text{loc}}^2(K_i, T_j) K_i^2 \frac{\partial^2 C}{\partial K^2} + (r_j - q_j) K_i \frac{\partial C}{\partial K} + q_j C \right|^2$$

### Discretization Stencils
- $\frac{\partial C}{\partial T}$: Forward difference along maturity $T$.
- $\frac{\partial C}{\partial K}$: Central difference $\frac{C_{i+1, j} - C_{i-1, j}}{2 \Delta K}$.
- $\frac{\partial^2 C}{\partial K^2}$: Second central difference $\frac{C_{i+1, j} - 2C_{i, j} + C_{i-1, j}}{\Delta K^2}$.

All stencils are implemented via fused 2D convolution (`torch.nn.functional.conv2d`) with fixed kernel weights, executing in $< 0.2\text{ ms}$ on GPU.

---

## 3. Reptile Meta-Optimization Loop

Meta-parameters $\phi$ are trained across historical stress scenarios (Covid-19, Lehman, SVB crash) via the first-order Reptile algorithm:

1. Sample a market stress task $\tau \sim \mathcal{T}$ with target quotes $C_\tau$.
2. Clone initialization: $\theta_0 = \phi$.
3. Perform $k$ inner adaptation steps: $\theta_k = \theta_{k-1} - \alpha \nabla_\theta (\mathcal{L}_{\text{mkt}} + \lambda \mathcal{L}_{\text{PDE}})$.
4. Meta-update: $\phi \leftarrow \phi + \epsilon (\theta_k - \phi)$.
