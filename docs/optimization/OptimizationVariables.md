# `OptimizationVariables` 

**Module:** `pyzefir.optimization.linopy.preprocessing.opt_variables` *(inferred)*

---

## Overview

`OptimizationVariables` is a container class that initializes and aggregates all Linopy decision variable groups required to formulate the energy network optimization problem.

During initialization, it instantiates domain-specific variable containers—covering buses, generation fractions, generators, storage units, technology types, and transmission lines—and registers their underlying variables directly onto the provided `linopy.Model` instance.

---

## Constructor

``` 
OptimizationVariables(
    model: Model,
    network: Network,
    indices: Indices,
    opt_config: OptConfig,
    parameters: OptimizationParameters,
) -> None
```

### Constructor Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model` | `linopy.Model` | The Linopy optimization model instance to which all decision variables are added. |
| `network` | `Network` | The energy network object containing physical topology, buses, generators, and storage units. |
| `indices` | `Indices` | Collection of `IndexingSet` mappings defining coordinate dimensions for the variables. |
| `opt_config` | `OptConfig` | Optimization engine configuration (e.g., ENS settings, time horizons, solver parameters). |
| `parameters` | `OptimizationParameters` | Preprocessed optimization parameters passed to generator and storage variable builders. |

---

## Attributes Reference

All attributes are initialized during `__init__` and hold specialized variable container objects bound to `model`.

| Attribute | Type | Constructor Arguments Passed | Description |
| :--- | :--- | :--- | :--- |
| `bus` | `BusVariables` | `(model, network, indices, opt_config)` | Decision variables associated with network buses (e.g., energy balance, Energy Not Served). |
| `frac` | `FractionVariables` | `(model, indices)` | Decision variables representing generation or technology share fractions. |
| `tgen` | `GeneratorTypeVariables` | `(model, indices)` | Decision variables aggregated or defined at the generator technology type level. |
| `gen` | `GeneratorVariables` | `(model, indices, network, parameters)` | Operational and capacity decision variables for individual generator units. |
| `stor` | `StorageVariables` | `(model, indices, network, parameters)` | Operational, state-of-charge, and capacity decision variables for individual storage units. |
| `tstor` | `StorageTypeVariables` | `(model, indices)` | Decision variables aggregated or defined at the storage technology type level. |
| `line` | `LineVariables` | `(model, indices)` | Power flow and capacity decision variables for transmission lines. |

---

## Usage Example

``` 
from linopy import Model
from pyzefir.model.network import Network
from pyzefir.optimization.opt_config import OptConfig
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import OptimizationParameters
from pyzefir.optimization.linopy.preprocessing.opt_variables import OptimizationVariables

# Assume `network` and `opt_config` are already initialized
model = Model()
indices = Indices(network=network, opt_config=opt_config)
parameters = OptimizationParameters(network=network, indices=indices, opt_config=opt_config)

# Register and group all model decision variables
variables = OptimizationVariables(
    model=model,
    network=network,
    indices=indices,
    opt_config=opt_config,
    parameters=parameters,
)

# Access specific variable groups
generator_vars = variables.gen
storage_vars = variables.stor
line_vars = variables.line
```
