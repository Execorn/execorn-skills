---
name: model-risk-sr26-2
description: >-
  Model governance, continuous input feature drift tracking via Population Stability Index (PSI),
  Out-of-Distribution (OOD) parameter detection, and automated analytical fallback routing
  under Federal Reserve SR 11-7 and SR 26-2 standards.
---

# Model Risk Management & Regulatory Governance (SR 26-2)

This skill provides procedures for ensuring compliance of AI/ML neural surrogates with institutional model risk standards (Fed SR 11-7 and SR 26-2).

---

## 1. Population Stability Index (PSI) Drift Monitoring

Surrogate neural models degrade when production market parameters drift from the training distribution.

### Metric Formula
$$\text{PSI} = \sum_{b=1}^B (P_b - Q_b) \times \ln\left(\frac{P_b}{Q_b}\right)$$
- $P_b$: Percentage of live observations in bucket $b$.
- $Q_b$: Percentage of baseline training observations in bucket $b$.

### Action Thresholds
- $\text{PSI} < 0.1$: No significant drift; neural surrogate operational.
- $0.1 \le \text{PSI} < 0.25$: Moderate drift; issue non-blocking warning log.
- $\text{PSI} \ge 0.25$: Critical drift; flag compliance breach and activate daily retraining queue.

---

## 2. Out-of-Distribution (OOD) Detection

Before executing an inference pass with the neural surrogate, check if inputs lie outside the valid convex hull:
```python
def check_parameter_bounds(theta: dict) -> tuple[bool, str]:
    if not (-0.99 <= theta.get("rho", -0.5) <= 0.0):
        return False, f"OOD correlation: rho={theta.get('rho')}"
    if not (0.01 <= theta.get("v0", 0.04) <= 0.50):
        return False, f"OOD initial variance: v0={theta.get('v0')}"
    if not (0.01 <= theta.get("H", 0.07) <= 0.50):
        return False, f"OOD Hurst exponent: H={theta.get('H')}"
    return True, "IN_DISTRIBUTION"
```

---

## 3. Guardian Fallback Routing Protocol

When an input parameter combination triggers an OOD alert or the neural operator output exhibits calendar/butterfly arbitrage violations:
1. Log a structured JSON audit event: `[AUDIT_FAILOVER] Model=RoughHeston Reason=OOD_RHO Target=FourierCOS`.
2. Seamlessly route the request to the deterministic ground truth pricer (`Fourier-COS` or `Particle SDE`).
3. Return the exact same API response payload structure with a header flag `"guardian_fallback": true`.
