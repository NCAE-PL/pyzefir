# `IndexingSet` 

## Overview

The `IndexingSet` class maps a 1D sequence of unique identifiers (strings or integers) to a consecutive sequence of zero-based integer indices (`0, 1, ..., N - 1`). It relies on a bidirectional dictionary (`bidict`) to provide $O(1)$ lookups in both directions (`ordinal index -> element` and `element -> ordinal index`), making it efficient for indexing components in energy network optimization models.

---

## Constructor

```
IndexingSet(iis: np.ndarray, name: str | None = None)
```

### Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `iis` | `np.ndarray` | *Required* | A 1D NumPy array containing unique strings or integers to be indexed. |
| `name` | `str \| None` | `None` | Optional human-readable name for the indexing set (useful for debugging). Defaults to `""` if `None`. |

### Raises

* **`ValueError`**: Raised via `validate_input` if `iis` is not a 1D array or if it contains duplicate elements.

---

## Properties

| Property | Type | Access | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | Read / Write | Human-readable label of the indexing set. Setter raises `ValueError` if assigned a non-string value. |
| `ord` | `np.ndarray` | Read-only | 1D array of ordinal integer indices (`0` to `len(iis) - 1`). |
| `ii` | `np.ndarray` | Read-only | 1D array of the original elements provided during initialization. |
| `mapping` | `bidict[int, str \| int]` | Read-only | Bidirectional mapping from ordinal index to original element (`ord -> element`). |
| `inverse` | `bidict[str \| int, int]` | Read-only | Inverse bidirectional mapping from original element to ordinal index (`element -> ord`). |

---

## Methods

### `validate_input`

``` 
@staticmethod
def validate_input(iis: np.ndarray) -> None
```

Validates the input array before constructing the index.

* **Parameters:**
  * `iis` (`np.ndarray`): Input array to check.
* **Raises:**
  * `ValueError`: If `len(iis.shape) != 1` (array is not 1-dimensional) or if `np.unique(iis).shape != iis.shape` (array contains duplicate values).

---

### `remove`

``` 
def remove(self, element: str | int) -> None
```

Removes a specified element from the indexing set, updating the internal mappings (`_mapping`), original element array (`_ii`), and ordinal index array (`_ord`).

* **Parameters:**
  * `element` (`str | int`): The original identifier to remove from the index.
* **Raises:**
  * `ValueError`: If `element` does not exist in the indexing set.

> **Note:** Removing an element deletes its entry from `ord` without re-indexing the remaining ordinal numbers (e.g., removing index `1` from `[0, 1, 2]` leaves `ord` as `[0, 2]`).

---

### `create_from_network_elements_dict`

``` 
@classmethod
def create_from_network_elements_dict(
    cls,
    network_elements: NetworkElementsDict,
    name: str | None = None,
) -> Self
```

Factory method that constructs an `IndexingSet` directly from the keys of a `NetworkElementsDict` container.

* **Parameters:**
  * `network_elements` (`NetworkElementsDict`): Dictionary-like collection of network components.
  * `name` (`str | None`, optional): Optional name assigned to the resulting `IndexingSet`. Defaults to `None`.
* **Returns:**
  * `IndexingSet` (`Self`): A new instance populated with the element names from `network_elements`.

---

## Magic (Dunder) Methods

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `__len__()` | `int` | Returns the total number of elements currently stored in the indexing set (`self._ord.shape[0]`). |
| `__bool__()` | `bool` | Returns `True` if the indexing set contains at least one element (`len(self) > 0`), and `False` otherwise. |

---

## Usage Examples

### Basic Initialization and Lookup

``` 
import numpy as np
from pyzefir.optimization.linopy.preprocessing.indices import IndexingSet

buses = IndexingSet(np.array(["BUS_A", "BUS_B", "BUS_C"]), name="BUS")

print(len(buses))              # Output: 3
print(buses.ord)               # Output: array([0, 1, 2])
print(buses.mapping[1])        # Output: 'BUS_B'
print(buses.inverse["BUS_C"])  # Output: 2
```

### Creating from `NetworkElementsDict`

``` 
from pyzefir.model.network import NetworkElementsDict

# Assuming `network.generators` is a NetworkElementsDict instance
gen_index = IndexingSet.create_from_network_elements_dict(network.generators, name="GEN")
```
