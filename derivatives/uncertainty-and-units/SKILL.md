---
name: uncertainty-and-units
description: Physical units consistency, dimensional analysis, and experimental error propagation using Pint and Uncertainties. Use when converting units, validating dimensional homogeneity in scientific equations, calculating dimensionless numbers (Reynolds, Peclet, Mach), performing linear and non-linear Gaussian error propagation, or building GUM-compliant uncertainty budgets.
---

# Uncertainty & Physical Units Metrology

This skill provides automated physical units verification, dimensional analysis, and statistical error propagation using `pint` and `uncertainties`.

---

## 1. Installation & Environment Setup

```bash
uv pip install pint uncertainties
```

Verify the environment:
```bash
python3 -c "import pint, uncertainties; print(pint.__version__, uncertainties.__version__)"
```

---

## 2. Core Operational Workflows

### A. Dimensional Analysis & Unit Tracking with Pint
```python
import pint

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity

# Define physical parameters with units
length = 15.0 * ureg.meter
time_elapsed = 2.5 * ureg.second
mass = 75.0 * ureg.kilogram

# Calculate derived quantities
velocity = length / time_elapsed
kinetic_energy = 0.5 * mass * velocity**2

# Dimensional homogeneity validation
assert kinetic_energy.check('[mass] * [length]**2 / [time]**2')

# Convert to standard scientific units
joules = kinetic_energy.to(ureg.joule)
calories = kinetic_energy.to(ureg.calorie)
print(f"Energy: {joules:.2f} = {calories:.2f}")
```

### B. Computing Dimensionless Numbers
```python
import pint

ureg = pint.UnitRegistry()

# Fluid flow parameters
rho = 998.2 * ureg.kg / ureg.m**3       # Density
v = 1.25 * ureg.m / ureg.s              # Velocity
D = 0.05 * ureg.m                       # Pipe diameter
mu = 1.002e-3 * ureg.Pa * ureg.second   # Dynamic viscosity

# Compute Reynolds number
Re = (rho * v * D) / mu
assert Re.dimensionless, "Reynolds number must be dimensionless!"
print(f"Reynolds Number: {Re.to_base_units():.1f}")
```

### C. Gaussian Error Propagation with Uncertainties
```python
import uncertainties as unc
from uncertainties import ufloat
from uncertainties.umath import sin, exp

# Quantities with standard uncertainties (value +/- 1 sigma)
V = ufloat(12.0, 0.2)     # Voltage: 12.0 +/- 0.2 V
R = ufloat(4.0, 0.1)      # Resistance: 4.0 +/- 0.1 Ohm

# Ohm's Law: I = V / R
I = V / R
print(f"Current: {I}")    # Automatically tracks covariance and std dev

# Non-linear function with sensitivities
P = I**2 * R
print(f"Power dissipation: {P:.2f} W")
print(f"Relative uncertainty: {P.std_dev / P.nominal_value * 100:.2f}%")
```

### D. Combining Pint and Uncertainties
```python
import pint
from uncertainties import ufloat

ureg = pint.UnitRegistry()
ureg.default_format = "~P"

# Integrate ufloat into Pint Quantities
T_amb = ureg.Quantity(ufloat(298.15, 0.5), ureg.kelvin)
k = ureg.Quantity(ufloat(0.606, 0.015), ureg.watt / (ureg.meter * ureg.kelvin))
print(f"Thermal Conductivity: {k}")
```

---

## 3. Best Practices & Pitfalls
- **Avoid Implicit Unit Stripping**: Never extract `.magnitude` without verifying units first; perform conversions explicitly with `.to()`.
- **Temperature Handling**: Always distinguish between absolute temperatures (`ureg.kelvin`, `ureg.degC`) and temperature differences (`ureg.delta_degC`).
- **GUM Uncertainty Compliance**: Use uncorrelated assumption only when variables originate from independent measurement systems; otherwise specify covariance matrices via `uncertainties.correlated_values()`.
