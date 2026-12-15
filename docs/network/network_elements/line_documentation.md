# `Line`

## Overview

The `Line` class represents a directed energy transmission or transport connection between two buses (`fr` and `to`) within the network model. It inherits from `NetworkElement` and is implemented as a keyword-only `@dataclass(kw_only=True)` [cite: 10].

It defines the physical and economic properties of a connection—such as energy type, capacity limits, transmission losses, and optional transmission fees—and provides validation logic to verify network topology and parameter integrity [cite: 10].

---

## Class Definition

``` 
@dataclass(kw_only=True)
class Line(NetworkElement):
    ...
```

---

## Attributes

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *Inherited* | Unique identifier of the line element (inherited from `NetworkElement`) [cite: 10]. |
| `energy_type` | `str` | *Required* | Unique name of the energy type carried by this line (must exist in `network.energy_types`) [cite: 10]. |
| `fr` | `str` | *Required* | Unique name of the origin `Bus` from which the line departs [cite: 10]. |
| `to` | `str` | *Required* | Unique name of the destination `Bus` into which the line enters [cite: 10]. |
| `transmission_loss` | `float` | *Required* | Relative energy loss factor along the line, constrained to the closed interval `[0, 1]` [cite: 10]. |
| `max_capacity` | `float` | *Required* | Maximum amount of energy that can flow through the line within a single hour [cite: 10]. |
| `transmission_fee` | `str \| None` | `None` | Optional name of the `TransmissionFee` element defining the cost of energy transmission [cite: 10]. |

---

## Methods

### Public Methods

#### `validate`

``` 
def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Runs the complete validation pipeline for the `Line` instance and appends any detected issues to `exception_collector` [cite: 10].

* **Parameters:**
  * `network` (`Network`): The network instance to which the line belongs [cite: 10].
  * `exception_collector` (`ValidationExceptionCollector`): Collector used to aggregate `NetworkValidatorException` errors [cite: 10].
* **Validation Steps:**
  1. Verifies that `self.name` is a valid string via `_validate_name_type` [cite: 10].
  2. Checks that `energy_type` is registered in `network.energy_types` via `_validate_energy_type` [cite: 10].
  3. Validates the `fr` and `to` bus references and their energy type compatibility via `_validate_line_connections` [cite: 10].
  4. Validates the type and `[0, 1]` bounds of `transmission_loss` via `_validate_transmission_loss` [cite: 10].
  5. Validates the numeric type of `max_capacity` via `_validate_max_capacity` [cite: 10].
  6. If `transmission_fee` is provided (`not None`), verifies that it exists in `network.transmission_fees` [cite: 10].

---

### Internal Validation Methods

#### `_validate_energy_type`

``` 
def _validate_energy_type(
    self,
    network: Network,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Checks whether `self.energy_type` is present in `network.energy_types` [cite: 10]. Appends a `NetworkValidatorException` listing available sorted energy types if not found [cite: 10].

---

#### `_validate_line_connections`

``` 
def _validate_line_connections(
    self,
    network: Network,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Validates the endpoint buses (`fr` as `"beginning"` and `to` as `"end"`) using a nested helper `_validate_line_connection` [cite: 10]:

1. Ensures both `fr` and `to` are of type `str` [cite: 10].
2. Ensures both buses exist in `network.buses` [cite: 10].
3. Ensures each connected bus has an `energy_type` matching `self.energy_type` [cite: 10].
4. Confirms that the origin bus (`fr`) and destination bus (`to`) share the same `energy_type` [cite: 10].

---

#### `_validate_transmission_loss`

``` 
def _validate_transmission_loss(
    self,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Validates `transmission_loss` [cite: 10]:

1. Verifies that the value is an instance of `float | int` (returns early if invalid) [cite: 10].
2. Verifies via `check_interval` that `0 <= self.transmission_loss <= 1` [cite: 10].

---

#### `_validate_max_capacity`

``` 
def _validate_max_capacity(
    self,
    exception_collector: ValidationExceptionCollector,
) -> None
```

Verifies that `self.max_capacity` is an instance of `float | int` [cite: 10].

---

## Usage Example

``` 
from pyzefir.model.network_elements import Line
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

line = Line(
    name="HV_LINE_1",
    energy_type="electricity",
    fr="BUS_NORTH",
    to="BUS_SOUTH",
    transmission_loss=0.02,
    max_capacity=500.0,
    transmission_fee="GRID_FEE_STANDARD",
)

collector = ValidationExceptionCollector()
line.validate(network=network, exception_collector=collector)
```
