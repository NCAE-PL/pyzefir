# Capacity factors

Data for non-dispatchable units, like PV or wind farms.


## Excel form

Ecxel file "capacity_factors.xlsx". The structure consists in a column with *hour_idx* and one or more columns wit values of the corresponding capacity factor, with the name as the header. 

Example:

| hour_idx | SUN         |
| -------- | ----------- |
| 0        | 0           |
| 1        | 0           |
| 2        | 0           |
| 3        | 0           |
| 4        | 0           |
| 5        | 0           |
| 6        | 0           |
| 7        | 0,01738 |
| 8        | 0,10562 |
| 9        | 0,19212 |
...

where **SUN** is and example capacity factor. The number of rows is the number of hours (timestamps) in the model.

## Csv form

Folder "capacity_factors" with a file "Profiles.csv" of the same structure as "capacity_factors.xlsx"

