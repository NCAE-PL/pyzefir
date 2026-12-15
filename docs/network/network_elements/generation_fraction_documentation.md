# GenerationFraction

## Overview

`GenerationFraction` is a dataclass inheriting from `NetworkElement` that defines minimum and maximum generation fraction constraints for generators or storages identified by tags within an energy network model [cite: 10].

- **Module:** `pyzefir.model.generation_fraction` (inferred from package structure)
- **Inherits from:** `NetworkElement`
- **Decorators:** `@dataclass`

---

## Attributes

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Inherited from `NetworkElement`. Unique identifier of the generation fraction constraint [cite: 10]. |
| `tag` | `str` | Primary identifier tag for a generator or storage unit [cite: 10]. |
| `sub_tag` | `str` | Secondary sub-identifier tag for a generator or storage unit [cite: 10]. |
| `fraction_type` | `str` | Type of generation fraction, indicating the temporal resolution/shape (e.g., `"yearly"`, `"hourly"`) [cite: 10]. |
| `energy_type` | `str` | Name of the energy type produced by the associated `GeneratorType` or `StorageType` [cite: 10]. |
| `min_generation_fraction` | `pd.Series` | Minimum generation fraction series with values in `[0.0, 1.0]` (or `NaN`), indexed across network simulation years (`n_years`) [cite: 10]. |
| `max_generation_fraction` | `pd.Series` | Maximum generation fraction series with values in `[0.0, 1.0]` (or `NaN`), indexed across network simulation years (`n_years`) [cite: 10]. |

---

## Methods

### Public Methods

#### `validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`
Executes the complete validation pipeline for the `GenerationFraction` instance against the provided `Network` [cite: 10]. Any detected validation errors are appended to `exception_collector` rather than raised immediately [cite: 10].

**Parameters:**
- `network` (`Network`): The network instance to which the `GenerationFraction` belongs [cite: 10].
- `exception_collector` (`ValidationExceptionCollector`): Collector object accumulating `NetworkValidatorException` instances [cite: 10].

**Validation Steps:**
1. `_validate_types`: Verifies attribute types [cite: 10].
2. `_validate_energy_type`: Verifies that `energy_type` exists in `network.energy_types` [cite: 10].
3. `_validate_fraction_series`: Validates length, data types, and `[0.0, 1.0]` value bounds of `min_generation_fraction` and `max_generation_fraction` [cite: 10].
4. `_validate_tags`: Verifies that `tag` and `sub_tag` exist among network generators/storages and match the specified `energy_type` [cite: 10].

---

### Internal Validation Methods

#### `_validate_types(self, exception_collector: ValidationExceptionCollector) -> None`
Checks that `tag`, `sub_tag`, `fraction_type`, and `energy_type` are instances of `str`, and that `min_generation_fraction` and `max_generation_fraction` are instances of `pd.Series` [cite: 10].

#### `_validate_fraction_series(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`
Validates both `min_generation_fraction` and `max_generation_fraction`:
- Uses `validate_series` to verify series length equals `network.constants.n_years`, values are of type `float`, and `NaN` values are permitted (`allow_null=True`) [cite: 10].
- Ensures all non-null values fall within the closed interval `[0.0, 1.0]` [cite: 10].

#### `_validate_energy_type(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`
Checks whether `self.energy_type` is present in `network.energy_types` [cite: 10]. If not, records a `NetworkValidatorException` [cite: 10].

#### `_validate_tags(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`
Collects all tags and supported energy types across `network.generators` and `network.storages`:
- Verifies that both `self.tag` and `self.sub_tag` appear in the collected set of network tags [cite: 10].
- Verifies that `self.energy_type` is supported by at least one generator or storage type in the network [cite: 10].

---

## Usage Example

``` 
import pandas as pd
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

gen_fraction = GenerationFraction(
    name="res_share_constraint",
    tag="RES",
    sub_tag="PV",
    fraction_type="yearly",
    energy_type="electricity",
    min_generation_fraction=pd.Series([0.2, 0.25, 0.3]),
    max_generation_fraction=pd.Series([0.8, 0.85, 0.9]),
)

collector = ValidationExceptionCollector()
gen_fraction.validate(network=network, exception_collector=collector)
```
