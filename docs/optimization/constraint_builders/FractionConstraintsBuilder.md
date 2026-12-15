# `FractionConstraintsBuilder`

## Overview

`FractionConstraintsBuilder` is a concrete constraint builder class inheriting from `PartialConstraintsBuilder`. It manages the technology share (`fraction`) decision variables governing how aggregated consumers (`AGGR`) allocate their demand across available Local Balancing Stacks (`LBS`) over the optimization horizon.

It enforces three structural rules:
1. Initial technology shares in the base year ($y = 0$) match historical/input baseline fractions.
2. Aggregated consumers can only allocate positive shares to LBS units explicitly assigned to them.
3. Total technology shares across all LBS units for every aggregated consumer sum to `1.0` (100%) in each year.

**Module:** `pyzefir.optimization.linopy.constraints_builder.fraction` (or corresponding constraints builder module)  
**Parent Class:** `PartialConstraintsBuilder`

---

## Class Signature

``` 
class FractionConstraintsBuilder(PartialConstraintsBuilder):
    def __init__(
        self,
        indices: Indices,
        parameters: OptimizationParameters,
        variables: OptimizationVariables,
        model: Model,
    ) -> None: ...
```

---

## Methods Reference

| Method | Parameters | Returns | Description |
| :--- | :--- | :--- | :--- |
| `build_constraints()` | `None` | `None` | Executes all three fraction constraint builders in sequence. |
| `build_base_fraction_constraint()` | `None` | `None` | Fixes `variables.frac.fraction` at `year=0` to `parameters.aggr.fr_base` across all `(aggr, lbs)` pairs. |
| `build_fraction_upper_bound_constraint()` | `None` | `None` | Bounds `variables.frac.fraction` from above by the binary availability matrix `parameters.aggr.lbs_indicator` (`1` if available, `0` otherwise). |
| `build_lbs_involvement_in_consumer_aggregates_constraint()` | `None` | `None` | Enforces that the sum of `variables.frac.fraction` across the `"lbs"` dimension equals `1.0` for every aggregated consumer and year. |

---

## Generated Model Constraints

| Constraint Name | Dimensions | Mathematical Formulation | Description |
| :--- | :--- | :--- | :--- |
| `BASE_FRACTION_CONSTRAINT` | `aggr`, `lbs` | $	ext{fraction}_{a, l, y=0} = 	ext{fr\_base}_{a, l}$ | Sets starting LBS shares for each aggregated consumer in the base year. |
| `FRACTION_UPPER_BOUND_CONSTRAINT` | `aggr`, `lbs`, `year` | $	ext{fraction}_{a, l, y} \le 	ext{lbs\_indicator}_{a, l}$ | Prevents assigning non-zero shares to unavailable LBS technologies ($	ext{indicator} \in \{0, 1\}$). |
| `LBS_INVOLVEMENT_IN_CONSUMER_AGGREGATES_CONSTRAINT` | `aggr`, `year` | $\sum_{l \in 	ext{LBS}} 	ext{fraction}_{a, l, y} = 1.0$ | Ensures complete coverage of each aggregated consumer's demand across available LBS options in every year. |

---

## Usage Example

``` 
from linopy import Model
from pyzefir.optimization.linopy.constraints_builder.fraction import (
    FractionConstraintsBuilder,
)

model = Model()
fraction_builder = FractionConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
fraction_builder.build_constraints()
```
