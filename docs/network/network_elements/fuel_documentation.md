# Fuel

## Overview

`Fuel` is a dataclass inheriting from `NetworkElement` that models a fuel resource within the energy network structure. It defines fuel-specific physical and economic properties—such as energy content, annual cost, annual availability limits, and emission factors—that can be referenced by dispatchable generators.

**Module:** `pyzefir.model.network_elements.fuel` (or `pyzefir.model`)  
**Inherits from:** `NetworkElement`  
**Decorator:** `@dataclass`

---

## Attributes

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Unique identifier of the fuel element (inherited from `NetworkElement`). |
| `emission` | `dict[str, float]` | Dictionary mapping emission type names (e.g., `"CO2"`, `"NOx"`) to emission quantities produced per unit of consumed fuel. |
| `availability` | `pd.Series \| None` | Optional annual series specifying the maximum available quantity of the fuel for each simulation year (`length == network.constants.n_years`). If `None`, fuel availability is unbounded. |
| `cost` | `pd.Series` | Annual series specifying the cost of one unit of fuel for each simulation year (`[$/unit]`, `length == network.constants.n_years`). |
| `energy_per_unit` | `float` | Amount of energy obtained from burning one unit of fuel (`float` or `int`). |

---

## Methods

### Public Methods

#### `validate`

``` 
def validate(
    self,
    network: Network,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Performs full validation of the `Fuel` instance against network rules and records any errors in the provided `ValidationExceptionCollector`.

**Validation Steps:**
1. Validates the `name` attribute type via `_validate_name_type`.
2. Validates attribute types and series lengths (`availability`, `cost`, `energy_per_unit`, `emission`) via `_validate_attributes`.
3. If `emission` is a `dict`, verifies that all specified emission types are registered in `network.emission_types` via `_validate_emission`.

**Parameters:**
* `network` (`Network`): The parent network instance containing simulation constants (`n_years`) and registered `emission_types`.
* `exception_collector` (`ValidationExceptionCollector`): Collector instance used to accumulate `NetworkValidatorException` errors.

---

### Internal Validation Methods

#### `_validate_attributes`

``` 
def _validate_attributes(
    self,
    network: Network,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Validates the types and dimensions of `Fuel` attributes:
* **`availability`**: If not `None`, validates that it is a `pd.Series` matching `network.constants.n_years` via `validate_series`.
* **`cost`**: Validates that it is a `pd.Series` matching `network.constants.n_years` via `validate_series`.
* **`energy_per_unit`**: Checks that the value is an instance of `float | int`.
* **`emission`**: Uses `validate_dict_type` to ensure keys are `str` and values are `float | int`.

#### `_validate_emission`

``` 
def _validate_emission(
    self,
    network: Network,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Checks whether every emission type key in `self.emission` exists in `network.emission_types`. Appends a `NetworkValidatorException` for each undefined emission type.

---

## Usage Example

``` 
import pandas as pd
from pyzefir.model.network_elements.fuel import Fuel
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

natural_gas = Fuel(
    name="natural_gas",
    emission={"CO2": 0.202, "NOx": 0.0001},
    availability=pd.Series([1000.0, 950.0, 900.0], index=[0, 1, 2]),
    cost=pd.Series([45.0, 47.5, 50.0], index=[0, 1, 2]),
    energy_per_unit=10.5,
)

collector = ValidationExceptionCollector()
natural_gas.validate(network=network, exception_collector=collector)
```
