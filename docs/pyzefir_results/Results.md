# `Results` Class 

## Overview

The `Results` class (defined in `pyzefir.optimization.linopy.results` / the results processing module) is a `@dataclass` responsible for aggregating, structuring, and exporting the optimal solution produced by the `linopy` optimization model.

Upon initialization, it automatically instantiates specialized result containers (`ResultsGroup` subclasses) for every component of the energy system—generators, energy storages, transmission lines, consumer fractions, and buses—and provides a unified interface (`to_exportable`) to convert them into export-ready data structures (`ExportableResults`).

---

## Class Signature

``` 
@dataclass
class Results:
    variables: InitVar[OptimizationVariables]
    indices: InitVar[Indices]
    parameters: InitVar[OptimizationParameters]
    objective_value: float
    generators_results: GeneratorsResults = field(init=False)
    storages_results: StoragesResults = field(init=False)
    lines_results: LinesResults = field(init=False)
    fractions_results: FractionsResults = field(init=False)
    bus_results: BusResults = field(init=False)
```

---

## Initialization Parameters (`InitVar` & Fields)

When instantiating `Results`, four arguments must be passed to the constructor. The three `InitVar` fields are forwarded to `__post_init__` to populate the component result groups and are not retained as attributes on the resulting instance.

| Parameter | Type | Kind | Description |
| :--- | :--- | :--- | :--- |
| `variables` | `OptimizationVariables` | `InitVar` | Container holding all solved `linopy` decision variables (`gen`, `tgen`, `stor`, `tstor`, `line`, `frac`, `bus`). |
| `indices` | `Indices` | `InitVar` | Object containing bidirectional index mappings (`IndexingSet`) for hours, years, and network elements. |
| `parameters` | `OptimizationParameters` | `InitVar` | Container holding preprocessed model parameters, efficiencies, discount rates, and scaling factors. |
| `objective_value` | `float` | Field | The optimal objective function value returned by the solver. |

---

## Instance Attributes

| Attribute | Type | Initialized In | Exportable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `objective_value` | `float` | `__init__` | Yes | Optimal objective function value from the optimization run. |
| `generators_results` | `GeneratorsResults` | `__post_init__` | Yes | Aggregated generator dispatch, capacity evolution, reserves, curtailment, and CAPEX results. |
| `storages_results` | `StoragesResults` | `__post_init__` | Yes | Aggregated storage discharge, charging load, state of charge (SOC), capacity, and CAPEX results. |
| `lines_results` | `LinesResults` | `__post_init__` | Yes | Optimal energy flows across transmission lines. |
| `fractions_results` | `FractionsResults` | `__post_init__` | Yes | Optimal shares (fractions) of local balancing stacks (LBS) within aggregated consumers. |
| `bus_results` | `BusResults` | `__post_init__` | Yes | Energy Not Supplied (ENS) and demand-side response (DSR) upward/downward load shifts per bus. |

---

## Methods

### `__post_init__`

``` 
def __post_init__(
    self,
    variables: OptimizationVariables,
    indices: Indices,
    parameters: OptimizationParameters,
) -> None
```

Automatically invoked after dataclass initialization to instantiate all five domain-specific result groups:

1. **`self.generators_results`**: Instantiates `GeneratorsResults` using `variables.gen`, `variables.tgen`, `indices`, `parameters.gen`, `parameters.tgen`, `parameters.bus`, and `parameters.scenario_parameters`.
2. **`self.storages_results`**: Instantiates `StoragesResults` using `variables.stor`, `variables.tstor`, `indices`, `parameters.stor`, `parameters.tstor`, `parameters.bus`, and `parameters.scenario_parameters`.
3. **`self.lines_results`**: Instantiates `LinesResults` using `variables.line` and `indices`.
4. **`self.fractions_results`**: Instantiates `FractionsResults` using `variables.frac` and `indices`.
5. **`self.bus_results`**: Instantiates `BusResults` using `variables.bus` and `indices`.

---

### `to_exportable`

``` 
def to_exportable(self) -> ExportableResults
```

Converts all internal result containers and the objective value into standardized, export-ready `pandas` structures wrapped in an `ExportableResults` object.

**Returns:**
* `ExportableResults`: An object containing:
  * `objective_value`: `pd.Series` named `"Objective_func_value"` wrapping `self.objective_value`.
  * `generators_results`: Output of `self.generators_results.to_exportable()` (`ExportableGeneratorsResults`).
  * `storages_results`: Output of `self.storages_results.to_exportable()` (`ExportableStorageResults`).
  * `lines_results`: Output of `self.lines_results.to_exportable()` (`ExportableLinesResults`).
  * `fractions_results`: Output of `self.fractions_results.to_exportable()` (`ExportableFractionsResults`).
  * `bus_results`: Output of `self.bus_results.to_exportable()` (`ExportableBusResults`).

---

## Architecture & Component Hierarchy

```text
Results
 ├── objective_value: float
 ├── generators_results: GeneratorsResults(ResultsGroup)
 ├── storages_results: StoragesResults(ResultsGroup)
 ├── lines_results: LinesResults(ResultsGroup)
 ├── fractions_results: FractionsResults(ResultsGroup)
 └── bus_results: BusResults(ResultsGroup)
```

---

## Usage Example

``` 
from pyzefir.optimization.linopy.results import Results

# Assuming `model` has been solved and `variables`, `indices`, `parameters` are populated
optimization_results = Results(
    variables=variables,
    indices=indices,
    parameters=parameters,
    objective_value=float(model.objective.value),
)

# Access structured DataFrames for specific components
gen_dispatch = optimization_results.generators_results.gen
storage_soc = optimization_results.storages_results.soc
line_flows = optimization_results.lines_results.flow

# Convert all results to exportable format for serialization / reporting
exportable = optimization_results.to_exportable()
```
