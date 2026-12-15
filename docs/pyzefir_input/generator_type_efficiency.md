
# Generator type efficiency

Defining (vector) efficiency for generation technologies. These are hourly coefficients. WARNING: the efficiency can be defined alternatively in **Generator Types** in the sheet *Generator Type** (column **efficiency**). If technology the efficiency was already defined in  **Generator Types** as a scalar coefficient, then it cannot be present here.

## Excel form

A single file *generator_type_efficiency.xlsx*. It contains one or more sheets named by the corresponding technology type. Each of them has the form of a table, where the first column is for timestamps - *hour_idx*, while the rest contain efficiency coefficients for a certain technology. Note that a single generator can have more than one efficiency. For example, for an example generator type **CHP_COAL** one can define: 

Sheet name = **CHP_COAL**

| hour_idx | HEAT | EE   |
| -------- | ---- | ---- |
| 0        | 0,5  | 0,43 |
| 1        | 0,5  | 0,35 |
| 2        | 0,4  | 0,35 |
| 3        | 0,5  | 0,35 |
| 4        | 0,7  | 0,17 |
| 5        | 0,5  | 0,35 |
| 6        | 0,6  | 0,35 |
| 7        | 0,5  | 0,35 |
...

## Csv form

A folder "generator_type_efficiency" with csv files defining efficiencies. They are named after the corresponding generator types.


