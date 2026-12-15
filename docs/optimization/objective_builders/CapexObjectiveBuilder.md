# `CapexObjectiveBuilder`

## Overview

`CapexObjectiveBuilder` is a concrete subclass of `ObjectiveBuilder` responsible for constructing the capital expenditure (`CAPEX`) component of the optimization objective function for energy generators and storage systems.

It aggregates annualized, discounted investment costs across the simulation horizon by separating assets into two categories:
* **Global (non-location-based) assets:** Individual generators and storage units not assigned to a Local Balancing Stack (`LBS`), tracked via `cap_plus`.
* **Local (location-based) assets:** Aggregated generator and storage technologies assigned to consumer aggregates (`AGGR`), tracked via `tcap_plus`.

That is, there are two different mechanisms of calculating capex costs. For central technologies, the global capex is calculated multiplying capex cost parameter by the corresponding capacity divided by its lifetime (to include financing). The resulting cost is also discounted using  discount rate coefficient. On the other hand, capex for LBS technologies is a little bit different. It is not strictly speaking per device, but per technology related with certain aggregate connected to certain Balancing Stacks. In particular, if two LBS's LBS1 and LBS2 are connected to the same aggregate AGGR0, then capex cost will be calculated from total capacity spread over LBS1 and LBS2. If in LBS1 a heat pump increases by 10 MW, while in LBS decreases by the same amount, this it will not affect capex. 

---

## Class Signature & Inheritance

``` 
class CapexObjectiveBuilder(ObjectiveBuilder)
```

* **Module:** `pyzefir.optimization.linopy.objective_builder.capex` (or corresponding objective builder module)
* **Inherits from:** `pyzefir.optimization.linopy.objective_builder.ObjectiveBuilder`

---

## Methods

### Public Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `build_expression` | `self` | `LinearExpression` | Entry point that constructs and returns the combined global and local CAPEX objective expression (`self.global_capex() + self.local_capex()`). |
| `local_capex` | `self` | `LinearExpression` | Computes total CAPEX for location-based generator types (`tgen`) and storage types (`tstor`) across all consumer aggregates. |
| `global_capex` | `self` | `LinearExpression` | Computes total CAPEX for individual non-LBS generators (`gen`) and storage units (`stor`). |
| `global_capex_per_unit_per_year` *(static)* | `capex: np.ndarray`<br>`cap_plus: Variable`<br>`disc_rate: np.ndarray`<br>`lt: int`<br>`s_idx: int`<br>`u_idx: int`<br>`y_idxs: IndexingSet` | `LinearExpression \| float` | Calculates the discounted, amortized investment cost for a single global unit `u_idx` incurred in evaluation year `s_idx`. |
| `local_capex_per_unit_per_year` *(static)* | `capex: np.ndarray`<br>`tcap_plus: Variable`<br>`disc_rate: np.ndarray`<br>`lt: int`<br>`s_idx: int`<br>`ut_idx: int`<br>`aggr_idx: int`<br>`y_idxs: IndexingSet` | `LinearExpression \| float` | Calculates the discounted, amortized investment cost for a local technology type `ut_idx` in aggregate `aggr_idx` incurred in evaluation year `s_idx`. |

### Internal / Helper Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `_global_capex` | `self`<br>`cap_plus: Variable`<br>`unit_type_param: GeneratorTypeParameters \| StorageTypeParameters`<br>`unit_type_idx: dict`<br>`non_lbs_unit_idxs: set`<br>`multipliers: dict[int, float] \| None = None` | `LinearExpression \| float` | Iterates over all non-LBS units and simulation years, accumulating `global_capex_per_unit_per_year` scaled by optional capacity cost multipliers. |
| `_local_capex` | `self`<br>`tcap_plus: Variable`<br>`unit_type_param: GeneratorTypeParameters \| StorageTypeParameters`<br>`aggr_map: dict[..., set]`<br>`multipliers: dict[int, float] \| None = None` | `LinearExpression \| float` | Iterates over all consumer aggregates, local technology types, and simulation years, accumulating `local_capex_per_unit_per_year` scaled by optional capacity cost multipliers. |
| `_amortization_matrix_indicator` *(static)* | `lt: int`<br>`yy: IndexingSet` | `np.ndarray` | Generates a binary 2D matrix $A_{y, s} \in \{0, 1\}$ indicating whether capacity added in year $y$ is still being amortized in year $s$ ($y \le s \le \min(y + lt - 1, |Y|)$). |

---

## Mathematical Formulation

For each investment year $y \in Y$ and evaluation year $s \in Y$, the amortized annual cost is divided evenly over the asset lifetime $lt$ and discounted using `disc_rate[s]`:

$$
\text{CAPEX}_{\text{global}} = \sum_{u \in U_{\text{global}}} m_{t(u)} \sum_{s \in Y} \sum_{y \in Y} A_{y, s}^{(lt)} \cdot \frac{\text{capex}_{t(u), y} \cdot \text{cap\_plus}_{u, y} \cdot d_s}{lt_{t(u)}}
$$

$$
\text{CAPEX}_{\text{local}} = \sum_{a \in \text{AGGR}} \sum_{t \in T_a} m_t \sum_{s \in Y} \sum_{y \in Y} A_{y, s}^{(lt)} \cdot \frac{\text{capex}_{t, y} \cdot \text{tcap\_plus}_{a, t, y} \cdot d_s}{lt_t}
$$

Where:
* $m_t$: Generator capacity cost multiplier (`brutto` vs `netto` via `get_generator_types_capacity_multipliers`), equal to $1.0$ for storages.
* $A_{y, s}^{(lt)}$: Binary amortization indicator from `_amortization_matrix_indicator`.
* $d_s$: Discount rate factor computed via `self.expr.discount_rate(...)`.

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.capex import CapexObjectiveBuilder

capex_builder = CapexObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)

capex_objective = capex_builder.build_expression()
model.add_objective(capex_objective, sense="min")
```
