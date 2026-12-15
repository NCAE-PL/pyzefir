# `CapacityEvolutionConstrBuilder`

## Overview

`CapacityEvolutionConstrBuilder` is a concrete subclass of [`PartialConstraintsBuilder`](PartialConstraintsBuilder_documentation.md) responsible for modeling multi-year capacity expansion, retirement, lifetime expiration, and operational power limits for both generators and storage units.

It handles two distinct topological scopes:
1. **Global (non-aggregated) units:** Individual generators and storages not belonging to a Local Balancing Stack (LBS).
2. **Local (aggregated) units:** Technology-level capacity variables (`tcap`, `tcap_plus`, `tcap_minus`, `tcap_base_minus`) linked to aggregated consumers (`AGGR`) and device-level nominal power bounds.

---

## Class Signature & Inheritance

``` 
class CapacityEvolutionConstrBuilder(PartialConstraintsBuilder):
    ...
```

* **Module:** `pyzefir.optimization.linopy.constraints_builder`
* **Base Class:** `PartialConstraintsBuilder`
* **Inherited Attributes:** `indices`, `parameters`, `variables`, `model`, `expr`

---

## Public Methods

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `build_constraints()` | `None` | Orchestrates building capacity evolution, supplementary bounds, base capacity, and device min/max power constraints. |
| `capacity_evolution_constraints()` | `None` | Builds multi-year capacity balance equations for both global units and local aggregated technologies. |
| `supplementary_evolution_constraints()` | `None` | Builds decommissioning upper bounds and local `tcap` $\leftrightarrow$ `cap` aggregation equations. |
| `base_capacity_constraints()` | `None` | Fixes year `0` installed capacities (`cap`) of all generators and storages to their `base_cap` parameters. |
| `generator_n_min_max_power_constraints()` | `None` | Enforces minimum and maximum nominal device power limits for aggregated generators and storages. |

---

## Generated Model Constraints

| Constraint Name Pattern | Description & Mathematical Logic |
| :--- | :--- |
| `GEN_{idx}_Y0_CAP_CONSTRAINT`<br>`STOR_{idx}_Y0_CAP_CONSTRAINT` | Sets initial capacity at $y = 0$: $\text{cap}_{u, 0} = \text{base\_cap}_{u}$. |
| `{unit_ii.name}_{u_name}_Y_{y}_CAPACITY_EVOLUTION_CONSTRAINT` | Global unit capacity balance at year $y$: $\text{cap}_{u, y} = \text{initial\_cap}_{u, y} + \sum_{s} \text{cap\_plus}_{u, s} - \sum_{s, t} \text{cap\_minus}_{u, s, t}$, accounting for build time (`bt`) and lifetime (`lt`). |
| `aggr_{aggr_idx}_{unit_type}_type_{t_idx}_Y_{y}_LOCAL_CAPACITY_EVOLUTION_CONSTRAINT` | Aggregated technology capacity balance for `tcap` at `(aggr_idx, t_idx, y)` using summed `base_cap`, `tcap_plus`, `tcap_minus`, and `tcap_base_minus`. |
| `{unit_ii.name}_{u_name}_Y_{y}_ZERO_REDUCED_CAPACITY_CONSTRAINT` | Prohibits premature decommissioning (`cap_minus == 0`) during active build/lifetime windows `_t_range(y, y, lt, bt)`. |
| `{unit_ii.name}_{u_name}_Y_{y}_REDUCED_CAPACITY_UB_CONSTRAINT` | Ensures cumulative decommissioning from vintage $y$ does not exceed additions in year $y$: $\sum_{s} \text{cap\_minus}_{u, y, s} \le \text{cap\_plus}_{u, y}$. |
| `aggr_idx_{aggr_idx}_{dim}_t_idx_{type_idx}_Y_{y}_LOCAL_ZERO_REDUCED_CAPACITY_CONSTRAINT` | Local technology equivalent of `ZERO_REDUCED_CAPACITY_CONSTRAINT` for `tcap_minus`. |
| `aggr_idx_{aggr_idx}_{dim}_t_idx_{type_idx}_Y_{y}_LOCAL_REDUCED_CAPACITY_UB_CONSTRAINT` | Local technology equivalent of `REDUCED_CAPACITY_UB_CONSTRAINT` ensuring $\sum_s \text{tcap\_minus} \le \text{tcap\_plus}$. |
| `cap_{aggr_idx}_{dim}_t_idx_{type_idx}_Y_{y}_CAP_LOCAL_SUM_CONSTRAINT` | Couples local technology capacity to individual units in the aggregator: $\text{tcap}_{aggr, t, y} = \sum_{u \in U_{aggr, t}} \text{cap}_{u, y}$. |
| `{aggr_idx}_{u_name}_{y}_DEVICE_MIN_POWER_CONSTRAINTS` | Enforces minimum nominal capacity for aggregated units ($y \ge 1$): $N_{\text{cons}} \cdot P_{\min} \cdot \text{fraction} \le \text{cap}_{u, y}$. |
| `{aggr_idx}_{u_name}_{y}_DEVICE_MAX_POWER_CONSTRAINS` | Enforces maximum nominal capacity for aggregated units ($y \ge 1$): $N_{\text{cons}} \cdot P_{\max} \cdot \text{fraction} \ge \text{cap}_{u, y}$. *(Note: `CONSTRAINS` spelling matches source code).* |

---

## Internal & Static Helper Methods

| Method | Signature | Description |
| :--- | :--- | :--- |
| `_build_capacity_evolution_constraints_gen_stor` | `() -> None` | Dispatches `_build_capacity_evolution_constraints` for generators and storages. |
| `_build_local_capacity_evolution_constraints_gen_stor` | `() -> None` | Dispatches `_build_local_capacity_evolution_constraints` for local generator and storage types. |
| `_build_reduced_capacity_upper_bound_constraints_gen_stor` | `() -> None` | Dispatches `_build_reduced_capacity_upper_bound_constraints` for generators and storages. |
| `_build_local_supplementary_capacity_upper_bound_constraints_gen_stor` | `() -> None` | Dispatches `_build_local_supplementary_capacity_upper_bound_constraints` for local generator and storage types. |
| `_build_capacity_evolution_constraints` | `(unit_ii, unit_par, unit_tpar, unit_tidx, unit_var, unit_aggr_map) -> None` | Core implementation of global capacity evolution equations (skips units in `unit_aggr_map`). |
| `_build_local_capacity_evolution_constraints` | `(unit_par, unit_tpar, unit_tidx, unit_tvar, unit_aggr_map, unit_aggr_tmap, unit_type) -> None` | Core implementation of local technology capacity evolution equations. |
| `_build_reduced_capacity_upper_bound_constraints` | `(unit_ii, unit_tpar, unit_tidx, unit_var, unit_aggr_map) -> None` | Core implementation of global decommissioning bounds. |
| `_build_local_supplementary_capacity_upper_bound_constraints` | `(unit_tpar, unit_tidx, unit_var, unit_tvar, unit_aggr_tmap, unit_aggr_map) -> None` | Core implementation of local decommissioning bounds and `tcap` summation constraints. |
| `_build_n_min_max_power_constraints` | `(unit_ii, unit_par, unit_var) -> None` | Matches units to LBS bus sets and triggers `_build_n_min_max_power_for_aggr_constraints`. |
| `_build_n_min_max_power_for_aggr_constraints` | `(lbs_idx, u_idx, u_name, unit_par, unit_var) -> None` | Builds device-level min/max nominal power constraints for a unit within an aggregated consumer. |
| `_get_unit_idx_from_type` *(static)* | `(unit_t_idx: dict[int, int], type_idx: int, unit_in_aggr: set[int]) -> list[int]` | Filters unit indices belonging to both `type_idx` and `unit_in_aggr`. |
| `_s_range` *(static)* | `(y: int, lt: int, bt: int) -> range` | Returns active investment vintage years `range(max(0, y - lt - bt + 1), y - bt + 1)`. |
| `_t_range` *(static)* | `(y: int, s: int, lt: int, bt: int) -> range` | Returns active decommissioning years `range(s + bt, min(y, s + bt + lt - 1) + 1)`. |

---

## Usage Example

``` 
from pyzefir.optimization.linopy.constraints_builder.capacity_evolution import CapacityEvolutionConstrBuilder

builder = CapacityEvolutionConstrBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
builder.build_constraints()
```
