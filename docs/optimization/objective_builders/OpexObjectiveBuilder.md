# `OpexObjectiveBuilder`

**Module:** `pyzefir.optimization.linopy.objective_builder`  
**Inherits from:** `ObjectiveBuilder`

---

## Overview

`OpexObjectiveBuilder` constructs the fixed operational expenditure (OPEX) component of the objective function for both generation units and energy storage facilities. It computes annual maintenance and operational costs proportional to installed unit capacities across the simulation horizon, applying capacity cost multipliers (for generators), discount factors, and year aggregation weights.

---

## Class Signature

``` 
class OpexObjectiveBuilder(ObjectiveBuilder)
```

---

## Methods

### `build_expression()`

Aggregates operational expenditures for all generators and storage units into a single linear objective expression.

``` 
def build_expression(self) -> LinearExpression
```

* **Behavior:** Calls `generator_opex()` and `storage_opex()` and returns their sum.
* **Returns:** `LinearExpression` — Total system OPEX objective expression.

---

### `generator_opex()`

Builds the OPEX objective expression for all generators in the network.

``` 
def generator_opex(self) -> LinearExpression
```

* **Behavior:**
  1. Computes capacity cost multipliers via `get_generators_capacity_multipliers` based on `generator_capacity_cost` (`"brutto"` or `"netto"`).
  2. Constructs a 2D `xarray.DataArray` (`dims=["gen", "year"]`) combining technology-level OPEX (`parameters.tgen.opex`) with unit multipliers.
  3. Multiplies by installed generator capacity (`variables.gen.cap`), year aggregation weights, and discount factors, then sums over all dimensions.
* **Returns:** `LinearExpression` — Total discounted OPEX for generators.

---

### `storage_opex()`

Builds the OPEX objective expression for all storage units in the network.

``` 
def storage_opex(self) -> LinearExpression | float
```

* **Behavior:**
  1. Checks if any storage units exist (`self.indices.STOR.ord.size > 0`).
  2. If present, builds a 2D `xarray.DataArray` (`dims=["stor", "year"]`) from `parameters.tstor.opex`, multiplies by `variables.stor.cap`, year aggregation weights, and discount factors, and sums over all dimensions.
  3. Logs a warning and returns `0` if no storage units are defined.
* **Returns:** `LinearExpression | float` — Total discounted OPEX for storage units, or `0` if `STOR` is empty.

---

## Mathematical Formulation

$$
	ext{Objective}_{	ext{opex}} = 	ext{OPEX}_{	ext{gen}} + 	ext{OPEX}_{	ext{stor}}
$$

Where:

$$
	ext{OPEX}_{	ext{gen}} = \sum_{g \in 	ext{GEN}} \sum_{y \in Y} \left( C^{	ext{opex}}_{	ext{tgen}(g), y} \cdot M_g \cdot 	ext{cap}_{g, y} \cdot W_y \cdot D_y 
ight)
$$

$$
	ext{OPEX}_{	ext{stor}} = \sum_{s \in 	ext{STOR}} \sum_{y \in Y} \left( C^{	ext{opex}}_{	ext{tstor}(s), y} \cdot 	ext{cap}_{s, y} \cdot W_y \cdot D_y 
ight)
$$

* $C^{	ext{opex}}_{	ext{tgen}(g), y}, C^{	ext{opex}}_{	ext{tstor}(s), y}$ — Unit fixed OPEX rate in year $y$.
* $M_g$ — Capacity cost adjustment multiplier for generator $g$ (`brutto` vs. `netto`).
* $	ext{cap}_{g, y}, 	ext{cap}_{s, y}$ — Installed capacity variables (`variables.gen.cap`, `variables.stor.cap`).
* $W_y$ — Year aggregation weight (`indices.years_aggregation_array`).
* $D_y$ — Discount factor for year $y$ (`self.discount_factor()`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.opex import OpexObjectiveBuilder

opex_builder = OpexObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)
opex_objective = opex_builder.build_expression()
```
