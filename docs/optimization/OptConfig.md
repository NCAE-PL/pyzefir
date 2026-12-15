# `OptConfig`

## Overview

`OptConfig` is a configuration container class responsible for storing, transforming, and validating all parameters required to set up and run an optimization engine. Upon initialization, it automatically normalizes sequence inputs (such as `hours`, `years`, and sampling arrays), computes scaling factors, and executes comprehensive validation checks via `validate()`.

---

## Custom Exceptions

The module defines two custom exceptions used during initialization and validation:

* **`OptConfigError(Exception)`**: Raised when a single configuration parameter fails validation or type checking (e.g., inside `get_sample()`).
* **`OptConfigErrorGroup(OptConfigError, ExceptionGroup)`**: Raised by `validate()` when one or more validation rules fail, bundling all detected `OptConfigError` instances together.

---

## Constructor Signature

```
OptConfig(
    hours: int | ndarray,
    years: int | ndarray,
    discount_rate: ndarray | None = None,
    hour_sample: int | ndarray | None = None,
    year_sample: int | ndarray | None = None,
    sol_dump_path: Path | None = None,
    opt_logs_dump_path: Path | None = None,
    money_scale: float = 1.0,
    ens: float = np.nan,
    use_hourly_scale: bool = True,
    solver_name: str | None = None,
    solver_settings: dict[str, dict[str, Any]] | None = None,
    generator_capacity_cost: str = "brutto",
    year_aggregates: ndarray | None = None,
    discounted_objective_builders: dict[str, bool] | None = None,
    output_path: Path | None = None,
    precision: float = 1e-6,
    fourier_block_length: int | None = None,
    fourier_correction: float = 1.0,
    fourier_relaxation: float = 0.0,
    fourier_matrix_decimal_precision: int = 12,
    fourier_decimal_precision: int = 4,
    fourier_diversification: bool = True,
    fourier_dynamic_form: int = 0,
    clifford_block_length: int | None = None,
    clifford_correction: float = 0.5,
    clifford_extra_correction: float = 0.5,
    clifford_relaxation: float = 0.0,
    clifford_matrix_decimal_precision: int = 12,
    clifford_decimal_precision: int = 5,
    clifford_diversification: bool = False,
    clifford_extended: bool = False,
    clifford_extra_extended: bool = False,
    clifford_dynamic_form: int = 0,
    clifford_extra_reflection: bool = True,
)
```

### Constructor Initialization Behavior
During `__init__`, several constructor arguments are normalized into internal instance attributes:
1. **`hours` & `years`**: If passed as an `int`, converted to a 1D `numpy.ndarray` via `numpy.arange(...)`.
2. **`discount_rate`**: If `None` (or not an `ndarray`), initialized as `numpy.zeros(years)`. *(Note: Passing `years` as an `ndarray` while leaving `discount_rate=None` will create a multi-dimensional zero array of shape `years`, which subsequently triggers a 1D validation error in `validate()`).*
3. **`hour_sample` & `year_sample`**: Processed through `OptConfig.get_sample(...)` (`use_arange=False` for hours, `use_arange=True` for years).
4. **`hourly_scale`**: Computed dynamically as `len(self.hours) / len(self.hour_sample)` when `use_hourly_scale` is `True`, otherwise set to `1.0`.
5. **Validation**: Calls `self.validate()` at the end of initialization.

---

## Attributes Reference

### 1. Time Horizon, Sampling & Financial Scaling

| Attribute | Type | Default / Initialization | Description |
| :--- | :--- | :--- | :--- |
| `hours` | `ndarray` | `arange(hours)` if `int` | Sequence of all hours in a year. |
| `years` | `ndarray` | `arange(years)` if `int` | Sequence of all years in the optimization horizon. |
| `hour_sample` | `ndarray` | Derived via `get_sample` | Subsequence (sample) of hours used in the model. |
| `year_sample` | `ndarray` | Derived via `get_sample` | Consecutive subsequence of years used in the model. |
| `hourly_scale` | `float` | `len(hours) / len(hour_sample)` or `1.0` | Ratio of total hours to sampled hours (controlled by `use_hourly_scale`). |
| `year_aggregates` | `ndarray \| None` | `None` | Array defining year aggregations. |
| `discount_rate` | `ndarray` | `zeros(years)` if `None` | Capital discount rate for each year. |
| `discounted_objective_builders` | `dict[str, bool]` | `{}` | Flags determining whether discounting is applied by each objective builder. |
| `money_scale` | `float` | `1.0` | Numeric scaling factor for monetary values (must be `>= 1`). |
| `ens` | `float` | `np.nan` | Energy Not Supplied (ENS) penalty/flag associated with unbalanced buses. |
| `generator_capacity_cost` | `str` | `"brutto"` | Generator capacity cost mode; must be `"brutto"` or `"netto"`. |

### 2. Solver, Precision & Output Paths

| Attribute | Type | Default / Initialization | Description |
| :--- | :--- | :--- | :--- |
| `solver_name` | `str \| None` | `None` | Name of the optimization solver to be used. |
| `solver_settings` | `dict[str, dict[str, Any]]` | `{}` | Solver-specific configuration parameters keyed by solver name. |
| `precision` | `float` | `1e-6` | Main global numerical precision tolerance. |
| `output_path` | `Path \| None` | `None` | Directory or file path for general optimization outputs. |
| `sol_dump_path` | `Path \| None` | `None` | File path where the `.sol` solution file will be dumped. |
| `opt_logs_dump_path` | `Path \| None` | `None` | File path where the `linopy` solver log file will be dumped. |

### 3. Fourier Linearization / Transformation Parameters

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `fourier_block_length` | `int \| None` | `None` | Non-zero diagonal block length for Fourier transformation. |
| `fourier_correction` | `float` | `1.0` | Coefficient controlling the strength of Fourier constraints. |
| `fourier_relaxation` | `float` | `0.0` | Total relaxation of orthogonality constraints, within `[0, 1]`. |
| `fourier_matrix_decimal_precision` | `int` | `12` | Number of decimal places to round matrix entries for Fourier constraints. |
| `fourier_decimal_precision` | `int` | `4` | Number of decimal places to round remaining Fourier constraints. |
| `fourier_diversification` | `bool` | `True` | Enables additional rotations when constructing the sparse Fourier transform matrix. |
| `fourier_dynamic_form` | `int` | `0` | Controls iterative updates to the Fourier transform form. |

### 4. Clifford Algebra Linearization / Transformation Parameters

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `clifford_block_length` | `int \| None` | `None` | Non-zero diagonal block length for Clifford representation. |
| `clifford_correction` | `float` | `0.5` | Coefficient controlling the strength of Clifford constraints. |
| `clifford_extra_correction` | `float` | `0.5` | Extra correction coefficient for Clifford constraints. |
| `clifford_relaxation` | `float` | `0.0` | Total Clifford relaxation of orthogonality constraints, within `[0, 1]`. |
| `clifford_matrix_decimal_precision` | `int` | `12` | Number of decimal places to round matrix entries for Clifford constraints. |
| `clifford_decimal_precision` | `int` | `5` | Precision (decimal places) for remaining vector Clifford constraints. |
| `clifford_diversification` | `bool` | `False` | Enables additional rotations when constructing the sparse matrix for Clifford form. |
| `clifford_extended` | `bool` | `False` | Enables additional variables in the Clifford formulation. |
| `clifford_extra_extended` | `bool` | `False` | Enables the extended version for extra correction constraints. |
| `clifford_dynamic_form` | `int` | `0` | Controls iterative changes to the Clifford algebra representation form. |
| `clifford_extra_reflection` | `bool` | `True` | Changes the order of gamma matrices in extra correction constraints. |

---

## Methods

### `validate() -> None`
Validates the consistency, types, shapes, and value bounds of the configuration attributes. All detected errors are accumulated into a list and raised together as an `OptConfigErrorGroup`.

**Validation Rules:**
1. **Dimensionality:** `discount_rate`, `hours`, and `years` must all be 1D `numpy.ndarray` objects (`len(shape) == 1`).
2. **Shape Matching:** `discount_rate.shape` must equal `years.shape`.
3. **ENS Type:** `ens` must be an instance of `float` (note: Python `int` values such as `0` will fail this check; pass `0.0` or `np.nan`).
4. **Money Scale Bound:** `money_scale` must be greater than or equal to `1`.
5. **Consecutive Year Sample:** `year_sample` must start at `0` (`year_sample[0] == 0`) and consist of consecutive integers with step `1` (`np.all(diff(year_sample) == 1)`).
6. **Capacity Cost Mode:** `generator_capacity_cost` must be either `"brutto"` or `"netto"`.

**Raises:**
* `OptConfigErrorGroup`: Contains all `OptConfigError` instances triggered during validation.

---

### `@staticmethod get_sample(idx: ndarray, sample: int | ndarray | None, use_arange: bool = False) -> ndarray`
Generates or validates a sample index array from a base index array `idx`.

**Parameters:**
* `idx` (`ndarray`): Base array of indices (e.g., `self.hours` or `self.years`).
* `sample` (`int | ndarray | None`):
  * `None`: Returns `idx` unchanged.
  * `ndarray`: Returns `sample` directly.
  * `int`:
    * If `use_arange=True`: Returns `numpy.arange(sample)` provided `sample <= len(idx)`.
    * If `use_arange=False`: Randomly samples `sample` indices without replacement from `idx.shape[0]` using `numpy.random.choice`.
* `use_arange` (`bool`, optional): Determines whether integer `sample` inputs produce a sequential range (`True`) or a random subset without replacement (`False`). Defaults to `False`.

**Returns:**
* `ndarray`: The resulting sample array.

**Raises:**
* `OptConfigError`: If `use_arange=True` and `sample > len(idx)`, or if `sample` is not of type `int`, `ndarray`, or `None`.

---

## Usage Example

```python
from pathlib import Path
import numpy as np
from pyzefir.optimization.opt_config import OptConfig

config = OptConfig(
    hours=8760,
    years=5,
    discount_rate=np.array([0.05, 0.05, 0.05, 0.05, 0.05]),
    hour_sample=168,
    year_sample=3,
    solver_name="highs",
    solver_settings={"highs": {"threads": 4}},
    generator_capacity_cost="netto",
    money_scale=1000.0,
    ens=10000.0,
    output_path=Path("./results"),
)

print(f"Sampled years: {config.year_sample}")       # [0 1 2]
print(f"Hourly scale factor: {config.hourly_scale}")  # 52.142857142857146
```
