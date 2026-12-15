# `BalancingConstraintsBuilder`

## Overview

`BalancingConstraintsBuilder` is a concrete subclass of [`PartialConstraintsBuilder`](PartialConstraintsBuilder_documentation.md) located in `pyzefir.optimization.linopy.constraints_builder`. It constructs linear constraints governing nodal energy balance, demand chunk energy delivery, and Demand-Side Response (DSR) load shifting within a `linopy` power network optimization model.

---

## Class Signature & Inheritance

``` 
class BalancingConstraintsBuilder(PartialConstraintsBuilder):
    ...
```

* **Module:** `pyzefir.optimization.linopy.constraints_builder`
* **Base Class:** `PartialConstraintsBuilder`
* **Inherited Attributes:** `indices`, `parameters`, `variables`, `model`, `expr`

---

## Public Methods

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `build_constraints()` | `None` | Entry point that orchestrates building all balancing, demand chunk, and DSR load-shifting constraints. |
| `balancing_constraint()` | `None` | Adds the nodal energy balance equality constraint for every bus in `self.indices.BUS`. |
| `demand_chunk_balancing_constraint()` | `None` | Adds multi-hour period energy delivery constraints for every configured demand chunk (`DEMCH`). |
| `load_shifting_constraints()` | `None` | Iterates over buses equipped with DSR within a Local Balancing Stack (LBS) and adds hourly and interval-based shifting constraints. |

---

## Generated Model Constraints

| Constraint Name Pattern | Mathematical Formulation | Scope & Trigger Condition |
| :--- | :--- | :--- |
| `{bus_name}_BALANCING_CONSTRAINT` | $\text{shift} + \text{net\_load} + \text{net\_outflow} = \text{ens} + \text{net\_inflow} + \text{net\_injection}$ | Added for every bus in `indices.BUS`. |
| `DEMCH_{dch_idx}_START_{p_start}_END_{p_end}_BALANCING_CONSTRAINT` | $\sum_{h=p_{\text{start}}}^{p_{\text{end}}} \left(\sum_{g} \text{gen\_dch}_{dch,g,h} + \sum_{s} \text{stor\_dch}_{dch,s,h}\right) = \text{demand}_{dch,p,y}$ | Added for each period `(p_start, p_end)` of each demand chunk when at least one generator or storage contributes. |
| `DSR_{dsr_idx}_BUS_{bus_idx}_RANGE_{[start, stop]}_COMPENSATION_CONSTRAINT` | $\sum_{h \in I} \text{shift\_plus}_{b,h} = \alpha_{\text{comp}, dsr} \sum_{h \in I} \text{shift\_minus}_{b,h}$ | Added for each balancing interval $I$ on buses with DSR mapped to an LBS. |
| `DSR_{dsr_idx}_BUS_{bus_idx}_RANGE_{[start, stop]}_RELATIVE_SHIFT_CONSTRAINT` | $\sum_{h \in I} \text{shift\_minus}_{b,h} \le r_{\text{lim}, dsr} \sum_{h \in I} \text{net\_load}_{b,h}$ | Added per interval $I$ when `dsr_idx` is present in `parameters.dsr.relative_shift_limit`. |
| `DSR_{dsr_idx}_BUS_{bus_idx}_RANGE_{[start, stop]}_ABSOLUTE_SHIFT_CONSTRAINT` | $\sum_{h \in I} \text{shift\_minus}_{b,h} \le A_{\text{lim}, dsr}$ | Added per interval $I$ when `dsr_idx` is present in `parameters.dsr.abs_shift_limit`. |
| `LOAD_SHIFTING_RELATIVE_HOURLY_LIMIT_CONSTRAINT_BUS_{bus_idx}_DSR{dsr_idx}` | $\text{shift\_minus}_{b} \le \text{net\_load}_{b} \cdot r_{h-, dsr}$ | Added when `dsr_idx` is present in `parameters.dsr.hourly_relative_shift_minus_limit`. |
| `LOAD_COMPENSATION_RELATIVE_HOURLY_LIMIT_CONSTRAINT_BUS_{bus_idx}_DSR{dsr_idx}` | $\text{shift\_plus}_{b} \le \text{net\_load}_{b} \cdot r_{h+, dsr}$ | Added when `dsr_idx` is present in `parameters.dsr.hourly_relative_shift_plus_limit`. |

---

## Internal Helper Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `_shift` | `bus_idx: int` | `LinearExpression \| float` | Returns `shift_plus[bus_idx] - shift_minus[bus_idx]` if the bus has DSR enabled; otherwise `0.0`. |
| `_bus_net_inflow` | `bus_idx: int` | `LinearExpression \| float` | Sums net line inflows (`expr.netto_flow_l(line_idx)`) for all incoming lines on the bus. |
| `_bus_outflow` | `bus_idx: int` | `LinearExpression \| float` | Sums line flow variables (`variables.line.flow`) for all outgoing lines on the bus. |
| `_bus_net_load` | `bus_idx: int` | `LinearExpression` | Computes total bus load as `expr.fraction_dem(bus_idx) + _converters_demand(bus_idx)`. |
| `_converters_demand` | `bus_idx: int` | `LinearExpression \| float` | Computes input energy consumed by energy-converting generators connected to the bus (`gen / conv_rate`). |
| `_bus_net_injection` | `bus_idx: int` | `LinearExpression` | Sums net injections from storages and generators at the bus. |
| `_generators_net_injection` | `bus_idx: int` | `LinearExpression \| float` | Sums `gen_et[gen_idx][bus_et]` across all generators connected to `bus_idx` matching the bus energy type. |
| `_storages_net_injection` | `bus_idx: int` | `LinearExpression` | Computes `_storages_net_bus_balance(bus_idx) - _storages_net_demand_chunk_generation(bus_idx)`. |
| `_storages_net_bus_balance` | `bus_idx: int` | `LinearExpression \| float` | Sums `expr.gen_netto_st(st_idx) - load` across all storage units on the bus. |
| `_storages_net_demand_chunk_generation` | `bus_idx: int` | `LinearExpression \| float` | Sums storage generation allocated to demand chunks (`gen_dch`) for storages on the bus. |
| `_gen_compensation_constraint` | `interval: range, bus_idx: int, dsr_idx: int` | `None` | Enforces energy conservation (scaled by `compensation_factor`) between upward and downward shifts within an interval. |
| `_gen_relative_shift_limit` | `interval: range, bus_idx: int, dsr_idx: int` | `None` | Caps cumulative downward shift over an interval to a fraction of cumulative bus net load. |
| `_gen_abs_shift_limit` | `interval: range, bus_idx: int, dsr_idx: int` | `None` | Caps cumulative downward shift over an interval to a fixed absolute limit. |
| `_shift_minus_relative_hourly_limit_constraint` | `bus_idx: int, dsr_idx: int` | `None` | Delegates creation of the hourly downward shift limit constraint. |
| `_shift_plus_relative_hourly_limit_constraint` | `bus_idx: int, dsr_idx: int` | `None` | Delegates creation of the hourly upward shift limit constraint. |
| `_load_shifting_relative_hourly_limit_constraint` | `bus_idx, dsr_idx, shift_var, limit_param, constr_name` | `None` | Generic helper adding `shift_var[bus_idx] <= _bus_net_load(bus_idx) * limit_param[dsr_idx]`. |

---

## Usage Example

``` 
from pyzefir.optimization.linopy.constraints_builder.balancing import BalancingConstraintsBuilder

builder = BalancingConstraintsBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
builder.build_constraints()
```
