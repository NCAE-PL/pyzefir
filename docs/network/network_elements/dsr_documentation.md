# `DSR` 

---

## Overview

The `DSR` class represents a **Demand Side Response** element within the energy network model. It inherits from `NetworkElement` and is implemented as a   `@dataclass`. It encapsulates parameters governing load shifting flexibility, balancing period durations, penalization costs, and relative/absolute shifting limits, along with validation logic to ensure parameter integrity.

- **Module:** `pyzefir.model` (DSR element module)
- **Inherits from:** `NetworkElement`
- **Decorator:** `@dataclass`

---

## Attributes

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *Required* | Unique name identifying the individual DSR unit. |
| `compensation_factor` | `float` | *Required* | Factor determining how much shifted energy is compensated, within the closed interval $[0, 1]$. |
| `balancing_period_len` | `int` | *Required* | Number of hours defining the length of the DSR balancing period. |
| `penalization_minus` | `float` | *Required* | Cost penalty for downward demand shift (`shift_minus`) per unit of energy $[	ext{PLN} / 	ext{xWh}]$. |
| `penalization_plus` | `float` | *Required* | Cost penalty for upward demand shift (`shift_plus`) per unit of energy $[	ext{PLN} / 	ext{xWh}]$. |
| `hourly_relative_shift_plus_limit` | `float` | `1.0` | Maximum amount of energy usable for load shifting compensation in a single hour, expressed as a fraction of total net injection at a node ($[0, 1]$). |
| `hourly_relative_shift_minus_limit` | `float` | `1.0` | Maximum amount of energy that can be shifted downward in a single hour, expressed as a fraction of total net injection at a node ($[0, 1]$). |
| `relative_shift_limit` | `float \| None` | `None` | Maximum cumulative downward shift (`shift_minus`) per balancing period, expressed as a fraction of total net injection over that period ($[0, 1]$). |
| `abs_shift_limit` | `float \| None` | `None` | Maximum total absolute energy shift allowed per balancing period. |

---

## Methods

### `validate`

``` 
def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Public entry point for validating the `DSR` instance before adding it to or evaluating it within a `Network`. Logs progress and delegates the checks to `_validate`.

#### Parameters
- **`network`** (`Network`): The network instance to which this DSR element belongs.
- **`exception_collector`** (`ValidationExceptionCollector`): Collector object that accumulates `NetworkValidatorException` instances encountered during validation.

#### Raises
- `NetworkValidatorExceptionGroup`: Raised by the caller/collector framework if validation errors are accumulated.

---

### `_validate`

``` 
def _validate(self, exception_collector: ValidationExceptionCollector) -> None
```

Internal helper method that performs attribute type checks and numerical range validations:

1. **Attribute Type Validation:** Iterates through all dataclass fields (`dataclasses.fields(self)`) and verifies each attribute against its annotated type via `self._validate_attribute_type(...)`.
2. **Compensation Factor Bounds:** Checks that `compensation_factor` (if not `None`) lies within $[0, 1]$ using `check_interval(lower_bound=0, upper_bound=1, value=...)`.
3. **Relative Shift Limit Bounds:** Checks that `relative_shift_limit` (if not `None`) lies within $[0, 1]$ using `check_interval(lower_bound=0, upper_bound=1, value=...)`.
4. **Hourly Relative Shift Plus Limit Bounds:** Checks that `hourly_relative_shift_plus_limit` lies within $[0, 1]$.
5. **Hourly Relative Shift Minus Limit Bounds:** Checks that `hourly_relative_shift_minus_limit` lies within $[0, 1]$.

#### Parameters
- **`exception_collector`** (`ValidationExceptionCollector`): Collector object to which any `NetworkValidatorException` is appended.

---

## Usage Example

``` 
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

dsr_unit = DSR(
    name="industrial_dsr_1",
    compensation_factor=0.95,
    balancing_period_len=24,
    penalization_minus=15.0,
    penalization_plus=10.0,
    hourly_relative_shift_plus_limit=0.5,
    hourly_relative_shift_minus_limit=0.5,
    relative_shift_limit=0.2,
    abs_shift_limit=500.0,
)

collector = ValidationExceptionCollector()
dsr_unit.validate(network=my_network, exception_collector=collector)
```
