# `GeneratorsResults` 

## Overview

`GeneratorsResults` is a `@dataclass` subclass of `ResultsGroup` responsible for extracting, processing, and organizing optimization results associated with energy generators in the `pyzefir` framework. It transforms raw `linopy` optimization variables and parameters into structured `pandas.DataFrame` objects and prepares them for export via `ExportableGeneratorsResults`.

---

## Class Signature & Inheritance

``` 
@dataclass
class GeneratorsResults(ResultsGroup):
```

* **Inherits from:** `ResultsGroup`
* **Decorators:** `@dataclass`

---

## Initialization Parameters (`InitVar`)

These parameters are passed upon instantiation to populate the internal result attributes during `__post_init__` and are not stored as permanent instance attributes.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `variable_group` | `GeneratorVariables` | Container holding solved optimization variables for individual generators. |
| `tvariable_group` | `GeneratorTypeVariables` | Container holding solved optimization variables for aggregated generator types. |
| `tparameters` | `GeneratorTypeParameters` | Technical and economic parameters defined per generator type (e.g., CAPEX, lifetime). |
| `parameters` | `GeneratorParameters` | Parameters defined per individual generator (e.g., mapping to generator types). |
| `bus_parameters` | `BusParameters` | Bus-level configuration, including mappings between buses and connected generators. |
| `scenario_parameters` | `ScenarioParameters` | Scenario-wide settings such as discount rates, monetary scaling factors, and capacity cost multipliers. |
| `indices` | `Indices` | Indexing object providing mappings and ordered sets for hours, years, generators, energy types, and aggregations. |

---

## Instance Attributes

All instance attributes are initialized automatically in `__post_init__` (`field(init=False)`).

### Exportable Attributes
* **`gen`** (`dict[str, pd.DataFrame]`): Total energy generation per generator, indexed by hour and year.
* **`gen_et`** (`dict[str, dict[str, pd.DataFrame]]`): Energy generation broken down by generator name and energy type.
* **`dump_et`** (`dict[str, dict[str, pd.DataFrame]]`): Curtailed/dumped energy broken down by generator name and energy type.
* **`cap`** (`dict[str, pd.DataFrame]`): Installed capacity per generator over the modeled years.
* **`global_capex`** (`dict[str, pd.DataFrame]`): Annualized capital expenditure (CAPEX) for non-aggregated (global) generators.
* **`local_capex`** (`dict[str, pd.DataFrame]`): Annualized capital expenditure (CAPEX) for aggregated technologies within Local Balancing Stacks (LBS).

### Non-Exportable / Internal Attributes
* **`gen_dch`** (`dict[str, dict[str, pd.DataFrame]]`): Generation allocated to specific demand chunks per generator.
* **`gen_reserve_et`** (`dict[str, dict[str, dict[str, pd.DataFrame]]]`): Generation allocated to energy reserves, nested by tag name, generator name, and energy type.
* **`cap_plus`** (`dict[str, pd.DataFrame]`): Capacity additions per non-aggregated generator by year.
* **`cap_minus`** (`dict[str, pd.DataFrame]`): Capacity decommissioning/reductions per non-aggregated generator across commissioning and decommissioning years.
* **`cap_base_minus`** (`dict[str, pd.DataFrame]`): Reductions in initial (base) capacity per non-aggregated generator by year.
* **`tcap`** (`dict[str, dict[str, pd.DataFrame]]`): Total installed capacity per aggregated node and generator technology type.
* **`tcap_plus`** (`dict[str, dict[str, pd.DataFrame]]`): Capacity additions per aggregated node and generator technology type.
* **`tcap_minus`** (`dict[str, dict[str, pd.DataFrame]]`): Capacity reductions per aggregated node and generator technology type.
* **`tcap_base_minus`** (`dict[str, dict[str, pd.DataFrame]]`): Base capacity reductions per aggregated node and generator technology type.

---

## Methods

### Lifecycle Methods

#### `__post_init__(...) -> None`
Orchestrates the extraction and computation of all generator-related variables upon dataclass creation:
1. Extracts time-series generation (`gen`), energy-type generation (`gen_et`), dumped energy (`dump_et`), demand-chunk generation (`gen_dch`), and reserve generation (`gen_reserve_et`).
2. Extracts capacity trajectories (`cap`) as well as 1D and 2D capacity expansion/retirement variables for both individual generators (`cap_plus`, `cap_minus`, `cap_base_minus`) and aggregated generator types (`tcap`, `tcap_plus`, `tcap_minus`, `tcap_base_minus`).
3. Computes discounted `global_capex` and `local_capex` using inherited `ResultsGroup` methods and capacity cost multipliers (`get_generator_types_capacity_multipliers`).

---

### Static Methods

#### `process_gen(variable_group: GeneratorVariables) -> dict[str, pd.DataFrame]`
Extracts the `gen` variable solution and reshapes it into a dictionary mapping each generator name to a 2D `DataFrame` (Hours × Years).

* **Parameters:**
  * `variable_group` (`GeneratorVariables`): Source variable group containing `gen`.
* **Returns:** `dict[str, pd.DataFrame]`

---

#### `process_h_y_var(var: dict[int, dict[str, Variable]], indices: Indices) -> dict[str, dict[str, pd.DataFrame]]`
Processes hourly-yearly optimization variables indexed by generator ID and energy type (used for `gen_et` and `dump_et`). If a generator does not produce or dump a specific energy type, a zero-filled DataFrame is generated via `empty_generation_dataframe`.

* **Parameters:**
  * `var` (`dict[int, dict[str, Variable]]`): Nested dictionary keyed by generator index and energy type string.
  * `indices` (`Indices`): Indexing mappings for generators (`GEN`) and energy types (`ET`).
* **Returns:** `dict[str, dict[str, pd.DataFrame]]` — Nested dictionary `[generator_name][energy_type] -> DataFrame`.

---

#### `process_cap(variable_group: GeneratorVariables) -> dict[str, pd.DataFrame]`
Extracts the installed capacity (`cap`) solution per generator and renames the value column to `"cap"`.

* **Parameters:**
  * `variable_group` (`GeneratorVariables`): Source variable group containing `cap`.
* **Returns:** `dict[str, pd.DataFrame]`

---

#### `fetch_d_dataframe(...) -> dict[str, pd.DataFrame]`
Fetches 1D or 2D variable data for individual units from a multi-indexed `DataFrame`, excluding aggregated units specified in `filter_map`.

* **Signature:**
  ``` 
  @staticmethod
  def fetch_d_dataframe(
      dimension: int,
      index: IndexingSet,
      variable: pd.DataFrame,
      row_index: IndexingSet,
      column_index: IndexingSet,
      filter_map: dict[int, set] | set | None = None,
  ) -> dict[str, pd.DataFrame]
  ```
* **Parameters:**
  * `dimension` (`int`): Dimensionality of the variable per unit (`1` for vector over `row_index`, `2` for matrix over `row_index` × `column_index`).
  * `index` (`IndexingSet`): Primary unit indexing set (e.g., `indices.GEN`).
  * `variable` (`pd.DataFrame`): Flattened solution DataFrame of the optimization variable.
  * `row_index` (`IndexingSet`): Indexing set for DataFrame rows (typically `indices.Y`).
  * `column_index` (`IndexingSet`): Indexing set for DataFrame columns (typically `indices.Y`).
  * `filter_map` (`dict[int, set] | set | None`): Optional collection of unit indices to skip (e.g., units belonging to aggregated LBS groups).
* **Returns:** `dict[str, pd.DataFrame]`

---

#### `fetch_d_tvariable(...) -> dict[str, dict[str, pd.DataFrame]]`
Fetches 1D or 2D technology-level variables for aggregated units (Local Balancing Stacks).

* **Signature:**
  ``` 
  @staticmethod
  def fetch_d_tvariable(
      dimension: int,
      aggr_index: IndexingSet,
      t_index: IndexingSet,
      variable: pd.DataFrame,
      row_index: IndexingSet,
      index_map: dict[int, set],
      column_index: IndexingSet,
  ) -> dict[str, dict[str, pd.DataFrame]]
  ```
* **Parameters:**
  * `dimension` (`int`): Dimensionality of the variable (`1` or `2`).
  * `aggr_index` (`IndexingSet`): Indexing set for aggregated entities (`indices.AGGR`).
  * `t_index` (`IndexingSet`): Indexing set for technology types (`indices.TGEN`).
  * `variable` (`pd.DataFrame`): Flattened solution DataFrame of the technology variable.
  * `row_index` (`IndexingSet`): Row indexing set (`indices.Y`).
  * `index_map` (`dict[int, set]`): Mapping from aggregate indices to valid technology type indices.
  * `column_index` (`IndexingSet`): Column indexing set (`indices.Y`).
* **Returns:** `dict[str, dict[str, pd.DataFrame]]` — Nested dictionary `[aggregate_name][technology_name] -> DataFrame`.

---

### Instance Methods

#### `to_exportable(self) -> ExportableGeneratorsResults`
Packages the processed generator results into an `ExportableGeneratorsResults` dataclass instance with standardized axis labels (`Hour`, `Year`, `Generator`, `Energy Type`).

* **Returns:** `ExportableGeneratorsResults` containing:
  * `generation`: 2D DataFrames of hourly generation per year.
  * `capacity`: Combined 1D DataFrame of generator capacities (`Year` × `Generator`).
  * `generation_per_energy_type`: Concatenated DataFrames indexed by `Energy Type` and `Hour`.
  * `dump_energy_per_energy_type`: Concatenated DataFrames of curtailed energy indexed by `Energy Type` and `Hour`.
  * `global_capex`: Combined 1D DataFrame of global CAPEX (`Year` × `Generator`).
  * `local_capex`: Dictionary of DataFrames representing local CAPEX per aggregated unit.

---

## Usage Example

``` 
gen_results = GeneratorsResults(
    variable_group=opt_variables.gen,
    tvariable_group=opt_variables.tgen,
    tparameters=opt_parameters.tgen,
    parameters=opt_parameters.gen,
    bus_parameters=opt_parameters.bus,
    scenario_parameters=opt_parameters.scenario_parameters,
    indices=model_indices,
)

exportable_gen_results = gen_results.to_exportable()
```
