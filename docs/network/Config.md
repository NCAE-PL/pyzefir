
# `ConfigParams` 

## Overview

`ConfigParams` is an immutable dataclass (`@dataclass(frozen=True, kw_only=True)`) that encapsulates all configuration parameters required to initialize, validate, and run the model simulation. It manages input/output file paths, sampling vectors, network settings, optimization options, solver configurations, and specialized linearization parameters (Fourier and Clifford methods).

Because `kw_only=True` and `frozen=True` are enforced:
* All attributes must be passed as **keyword arguments** upon instantiation.
* Attribute values cannot be modified after the object is created.
* Parameter integrity is automatically verified immediately after initialization via the `__post_init__` hook.

---

## Attributes Reference

The attributes are grouped below by functional domain.

### 1. Input & Output Paths

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `input_path` | `Path` | *Required* | Path to the directory containing model input data (`*.csv`, `*.xlsx`, or `*.feather` files). |
| `scenario` | `str` | *Required* | Name of the simulated scenario. |
| `input_format` | `str` | *Required* | Format of the input files (`"csv"`, `"xlsx"`, or `"feather"`). |
| `output_path` | `Path` | *Required* | Path to the directory where model outputs will be stored (created automatically if it does not exist). |
| `csv_dump_path` | `Path | None` | *Required* | Path to the folder where converted (`xlsx` $\rightarrow$ `csv`) files are stored. Required when `input_format="xlsx"`; must be `None` when `input_format="csv"`. |
| `sol_dump_path` | `Path` | *Required* | File path where the `linopy` `*.sol` solution file will be dumped (must end with `.sol`). |
| `opt_logs_path` | `Path` | *Required* | File path where the `linopy` optimization log file will be saved. |
| `xlsx_results` | `bool` | `True` | Flag indicating whether to export results into additional `.xlsx` files alongside the default CSV outputs. |
| `feather_results` | `bool` | `True` | Flag indicating whether to export results into additional `.feather` files alongside the default CSV outputs. |
| `gurobi_parameters_path` | `Path | None` | `None` | Optional path to a `.csv` file storing Gurobi solver parameters (used only when the Gurobi solver is selected). |

### 2. Simulation Scope, Sampling & Discounting

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `year_sample` | `np.ndarray | None` | *Required* | 1D array of year indices forming the simulation year sample. If `None`, the full year index is used. |
| `hour_sample` | `np.ndarray | None` | *Required* | 1D array of hour indices forming the simulation hour sample. If `None`, the full hour index is used. |
| `discount_rate` | `np.ndarray | None` | *Required* | 1D vector containing discount rates/years for consecutive simulation years. If `None`, a zero discount rate is assumed. |
| `discounted_objective_builders` | `dict[str, bool]` | `{}` | Mapping of objective builder names to boolean flags indicating whether discounting is applied to each builder. |
| `n_years` | `int | None` | *Required* | Number of years in which the simulation will be calculated (used by the structure creator). |
| `n_hours` | `int | None` | *Required* | Number of hours in which the simulation will be calculated (used by the structure creator). |
| `structure_creator_input_path` | `Path | None` | `None` | Path to the directory containing input files for the structure creator. |

### 3. Network, Optimization & Solver Settings

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `network_config` | `dict[str, Any]` | *Required* | Dictionary holding core network configuration parameters (`binary_fraction`, `ens_penalty_cost`, `generator_capacity_cost`). |
| `network_validation_raise_exceptions` | `bool` | `True` | Whether to raise an exception when network object validation fails. |
| `money_scale` | `float` | `1.0` | Numeric scaling parameter applied to monetary values. |
| `use_hourly_scale` | `bool` | `True` | Whether to scale hourly costs/values using the ratio of total hours to the number of hours in the given `hour_sample`. |
| `solver` | `str | None` | `None` | Name of the optimization solver to use (must be supported by `linopy.available_solvers`). |
| `solver_settings` | `dict[str, dict[str, Any]]` | `{}` | Additional solver-specific configuration options keyed by solver name (e.g., `gurobi`, `cplex`, `highs`, `glpk`). |
| `n_years_aggregation` | `int` | `1` | Number of years to aggregate during optimization. |
| `year_aggregates` | `np.ndarray | None` | `None` | Array of year indices defining how years are grouped for aggregation. |
| `aggregation_method` | `str | None` | `None` | Method used for multi-year aggregation (e.g., `"last"`). |
| `precision` | `float` | `(1e-6,)` | Numerical precision threshold for cleaning optimization results. *(Note: defined with a trailing comma in source, evaluating to a 1-element tuple `(1e-6,)` unless overridden).* |

### 4. Logging & Error Handling

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `log_level` | `int` | *Required* | Numeric logging verbosity level (mapped via `LOG_LEVEL_MAPPING`). |
| `format_exceptions` | `bool` | `True` | Whether to format network/configuration exceptions cleanly or let them propagate unhandled. |

### 5. Fourier Linearization Parameters

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `block_length` | `int | None` | `None` | Non-zero block length for Fourier transformation (must be $\ge 2$ and $\le \text{len}(\text{hour\_sample})$). |
| `correction` | `float` | `1.0` | Non-negative coefficient controlling the strength of Fourier constraints. |
| `relaxation` | `float` | `0.0` | Total relaxation of orthogonality constraints, constrained to the range $[0, 1]$. |
| `matrix_decimal_precision` | `int` | `12` | Number of decimal places used when rounding transformation matrices ($\ge 0$). |
| `decimal_precision` | `int` | `4` | Decimal precision for remaining Fourier constraint vectors ($\ge 0$). |
| `diversification` | `bool` | `False` | Enables additional rotations when constructing the sparse Fourier transform matrix. |
| `dynamic_form` | `int` | `0` | If non-zero (`1`), updates the Fourier transform after each iteration. Allowed values: `{0, 1}`. |

### 6. Clifford Linearization Parameters

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `c_block_length` | `int | None` | `None` | Non-zero block length for Clifford transformation (must be an **even** integer $\ge 2$ and $\le \text{len}(\text{hour\_sample})$). |
| `c_correction` | `float` | `0.5` | Non-negative coefficient controlling the strength of Clifford constraints. |
| `c_extra_correction` | `float` | `0.5` | Non-negative extra correction coefficient for Clifford constraints. |
| `c_relaxation` | `float` | `0.0` | Total relaxation of orthogonality constraints, constrained to the range $[0, 1]$. |
| `c_matrix_decimal_precision` | `int` | `12` | Number of decimal places used when rounding Clifford transformation matrices ($\ge 0$). |
| `c_decimal_precision` | `int` | `5` | Decimal precision for remaining Clifford constraint vectors ($\ge 0$). |
| `c_diversification` | `bool` | `False` | Enables additional rotations when constructing the sparse matrix for the Clifford form. |
| `c_extended` | `bool` | `False` | Enables the extended version of the Clifford algorithm with additional variables. |
| `c_extra_extended` | `bool` | `False` | Enables the extended option for the extra correction step. |
| `c_dynamic_form` | `int` | `0` | Controls dynamic updates of Clifford algebra gamma matrices after each iteration. Allowed values: `{0, 1, 2, 3, 4, 5}`. |
| `c_extra_reflection` | `bool` | `True` | Applies an additional sign change in the extra correction algorithm. |

---

## Validation Rules (`__post_init__`)

Upon instantiation, `ConfigParams.__post_init__` executes a series of validation checks. If any check fails, a `ConfigException` is raised:

1. **Directory & File Paths:**
   * `input_path` and `opt_logs_path.parent` must exist and be directories.
   * `output_path` is validated as a directory and created automatically if missing (`create=True`).
   * `sol_dump_path` must reside in an existing parent directory and carry a `.sol` extension.
   * `gurobi_parameters_path` (if provided) must reside in an existing parent directory and carry a `.csv` extension.
2. **Input Format & CSV Dump Consistency:**
   * `input_format` must be one of `"csv"`, `"xlsx"`, or `"feather"`.
   * If `input_format == "csv"`, `csv_dump_path` must be `None`.
   * If `input_format == "xlsx"`, `csv_dump_path` must be provided (and is created if missing).
3. **1D Sampling & Discount Vectors:**
   * `year_sample`, `hour_sample`, and `discount_rate` (when not `None`) must be 1-dimensional NumPy arrays (`ndim == 1`).
4. **Solver Verification:**
   * `solver` (when not `None`) must be present in `linopy.available_solvers`.
5. **Structure Creator Consistency:**
   * `n_hours` and `n_years` must either both be `None` or both be integers. If both are integers and `structure_creator_input_path` is set, that path must be an existing directory.
6. **Network Configuration (`network_config`):**
   * `network_config["binary_fraction"]` must be a `bool`.
   * `network_config["ens_penalty_cost"]` must be a `float`.
   * `network_config["generator_capacity_cost"]` must be either `"netto"` or `"brutto"`.
7. **Linearization Parameters (Fourier & Clifford):**
   * Validated whenever `hour_sample` is provided:
     * `block_length` / `c_block_length` must satisfy $2 \le \text{block\_length} \le \text{len}(\text{hour\_sample})$, and `c_block_length` must be even.
     * `relaxation` / `c_relaxation` must be within $[0, 1]$.
     * `correction`, `c_correction`, `c_extra_correction`, and precision fields must be $\ge 0$.
     * `dynamic_form` must be in `{0, 1}`; `c_dynamic_form` must be in `{0, 1, 2, 3, 4, 5}`.

---

## Usage Examples

### Loading from a `.ini` Configuration File (Recommended)

In standard workflows, `ConfigParams` is instantiated via `ConfigLoader.load()`:

```python
from pathlib import Path
from pyzefir.utils.config_parser import ConfigLoader

loader = ConfigLoader(Path("path/to/config.ini"))
config_params = loader.load()

print(config_params.scenario)
print(config_params.network_config)
```

### Direct Instantiation

When constructing `ConfigParams` programmatically (e.g., in unit tests), all non-default fields must be supplied as keyword arguments:

```python
from pathlib import Path
import numpy as np
from pyzefir.utils.config_parser import ConfigParams

params = ConfigParams(
    input_path=Path("./data/input"),
    scenario="base_scenario",
    input_format="csv",
    output_path=Path("./data/output"),
    csv_dump_path=None,
    sol_dump_path=Path("./data/output/results.sol"),
    opt_logs_path=Path("./data/output/opt.log"),
    year_sample=np.array([2025, 2030, 2035]),
    hour_sample=np.arange(0, 8760),
    discount_rate=np.array([0.05, 0.05, 0.05]),
    network_config={
        "binary_fraction": False,
        "ens_penalty_cost": 10000.0,
        "generator_capacity_cost": "brutto",
    },
    n_years=None,
    n_hours=None,
    log_level=20,
    solver="highs",
)
```
