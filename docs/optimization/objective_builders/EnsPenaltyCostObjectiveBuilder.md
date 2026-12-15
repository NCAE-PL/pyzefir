# `EnsPenaltyCostObjectiveBuilder`

## Overview

`EnsPenaltyCostObjectiveBuilder` is a concrete subclass of `ObjectiveBuilder` responsible for constructing the objective term that penalizes **Energy Not Supplied (ENS)** across network buses.

To ensure that unserved energy is only utilized as a last resort when physical or economic constraints prevent full demand satisfaction, this builder dynamically computes a high base cost from the maximum marginal costs across the entire system (variable fuel/emission costs, DSR costs, OPEX, CAPEX, and transmission fees) and multiplies it by user-defined, energy-type-specific ENS penalty coefficients.

---

## Class Signature & Inheritance

``` 
class EnsPenaltyCostObjectiveBuilder(ObjectiveBuilder)
```

* **Module:** `pyzefir.optimization.linopy.objective_builder.ens_penalty`
* **Inherits from:** `pyzefir.optimization.linopy.objective_builder.ObjectiveBuilder`

---

## Methods

### Public Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `build_expression` | `self` | `LinearExpression \| float` | Entry point that checks whether ENS penalties are configured (`_ens_penalty_defined()`) and returns `build_ens_penalty_expression()`, or `0.0` otherwise. |
| `build_ens_penalty_expression` | `self` | `LinearExpression \| float` | Groups buses by energy type (`ET`), applies the calculated ENS penalty rate per energy type, and sums discounted, year-aggregated `bus_ens` variables. |

### Internal / Helper Methods

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `_h_scale` | `self` | `float` | Returns `self.parameters.scenario_parameters.hourly_scale`. |
| `_get_max_or_zero` *(static)* | `data: dict[str \| int, np.ndarray \| float]` | `float` | Extracts the maximum value from a dictionary of scalars/arrays, defaulting to `0.0` if empty. |
| `_ens_penalty_defined` | `self` | `bool` | Checks whether `parameters.scenario_parameters.ens_penalty_cost` is non-empty. |
| `_get_ens_penalty` | `self` | `dict[str, float]` | Computes the final penalty rate per energy type as `ens_penalty_coefficient * base_cost`, where `base_cost` is the maximum across variable, DSR, OPEX, CAPEX, and transmission fee costs. |
| `_get_max_var_cost` | `self` | `float` | Sums maximum fuel and emission costs per energy unit across all fuels. |
| `_fuel_cost_per_energy_unit` | `self`, `fuel_idx: int` | `float` | Computes $(\max(\text{unit\_cost}) / \text{energy\_per\_unit}) \times \text{hourly\_scale}$ for a given fuel. |
| `_fuel_max_emission_cost_per_energy_unit` | `self`, `fuel_idx: int` | `float` | Computes the maximum emission cost per energy unit for a given fuel scaled by `hourly_scale`. |
| `_get_max_capex_cost` | `self` | `float` | Returns the maximum CAPEX across `tgen` and `tstor`. |
| `_get_max_opex_cost` | `self` | `float` | Returns the maximum OPEX across `tgen` and `tstor`. |
| `_get_max_dsr_cost` | `self` | `float` | Returns the maximum `dsr.penalization_minus` scaled by `hourly_scale`. |
| `_get_max_transmission_fee_cost` | `self` | `float` | Returns the maximum `tf.fee` scaled by `hourly_scale`. |

---

## Mathematical Formulation

1. **System Reference Base Cost:**
   $$
   C_{\text{base}} = \max\left(C_{\text{var}}^{\max},\; C_{\text{DSR}}^{\max},\; C_{\text{OPEX}}^{\max},\; C_{\text{CAPEX}}^{\max},\; C_{\text{TF}}^{\max}\right)
   $$

2. **Energy-Type Penalty Rate:**
   $$
   P_{et} = \alpha_{et} \cdot C_{\text{base}}
   $$

3. **Objective Expression:**
   $$
   C_{\text{ENS}} = \sum_{et \in \text{ET}_{\text{ENS}}} \sum_{b \in B_{et}} \sum_{y \in Y} \sum_{h \in H} \text{bus\_ens}_{b, h, y} \cdot w_y \cdot d_y \cdot P_{et}
   $$

Where $\alpha_{et}$ is `scenario_parameters.ens_penalty_cost[et]`, $w_y$ is `years_aggregation_array`, and $d_y$ is `discount_factor()`.

---

## Usage Example

``` 
from pyzefir.optimization.linopy.objective_builder.ens_penalty import (
    EnsPenaltyCostObjectiveBuilder,
)

ens_builder = EnsPenaltyCostObjectiveBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
)

ens_penalty_expr = ens_builder.build_expression()
```
