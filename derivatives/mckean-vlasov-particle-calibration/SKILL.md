---
name: mckean-vlasov-particle-calibration
description: >-
  Particle calibration of McKean-Vlasov Local Stochastic Volatility (MLSV) models,
  Nadaraya-Watson conditional expectation kernel estimation, RKHS Gaussian ridge regression,
  and memory-coalesced GPU particle simulation.
---

# McKean-Vlasov SDE (MLSV) Particle Calibration

This skill details the calibration of Local Stochastic Volatility (LSV) models where the local volatility function depends on the cross-sectional distribution of simulated particles.

---

## 1. The McKean-Vlasov SDE Formulation

The McKean-Vlasov Local Stochastic Volatility process is:

$$d S_t = (r - q) S_t dt + \lambda(S_t, t) \sqrt{V_t} S_t dW_t^S$$
$$d V_t = \kappa(\theta - V_t) dt + \xi \sqrt{V_t} dW_t^V$$
$$d\langle W^S, W^V \rangle_t = \rho dt$$

To exactly match the market implied volatility surface, Gyöngy's lemma dictates that the leverage function $\lambda(K, t)$ must satisfy:

$$\lambda^2(K, t) = \frac{\sigma_{\text{Dup}}^2(K, t)}{\mathbb{E}[V_t \mid S_t = K]}$$

where $\sigma_{\text{Dup}}(K, t)$ is the Dupire local volatility and $\mathbb{E}[V_t \mid S_t = K]$ is the conditional expectation of variance given spot.

---

## 2. Conditional Expectation Estimation on GPU

To evaluate $\mathbb{E}[V_t \mid S_t = K]$ over $N_p = 50{,}000$ particles:

### 2.1. Nadaraya-Watson Kernel Density Estimator (KDE)
$$\hat{\mathbb{E}}[V_t \mid S_t = K] = \frac{\sum_{i=1}^{N_p} V_t^{(i)} \mathcal{K}_h(S_t^{(i)} - K)}{\sum_{i=1}^{N_p} \mathcal{K}_h(S_t^{(i)} - K)}$$

- Gaussian kernel: $\mathcal{K}_h(u) = \exp\left(-\frac{u^2}{2 h^2}\right)$.
- Bandwidth selection: Silverman's rule of thumb $h_t = 1.06 \cdot \hat{\sigma}(S_t) \cdot N_p^{-1/5}$.

### 2.2. Fast GEMM Computation
To avoid $O(N_p \cdot N_K)$ intermediate allocations, expand $(S_t^{(i)} - K_j)^2 = (S_t^{(i)})^2 + K_j^2 - 2 S_t^{(i)} K_j$ and compute via `torch.addmm` on Tensor Cores.

---

## 3. Regularized RKHS Alternative (Reproducing Kernel Hilbert Space)

When sample paths exhibit sparse tails (extreme out-of-the-money options), standard KDE produces high variance. The RKHS Gaussian ridge regression solves:

$$\min_{f \in \mathcal{H}} \frac{1}{N_p} \sum_{i=1}^{N_p} \left( V_t^{(i)} - f(S_t^{(i)}) \right)^2 + \gamma \| f \|_{\mathcal{H}}^2$$

providing globally smooth conditional variance curves without boundary singularities.
