# `CapacityBoundsConstraintsBuilder`

## Overview

`CapacityBoundsConstraintsBuilder` is a concrete subclass of [`PartialConstraintsBuilder`](PartialConstraintsBuilder_documentation.md) that enforces linear capacity relationships between pairs of units (generators or storage facilities). Each capacity bound rule defines a left-hand side unit scaled by a coefficient and compares it against a right-hand side unit using either equality (`EQ`) or less-than-or-equal inequality (`<=`) across investment years (`year` index `1:` onward).

---

## Class Signature & Inheritance

``` 
class CapacityBoundsConstraintsBuilder(PartialConstraintsBuilder):
    ...
```

* **Module:** `pyzefir.optimization.linopy.constraints_builder`
* **Base Class:** `PartialConstraintsBuilder`
* **Inherited Attributes:** `indices`, `parameters`, `variables`, `model`, `expr`

---

## Methods

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `build_constraints()` | `None` | Iterates over all entries in `self.indices.CAP_BOUND` and registers capacity equality or upper-bound constraints on `self.model`. |

---

## Generated Model Constraints

| Constraint Name Pattern | Mathematical Formulation | Parameter Mapping |
| :--- | :--- | :--- |
| `{idx}_CAPACITY_BOUNDS_CONSTRAINT` | $\text{coeff}_{idx} \cdot \text{cap}_{\text{lhs}, y} = \text{cap}_{\text{rhs}, y}$ (if `sense == "EQ"`)<br>$\text{coeff}_{idx} \cdot \text{cap}_{\text{lhs}, y} \le \text{cap}_{\text{rhs}, y}$ (otherwise) | Applied for $y \in Y_{1:}$. `lhs_type` and `rhs_type` select between `variables.gen.cap` (`"GEN"`) and `variables.stor.cap` (otherwise, e.g., `"STOR"`). |

---

## Parameters Used

| Parameter Path | Description |
| :--- | :--- |
| `parameters.capacity_bounds.lhs_idx[idx]` | Index of the left-hand side generator or storage unit. |
| `parameters.capacity_bounds.lhs_type[idx]` | Unit category on the left-hand side (`"GEN"` or storage). |
| `parameters.capacity_bounds.rhs_idx[idx]` | Index of the right-hand side generator or storage unit. |
| `parameters.capacity_bounds.rhs_type[idx]` | Unit category on the right-hand side (`"GEN"` or storage). |
| `parameters.capacity_bounds.sense[idx]` | Constraint sense (`"EQ"` for `==`, any other value for `<=`). |
| `parameters.capacity_bounds.coeff[idx]` | Scalar multiplier applied to the left-hand side capacity. |

---

## Usage Example

``` 
from pyzefir.optimization.linopy.constraints_builder.capacity_bounds import CapacityBoundsConstraintsBuilder

builder = CapacityBoundsConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
builder.build_constraints()
```
