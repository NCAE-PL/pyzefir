# AggregatedConsumer

**Module:** `pyzefir.model.network_elements.aggregated_consumer` (or corresponding model element module)  
**Inherits from:** `NetworkElement`  
**Decorators:** `@dataclass`

## Overview

`AggregatedConsumer` represents a group of energy consumers in the network structure that aggregates one or more `LocalBalancingStack` (LBS) units. It defines the consumer group's demand profile, annual energy consumption across energy types, population count, and the initial and allowable dynamic shares (fractions) of connected local balancing stacks over the simulation horizon.

The class provides comprehensive validation routines to verify data types, network references, mathematical boundary constraints, and inter-year transition limits before the model is constructed.

---

## Attributes

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | *(Inherited from `NetworkElement`)* Unique identifier of the aggregated consumer. |
| `demand_profile` | `str` | Unique name of the `DemandProfile` holding normalized hourly demand `pd.Series`. |
| `stack_base_fraction` | `dict[str, float]` | Maps `LocalBalancingStack.name` to a `float` representing the initial share (in base year `0`) for each technology. Values must be in `[0, 1]` and sum to `1.0`. |
| `yearly_energy_usage` | `dict[str, pd.Series]` | Maps energy type names (`str`) to `pd.Series` representing the total annual energy required by the aggregate for each simulation year. |
| `min_fraction` | `dict[str, pd.Series]` | Maps `LocalBalancingStack.name` to `pd.Series` defining the minimum allowed share (`[0, 1]`) of energy supplied by that stack per year. |
| `max_fraction` | `dict[str, pd.Series]` | Maps `LocalBalancingStack.name` to `pd.Series` defining the maximum allowed share (`[0, 1]`) of energy supplied by that stack per year. |
| `max_fraction_decrease` | `dict[str, pd.Series]` | Maps `LocalBalancingStack.name` to `pd.Series` defining the maximum allowable year-over-year decrease (`[0, 1]`) in the stack's share. |
| `max_fraction_increase` | `dict[str, pd.Series]` | Maps `LocalBalancingStack.name` to `pd.Series` defining the maximum allowable year-over-year increase (`[0, 1]`) in the stack's share. |
| `n_consumers` | `pd.Series` | Integer time series indicating the number of individual consumers represented by the aggregate in each simulation year (must be strictly positive). |
| `average_area` | `float \| None` | Optional average floor/surface area of a consumer in this aggregate. |

---

## Properties

### `available_stacks`

``` 
@property
def available_stacks(self) -> list[str]
```

Returns a list of unique `LocalBalancingStack` names associated with this `AggregatedConsumer` via the keys of `stack_base_fraction`.

* **Returns:** `list[str]` — Names of available local balancing stacks.

---

## Public Methods

### `validate`

``` 
def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Executes the full validation pipeline for the `AggregatedConsumer` instance against the given `Network` and appends any encountered errors to `exception_collector`.

**Validation Steps Performed:**
1. Validates the `name` attribute type (`_validate_name_type` from `NetworkElement`).
2. Validates `demand_profile` existence and energy type compatibility with connected stacks (`_validate_demand_profile`).
3. Validates `yearly_energy_usage` structure, index alignment, and energy type consistency (`_validate_yearly_energy_usage`).
4. Validates `n_consumers` series length, integer types, and positivity (`_validate_n_consumers`).
5. Validates `stack_base_fraction` types, bounds `[0, 1]`, sum equal to `1.0`, stack existence, and binary constraints if enabled (`_validate_stack_base_fraction`).
6. Validates dynamic fraction series (`min_fraction`, `max_fraction`, `max_fraction_decrease`, `max_fraction_increase`) and their cross-year consistency (`_validate_fractions`).
7. Validates that `average_area`, if provided (not `None`), is of type `float`.

**Parameters:**
* `network` (`Network`): The parent network object containing constants, demand profiles, and local balancing stacks.
* `exception_collector` (`ValidationExceptionCollector`): Collector instance where `NetworkValidatorException` objects are accumulated.

---

## Internal Validation Methods

The following helper methods decompose the validation rules executed by `validate`:

### Demand & Energy Usage Validation
* **`_validate_demand_profile(network: Network, exception_collector: ValidationExceptionCollector) -> None`**  
  Checks that `demand_profile` is a `str`, exists in `network.demand_profiles`, and that its energy types match the `buses_out` energy types of every connected `LocalBalancingStack`.
* **`_validate_yearly_energy_usage_types(exception_collector: ValidationExceptionCollector) -> bool`**  
  Verifies that `yearly_energy_usage` is a `dict[str, pd.Series]`.
* **`_validate_yearly_energy_usage(network: Network, exception_collector: ValidationExceptionCollector) -> None`**  
  Ensures `yearly_energy_usage` is non-empty, all energy type series share an identical `pd.Index`, and the energy types match those defined in connected stacks' `buses_out`.

### Base Fraction Validation
* **`_validate_stack_base_fraction_type(exception_collector: ValidationExceptionCollector) -> bool`**  
  Ensures `stack_base_fraction` is a `dict` with `str` keys and `int | float` values.
* **`_validate_stack_base_fraction(network: Network, exception_collector: ValidationExceptionCollector) -> None`**  
  Verifies that base fractions sum to `1.0` (using `math.isclose`), each value falls within `[0, 1]`, every referenced stack exists in `network.local_balancing_stacks`, and values are strictly `0` or `1` when `network.constants.binary_fraction` is enabled.

### Dynamic Fraction Validation
* **`_validate_fraction_types(number_of_years: int, exception_collector: ValidationExceptionCollector, fraction_name: str) -> bool`**  
  Validates dictionary key/value types (`str` -> `pd.Series`) for a given fraction attribute and delegates series validation to `_validate_series_types`.
* **`_validate_series_types(number_of_years: int, exception_collector: ValidationExceptionCollector, fraction_name: str) -> bool`**  
  Checks that each fraction `pd.Series` has length equal to `number_of_years`, an integer index, floating-point values, and all non-NaN entries within `[0, 1]`.
* **`_validate_fraction(fraction_name: str, network: Network, exception_collector: ValidationExceptionCollector) -> bool`**  
  Ensures referenced stacks exist in `available_stacks`, the base year (`iloc[0]`) is `NaN` (since base year shares are governed by `stack_base_fraction`), and values are in `{0, 1, np.nan}` when `binary_fraction` is active.
* **`_validate_fractions(network: Network, exception_collector: ValidationExceptionCollector) -> None`**  
  Orchestrates validation across `min_fraction`, `max_fraction`, `max_fraction_decrease`, and `max_fraction_increase`, invoking `_validate_fraction_values` if all individual checks pass.
* **`_validate_fraction_values(exception_collector: ValidationExceptionCollector) -> None`**  
  Converts `min_fraction` and `max_fraction` into DataFrames and runs cross-stack (`_validate_fraction_aggregated_values`) and per-stack (`_validate_stack_fractions`) checks.
* **`_validate_fraction_aggregated_values(min_df: pd.DataFrame, max_df: pd.DataFrame, exception_collector: ValidationExceptionCollector) -> None`**  
  Ensures that for every year, individual and summed `min_fraction` values do not exceed `1.0`, and if `max_fraction` is defined for all `available_stacks`, their annual sum is at least `1.0`.
* **`_validate_stack_fractions(exception_collector: ValidationExceptionCollector) -> None`**  
  Iterates over `available_stacks` and delegates per-stack boundary and transition validation to `_validate_fraction_per_stack`.
* **`_validate_fraction_per_stack(min_fraction, max_fraction, max_fraction_increase, max_fraction_decrease, exception_collector) -> None`** *(staticmethod)*  
  Enforces:
  * `min_fraction <= max_fraction` in every year.
  * `min_fraction[t+1] - max_fraction[t] <= max_fraction_increase[t]` (feasibility of required increase).
  * `min_fraction[t] - max_fraction[t+1] <= max_fraction_decrease[t]` (feasibility of required decrease).

### Consumer Count Validation
* **`_validate_n_consumers(n_years: int, exception_collector: ValidationExceptionCollector) -> None`**  
  Validates that `n_consumers` is a non-null integer `pd.Series` of length `n_years` with strictly positive (`> 0`) values.

---

## Usage Example

``` 
import numpy as np
import pandas as pd
from pyzefir.model.network_elements import AggregatedConsumer
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

years = pd.Index([0, 1, 2], dtype=np.int64)

consumer = AggregatedConsumer(
    name="Residential_Urban",
    demand_profile="Urban_Heat_Elec_Profile",
    stack_base_fraction={"Gas_Boiler_LBS": 0.7, "Heat_Pump_LBS": 0.3},
    yearly_energy_usage={
        "electricity": pd.Series([1200.0, 1250.0, 1300.0], index=years),
        "heat": pd.Series([3500.0, 3400.0, 3300.0], index=years),
    },
    min_fraction={
        "Gas_Boiler_LBS": pd.Series([np.nan, 0.2, 0.1], index=years),
        "Heat_Pump_LBS": pd.Series([np.nan, 0.3, 0.4], index=years),
    },
    max_fraction={
        "Gas_Boiler_LBS": pd.Series([np.nan, 0.8, 0.7], index=years),
        "Heat_Pump_LBS": pd.Series([np.nan, 0.8, 0.9], index=years),
    },
    max_fraction_decrease={
        "Gas_Boiler_LBS": pd.Series([np.nan, 0.2, 0.2], index=years),
        "Heat_Pump_LBS": pd.Series([np.nan, 0.1, 0.1], index=years),
    },
    max_fraction_increase={
        "Gas_Boiler_LBS": pd.Series([np.nan, 0.1, 0.1], index=years),
        "Heat_Pump_LBS": pd.Series([np.nan, 0.2, 0.2], index=years),
    },
    n_consumers=pd.Series([1000, 1020, 1050], index=years, dtype=np.int64),
    average_area=65.5,
)

collector = ValidationExceptionCollector()
consumer.validate(network=my_network, exception_collector=collector)
```
