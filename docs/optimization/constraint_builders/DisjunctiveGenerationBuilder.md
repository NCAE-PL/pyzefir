# `DisjunctiveGenerationBuilder`
## Overview

`DisjunctiveGenerationBuilder` is a concrete constraint builder class inheriting from `PartialConstraintsBuilder`. It enforces mutually exclusive (disjunctive) operational and capacity rules between paired sets of generators (`left` and `right` groups) associated with a shared tag.

It supports multiple mathematical formulations for disjunctive switching (`AllowedSwitchingMethods`), ranging from exact Mixed-Integer Linear Programming (MILP) formulations to heuristic/linearized relaxations based on data cleaning, Fourier transforms, and Clifford algebra representations.

**Module:** `pyzefir.optimization.linopy.constraints_builder.disjunctive_generation` (or corresponding constraints builder module)  
**Parent Class:** `PartialConstraintsBuilder`

---

## Class Signature

``` 
class DisjunctiveGenerationBuilder(PartialConstraintsBuilder):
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

### Public Methods

| Method | Parameters | Returns | Description |
| :--- | :--- | :--- | :--- |
| `build_constraints()` | `None` | `None` | Entry point that estimates maximum local generation capacities and invokes all five disjunctive constraint builders (MILP generation, MILP capacity, cleaning, Fourier, and Clifford). |
| `binary_disjunctive_generation_constraints(max_local)` | `max_local: dict` | `None` | Adds binary MILP constraints preventing simultaneous hourly generation between `left` and `right` generator groups for tags using `AllowedSwitchingMethods.milp`. |
| `binary_disjunctive_capacity_constraints(max_local)` | `max_local: dict` | `None` | Adds binary MILP constraints preventing simultaneous non-zero installed capacity (for years $y \ge 1$) between `left` and `right` generator groups using `AllowedSwitchingMethods.milp`. |
| `cleaning_disjunctive_generation_constraints(max_local)` | `max_local: dict` | `None` | Generates deterministic binary pseudo-drivers (`disjunctive_gen_pseudo_bin` + `cleaning_data`) and bounds left/right generation for tags configured with the `"cleaning"` method. |
| `fourier_disjunctive_generation_constraints(max_local)` | `max_local: dict` | `None` | Iterates through all methods in `AllowedSwitchingMethods.fourier_methods()` and delegates to `fourier_by_method`. |
| `fourier_by_method(max_local, method_name)` | `max_local: dict`<br>`method_name: str` | `None` | Formulates continuous orthogonality constraints using Fourier basis matrices (`xbeta`), modal variables (`cn`, `dn`), optional relaxation bounds, and even/odd parity constraints. |
| `clifford_disjunctive_generation_constraints(max_local)` | `max_local: dict` | `None` | Iterates through all methods in `AllowedSwitchingMethods.clifford_methods()` and delegates to `clifford_by_method`. |
| `clifford_by_method(max_local, method_name)` | `max_local: dict`<br>`method_name: str` | `None` | Formulates continuous orthogonality constraints using Clifford algebra gamma matrix representations via `clifford_orthogonality`. |

### Internal Helper Methods

| Method | Parameters | Returns | Description |
| :--- | :--- | :--- | :--- |
| `_estimate_max_gen(max_local, left_idxs, right_idxs)` | `max_local: dict`<br>`left_idxs: list[int]`<br>`right_idxs: list[int]` | `float` | Computes the overall Big-M upper bound across both `left` and `right` generator groups by taking the maximum of `_estimate_max_power`. |
| `_max_local_gen()` | `None` | `dict[int, float]` | Calculates maximum possible capacity for local generators inside Local Balancing Stacks (LBS) assuming full consumer adoption ($	ext{fraction} = 1$). Raises `ValueError` if LBS-to-bus mapping is ambiguous. |
| `_estimate_max_power(gen_idx, max_local_dict)` | `gen_idx: int`<br>`max_local_dict: dict` | `float` | Determines the upper capacity bound for a single generator from global type limits, global unit limits, base capacity, and local estimates, scaled by a `1.1` safety margin. Raises `DisjunctiveValidatorException` if no upper bound is defined. |

---

## Generated Model Constraints

| Constraint Name Pattern | Mathematical Formulation | Condition / Scope |
| :--- | :--- | :--- |
| `{tag}__MILP_GEN_DISJ_CONSTRAINT_LEFT` | $rac{\sum_{g \in L} 	ext{gen}_g}{M} \le z_{	ext{gen}}$ | MILP generation tag where $M > 0$ |
| `{tag}__MILP_GEN_DISJ_CONSTRAINT_RIGHT` | $rac{\sum_{g \in R} 	ext{gen}_g}{M} + z_{	ext{gen}} \le 1.0$ | MILP generation tag where $M > 0$ |
| `{tag}__MILP_ZERO_GEN_DISJ_CONSTRAINT_LEFT` / `_RIGHT` | $\sum_{g \in L} 	ext{gen}_g = 0.0$, $\sum_{g \in R} 	ext{gen}_g = 0.0$ | MILP generation tag where $M = 0$ |
| `{tag}__MILP_CAPACITY_DISJ_CONSTRAINT_LEFT` | $rac{\sum_{g \in L} 	ext{cap}_{g, y \ge 1}}{M} \le z_{	ext{cap}}$ | MILP capacity tag where $M > 0$ |
| `{tag}__MILP_CAPACITY_DISJ_CONSTRAINT_RIGHT` | $rac{\sum_{g \in R} 	ext{cap}_{g, y \ge 1}}{M} + z_{	ext{cap}} \le 1.0$ | MILP capacity tag where $M > 0$ |
| `{tag}__MILP_ZERO_CAPACITY_DISJ_CONSTRAINT_LEFT` / `_RIGHT` | $\sum_{g \in L} 	ext{cap}_{g, y \ge 1} = 0.0$, $\sum_{g \in R} 	ext{cap}_{g, y \ge 1} = 0.0$ | MILP capacity tag where $M = 0$ |
| `CLEANING_DISJUNCTIVE_GEN_{tag}_LEFT_CONSTRAINT` / `_RIGHT_CONSTRAINT` | $\sum_{g \in L} 	ext{gen}_g \le 	ext{gen}_{	ext{left},0} \cdot M$, $\sum_{g \in R} 	ext{gen}_g \le 	ext{gen}_{	ext{right},0} \cdot M$ | Tags using `"cleaning"` switching method |
| `{tag}_RIGHT_DISJ_GEN_FOURIER_CONSTRAINT` / `_LEFT_...` | $rac{	ext{gen}_R}{M} - x_{	ext{right},0} \le c_n \cdot eta$, $rac{	ext{gen}_L}{M} - x_{	ext{left},0} \le d_n \cdot eta$ | Fourier methods where $M > 10^{-	ext{prec}}$ |
| `{tag}_DISJ_GEN_BASE_FOURIER_CONSTRAINT` | $\sum_m (c_0 \cdot d_n + d_0 \cdot c_n) = 0$ | Fourier methods when $	ext{relaxation} \le \epsilon$ |
| `{tag}_DISJ_GEN_BASE_RELAXATION_MINUS` / `_PLUS` | $-x_{	ext{max}} \cdot r \le \sum_m (c_0 \cdot d_n + d_0 \cdot c_n) \le x_{	ext{max}} \cdot r$ | Fourier methods when $\epsilon < 	ext{relaxation} 
e 1$ |
| `{tag}_DISJ_GEN_EVEN_ODD_CONSTRAINT` | Parity restrictions on $c_n, d_n$ via `even_constraints` / `odd_constraints` | Fourier `even` or `odd` switching methods |
| `{tag}_CLIFF_RIGHT_DISJ_GEN_CLIFFORD_CONSTRAINT` / `_LEFT_...` | $rac{	ext{gen}_R}{M} - x_{	ext{right},0} \le 	ext{corr}_0$, $rac{	ext{gen}_L}{M} - x_{	ext{left},0} \le 	ext{corr}_1$ | Clifford methods where $M > 10^{-	ext{prec}}$ (or zero-generation constraints if $M \le 10^{-	ext{prec}}$) |

*(Note: $L$ and $R$ denote left and right generator index sets, and $M$ denotes `upper_value`.)*

---

## Exceptions

* **`DisjunctiveValidatorException`**: Raised in `_estimate_max_power` if neither the generator nor its generator type defines a maximum capacity or base capacity.
* **`ValueError`**: Raised in `_max_local_gen` if a generator's buses map to more than one Local Balancing Stack (`len(gen_lbs) != 1`).

---

## Usage Example

``` 
from linopy import Model
from pyzefir.optimization.linopy.constraints_builder.disjunctive_generation import (
    DisjunctiveGenerationBuilder,
)

model = Model()
builder = DisjunctiveGenerationBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
builder.build_constraints()
```
