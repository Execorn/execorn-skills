---
name: sympy
description: Symbolic mathematics, algebraic equations, calculus, matrix algebra, and code generation with SymPy. Use when deriving analytical formulas, computing exact derivatives, integrals, series expansions, solving ODEs/PDEs symbolically, formulating Hamiltonian systems, or translating symbolic expressions into NumPy/Numba/C via lambdify and codegen.
---

# SymPy Symbolic Mathematics & Code Generation

This skill provides operational workflows and rigorous patterns for symbolic computation, exact calculus, matrix algebra, and numerical code generation using SymPy.

---

## 1. Installation & Environment Setup

```bash
uv pip install "sympy>=1.13.0"
```

Verify the environment:
```bash
python3 -c "import sympy; x=sympy.Symbol('x'); print(sympy.diff(x**2, x))"
```

---

## 2. Core Operational Workflows

### A. Defining Symbols with Physical & Mathematical Assumptions
Always declare domain assumptions (`real=True`, `positive=True`, `integer=True`) to avoid ambiguous branch cuts and enable algebraic simplification:

```python
import sympy as sp

# Declare variables with explicit assumptions
x, y = sp.symbols('x y', real=True)
t = sp.symbols('t', real=True, nonnegative=True)
sigma = sp.symbols('sigma', positive=True)
n = sp.symbols('n', integer=True, positive=True)
```

### B. Calculus: Exact Derivatives, Integrals, and Series Expansions
```python
import sympy as sp

x, t, nu = sp.symbols('x t nu', real=True, positive=True)
f = sp.exp(-x**2 / (2 * nu * t)) / sp.sqrt(2 * sp.pi * nu * t)

# Partial derivatives
df_dt = sp.diff(f, t)
df_dx = sp.diff(f, x, 2)

# Verify 1D Heat Equation: df/dt = (nu/2) * d^2f/dx^2
heat_pde_residual = sp.simplify(df_dt - (nu / 2) * df_dx)
assert heat_pde_residual == 0

# Taylor Series expansion
series_expansion = sp.series(sp.cos(x), x, 0, n=6)
print("Taylor Series:", series_expansion)
```

### C. Solving Ordinary & Partial Differential Equations
```python
import sympy as sp

t = sp.symbols('t', real=True)
x = sp.Function('x')
gamma, omega_0 = sp.symbols('gamma omega_0', positive=True)

# Damped harmonic oscillator ODE: x''(t) + 2*gamma*x'(t) + omega_0^2*x(t) = 0
ode = sp.Eq(sp.diff(x(t), t, 2) + 2 * gamma * sp.diff(x(t), t) + omega_0**2 * x(t), 0)
sol = sp.dsolve(ode, x(t))
print("ODE Solution:", sol)
```

### D. High-Performance Code Generation (`lambdify` and `codegen`)
Compile complex symbolic expressions into vectorized NumPy functions or C code:

```python
import sympy as sp
import numpy as np

x, y = sp.symbols('x y', real=True)
expr = sp.sin(x)**2 + sp.cos(y)**2 + sp.exp(-(x**2 + y**2))

# Vectorized NumPy evaluation
fast_func = sp.lambdify((x, y), expr, modules=['numpy'])
X, Y = np.meshgrid(np.linspace(-3, 3, 100), np.linspace(-3, 3, 100))
Z = fast_func(X, Y)

# Generate ANSI C code
from sympy.utilities.codegen import codegen
[(c_name, c_code), (h_name, h_code)] = codegen(
    ("eval_kernel", expr),
    language="C",
    project="analytical_eval",
    header=True,
    empty=False
)
```

---

## 3. Best Practices & Pitfalls
- **Avoid Python Floats in Symbolic Expressions**: Use `sp.Rational(1, 2)` or `sp.S(1)/2` instead of `0.5` to prevent premature floating-point rounding.
- **Cache Expensive Simplifications**: `sp.simplify()` can be slow on large ASTs; prefer targeted transformations such as `sp.trigsimp()`, `sp.expand()`, or `sp.factor()`.
- **Matrix Calculus**: Use `sp.Matrix` with `.jacobian()` and `.hessian()` for multivariate sensitivity analysis.
