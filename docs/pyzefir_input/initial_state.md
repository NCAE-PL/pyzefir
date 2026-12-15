
# Initial state

The initial state data specifies the initial information in the first optimization year, when capacities are not the optimization subject. This base capacities of the system and base fractions.

## Excel form

The file "initial_state.xlsx" composed of two sheets: **Technology** and **TechnologyStack**.

### Technology

Base capacity for a given technology. The structure of the form:

| technology           | base_capacity |
| -------------------- | ------------- |
| POWER_PLANT_COAL_KSE | 100.0     |
| PV_FARM_KSE          | 10.0      |
| CHP_COAL_KSE         | 13.0     |
| CHP_BIOMASS_KSE      | 23.0     |
...

### TechnologyStack

Specifies the connection of Technology Stack, the so called *Local Balancing Stack* (*LBS*) to a given aggregate. A table with three columns: **technology_stack**, **aggregate**, **base_fraction**, as in the following example

| technology_stack | aggregate     | base_fraction |
| ---------------- | ------------- | ------------- |
| MF_BASIC         | MULTI_FAMILY  | 0,8           |
| MF_GAS           | MULTI_FAMILY  | 0,1           |
| MF_HP            | MULTI_FAMILY  | 0,1           |
| SF_COAL          | SINGLE_FAMILY | 0,5           |
...

Base fraction specifies the percentage coverage of the aggregate demand by the corresponding LBS (technology_stack), so base_fraction $\in [0,1]$.

## Csv form

A folder "initial_state" with two files **Technology.csv** and **TechnologyStack.csv** of the form identical with the corresponding excel sheds described above.