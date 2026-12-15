# `GenerationFractionConstraintsBuilder`

## Overview

`GenerationFractionConstraintsBuilder` is a concrete constraint builder class inheriting from `PartialConstraintsBuilder`. It enforces policy or system-level minimum and maximum generation share constraints across tagged groups of generators and storage units.

For each configured `GenerationFraction` rule (`indices.GF`), it compares the energy output of units carrying a `sub_tag` against a target fraction (`multiplier`) of the energy output from units carrying a primary `tag` for a given energy type (`et`). Constraints can be evaluated either on an hourly basis or aggregated over the entire year (`fraction_type == "yearly"`).

**Module:** `pyzefir.optimization.linopy.constraints_builder.generation_fraction` (or corresponding constraints builder module)  
**Parent Class:** `PartialConstraintsBuilder`

---

## Class Signature

``` 
class GenerationFractionConstraintsBuilder(PartialConstraintsBuilder):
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
| `build_constraints()` | `None` | `None` | Main entry point that builds all minimum and maximum generation fraction constraints. |
| `min_max_generation_fraction_constraints()` | `None` | `None` | Iterates over `indices.GF.ord`, filters non-NaN target years for `max_generation_fraction` and `min_generation_fraction`, resolves matching unit sets via `_get_tags`, and invokes `_gen_constraints`. |
| `_gen_constraints(...)` | `idx: int`, `et: int`, `tag_gen_idxs: set[int]`, `sub_tag_gen_idxs: set[int]`, `tag_stor_idxs: set[int]`, `sub_tag_stor_idxs: set[int]`, `years: np.ndarray`, `fraction_type: str`, `multiplier: xr.DataArray`, `constraint_type: str` | `None` | Constructs the LHS (`sub_tag` units) and RHS (`tag` units scaled by `multiplier`) expressions via `_expr_gen` and adds `>=` (`"MIN"`) or `<=` (`"MAX"`) constraints to the model. |
| `_unit_of_given_tag(unit_tags, tag_idx)` | `unit_tags: dict[int, set[int]]`<br>`tag_idx: int` | `set[int]` | Static helper that returns all unit indices whose tag set contains `tag_idx`. |
| `_get_tags(tag, sub_tag)` | `tag: int`<br>`sub_tag: int` | `tuple[set[int], set[int], set[int], set[int]]` | Resolves four index sets: `(tag_gen_idxs, sub_tag_gen_idxs, tag_stor_idxs, sub_tag_stor_idxs)`. |
| `_expr_gen(...)` | `et: int`, `gen_idxs: set[int]`, `stor_idxs: set[int]`, `years: np.ndarray`, `fraction_type: str`, `multiplier: xr.DataArray \| None = None` | `LinearExpression \| float` | Computes combined energy output from specified generators (`gen_et`) and storage discharges (`stor.gen * stor.gen_eff`), applying optional scaling multipliers and summing over `"hour"` when `fraction_type == "yearly"`. |

---

## Generated Model Constraints

| Constraint Name Pattern | Condition | Mathematical Formulation | Description |
| :--- | :--- | :--- | :--- |
| `{idx}_MAX_GENERATION_FRACTION_CONSTRAINT` | Non-NaN entries exist in `max_generation_fraction[idx]` | $E_{	ext{sub\_tag}}(et, y) \le lpha^{\max}_{y} \cdot E_{	ext{tag}}(et, y)$ | Caps the energy share of `sub_tag` generators and storages relative to `tag` units for active years $y$. |
| `{idx}_MIN_GENERATION_FRACTION_CONSTRAINT` | Non-NaN entries exist in `min_generation_fraction[idx]` | $E_{	ext{sub\_tag}}(et, y) \ge lpha^{\min}_{y} \cdot E_{	ext{tag}}(et, y)$ | Enforces a minimum energy share (e.g., renewable portfolio quota) for `sub_tag` units relative to `tag` units for active years $y$. |

*(Note: When `fraction_type == "yearly"`, $E(\cdot)$ represents the sum over all hours in the sample; otherwise, the inequality applies per hour.)*

---

## Usage Example

``` 
from linopy import Model
from pyzefir.optimization.linopy.constraints_builder.generation_fraction import (
    GenerationFractionConstraintsBuilder,
)

model = Model()
gf_builder = GenerationFractionConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
gf_builder.build_constraints()
```
