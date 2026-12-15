# StoragesResults 

## Overview
`StoragesResults` is a dataclass inheriting from `ResultsGroup` that processes, structures, and formats optimization results related to energy storage systems. It extracts optimal solutions from storage variables and storage type variables, adjusts generation by efficiency, calculates global and local capital expenditures (CAPEX), and converts the processed data into structured `pandas.DataFrame` objects ready for export or further analysis.

- **Module:** `pyzefir.optimization.linopy.results` (inferred from imports)
- **Inherits from:** `ResultsGroup`
- **Decorator:** `@dataclass`

---

## Initialization Parameters (`InitVar`)
These parameters are passed during class instantiation to populate the result attributes in `__post_init__` and are not stored as instance attributes afterward.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `variable_group` | `StorageVariables` | Container holding optimization variables for individual storage units (e.g., generation, load, state of charge, capacity). |
| `tvariable_group` | `StorageTypeVariables` | Container holding optimization variables for aggregated storage types (e.g., `tcap`, `tcap_plus`). |
| `tparameters` | `StorageTypeParameters` | Parameters associated with storage types (e.g., CAPEX, lifetime `lt`). |
| `parameters` | `StorageParameters` | Parameters specific to individual storage units (e.g., generation efficiency `gen_eff`, type mapping `tstor`). |
| `bus_parameters` | `BusParameters` | Parameters defining bus connections, including storage-to-bus mappings. |
| `scenario_parameters` | `ScenarioParameters` | Scenario-wide settings such as `discount_rate` and `money_scale`. |
| `indices` | `Indices` | Indexing object providing mappings for storage units (`STOR`), storage types (`TSTOR`), years (`Y`), hours (`H`), and aggregations. |

---

## Attributes

### Exportable Attributes
These attributes are formatted and included when calling `to_exportable()`.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `gen` | `dict[str, pd.DataFrame]` | Efficiency-adjusted energy generation (discharge) per storage unit across hours and years. |
| `load` | `dict[str, pd.DataFrame]` | Energy load (charging) per storage unit across hours and years. |
| `soc` | `dict[str, pd.DataFrame]` | State of charge per storage unit across hours and years. |
| `cap` | `dict[str, pd.DataFrame]` | Optimal installed capacity per storage unit across years. |
| `global_capex` | `dict[str, pd.DataFrame]` | Amortized capital expenditure (CAPEX) for non-aggregated (global) storage units across years. |
| `local_capex` | `dict[str, pd.DataFrame]` | Amortized capital expenditure (CAPEX) for aggregated (local balancing stack) storage technologies across years. |

### Non-Exportable / Internal Attributes
These attributes store intermediate or granular optimization data for internal diagnostics and are excluded from `ExportableStorageResults`.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `gen_dch` | `dict[str, dict[str, pd.DataFrame]]` | Storage generation broken down by demand chunks (`DEMCH`). |
| `cap_plus` | `pd.DataFrame` | Raw solution DataFrame for capacity additions of individual storage units. |
| `cap_minus` | `pd.DataFrame` | Raw solution DataFrame for capacity reductions of individual storage units. |
| `cap_base_minus` | `pd.DataFrame` | Raw solution DataFrame for base capacity reductions of individual storage units. |
| `tcap` | `pd.DataFrame` | Raw solution DataFrame for total capacity of aggregated storage types (dynamically assigned in `__post_init__`). |
| `tcap_plus` | `pd.DataFrame` | Raw solution DataFrame for capacity additions of aggregated storage types (dynamically assigned in `__post_init__`). |
| `tcap_minus` | `pd.DataFrame` | Raw solution DataFrame for capacity reductions of aggregated storage types (dynamically assigned in `__post_init__`). |
| `tcap_base_minus` | `pd.DataFrame` | Raw solution DataFrame for base capacity reductions of aggregated storage types (dynamically assigned in `__post_init__`). |

---

## Methods

### `__post_init__`
``` 
def __post_init__(
    self,
    variable_group: StorageVariables,
    tvariable_group: StorageTypeVariables,
    tparameters: StorageTypeParameters,
    parameters: StorageParameters,
    bus_parameters: BusParameters,
    scenario_parameters: ScenarioParameters,
    indices: Indices,
) -> None
```
Automatically invoked after dataclass initialization to process raw optimization variables into structured DataFrames:
1. **Adjusted Generation (`gen`):** Calls `calculate_storage_adjusted_generation` using raw generation solutions, `parameters.gen_eff`, and `indices.STOR.mapping`.
2. **Demand Chunk Generation (`gen_dch`):** Calls `process_gen_dch(..., energy_source_class="stor")`.
3. **Time-Series Variables (`load`, `soc`):** Groups solutions by `"stor"`, drops the `"stor"` index level, and unstacks into 2D DataFrames (`Hour` × `Year`).
4. **Capacity (`cap`):** Groups capacity solutions by `"stor"`, drops the `"stor"` index level, and renames the `"solution"` column to `"cap"`.
5. **Raw Capacity Variables:** Extracts `.solution.to_dataframe()` directly for `tcap`, `tcap_plus`, `cap_plus`, `cap_minus`, `tcap_minus`, `cap_base_minus`, and `tcap_base_minus`.
6. **CAPEX Calculations:** Invokes inherited `ResultsGroup.calculate_global_capex` and `ResultsGroup.calculate_local_capex` to compute discounted, amortized capital costs scaled by `scenario_parameters.money_scale`.

---

### `to_exportable`
``` 
def to_exportable(self) -> ExportableStorageResults
```
Converts the processed internal dictionaries of DataFrames into a standardized `ExportableStorageResults` container.

- **Returns:** `ExportableStorageResults` with the following mapped fields:
  - `generation`: 2D DataFrames (`Hour` × `Year`) formatted via `dict_of_2d_array_to_pandas(self.gen)`.
  - `load`: 2D DataFrames (`Hour` × `Year`) formatted via `dict_of_2d_array_to_pandas(self.load)`.
  - `state_of_charge`: 2D DataFrames (`Hour` × `Year`) formatted via `dict_of_2d_array_to_pandas(self.soc)`.
  - `capacity`: Single concatenated 1D-based DataFrame (`Year` × `Storage`) formatted via `dict_of_1d_array_to_pandas(self.cap, column_name=STORAGE_LABEL)`.
  - `global_capex`: Single concatenated DataFrame formatted via `dict_of_1d_array_to_pandas(self.global_capex, column_name=GENERATOR_LABEL)` *(Note: uses `GENERATOR_LABEL` in source implementation)*.
  - `local_capex`: Dictionary mapping aggregated unit names to annual CAPEX DataFrames per storage technology (`self.local_capex`).

---

## Inherited Helper Methods (from `ResultsGroup`)
`StoragesResults` relies on several static methods defined in `ResultsGroup`:
- `calculate_global_capex(...)`: Computes annual amortized global CAPEX for non-aggregated storage units.
- `calculate_local_capex(...)`: Computes annual amortized local CAPEX for aggregated storage unit types.
- `dict_of_1d_array_to_pandas(...)`: Concatenates dictionaries of single-column DataFrames into a unified DataFrame.
- `dict_of_2d_array_to_pandas(...)`: Validates 2D structure and assigns `Hour` and `Year` axis labels.

---

## Usage Example

``` 
storages_results = StoragesResults(
    variable_group=variables.stor,
    tvariable_group=variables.tstor,
    tparameters=parameters.tstor,
    parameters=parameters.stor,
    bus_parameters=parameters.bus,
    scenario_parameters=parameters.scenario_parameters,
    indices=indices,
)

# Convert to exportable format for reporting
exportable_storage = storages_results.to_exportable()

# Access state of charge for a specific storage unit
battery_soc_df = exportable_storage.state_of_charge["Battery_1"]
```
