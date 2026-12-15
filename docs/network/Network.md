# `Network` 

## Overview

The `Network` class (defined in `pyzefir.model.network`) represents the complete structure, topology, and components of an energy system model. It acts as a centralized container and validator for all network elements—such as buses, generators, storages, transmission lines, demand profiles, fuels, fees, and operational constraints—while tracking supported energy and emission types alongside global network constants.

Every element added to a `Network` instance undergoes type/nullability checks and domain-specific validation via `ValidationExceptionCollector` before being stored in a dedicated `NetworkElementsDict` collection.

---

## Constructor

```
Network(
    network_constants: NetworkConstants,
    energy_types: list[str],
    emission_types: list[str] | None = None,
)
```

### Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `network_constants` | `NetworkConstants` | *Required* | Global constants and configuration parameters applicable across the network. |
| `energy_types` | `list[str]` | *Required* | List of energy carriers/types supported within the network (e.g., electricity, heat). |
| `emission_types` | `list[str] \| None` | `None` | Optional list of emission types tracked by the network (e.g., $\text{CO}_2$). Initializes as an empty list if `None`. |

---

## Properties

| Property | Return Type | Description |
| :--- | :--- | :--- |
| `energy_types` | `list[str]` | Read-only access to the list of energy types supported by the network. |
| `emission_types` | `list[str]` | Read-only access to the list of emission types supported by the network. |

---

## Attributes

Upon initialization, `Network` creates empty `NetworkElementsDict` containers (mapping element names `str` to their respective element instances) for every component category, plus stores `constants`.

### Infrastructure & Topology

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `buses` | `NetworkElementsDict[Bus]` | Network nodes/buses where energy balance occurs. |
| `generators` | `NetworkElementsDict[Generator]` | Individual energy generation units connected to one or more buses. |
| `storages` | `NetworkElementsDict[Storage]` | Energy storage units attached to specific buses. |
| `lines` | `NetworkElementsDict[Line]` | Transmission lines connecting pairs of buses (`fr` and `to`). |

### Technology Definitions & Profiles

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `generator_types` | `NetworkElementsDict[GeneratorType]` | Technology definitions and parameters shared by generators. |
| `storage_types` | `NetworkElementsDict[StorageType]` | Technology definitions and parameters shared by storage units. |
| `fuels` | `NetworkElementsDict[Fuel]` | Fuel types and associated properties used by generation units. |
| `capacity_factors` | `NetworkElementsDict[CapacityFactor]` | Time-series availability or capacity factor profiles. |
| `demand_profiles` | `NetworkElementsDict[DemandProfile]` | Time-series energy demand profiles. |
| `demand_chunks` | `NetworkElementsDict[DemandChunk]` | Discrete or shiftable demand chunks. |

### Consumers, Balancing & Demand Response

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `local_balancing_stacks` | `NetworkElementsDict[LocalBalancingStack]` | Local balancing groups/stacks within the network. |
| `aggregated_consumers` | `NetworkElementsDict[AggregatedConsumer]` | Aggregated end-user consumer entities. |
| `dsr` | `NetworkElementsDict[DSR]` | Demand Side Response (DSR) mechanisms and parameters. |

### Fees, Constraints & Constants

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `transmission_fees` | `NetworkElementsDict[TransmissionFee]` | Fees associated with energy transmission across lines/buses. |
| `emission_fees` | `NetworkElementsDict[EmissionFee]` | Fees or penalties associated with specific emission types. |
| `capacity_bounds` | `NetworkElementsDict[CapacityBound]` | Upper/lower capacity constraints on network elements. |
| `generation_fractions` | `NetworkElementsDict[GenerationFraction]` | Constraints enforcing generation shares/fractions. |
| `constants` | `NetworkConstants` | Global network constants passed during initialization. |

---

## Methods

All `add_*` methods follow a consistent validation and registration workflow:
1. Verify that the passed object is not `None` (and check `isinstance` for `GeneratorType`, `StorageType`, `DemandProfile`, and `Generator`).
2. Instantiate a `ValidationExceptionCollector` and invoke `element.validate(self, exception_collector)`.
3. Call `exception_collector.raise_first_if_any()` to abort on validation errors.
4. Store the element in its corresponding `NetworkElementsDict` under `element.name` (raising `NetworkValidatorException` if a duplicate name already exists).
5. Update topological relationships on connected `Bus` objects where applicable (`add_storage`, `add_generator`, `add_line`).

### Element Registration Methods

| Method | Parameter | Side Effects & Topological Updates |
| :--- | :--- | :--- |
| `add_generator_type(gen_type)` | `gen_type: GeneratorType` | Validates type (`isinstance`) and adds to `self.generator_types`. |
| `add_storage_type(stor_type)` | `stor_type: StorageType` | Validates non-null & type (`isinstance`) and adds to `self.storage_types`. |
| `add_demand_profile(demand)` | `demand: DemandProfile` | Validates non-null & type (`isinstance`) and adds to `self.demand_profiles`. |
| `add_bus(bus)` | `bus: Bus` | Validates non-null and adds to `self.buses`. |
| `add_storage(storage)` | `storage: Storage` | Validates non-null, adds to `self.storages`, and attaches storage name to `self.buses[storage.bus]` via `attach_storage()`. |
| `add_generator(gen)` | `gen: Generator` | Validates type (`isinstance`), adds to `self.generators`, and attaches generator name to every bus in `gen.buses` via `attach_generator()`. |
| `add_line(line)` | `line: Line` | Validates non-null, adds to `self.lines`, and registers outgoing/incoming line references on `self.buses[line.fr]` (`attach_from_line()`) and `self.buses[line.to]` (`attach_to_line()`). |
| `add_transmission_fee(transmission_fee)` | `transmission_fee: TransmissionFee` | Validates non-null and adds to `self.transmission_fees`. |
| `add_emission_fee(emission_fee)` | `emission_fee: EmissionFee` | Validates non-null and adds to `self.emission_fees`. |
| `add_local_balancing_stack(local_bl_st)` | `local_bl_st: LocalBalancingStack` | Validates non-null and adds to `self.local_balancing_stacks`. |
| `add_aggregated_consumer(aggregated_consumer)` | `aggregated_consumer: AggregatedConsumer` | Validates non-null and adds to `self.aggregated_consumers`. |
| `add_fuel(fuel)` | `fuel: Fuel` | Validates non-null and adds to `self.fuels`. |
| `add_capacity_factor(capacity_factor)` | `capacity_factor: CapacityFactor` | Validates non-null and adds to `self.capacity_factors`. |
| `add_demand_chunk(demand_chunk)` | `demand_chunk: DemandChunk` | Validates non-null and adds to `self.demand_chunks`. |
| `add_dsr(dsr)` | `dsr: DSR` | Validates non-null and adds to `self.dsr`. |
| `add_capacity_bound(capacity_bound)` | `capacity_bound: CapacityBound` | Validates non-null and adds to `self.capacity_bounds`. |
| `add_generation_fraction(generation_fraction)` | `generation_fraction: GenerationFraction` | Validates non-null and adds to `self.generation_fractions`. |

---

## Error Handling & Exceptions

* **`NetworkValidatorException`**: Raised in any of the following scenarios:
  * Passing `None` to an `add_*` method.
  * Passing an object of an incorrect class to `add_generator_type`, `add_storage_type`, `add_demand_profile`, or `add_generator`.
  * Failing element-level domain validation inside `element.validate(self, exception_collector)`.
  * Attempting to register an element whose `.name` already exists in the target `NetworkElementsDict`.

---

## Usage Example

```python
from pyzefir.model.network import Network
from pyzefir.model.network_elements import Bus, Generator, GeneratorType, Line
from pyzefir.model.utils import NetworkConstants

# 1. Initialize the network
constants = NetworkConstants(...)
network = Network(
    network_constants=constants,
    energy_types=["electricity", "heat"],
    emission_types=["CO2"],
)

# 2. Register topology nodes (buses)
bus_north = Bus(name="bus_north", energy_type="electricity")
bus_south = Bus(name="bus_south", energy_type="electricity")
network.add_bus(bus_north)
network.add_bus(bus_south)

# 3. Register generator types and units
gen_type = GeneratorType(name="wind_onshore", )
network.add_generator_type(gen_type)

generator = Generator(name="wind_farm_1", generator_type="wind_onshore", buses=["bus_north"], )
network.add_generator(generator)

# 4. Connect buses with a transmission line
line = Line(name="line_n_s", fr="bus_north", to="bus_south", )
network.add_line(line)

# 5. Inspect registered elements
print(f"Registered buses: {list(network.buses.keys())}")
print(f"Total generators: {len(network.generators)}")
```
