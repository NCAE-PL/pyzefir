# `CurtailedEnergyCostObjectiveBuilder`

## Overview

`CurtailedEnergyCostObjectiveBuilder` is a concrete subclass of `ObjectiveBuilder` that constructs the objective function term representing the financial penalty or cost associated with **curtailed (dumped) energy** produced by generators.

When a generator produces energy that cannot be absorbed by the network or stored, the surplus is captured by the `dump_et` decision variable and penalized according to technology-specific yearly curtailment costs, discount factors, year aggregation weights, and hourly sampling scales.

---

## Class Signature & Inheritance

``` 
class CurtailedEnergyCostObjectiveBuilder(ObjectiveBuilder)
```

* **Module:** `pyzefir.optimization.linopy.objective_builder.curtailed_energy_cost`
* **Inherits from:** `pyzefir.optimization.linopy.objective_builder.ObjectiveBuilder`

---

## Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `build_expression` | `self` | `LinearExpression \| float` | Iterates over all generators whose generator type has an entry in `parameters.tgen.energy_curtailment_cost`, sums discounted and scaled curtailment costs across all energy types, hours, and years, and returns the resulting `LinearExpression` (or `0.0` if no curtailment costs apply). |

---

## Mathematical Formulation

Let $G_{\text{curt}}$ be the subset of generators whose technology type $t(g)$ defines `energy_curtailment_cost`. The total curtailed energy cost is:

$$
C_{\text{curt}} = \sum_{g \in G_{\text{curt}}} \sum_{et \in ET_g} \sum_{y \in Y} \sum_{h \in H} \text{dump\_et}_{g, et, h, y} \cdot w_y \cdot c^{\text{curt}}_{t(g), y} \cdot d_y \cdot s_h
$$

Where:
* $\text{dump\_et}_{g, et, h, y}$: Curtailed energy variable (`variables.gen.dump_et`).
* $w_y$: Year aggregation weight (`indices.years_aggregation_array`).
* $c^{\text{curt}}_{t(g), y}$: Yearly curtailment cost per unit of energy (`parameters.tgen.energy_curtailment_cost`).
* $d_y$: Discount factor (`self.discount_factor()`).
* $s_h$: Hourly scaling factor (`parameters.scenario_parameters.hourly_scale`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.curtailed_energy_cost import (
    CurtailedEnergyCostObjectiveBuilder,
)

curtailment_builder = CurtailedEnergyCostObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)

curtailment_cost_expr = curtailment_builder.build_expression()
```
