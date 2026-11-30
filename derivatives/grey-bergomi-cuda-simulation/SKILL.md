---
name: grey-bergomi-cuda-simulation
description: >-
  High-performance GPU simulation of the Grey Rough Bergomi (gRB) model:
  parallelized Mittag-Leffler series expansions on CUDA shared memory,
  circulant embedding path generation via cuFFT, and joint SPX+VIX smile calibration.
---

# Grey Rough Bergomi (gRB) CUDA Simulation & Calibration

This skill details the exact mathematical equations and CUDA acceleration protocols for simulating generalized grey Brownian motion (ggBm) and calibrating the Grey Rough Bergomi model.

---

## 1. Mathematical Formulation

The Grey Rough Bergomi (gRB) model (Jacquier et al., 2025) generalizes rough Bergomi to simultaneously fit the steep upward skew of VIX options and SPX options:

$$V_t = \xi_0(t) \mathcal{E}_\beta\left( \eta W_t^{H, \beta} \right)$$

where:
- $W_t^{H, \beta} \overset{d}{=} \sqrt{M_\beta} W_t^H$ is a **generalised grey Brownian motion**.
- $W_t^H$ is a fractional Brownian motion with Hurst index $H \in (0, 0.5)$.
- $M_\beta$ is an independent positive random variable following a Mainardi-Wright distribution with parameter $\beta \in (0, 1]$.
- $\mathcal{E}_\beta(z) = \sum_{k=0}^\infty \frac{z^k}{\Gamma(\beta k + 1)}$ is the **Mittag-Leffler function**.

When $\beta = 1$, the Mainardi-Wright scaling degenerates to $M_1 = 1$, the Mittag-Leffler function becomes the standard exponential $\exp(z)$, and gRB collapses to the standard rough Bergomi model.

---

## 2. CUDA Mittag-Leffler Series Kernel

Because evaluating $\mathcal{E}_\beta(z)$ on CPU via SciPy is prohibitively slow ($>100\text{ ms}$ per path batch), we evaluate the truncated series in parallel on GPU:

$$\mathcal{E}_\beta(z) \approx \sum_{k=0}^{K_{\text{trunc}}} \frac{z^k}{\Gamma(\beta k + 1)}$$

### CUDA Implementation Rules
1. Precompute $\ln \Gamma(\beta k + 1)$ for $k \in [0, K_{\text{trunc}}]$ into GPU **Shared Memory** (`__shared__`) to eliminate repeated transcendental operations.
2. Accumulate terms in log-space $\ln(\text{term}_k) = k \ln|z| - \ln \Gamma(\beta k + 1)$ to prevent 32-bit floating-point overflow for large $z$.
3. Truncate dynamically when $|\text{term}_k| < \text{tol} \cdot |\text{sum}|$ (default $\text{tol} = 10^{-7}$, $K_{\text{trunc}} \le 120$).

---

## 3. Circulant Embedding Path Simulation via cuFFT

Simulate the increments of $W_t^H$ in $O(N \log N)$ time using the Wood and Chan (1994) circulant embedding algorithm:

1. Construct the fractional autocovariance vector $\mathbf{R} \in \mathbb{R}^N$:
   $$R_j = \frac{1}{2}\left( |j+1|^{2H} - 2|j|^{2H} + |j-1|^{2H} \right), \quad j = 0, \dots, N-1$$
2. Embed $\mathbf{R}$ into a circulant vector $\mathbf{C} \in \mathbb{R}^{2N}$:
   $$\mathbf{C} = [R_0, R_1, \dots, R_{N-1}, 0, R_{N-1}, \dots, R_1]$$
3. Compute eigenvalues $\boldsymbol{\Lambda} = \text{FFT}(\mathbf{C})$ using `torch.fft.rfft` or `cuFFT`.
4. Clamp any numerical negative eigenvalues $\Lambda_k = \max(\Lambda_k, 0.0)$.
5. Multiply by complex Gaussian noise $Z_k \sim \mathcal{CN}(0, 1)$ and perform Inverse FFT (`torch.fft.irfft`) to generate exact fractional paths.
