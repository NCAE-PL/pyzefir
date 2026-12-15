# `TransmissionFeeObjectiveBuilder`

**Module:** `pyzefir.optimization.linopy.objective_builder`  
**Inherits from:** `ObjectiveBuilder`

---

## Overview

`TransmissionFeeObjectiveBuilder` constructs the objective function component representing transmission fees incurred by energy flows across network lines. For every transmission line associated with a defined tariff (`TransmissionFee`), it computes the hourly flow cost over the simulation horizon, applying discount factors, year aggregation weights, and the scenario hourly scaling factor.

---

## Class Signature

``` 
class TransmissionFeeObjectiveBuilder(ObjectiveBuilder)
```

---

## Methods

### `build_expression()`

Constructs the total transmission fee objective expression across all lines with assigned transmission tariffs.

``` 
def build_expression(self) -> LinearExpression | float
```

* **Behavior:**
  1. Checks if `self.parameters.line.tf` is non-empty; returns `0.0` immediately if no transmission fees are configured.
  2. Iterates over `(line_idx, tf_idx)` pairs in `self.parameters.line.tf`, accumulates `line_flow_cost(line_idx, tf_idx).sum()`, and scales the total by `hourly_scale`.
* **Returns:** `LinearExpression | float` — The total scaled transmission fee objective expression, or `0.0` if no fees apply.

---

### `line_flow_cost(line_idx, tf_idx)`

Calculates the discounted multi-year flow cost array for a single transmission line.

``` 
def line_flow_cost(self, line_idx: int, tf_idx: int) -> LinearExpression
```

#### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `line_idx` | `int` | Index of the transmission line in `self.indices.LINE`. |
| `tf_idx` | `int` | Index of the transmission fee tariff in `self.indices.TF`. |

* **Returns:** `LinearExpression` — A multi-dimensional linear expression (`hour`, `year`) representing flow costs along the specified line.

---

## Mathematical Formulation

For the set of lines with assigned transmission fees $L_{	ext{tf}} = \{ l \in 	ext{LINE} \mid l \in 	ext{parameters.line.tf} \}$:

$$
	ext{Objective}_{	ext{tf}} = lpha_{	ext{hour}} \sum_{l \in L_{	ext{tf}}} \sum_{y \in Y} \sum_{h \in H} \left( 	ext{flow}_{l, h, y} \cdot F_{	ext{tf}(l), h} \cdot W_y \cdot D_y 
ight)
$$

Where:
* $	ext{flow}_{l, h, y}$ — Energy flow on line $l$ in hour $h$ and year $y$ (`variables.line.flow`).
* $F_{	ext{tf}(l), h}$ — Hourly transmission fee rate for tariff $	ext{tf}(l)$ (`parameters.tf.fee`).
* $W_y$ — Year aggregation weight (`indices.years_aggregation_array`).
* $D_y$ — Discount factor for year $y$ (`self.discount_factor()`).
* $lpha_{	ext{hour}}$ — Hourly scaling factor (`parameters.scenario_parameters.hourly_scale`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.transmission_fee import (
    TransmissionFeeObjectiveBuilder,
)

tf_builder = TransmissionFeeObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)
tf_objective = tf_builder.build_expression()
```
