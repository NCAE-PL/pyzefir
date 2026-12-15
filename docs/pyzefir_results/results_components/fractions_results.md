# `FractionsResults` 

## Overview

`FractionsResults` is a dataclass inheriting from `ResultsGroup` responsible for fetching, structuring, and exporting optimization results related to the fraction of Local Balancing Stacks (LBS) within aggregated consumers in energy system models.

* **Module:** `pyzefir.optimization.linopy.results` (or corresponding module containing result classes)
* **Base Class:** `ResultsGroup`
* **Decorator:** `@dataclass`

---

## Initialization Parameters (`InitVar`)

These parameters are passed during class instantiation to populate internal attributes in `__post_init__` and are not stored as instance fields afterward.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `variable_group` | `FractionVariables` | Object containing the `linopy` optimization variable (`fraction`) representing LBS shares. |
| `indices` | `Indices` | Object containing model index mappings (passed to `__post_init__` for interface consistency with other `ResultsGroup` subclasses). |

---

## Attributes

| Attribute | Type | Exportable | Description |
| :--- | :--- | :--- | :--- |
| `frac` | `dict[str, dict[str, pd.DataFrame]]` | Yes | Nested dictionary mapping aggregated consumer names (`aggr`) to inner dictionaries of Local Balancing Stack names (`lbs`), where each value is a 1D `pd.DataFrame` containing a `"frac"` column indexed by year. |

---

## Methods

### `__post_init__(self, variable_group: FractionVariables, indices: Indices) -> None`

Automatically invoked after dataclass initialization to transform raw solver solutions into structured Pandas DataFrames.

* **Processing Logic:**
  1. Converts `variable_group.fraction.solution` to a `pd.DataFrame`.
  2. Groups the data by the `"aggr"` (aggregated consumer) index level.
  3. Within each aggregated consumer group, groups the data by the `"lbs"` (Local Balancing Stack) index level.
  4. Drops the `"aggr"` and `"lbs"` index levels and renames the `"solution"` column to `"frac"`.

---

### `to_exportable(self) -> ExportableFractionsResults`

Converts the internal `frac` data structure into an export-ready format (`ExportableFractionsResults`) suitable for reporting and downstream analysis.

* **Returns:** `ExportableFractionsResults` — An object containing a `fraction` dictionary mapping each aggregated consumer name (`aggr`) to a single consolidated `pd.DataFrame` (with `Year` as the index name and `Local Balancing Stack` as the column axis name).
* **Processing Logic:**
  Iterates over each aggregated consumer in `self.frac` and applies `self.dict_of_1d_array_to_pandas(...)` with `index_name=YEAR_LABEL` (`"Year"`) and `column_name=LBS_LABEL` (`"Local Balancing Stack"`).

---

## Inherited Helper Methods (from `ResultsGroup`)

* `dict_of_1d_array_to_pandas(data, column_name, index_name="Year")`: Validates that each inner DataFrame is 1-dimensional (single column), concatenates them horizontally into a single `pd.DataFrame`, and assigns `index.name = "Year"` and `columns.name = "Local Balancing Stack"`. Raises `ValueError` if any DataFrame is not 1D.

---

## Example Usage

``` 
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.variables.fraction_variables import (
    FractionVariables,
)

# Assuming `fraction_vars` holds solved linopy variables and `model_indices` is initialized
fractions_results = FractionsResults(
    variable_group=fraction_vars,
    indices=model_indices,
)

# Access raw nested dictionary: dict[aggr_name, dict[lbs_name, pd.DataFrame]]
raw_fractions = fractions_results.frac

# Convert to exportable format: dict[aggr_name, pd.DataFrame]
exportable_fractions = fractions_results.to_exportable()
```
