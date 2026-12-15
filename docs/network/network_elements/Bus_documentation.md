# `Bus` 

## Overview

The `Bus` class represents a node (bus) within the energy network structure. It inherits from `NetworkElement` and acts as a connection point for energy sources (`Generator`, `Storage`) and transmission lines (`Line`), tracking incoming and outgoing connections as well as optional Demand Side Response (DSR) configurations.

* **Module:** `pyzefir.model.network_elements.bus` (inferred from package structure)
* **Inherits from:** `NetworkElement`
* **Decorator:** `@dataclass`

---

## Class Signature

``` 
@dataclass
class Bus(NetworkElement):
    energy_type: str
    generators: set[str] = field(default_factory=set, init=False)
    storages: set[str] = field(default_factory=set, init=False)
    lines_in: set[str] = field(default_factory=set, init=False)
    lines_out: set[str] = field(default_factory=set, init=False)
    dsr_type: str | None = None
```

---

## Attributes

| Attribute | Type | Default | Initializable (`init`) | Description |
| :--- | :--- | :--- | :--- | :--- |
| `energy_type` | `str` | *Required* | Yes | Name of the energy type carried by the bus (e.g., `"electricity"`, `"heat"`). Must exist in `network.energy_types`. |
| `dsr_type` | `str \| None` | `None` | Yes | Optional name of the Demand Side Response (DSR) type associated with the bus. Must exist in `network.dsr` if provided. |
| `generators` | `set[str]` | `set()` | No (`init=False`) | Collection of generator names attached to this bus. Populated via `attach_generator()`. |
| `storages` | `set[str]` | `set()` | No (`init=False`) | Collection of storage unit names attached to this bus. Populated via `attach_storage()`. |
| `lines_in` | `set[str]` | `set()` | No (`init=False`) | Set of line names oriented positively (inflow orientation, where this bus is the destination/`to` node). |
| `lines_out` | `set[str]` | `set()` | No (`init=False`) | Set of line names oriented negatively (outflow orientation, where this bus is the origin/`from` node). |

> **Note:** `Bus` also inherits core attributes (such as `name`) and base validation helpers (such as `_validate_name_type`) from `NetworkElement`.

---

## Initialization Example

``` 
from pyzefir.model.network_elements import Bus

# Standard bus without DSR
electricity_bus = Bus(
    name="bus_el_01",
    energy_type="electricity",
)

# Bus with an assigned DSR type
dsr_bus = Bus(
    name="bus_el_dsr",
    energy_type="electricity",
    dsr_type="industrial_dsr",
)
```

---

## Methods

### Public Methods

#### `validate(network: Network, exception_collector: ValidationExceptionCollector) -> None`
Executes the full validation procedure for the `Bus` instance against the provided `Network` state, collecting any errors in `exception_collector`.

* **Parameters:**
  * `network` (`Network`): The network instance to which this bus belongs.
  * `exception_collector` (`ValidationExceptionCollector`): Collector instance used to accumulate `NetworkValidatorException` errors.
* **Validation Steps:**
  1. Calls `self._validate_name_type(exception_collector)` (inherited from `NetworkElement`) to verify the bus name type.
  2. Calls `self._validate_energy_type(network, exception_collector)` to ensure `energy_type` is a valid string supported by the network.
  3. Calls `self._validate_dsr_mapping(network, exception_collector)` to verify that `dsr_type` (if not `None`) is a string and exists in `network.dsr`.

---

#### `attach_generator(generator_name: str) -> None`
Adds a generator identifier to the bus's `generators` set. If the generator is already attached, logs a debug message and makes no changes.

* **Parameters:**
  * `generator_name` (`str`): Name of the generator to attach.

---

#### `attach_storage(storage_name: str) -> None`
Adds a storage unit identifier to the bus's `storages` set. If the storage unit is already attached, logs a debug message and makes no changes.

* **Parameters:**
  * `storage_name` (`str`): Name of the storage element to attach.

---

#### `attach_from_line(line_name: str) -> None`
Registers an outgoing line (where this bus is the `"from"` node) by adding `line_name` to `lines_out`. If the line is already present, logs a debug message and makes no changes.

* **Parameters:**
  * `line_name` (`str`): Name of the outgoing line to attach.

---

#### `attach_to_line(line_name: str) -> None`
Registers an incoming line (where this bus is the `"to"` node) by adding `line_name` to `lines_in`. If the line is already present, logs a debug message and makes no changes.

* **Parameters:**
  * `line_name` (`str`): Name of the incoming line to attach.

---

### Internal Validation Methods

#### `_validate_energy_type(network: Network, exception_collector: ValidationExceptionCollector) -> None`
Validates the `energy_type` attribute:
* Verifies that `self.energy_type` is an instance of `str`.
* Verifies that `self.energy_type` is present in `network.energy_types`.

#### `_validate_dsr_mapping(network: Network, exception_collector: ValidationExceptionCollector) -> None`
Validates the optional `dsr_type` attribute when it is not `None`:
* Verifies that `self.dsr_type` is an instance of `str`.
* Verifies that `self.dsr_type` exists as a key in `network.dsr`.

---

## Validation Rules Summary

All validation failures append a `NetworkValidatorException` to the passed `ValidationExceptionCollector`:

| Validation Check | Failure Condition | Exception Message |
| :--- | :--- | :--- |
| **Energy Type Data Type** | `not isinstance(self.energy_type, str)` | `"Energy Type must be a string, but given {type(self.energy_type)} instead"` |
| **Energy Type Support** | `self.energy_type not in network.energy_types` | `"Energy type {self.energy_type} is not compliant with the network energy types: {sorted(network.energy_types)}"` |
| **DSR Type Data Type** | `self.dsr_type is not None` and `not isinstance(self.dsr_type, str)` | `"DSR type must be type of str, not type {type(self.dsr_type).__name__}"` |
| **DSR Type Existence** | `self.dsr_type is not None` and `self.dsr_type not in network.dsr` | `"DSR type {self.dsr_type} does not exist in Network DSR"` |
