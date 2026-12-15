# `EmissionFeeObjectiveBuilder`

## Overview

`EmissionFeeObjectiveBuilder` is a concrete subclass of `ObjectiveBuilder` that constructs the objective function component representing **environmental emission fees** incurred by fuel-burning generators.

It links generator fuel consumption (computed via `ExpressionHandler.fuel_consumption`) to fuel-specific emission factors, generator-specific emission reduction factors, and yearly emission fee prices. If no fuels or no emission fees are defined in the model parameters, the builder short-circuits and returns `0.0`.

---

## Class Signature & Inheritance

``` 
class EmissionFeeObjectiveBuilder(ObjectiveBuilder)
```

* **Module:** `pyzefir.optimization.linopy.objective_builder.emission_fee`
* **Inherits from:** `pyzefir.optimization.linopy.objective_builder.ObjectiveBuilder`

---

## Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `build_expression` | `self` | `LinearExpression \| float` | Iterates over all generators and simulation years, summing discounted and year-aggregated emission costs via `yearly_generator_emission_cost`. Returns `0.0` if no fuels or emission fees are configured. |
| `yearly_generator_emission_cost` | `self`<br>`year_idx: int`<br>`gen_idx: int`<br>`eh: ExpressionHandler` | `LinearExpression \| float` | Calculates the emission fee cost for a single generator `gen_idx` in year index `year_idx` across all emission fees assigned to that generator. Returns `0.0` if the generator uses no fuel (`fuel_idx is None`). |

---

## Mathematical Formulation

For a generator $g$ using fuel $f = \text{fuel}(g)$ in year $y$:

$$
C_{\text{em}} = \sum_{g \in \text{GEN}} \sum_{y \in Y} w_y \cdot d_y \sum_{e \in E_g} \text{FC}_{f, g, y} \cdot u_{f, \tau(e)} \cdot \left(1 - r_{g, \tau(e), y}\right) \cdot p_{e, y}
$$

Where:
* $\text{FC}_{f, g, y}$: Total annual fuel consumption expression from `ExpressionHandler.fuel_consumption(...)` (already scaled by `hourly_scale`).
* $u_{f, \tau(e)}$: Unit emission factor of emission type $\tau(e)$ per unit of fuel $f$ (`parameters.fuel.u_emission`).
* $r_{g, \tau(e), y}$: Emission reduction fraction for generator $g$ in year $y$ (`parameters.gen.em_red`).
* $p_{e, y}$: Emission fee price for fee index $e$ in year $y$ (`parameters.emf.price`).
* $w_y$: Year aggregate multiplier (`indices.year_aggregates(year_idx)`).
* $d_y$: Discount factor (`self.discount_factor()`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.emission_fee import (
    EmissionFeeObjectiveBuilder,
)

emission_builder = EmissionFeeObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)

emission_fee_expr = emission_builder.build_expression()
```
