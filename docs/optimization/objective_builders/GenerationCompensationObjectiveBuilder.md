# `GenerationCompensationObjectiveBuilder`

**Module:** `pyzefir.optimization.linopy.objective_builder`  
**Inherits from:** `ObjectiveBuilder`

---

## Overview

`GenerationCompensationObjectiveBuilder` constructs the objective function component representing financial compensation (subsidies or negative costs) awarded for electricity generation from eligible generator types. It iterates over generators whose technology type has defined compensation rates, computes their annual generation volume, applies yearly compensation rates, discount factors, and year aggregation weights, and subtracts the resulting revenue from the total system objective (as a negative cost term).

---

## Class Signature

``` 
class GenerationCompensationObjectiveBuilder(ObjectiveBuilder)
```

---

## Methods

### `build_expression()`

Compiles the total generation compensation objective expression across all eligible generators.

``` 
def build_expression(self) -> LinearExpression | float
```

* **Behavior:**
  1. Filters `self.parameters.gen.tgen` to identify generators whose `tgen_idx` exists in `self.parameters.tgen.generation_compensation`.
  2. Calls `generator_compensation(gen_idx, tgen_idx)` for each eligible generator and sums the resulting expressions.
* **Returns:** `LinearExpression | float` — The total generation compensation expression (negative cost), or `0` if no generators qualify.

---

### `generator_compensation(gen_idx, tgen_idx)`

Calculates the discounted, multi-year generation compensation for a specific generator.

``` 
def generator_compensation(self, gen_idx: int, tgen_idx: int) -> LinearExpression | float
```

#### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `gen_idx` | `int` | Index of the generator in `self.indices.GEN`. |
| `tgen_idx` | `int` | Index of the corresponding generator type in `self.indices.TGEN`. |

* **Returns:** `LinearExpression | float` — The total discounted compensation expression for the given generator.

---

## Mathematical Formulation

For the subset of eligible generators $G_{	ext{comp}} = \{ g \in 	ext{GEN} \mid 	ext{tgen}(g) \in 	ext{generation\_compensation} \}$:

$$
	ext{Objective}_{	ext{comp}} = -lpha_{	ext{hour}} \sum_{g \in G_{	ext{comp}}} \sum_{y \in Y} \left( \sum_{h \in H} 	ext{gen}_{g, h, y} 
ight) \cdot R_{	ext{tgen}(g), y} \cdot W_y \cdot D_y
$$

Where:
* $	ext{gen}_{g, h, y}$ — Gross generation of generator $g$ in hour $h$ and year $y$ (`variables.gen.gen`).
* $R_{	ext{tgen}(g), y}$ — Compensation rate per unit of energy for generator type $	ext{tgen}(g)$ in year $y$ (`parameters.tgen.generation_compensation`).
* $W_y$ — Year aggregation weight (`indices.years_aggregation_array`).
* $D_y$ — Discount factor for year $y$ (`self.discount_factor()`).
* $lpha_{	ext{hour}}$ — Hourly scaling factor (`parameters.scenario_parameters.hourly_scale`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.generation_compensation import (
    GenerationCompensationObjectiveBuilder,
)

comp_builder = GenerationCompensationObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)
comp_objective = comp_builder.build_expression()
```
