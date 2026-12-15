# LocalBalancingStack

## Overview

`LocalBalancingStack` is a dataclass inheriting from `NetworkElement` that represents a local balancing stack within the network structure. It groups a set of buses that balance energy locally across defined energy types, designating specific outlet buses (`buses_out`) where aggregated consumer loads are attached.

---

## Class Signature

``` 
@dataclass
class LocalBalancingStack(NetworkElement):
```

* **Module:** `pyzefir.model.local_balancing_stack` (inferred from package structure)
* **Inherits from:** `NetworkElement`
* **Decorators:** `@dataclass`

---

## Attributes

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *(inherited)* | Unique identifier name of the local balancing stack (inherited from `NetworkElement`). |
| `buses_out` | `dict[str, str]` | `field(default_factory=dict)` | Dictionary mapping an energy type name to the name of the outlet bus where `AggregatedConsumer` load is attached. |
| `buses` | `dict[str, set[str]]` | `field(default_factory=dict)` | Dictionary mapping an energy type name to a set of all bus names of that energy type belonging to the stack. Not every bus in `buses` must appear in `buses_out`. |

---

## Methods

### `validate`

``` 
def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Runs the complete validation pipeline for the `LocalBalancingStack` instance, verifying its name, outlet buses mapping (`buses_out`), and constituent buses mapping (`buses`).

#### Parameters

* **`network`** (`Network`): The network instance to which the local balancing stack belongs.
* **`exception_collector`** (`ValidationExceptionCollector`): Collector instance used to accumulate `NetworkValidatorException` errors encountered during validation.

#### Validation Steps Executed

1. `_validate_name_type(exception_collector)` *(inherited from `NetworkElement`)*: Ensures `name` is a valid string.
2. `_validate_buses_out(network, exception_collector)`: Validates types, existence, and energy type consistency of outlet buses.
3. `_validate_buses(network, exception_collector)`: Validates types, energy types, and existence of all buses assigned to the stack.

---

### `_validate_buses_out`

``` 
def _validate_buses_out(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Validates the `buses_out` attribute against the network definition.

#### Validation Rules

* Checks that `buses_out` is a `dict`.
* Checks that every key (`energy_type`) and value (`bus_name`) in `buses_out` is of type `str`.
* Verifies that each `bus_name` exists in `network.buses`.
* Verifies that `network.buses[bus_name].energy_type` matches the corresponding `energy_type` key.

---

### `_validate_buses_type`

``` 
def _validate_buses_type(self, exception_collector: ValidationExceptionCollector) -> None
```

Validates the data types of the `buses` dictionary and its nested structures.

#### Validation Rules

* Ensures `buses` is a `dict` via `_validate_attribute_type`.
* Ensures all keys in `buses` are of type `str`.
* Ensures all values in `buses` are of type `set`.
* Ensures all elements within each `set` are of type `str`.

---

### `_validate_buses`

``` 
def _validate_buses(self, network: Network, exception_collector: ValidationExceptionCollector) -> None
```

Validates the contents of the `buses` mapping against the `network` structure.

#### Validation Rules

* Calls `_validate_buses_type(exception_collector)` to verify structural types.
* Verifies that every `energy_type` key in `buses` is defined in `network.energy_types`.
* Verifies that every `bus_name` in each set exists in `network.buses`.
* Verifies that `network.buses[bus_name].energy_type` matches the `energy_type` key under which the bus is grouped.

---

## Usage Example

``` 
from pyzefir.model.local_balancing_stack import LocalBalancingStack
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

lbs = LocalBalancingStack(
    name="LBS_Heat_Pump_System",
    buses_out={
        "electricity": "bus_el_out",
        "heat": "bus_heat_out",
    },
    buses={
        "electricity": {"bus_el_out", "bus_el_pv"},
        "heat": {"bus_heat_out", "bus_heat_buffer"},
    },
)

collector = ValidationExceptionCollector()
lbs.validate(network=network, exception_collector=collector)
```
