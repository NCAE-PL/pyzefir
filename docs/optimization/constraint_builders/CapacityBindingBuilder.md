# `CapacityBindingBuilder`

## Overview

`CapacityBindingBuilder` is a concrete subclass of [`PartialConstraintsBuilder`](PartialConstraintsBuilder_documentation.md) that enforces capacity coupling across groups of generators. When multiple generators share the same capacity binding identifier (`capacity_binding`), this builder adds equality constraints ensuring that their installed capacities remain identical across all investment years (`year` index `1:` onward).

---

## Class Signature & Inheritance

``` 
class CapacityBindingBuilder(PartialConstraintsBuilder):
    ...
```

* **Module:** `pyzefir.optimization.linopy.constraints_builder`
* **Base Class:** `PartialConstraintsBuilder`
* **Inherited Attributes:** `indices`, `parameters`, `variables`, `model`, `expr`

---

## Methods

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `build_constraints()` | `None` | Entry point that logs progress and invokes `capacity_binding_constraint()`. |
| `capacity_binding_constraint()` | `None` | Groups generator indices by `self.parameters.gen.capacity_binding` and equates the capacity of each subsequent generator in a group to the first (reference) generator. |

---

## Generated Model Constraints

| Constraint Name Pattern | Mathematical Formulation | Scope & Trigger Condition |
| :--- | :--- | :--- |
| `{ref_gen_idx}_{gen_idx}_CAPACITY_BINDING_{binding_name}_CONSTRAINT` | $\text{cap}_{\text{ref}, y} = \text{cap}_{g, y} \quad \forall y \in Y_{1:}$ | Added for every generator $g$ (after the first reference generator $\text{ref}$) in any binding group containing $\ge 2$ generators. Base year ($y = 0$) is excluded. |

---

## Usage Example

``` 
from pyzefir.optimization.linopy.constraints_builder.capacity_binding import CapacityBindingBuilder

builder = CapacityBindingBuilder(
    indices=indices,
    parameters=parameters,
    variables=variables,
    model=model,
)
builder.build_constraints()
```
