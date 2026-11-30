---
name: agno-basket-pricing
description: >-
  Equivariant Graph Neural Operator (EGNO) for multi-asset basket options pricing,
  permutation equivariance across asset indices, graph neural message passing,
  and spectral PSD eigenvalue thresholding.
---

# Equivariant Graph Neural Operator (EGNO) Basket Pricing

This skill defines the architecture and spectral optimization rules for pricing high-dimensional multi-asset basket options using permutation-equivariant graph neural operators.

---

## 1. Permutation Equivariance Invariant

A basket option price on $N$ underlying assets with payoff $\max\left( \sum_{i=1}^N w_i S_i(T) - K, 0 \right)$ is permutation-equivariant with respect to the ordering of the assets.

Standard MLPs and CNNs fail because permuting the input vector changes the output price arbitrarily.
**EGNO Invariant**:
$$\text{Price}(\mathbf{P} \mathbf{S}, \mathbf{P} \mathbf{w}, \mathbf{P} \boldsymbol{\Sigma} \mathbf{P}^T, K) = \text{Price}(\mathbf{S}, \mathbf{w}, \boldsymbol{\Sigma}, K)$$
where $\mathbf{P}$ is any $N \times N$ permutation matrix.

---

## 2. Graph Neural Operator Architecture

1. **Node Features**: Each asset $i \in \{1, \dots, N\}$ has node features:
   $$\mathbf{h}_i^{(0)} = [S_i / K, \sigma_i, w_i, q_i] \in \mathbb{R}^4$$
2. **Edge Features**: Pairwise correlations between assets $i$ and $j$:
   $$\mathbf{e}_{ij} = [\rho_{ij}, \text{Cov}(S_i, S_j)] \in \mathbb{R}^2$$
3. **Equivariant Message Passing**:
   $$\mathbf{m}_{ij}^{(l)} = \text{MLP}_{\text{edge}}\left( [\mathbf{h}_i^{(l)}, \mathbf{h}_j^{(l)}, \mathbf{e}_{ij}] \right)$$
   $$\mathbf{h}_i^{(l+1)} = \text{MLP}_{\text{node}}\left( [\mathbf{h}_i^{(l)}, \sum_{j \ne i} \mathbf{m}_{ij}^{(l)}] \right)$$
4. **Global Readout**: Permutation-invariant sum-pooling across all node embeddings:
   $$\text{Price} = \text{MLP}_{\text{out}}\left( \sum_{i=1}^N \mathbf{h}_i^{(L)}, T, r, K \right)$$

---

## 3. Spectral PSD Projection Rule ($N < 50$ Threshold)

When estimating or modifying the correlation matrix $\boldsymbol{\Sigma}$, non-positive-semidefinite matrices cause Monte Carlo / pricer breakdown.
- **Rule for $N < 50$**: Execute spectral projection $\boldsymbol{\Sigma}_{\text{PSD}} = \mathbf{V} \max(\boldsymbol{\Lambda}, 0) \mathbf{V}^T$ with negligible overhead ($\le 0.4\text{ ms}$).
- **Rule for $N \ge 50$**: Eigendecomposition adds $> 80\text{ ms}$ overhead ($O(N^3)$). Skip real-time spectral projection, log a warning, and delegate PSD enforcement to upstream input validation layers.
