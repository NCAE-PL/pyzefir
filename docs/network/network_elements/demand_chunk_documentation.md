# DemandChunk 

## Overview
The `DemandChunk` class represents a specific chunk of energy demand defined over discrete time intervals across simulation years within an energy network model. It inherits from `NetworkElement` and is implemented as a `@dataclass`.

- **Module:** `pyzefir.model.network_elements.demand_chunk` (or corresponding model element module)
- **Inherits from:** `NetworkElement`
- **Decorator:** `@dataclass`

---

## Attributes

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | *(Inherited from `NetworkElement`)* Unique identifier of the demand chunk element. |
| `tag` | `str` | Tag identifier associating the demand chunk with specific generators or storage units in the network. |
| `energy_type` | `str` | Type of energy requested by the demand chunk (must be registered in `network.energy_types`). |
| `periods` | `np.ndarray` | 2D integer array of shape `(n_periods, 2)`, where each row specifies `[period_start, period_end]` hour indices (`period_start < period_end`). |
| `demand` | `np.ndarray` | 2D numeric (`float` or `int`) matrix of shape `(n_periods, n_years)` specifying the energy demand for each period across every simulation year. |

---

## Methods

### Public Methods

#### `validate`
``` 
def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```
Validates the integrity and consistency of the `DemandChunk` instance against the provided `Network` configuration, appending any discovered errors to `exception_collector`.

- **Parameters:**
  - `network` (`Network`): The network instance to which the demand chunk belongs.
  - `exception_collector` (`ValidationExceptionCollector`): Collector instance used to accumulate `NetworkValidatorException` errors during validation.
- **Validation Rules:**
  1. **Tag Validation:** Checks that `tag` is a `str` and exists in the union of all tags defined across `network.generators` and `network.storages`.
  2. **Energy Type Validation:** Checks that `energy_type` is a `str` and is defined in `network.energy_types`.
  3. **Periods & Demand Validation:** Invokes `_validate_periods_and_demand(exception_collector, network)`.

---

### Private / Internal Methods

#### `_validate_periods_and_demand`
``` 
def _validate_periods_and_demand(
    self,
    exception_collector: ValidationExceptionCollector,
    network: Network,
) -> None
```
Performs structural, dimensional, and data-type checks on the `periods` and `demand` arrays.

- **Parameters:**
  - `exception_collector` (`ValidationExceptionCollector`): Collector instance for validation errors.
  - `network` (`Network`): The parent network containing simulation constants (such as `network.constants.n_years`).
- **Validation Rules:**
  - **Row Count Consistency:** Ensures `len(self.periods) == len(self.demand)`.
  - **Periods Columns:** Verifies `self.periods.shape[1] == 2`.
  - **Chronological Order:** Verifies that for every row in `periods`, `period_start < period_end` (`self.periods[:, 0] < self.periods[:, 1]`).
  - **Simulation Horizon Match:** Ensures `self.demand.shape[1] == network.constants.n_years`.
  - **Periods Data Type:** Checks that `self.periods.dtype` is an integer subtype (`np.integer`).
  - **Demand Data Type:** Checks that `self.demand.dtype` is a floating-point or integer subtype (`np.floating` or `np.integer`).

---

## Usage Example

``` 
import numpy as np
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

# Define 2 demand periods (hours 0-12 and 24-36) over 3 simulation years
periods = np.array([[0, 12], [24, 36]], dtype=np.int64)
demand = np.array([
    [100.0, 105.0, 110.0],
    [150.0, 155.0, 160.0],
], dtype=np.float64)

chunk = DemandChunk(
    name="industrial_peak_demand",
    tag="flexible_gen",
    energy_type="electricity",
    periods=periods,
    demand=demand,
)

collector = ValidationExceptionCollector()
chunk.validate(network=network, exception_collector=collector)
```
