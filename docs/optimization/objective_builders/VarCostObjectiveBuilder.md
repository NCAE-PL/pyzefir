# `VarCostObjectiveBuilder`

**Module:** `pyzefir.optimization.linopy.objective_builder`  
**Inherits from:** `ObjectiveBuilder`

---

## Overview

`VarCostObjectiveBuilder` constructs the variable operational cost objective component arising from fuel consumption by thermal and fuel-consuming generators. For each generator with an assigned fuel type, it evaluates fuel consumption via `ExpressionHandler`, multiplies it by yearly unit fuel prices, year aggregation weights, and discount factors, and sums the resulting costs across all years and eligible generators.

---

## Class Signature

``` 
class VarCostObjectiveBuilder(ObjectiveBuilder)
```

---

## Methods

### `build_expression()`

Constructs the total fuel-based variable cost objective across all generators.

``` 
def build_expression(self) -> LinearExpression | float
```

* **Behavior:**
  1. Iterates over all generator indices in `self.indices.GEN.ord`.
  2. Skips generators where `self.parameters.gen.fuel[gen_idx]` is `None`.
  3. Accumulates `generator_var_cost(gen_idx)` for each fuel-consuming generator.
* **Returns:** `LinearExpression | float` — The total variable cost objective expression, or `0.0` if no generators consume fuel.

---

### `generator_var_cost(gen_idx)`

Calculates the discounted multi-year variable fuel cost for a single generator.

``` 
def generator_var_cost(self, gen_idx: int) -> LinearExpression | float
```

#### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `gen_idx` | `int` | Index of the generator in `self.indices.GEN`. |

* **Behavior:**
  1. Retrieves `fuel_idx` from `self.parameters.gen.fuel[gen_idx]`.
  2. Obtains scaled fuel consumption via `self.expr.fuel_consumption(fuel_idx, gen_idx, hourly_scale)`.
  3. Multiplies fuel consumption by yearly unit fuel cost (`parameters.fuel.unit_cost[fuel_idx]`), year aggregation weights, and discount factors, then sums over all dimensions.
* **Returns:** `LinearExpression | float` — Total discounted fuel cost for the specified generator.

---

## Mathematical Formulation

For the subset of fuel-consuming generators $G_{	ext{fuel}} = \{ g \in 	ext{GEN} \mid 	ext{fuel}(g) 
eq 	ext{None} \}$:

$$
	ext{Objective}_{	ext{var}} = \sum_{g \in G_{	ext{fuel}}} \sum_{y \in Y} \left( 	ext{FC}_{g, y}(lpha_{	ext{hour}}) \cdot P_{	ext{fuel}(g), y} \cdot W_y \cdot D_y 
ight)
$$

Where:
* $	ext{FC}_{g, y}(lpha_{	ext{hour}})$ — Total fuel consumption of generator $g$ in year $y$ scaled by $lpha_{	ext{hour}}$ (`ExpressionHandler.fuel_consumption`).
* $P_{	ext{fuel}(g), y}$ — Unit cost of fuel $	ext{fuel}(g)$ in year $y$ (`parameters.fuel.unit_cost`).
* $W_y$ — Year aggregation weight (`indices.years_aggregation_array`).
* $D_y$ — Discount factor for year $y$ (`self.discount_factor()`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.var_cost import (
    VarCostObjectiveBuilder,
)

var_cost_builder = VarCostObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)
var_cost_objective = var_cost_builder.build_expression()
```
