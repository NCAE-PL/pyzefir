# `RampConstraintsBuilder`

## Overview

`RampConstraintsBuilder` is a concrete constraint builder class inheriting from `PartialConstraintsBuilder`. It enforces inter-hour ramping limits (`ramp_up` and `ramp_down`) on generation units based on their installed capacity (`cap`) and generator-type technical parameters.

For every generator whose type defines non-NaN `ramp_up` or `ramp_down` rates, it constrains the difference in gross generation between consecutive hours ($h$ and $h-1$) to stay within proportional bounds of the generator's capacity.

**Module:** `pyzefir.optimization.linopy.constraints_builder.ramp` (or corresponding constraints builder module)  
**Parent Class:** `PartialConstraintsBuilder`

---

## Class Signature

``` 
class RampConstraintsBuilder(PartialConstraintsBuilder):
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
| `build_constraints()` | `None` | `None` | Entry point that logs progress and invokes `ramp_up_constraint()`. |
| `ramp_up_constraint()` | `None` | `None` | Iterates over all generators in `indices.GEN.mapping` and adds hourly ramp-up and/or ramp-down constraints whenever `ramp_up` or `ramp_down` is not `NaN` for the generator's type. |

---

## Generated Model Constraints

| Constraint Name Pattern | Condition | Mathematical Formulation | Description |
| :--- | :--- | :--- | :--- |
| `{gen_name}_RAMP_UP_CONSTRAINT` | `not np.isnan(ramp_up)` for generator type $t$ | $	ext{gen}_{g, h, y} - 	ext{gen}_{g, h-1, y} \le 	ext{cap}_{g, y} \cdot 	ext{ramp\_up}_t \quad orall h \ge 1$ | Limits the maximum hourly increase in gross generation relative to installed capacity. |
| `{gen_name}_RAMP_DOWN_CONSTRAINT` | `not np.isnan(ramp_down)` for generator type $t$ | $-(	ext{gen}_{g, h, y} - 	ext{gen}_{g, h-1, y}) \le 	ext{cap}_{g, y} \cdot 	ext{ramp\_down}_t \quad orall h \ge 1$ | Limits the maximum hourly decrease in gross generation relative to installed capacity. |

---

## Usage Example

``` 
from linopy import Model
from pyzefir.optimization.linopy.constraints_builder.ramp import (
    RampConstraintsBuilder,
)

model = Model()
ramp_builder = RampConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
ramp_builder.build_constraints()
```
