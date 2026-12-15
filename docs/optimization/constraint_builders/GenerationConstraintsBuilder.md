# `GenerationConstraintsBuilder`

## Overview

`GenerationConstraintsBuilder` is a concrete constraint builder class inheriting from `PartialConstraintsBuilder`. It defines the core physical operating constraints for all generation units (`GEN`) in the energy system model.

Specifically, it links gross generation (`gen`) to installed capacity (`cap`), hourly power utilization limits, and renewable capacity factor profiles, while also enforcing energy conversion efficiencies, energy dumping, reserve allocations, and demand chunk deliveries per energy type (`et`).

**Module:** `pyzefir.optimization.linopy.constraints_builder.generation` (or corresponding constraints builder module)  
**Parent Class:** `PartialConstraintsBuilder`

---

## Class Signature

``` 
class GenerationConstraintsBuilder(PartialConstraintsBuilder):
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
| `build_constraints()` | `None` | `None` | Orchestrates building both capacity-to-generation constraints and energy conversion/dumping balance constraints. |
| `generation_vs_capacity_constraints()` | `None` | `None` | Distinguishes between non-dispatchable units (with an assigned `capacity_factor_id`) and dispatchable units, adding equality or min/max utilization inequalities accordingly. |
| `generation_and_dump_energy()` | `None` | `None` | Balances gross generation multiplied by hourly conversion efficiency (`eff`) against useful energy injection (`gen_et`), power reserves, dumped energy (`dump_et`), and demand chunk generation (`gen_dch`) for each energy type. |
| `generator_demand_chunk_expr(gen_idx, et)` | `gen_idx: int`<br>`et: str` | `LinearExpression \| float` | Sums generation variables (`variables.gen.gen_dch`) allocated to demand chunks matching generator `gen_idx` and energy type `et`. Returns `0.0` if no matching demand chunks exist. |
| `reserve_expr(gen_idx, et)` | `gen_idx: int`<br>`et: str` | `LinearExpression \| float` | Sums upward/downward reserve variables (`variables.gen.gen_reserve_et`) across all reserve tags for generator `gen_idx` and energy type `et`. Returns `0.0` if none exist. |

---

## Generated Model Constraints

| Constraint Name Pattern | Condition / Scope | Mathematical Formulation | Description |
| :--- | :--- | :--- | :--- |
| `{gen_name}_NON_DISPATCHABLE_GEN_CAP_CONSTRAINT` | Generator has a `capacity_factor_id` (`is not None`) | $	ext{gen}_{g, h, y} = 	ext{cf}_{g, h} \cdot 	ext{cap}_{g, y} \cdot 	ext{pu}_{t, h}$ | Fixes non-dispatchable generation strictly to the hourly capacity factor and power utilization profile. |
| `{gen_name}_DISPATCHABLE_GEN_CAP_CONSTRAINT` | Generator has no `capacity_factor_id` (`is None`) | $	ext{gen}_{g, h, y} \le 	ext{cap}_{g, y} \cdot 	ext{pu}_{t, h}$ | Caps dispatchable generation at available capacity adjusted by maximum hourly power utilization. |
| `{gen_name}_DISPATCHABLE_MIN_POWER_UTILIZATION_CONSTRAINT` | Generator has no `capacity_factor_id` (`is None`) | $	ext{gen}_{g, h, y} \ge 	ext{cap}_{g, y} \cdot 	ext{min\_pu}_{t, h}$ | Enforces minimum technical operating level for dispatchable generators. |
| `{gen_name}_{et}_GENERATION_ENERGY_LOSSES_CONSTRAINT` | For every generator $g$ and supported energy type $et \in 	ext{ett}_g$ | $	ext{gen}_{g, h, y} \cdot \eta_{t, et, h} = 	ext{gen\_et}_{g, et, h, y} + 	ext{res}_{g, et, h, y} + 	ext{dump}_{g, et, h, y} + 	ext{dch}_{g, et, h, y}$ | Distributes converted gross generation across bus injection, reserves, energy curtailment/dumping (set to `0.0` if `disable_dump_energy` is `True`), and demand chunks. |

---

## Usage Example

``` 
from linopy import Model
from pyzefir.optimization.linopy.constraints_builder.generation import (
    GenerationConstraintsBuilder,
)

model = Model()
gen_builder = GenerationConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
gen_builder.build_constraints()
```
