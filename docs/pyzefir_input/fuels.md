
# Fuels

Defining fuels.

## Excel form

A file "fuels.xls" with two sheets  *Emission per unit* and *Energy per unit*.

### Emission per unit

A table with headers **name**, **emission 1**, **emission 2**,... where **name** stands for the fuel name, while the rest stand for emissions. For instance:

| name    | CO2  | SO2    |
| ------- | ---- | ------ |
| GAS     | 2.72 | 0.0001 |
| COAL    | 2.86 | 0.035  |
| BIOMASS | 2.5  | 0.001  |

### Energy per unit

Two columns: **name** and **energy_per_unit**. The second is the energy from a unit of fuel. Example:

| name    | energy_per_unit |
| ------- | --------------- |
| GAS     | 240.0           |
| COAL    | 210.0           |
| BIOMASS | 225.0           |

## Csv form

A folder "fuels" with two files  **Emission_Per_Unit.csv** and **Energy_Per_Unit.csv**. The data as in the sheets above. 