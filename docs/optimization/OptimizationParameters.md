# OptimizationParameters 

## Overview

`OptimizationParameters` serves as a central data container and facade that aggregates all preprocessed optimization parameters required by the Linopy energy system model. During initialization, it transforms raw domain objects from `Network`, index mappings from `Indices`, and solver/scaling settings from `OptConfig` into structured, tensor-ready parameter containers.

---

## Constructor

``` 
OptimizationParameters(network: Network, indices: Indices, opt_config: OptConfig) -> None
```

### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `network` | `Network` | The energy network instance containing all physical components, technologies, profiles, fees, constraints, and system constants. |
| `indices` | `Indices` | The collection of `IndexingSet` mappings used to align model dimensions across all parameter containers. |
| `opt_config` | `OptConfig` | The optimization configuration object supplying financial scaling (`money_scale`), cost definitions, solver precision, output paths, and linearization parameters. |

---

## Attributes Reference

All attributes are initialized and populated inside `__init__`.

### Core Network Components

| Attribute | Type | Source Inputs | Description |
| :--- | :--- | :--- | :--- |
| `bus` | `BusParameters` | `network.buses`, `network.local_balancing_stacks`, `indices` | Parameters associated with network buses and their attached local balancing stacks. |
| `line` | `LineParameters` | `network.lines`, `indices` | Physical and operational parameters for transmission lines. |
| `gen` | `GeneratorParameters` | `network.generators`, `network.generator_types`, `network.demand_chunks`, `indices` | Unit-level parameters for generators, linked with their technology types and demand chunks. |
| `stor` | `StorageParameters` | `network.storages`, `network.storage_types`, `network.demand_chunks`, `indices` | Unit-level parameters for energy storage systems, linked with their storage types and demand chunks. |
| `tgen` | `GeneratorTypeParameters` | `network.generator_types`, `indices`, `opt_config.money_scale` | Technology-level parameters and scaled capital/operational costs for generator types. |
| `tstor` | `StorageTypeParameters` | `network.storage_types`, `indices`, `opt_config.money_scale` | Technology-level parameters and scaled costs for storage types. |
| `fuel` | `FuelParameters` | `network.fuels`, `indices`, `opt_config.money_scale` | Fuel properties and financially scaled fuel prices. |
| `cf` | `CapacityFactorParameters` | `network.capacity_factors`, `indices` | Time-series availability and capacity factor profiles for generation units. |

### Demand, Consumers, and Balancing

| Attribute | Type | Source Inputs | Description |
| :--- | :--- | :--- | :--- |
| `aggr` | `AggregatedConsumerParameters` | `network.aggregated_consumers`, `network.demand_profiles`, `indices` | Demand profiles and structural parameters for aggregated consumers. |
| `lbs` | `LBSParameters` | `network.local_balancing_stacks`, `network.aggregated_consumers`, `indices` | Parameters governing local balancing stacks and their links to aggregated consumers. |
| `demand_chunks_parameters` | `DemandChunkParameters` | `network.demand_chunks`, `indices` | Parameters defining discrete demand chunks allocated to generation or storage units. |
| `dsr` | `DsrParameters` | `network.dsr`, `indices`, `opt_config.money_scale` | Demand Side Response (DSR) flexibility parameters and financially scaled activation costs. |

### Fees, Constraints, and Scenario Settings

| Attribute | Type | Source Inputs | Description |
| :--- | :--- | :--- | :--- |
| `tf` | `TransmissionFeeParameters` | `network.transmission_fees`, `indices`, `opt_config.money_scale` | Financially scaled transmission tariff parameters across network lines/buses. |
| `emf` | `EmissionFeeParameters` | `network.emission_fees`, `indices`, `opt_config.money_scale` | Financially scaled emission penalty and carbon pricing parameters. |
| `capacity_bounds` | `CapacityBoundParameters` | `network.capacity_bounds`, `indices`, `network.generators` | Minimum and maximum installed capacity constraints applied to generators. |
| `gf` | `GenerationFractionParameters` | `network.generation_fractions`, `indices` | Constraints governing required or bounded generation shares across technologies or energy types. |
| `scenario_parameters` | `ScenarioParameters` | `indices`, `opt_config`, `network.constants` | Global scenario settings, including relative emission limits (converted to NumPy arrays), base total emissions, power reserves, ENS penalty cost, and generator capacity cost mode (`brutto`/`netto`). |

### Mathematical Linearization and Global Execution Settings

| Attribute | Type | Source Inputs | Description |
| :--- | :--- | :--- | :--- |
| `fourier` | `FourierParameters` | `opt_config`, `network.generators`, `network.storage_types` | Configuration and matrix parameters for Fourier-based linearization constraints. |
| `clifford` | `CliffordParameters` | `opt_config`, `network.generators`, `network.storage_types` | Configuration and matrix parameters for Clifford algebra-based linearization constraints. |
| `output_path` | `Path \| None` | `opt_config.output_path` | Directory path where optimization results and output artifacts are saved. |
| `precision` | `float` | `opt_config.precision` | Global numerical precision threshold passed from `OptConfig`. |

---

## Financial Scaling Behavior

To maintain numerical stability in the linear solver, `OptimizationParameters` automatically forwards `opt_config.money_scale` as the `scale` argument to all cost-bearing parameter builders:

* `fuel` (`FuelParameters`)
* `tgen` (`GeneratorTypeParameters`)
* `tstor` (`StorageTypeParameters`)
* `tf` (`TransmissionFeeParameters`)
* `emf` (`EmissionFeeParameters`)
* `dsr` (`DsrParameters`)

---

## Usage Example

``` 
from pyzefir.model.network import Network
from pyzefir.optimization.opt_config import OptConfig
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.parameters.optimization_parameters import (
    OptimizationParameters,
)

# Assuming `network` and `opt_config` are already initialized and validated
indices = Indices(network=network, opt_config=opt_config)

# Build the centralized optimization parameters container
opt_params = OptimizationParameters(
    network=network,
    indices=indices,
    opt_config=opt_config,
)

# Access specific preprocessed parameter groups
print("Global precision:", opt_params.precision)
print("Output directory:", opt_params.output_path)
print("Generator parameters:", opt_params.gen)
print("Scenario parameters:", opt_params.scenario_parameters)
```
