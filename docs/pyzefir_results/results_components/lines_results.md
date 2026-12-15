# `LinesResults` 

## Overview

`LinesResults` is a dataclass that inherits from `ResultsGroup`. It is responsible for extracting, structuring, and formatting optimization results related to transmission lines within an energy system model. Specifically, it processes optimal energy flows across lines into structured Pandas DataFrames indexed by hours and years, making them ready for further analysis or export.

- **Module:** `pyzefir.optimization.linopy.results` (inferred from imports)
- **Inherits from:** `ResultsGroup`
- **Decorator:** `@dataclass`

---

## Class Signature

``` 
@dataclass
class LinesResults(ResultsGroup):
```

---

## Initialization Parameters (`InitVar`)

These parameters are passed during class instantiation to initialize the internal attributes via `__post_init__`, and are not stored as permanent instance attributes.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `variable_group` | `LineVariables` | Container holding the `linopy` optimization variables associated with transmission lines (specifically `flow`). |
| `indices` | `Indices` | Object containing model index sets and mappings (e.g., hours, years, lines). |

---

## Instance Attributes

| Attribute | Type | Initialized | Exportable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `flow` | `dict[str, pd.DataFrame]` | `False` (via `__post_init__`) | Yes | A dictionary mapping each transmission line name (`str`) to a 2D `pd.DataFrame` containing the optimal line flows across hours (rows) and years (columns). |

---

## Methods

### `__post_init__`

``` 
def __post_init__(self, variable_group: LineVariables, indices: Indices) -> None
```

Automatically invoked after the dataclass `__init__` method. It extracts the optimal solution values from `variable_group.flow`, converts them into a Pandas DataFrame, groups the data by line name, and reshapes each group into a 2D matrix (hours vs. years).

**Parameters:**
- `variable_group` (`LineVariables`): The line optimization variables containing the solved `flow` variable.
- `indices` (`Indices`): Model indices object. *(Note: Accepted in signature for interface consistency across `ResultsGroup` subclasses, though not directly referenced inside the method body).*

**Populates:**
- `self.flow`: Dictionary of unstacked DataFrames per line.

---

### `to_exportable`

``` 
def to_exportable(self) -> ExportableLinesResults
```

Converts the processed internal line flow results into an exportable data structure suitable for reporting, serialization, or external consumption. It enforces 2D DataFrame validation and applies standardized axis labels (`"Hour"` for rows and `"Year"` for columns) via the inherited `ResultsGroup.dict_of_2d_array_to_pandas` method.

**Returns:**
- `ExportableLinesResults`: An exportable container holding the formatted `flow` dictionary (`dict[str, pd.DataFrame]`).

**Raises:**
- `ValueError`: Raised by `dict_of_2d_array_to_pandas` if any DataFrame in `self.flow` is not strictly 2-dimensional (e.g., has only one column).

---

## Inherited Helper Methods (from `ResultsGroup`)

`LinesResults` leverages the following static utility method from its base class `ResultsGroup`:

- `dict_of_2d_array_to_pandas(data, index_name="Hour", column_name="Year")`: Validates that each DataFrame in the dictionary has more than one column and assigns standardized axis names (`Hour` and `Year`).

---

## Usage Example

``` 
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.variables.line_variables import LineVariables

# Assuming `line_vars` has been solved by linopy and `model_indices` is initialized
lines_results = LinesResults(
    variable_group=line_vars,
    indices=model_indices,
)

# Access raw processed DataFrame for a specific line
line_a_flow_df = lines_results.flow["Line_A"]

# Convert to exportable format with standardized axis labels ("Hour", "Year")
exportable_lines = lines_results.to_exportable()
```
