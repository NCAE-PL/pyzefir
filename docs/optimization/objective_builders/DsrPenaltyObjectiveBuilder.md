# `DsrPenaltyObjectiveBuilder`

## Overview

`DsrPenaltyObjectiveBuilder` is a concrete subclass of `ObjectiveBuilder` responsible for building the objective term that penalizes **Demand-Side Response (DSR)** load shifting deviations at network buses.

In the optimization model, buses equipped with a DSR profile can shift demand downwards (`shift_minus`) or upwards (`shift_plus`). This builder applies directional penalty rates (`penalization_minus` and `penalization_plus`) to discourage unnecessary demand shifting unless economically justified by overall system savings. If no buses have DSR configured, it logs a warning and returns `0.0`.

---

## Class Signature & Inheritance

``` 
class DsrPenaltyObjectiveBuilder(ObjectiveBuilder)
```

* **Module:** `pyzefir.optimization.linopy.objective_builder.dsr_penalty`
* **Inherits from:** `pyzefir.optimization.linopy.objective_builder.ObjectiveBuilder`

---

## Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `build_expression` | `self` | `LinearExpression \| float` | Computes the sum of discounted, year-aggregated penalties for upward (`shift_plus`) and downward (`shift_minus`) load shifts across all DSR-enabled buses. Returns `0.0` when `parameters.bus.dsr_type` is empty. |

---

## Mathematical Formulation

Let $B_{\text{DSR}}$ denote the set of buses assigned a DSR type $r = \text{dsr\_type}(b)$:

$$
C_{\text{DSR}} = \sum_{b \in B_{\text{DSR}}} \sum_{y \in Y} \sum_{h \in H} w_y \cdot d_y \cdot \left( \text{shift\_minus}_{b, h, y} \cdot p^-_{r} + \text{shift\_plus}_{b, h, y} \cdot p^+_{r} \right)
$$

Where:
* $\text{shift\_minus}_{b, h, y}, \text{shift\_plus}_{b, h, y}$: Downward and upward demand shift variables (`variables.bus.shift_minus`, `variables.bus.shift_plus`).
* $p^-_r, p^+_r$: Penalization coefficients for downward and upward shifting (`parameters.dsr.penalization_minus`, `parameters.dsr.penalization_plus`).
* $w_y$: Year aggregation weight (`indices.years_aggregation_array`).
* $d_y$: Discount factor (`self.discount_factor()`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.dsr_penalty import (
    DsrPenaltyObjectiveBuilder,
)

dsr_builder = DsrPenaltyObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)

dsr_penalty_expr = dsr_builder.build_expression()
```
