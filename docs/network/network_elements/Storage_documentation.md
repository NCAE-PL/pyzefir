# `Storage`

## Overview

The `Storage` class represents an energy storage element within the network structure of `pyzefir`. It extends the base `EnergySource` class to model storage units attached to a single network bus, along with validation logic ensuring the integrity of its associated `StorageType` and bus energy type compatibility.

**Module:** `pyzefir.model.network_elements` (or corresponding module path)  
**Decorators:** `@dataclass(kw_only=True)`  
**Inherits from:** `EnergySource`

---

## Class Signature

``` 
@dataclass(kw_only=True)
class Storage(EnergySource)
```

Because the dataclass is defined with `kw_only=True`, all fields (including inherited ones) must be passed as keyword arguments upon instantiation.

---

## Attributes

In addition to the attributes inherited from `EnergySource` (such as `name` and `energy_source_type`), `Storage` defines the following attribute:

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `bus` | `str` | *Required* | The name of the single network bus to which the `Storage` element is attached. |

---

## Initialization Example

``` 
from pyzefir.model.network_elements import Storage

battery_storage = Storage(
    name="BESS_1",
    energy_source_type="lithium_ion_storage",
    bus="electricity_bus",
    # ... other required EnergySource keyword arguments
)
```

---

## Methods

### Public Methods

#### `validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`

Executes the full validation pipeline for the `Storage` instance against a given `Network`. Any validation failures are recorded as `NetworkValidatorException` instances inside `exception_collector` rather than raised immediately.

**Parameters:**
* `network` (`Network`): The network structure containing buses and storage types against which the storage unit is validated.
* `exception_collector` (`ValidationExceptionCollector`): Collector object accumulating all `NetworkValidatorException` errors encountered during validation.

**Validation Steps Performed:**
1. **Base Validation:** Invokes `self._validate_base_energy_source(network, exception_collector)` to verify inherited `EnergySource` properties.
2. **Storage Type Resolution & Validation:** Retrieves `storage_type` from `network.storage_types` using `self.energy_source_type` and validates it via `_validate_storage_type`.
3. **Bus Existence Check:** Verifies that `self.bus` exists in `network.buses`.
4. **Energy Type Compatibility Check:** If both the `StorageType` and `bus` are valid, confirms that `network.buses[self.bus].energy_type` matches `storage_type.energy_type`.

---

### Internal Validation Methods

#### `_validate_storage_type(self, storage_type: StorageType, exception_collector: ValidationExceptionCollector) -> bool`

Validates that the resolved `storage_type` exists in the network and is an instance of `StorageType`.

**Parameters:**
* `storage_type` (`StorageType`): The storage type object retrieved from `network.storage_types`.
* `exception_collector` (`ValidationExceptionCollector`): Collector object for recording validation errors.

**Returns:**
* `bool`: `True` if `storage_type` is present and is an instance of `StorageType`; otherwise `False`.

---

## Validation Rules & Error Conditions

The table below summarizes all conditions checked during `Storage.validate()` and the corresponding `NetworkValidatorException` messages appended to `exception_collector`:

| Check Category | Failure Condition | Exception Message Pattern |
| :--- | :--- | :--- |
| **Base Energy Source** | Inherited `EnergySource` validation fails | *Handled by `_validate_base_energy_source`* |
| **Storage Type Presence** | `self.energy_source_type` is not found in `network.storage_types` (`storage_type is None`) | `Storage type {self.energy_source_type} not found in the network` |
| **Storage Type Class** | `storage_type` is not an instance of `StorageType` | `Storage type must be of type StorageType, but it is {type(storage_type)} instead.` |
| **Bus Existence** | `self.bus` is not present in `network.buses` | `Bus {self.bus} does not exist in the network` |
| **Energy Type Match** | `network.buses[self.bus].energy_type != storage_type.energy_type` | `Bus {self.bus} energy type ({bus_et}) is different, than energy type ({storage_et}) attached to this bus` |
