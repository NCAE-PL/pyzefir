# `Generator`

## Overview

The `Generator` class represents a generator element within the `pyzefir` network structure. Implemented as a keyword-only   `@dataclass`, it inherits from `EnergySource` and extends it with generator-specific configuration attributes and comprehensive network validation logic, including bus connections, energy type compatibility, conversion rates, and emission fees.

---

## Class Signature

``` 
@dataclass(kw_only=True)
class Generator(EnergySource):
```

- **Inherits from:** `pyzefir.model.network_elements.EnergySource`
- **Initialization:** Keyword-only (`kw_only=True`)

---

## Attributes

| Attribute | Type | Default | Init | Description |
| :--- | :--- | :--- | :--- | :--- |
| `emission_fee` | `set[str]` | `set()` | Yes | Set of emission fee identifiers assigned to the generator. |
| `bus` | `InitVar[str \| set[str]]` | `None` | Yes (Init-only) | Initial bus name or set of bus names to attach the generator to. Converted into `buses` during `__post_init__`. |
| `buses` | `set[str]` | *Derived* | No | Collection of all bus names attached to the generator. Populated automatically from `bus`. |
| `generator_binding` | `str \| None` | `None` | Yes | Identifier of the generator binding, if applicable. |
| `disjunctive_generation` | `dict \| None` | `None` | Yes | Configuration/identifier dictionary for disjunctive generation constraints. |
| `disjunctive_capacity` | `dict \| None` | `None` | Yes | Configuration/identifier dictionary for disjunctive capacity constraints. |

> **Note:** Additional base attributes (such as `name` and `energy_source_type`) are inherited from `EnergySource`.

---

## Initialization Behavior

### `__post_init__(self, bus: str | set[str]) -> None`

Normalizes the `bus` initialization parameter into the `buses` attribute:
- If `bus` is `None`, `self.buses` is initialized as an empty `set()`.
- If `bus` is a `str`, `self.buses` is initialized as `{bus}`.
- If `bus` is already a `set[str]`, `self.buses` is assigned directly to `bus`.

#### Example Usage

``` 
# Attaching a generator to a single bus
gen_single = Generator(
    name="gas_turbine_1",
    energy_source_type="CCGT",
    bus="electricity_bus",
    emission_fee={"co2_fee"},
)
# gen_single.buses -> {"electricity_bus"}

# Attaching a generator to multiple buses (e.g., CHP unit)
gen_chp = Generator(
    name="chp_unit_1",
    energy_source_type="CHP",
    bus={"electricity_bus", "heat_bus"},
)
# gen_chp.buses -> {"electricity_bus", "heat_bus"}
```

---

## Methods

### Public Methods

#### `validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`

Executes the full validation pipeline to verify that the `Generator` instance is valid within the context of a given `Network`. Validation errors are accumulated in `exception_collector` rather than raised immediately.

**Parameters:**
- `network` (`Network`): The network instance against which the generator is validated.
- `exception_collector` (`ValidationExceptionCollector`): Collector object that records any `NetworkValidatorException` encountered during validation.

**Execution Flow:**
1. Validates base energy source properties via `self._validate_base_energy_source(...)`.
2. Retrieves `generator_type` from `network.generator_types` using `self.energy_source_type`.
3. Validates `generator_type` via `self._validate_generator_type(...)`.
4. If `generator_type` is a valid `GeneratorType` instance, validates connected buses via `self._validate_buses(...)`.
5. Validates assigned emission fees via `self._validate_emission_fee(...)`.

---

### Internal Validation Methods

#### `_validate_generator_type(self, exception_collector: ValidationExceptionCollector, network: Network, generator_type: GeneratorType) -> None`

Validates the generator's associated `GeneratorType`:
- Ensures `generator_type` is not `None` (exists in `network.generator_types`).
- Ensures `generator_type` is an instance of `GeneratorType`.
- Ensures all `generator_type.energy_types` are a subset of `network.energy_types`.

---

#### `_validate_buses(self, exception_collector: ValidationExceptionCollector, network: Network, generator_type: GeneratorType) -> None`

Validates the buses connected to the generator and their compatibility with `generator_type`:
- Verifies that `self.buses` is a `set` containing only `str` elements.
- Calls `_validate_buses_energy_types` to ensure no duplicate energy types exist among connected buses.
- Verifies that every bus name in `self.buses` exists in `network.buses`.
- Verifies that each connected bus's `energy_type` belongs to `generator_type.energy_types | generator_type.inbound_energy_type`.
- If all bus checks pass, verifies that all energy types defined in `generator_type.conversion_rate` are represented among the connected buses' energy types.

---

#### `_validate_buses_energy_types(self, exception_collector: ValidationExceptionCollector, network: Network) -> None`

Ensures that a generator is not connected to multiple buses sharing the same `energy_type`. If two or more connected buses have the same energy type, a `NetworkValidatorException` is appended to `exception_collector`.

---

#### `_validate_emission_fee(self, network: Network, exception_collector: ValidationExceptionCollector) -> None`

Validates the `emission_fee` identifiers assigned to the generator:
- Checks that each fee identifier in `self.emission_fee` exists in `network.emission_fees`.
- Ensures that no two assigned emission fees share the same `emission_type` (prevents duplicate fees for the same emission type on a single generator).

---

## Validation Rules Summary

| Category | Validation Rule | Error Condition |
| :--- | :--- | :--- |
| **Generator Type** | Must exist in `network.generator_types` | `generator_type` is `None` |
| **Generator Type** | Must be an instance of `GeneratorType` | `not isinstance(generator_type, GeneratorType)` |
| **Generator Type** | Energy types must exist in network | `not generator_type.energy_types.issubset(network.energy_types)` |
| **Buses** | `buses` must be a `set` of `str` | Invalid container type or non-string element in `buses` |
| **Buses** | Unique energy type per connected bus | Multiple connected buses share the same `energy_type` |
| **Buses** | Buses must exist in `network.buses` | `bus_name not in network.buses` |
| **Buses** | Compatible energy types | Bus `energy_type` not in `generator_type.energy_types \| generator_type.inbound_energy_type` |
| **Conversion Rate** | Coverage of conversion rate keys | Keys in `generator_type.conversion_rate` missing from connected buses' energy types |
| **Emission Fees** | Fees must exist in `network.emission_fees` | `fee not in network.emission_fees` |
| **Emission Fees** | Unique emission type per generator | Multiple assigned fees share the same `emission_type` |
