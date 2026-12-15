
# Demand types

Information about the demand for a certain energy type. The demand is defined for *aggregated consumers*. At least one Local Balancing Stack (LBS) is needed to define the demand.

## Excel form

A single file "demand_types.xlsx". It consists of multiple sheets. The sheet name is the *aggregate consumer* name. The structure is like in the following example

Sheet name - *SINGLE_FAMILY*

| hour_idx | HEAT        | EE          |
| -------- | ----------- | ----------- |
| 0        | 0,00030413  | 0,000125423 |
| 1        | 0,000309806 | 0,00011313  |
| 2        | 0,000313654 | 9,92E-05    |
| 3        | 0,00031754  | 9,00E-05    |
| 4        | 0,000319621 | 8,36E-05    |
| 5        | 0,000321297 | 8,27E-05    |
| 6        | 0,000323043 | 8,46E-05    |
....

The first column is the hour index: the number of rows is the number of timestamps in the system. Starting fro the second columns one defines the normalized demand, the headers *HEAT* and *EE* stand for the energy types. The profiles are normalized in the sense that

$\sum_h energy\_profile_h = 1$

## Csv form

A data folder "demand_types", containing csv files named by the aggregate names. So, in the example case above "SINGLE_FAMILY.csv" will be present. The more aggregates the more files. 