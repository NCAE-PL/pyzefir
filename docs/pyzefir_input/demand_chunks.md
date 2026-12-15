# Demand chunks

Defining periods of time when an additional load of a certain type
is satisfied by specified units, marked by the corresponding types.

## Excel form

Excel file "demand_chunks.xlsx". It is composed of two sheets: a sheet *Demand Chunks* and the sheet or sheets with dedicated demand chunk name.

#### Demand Chunk

The structure is as in the following simple example

| name   | tag         | energy_type |
| ------ | ----------- | ----------- |
| test1 | tag1 | EE          |
| test2  | tag2        | heat        |

where

- **name** - demand chunk name. Should be compatible with the sheet name specifying numerical demand chunk data
- **tag** - the tag representing units in the demand chunk
- **energy_type** - the corresponding energy type

#### Name

The structure is as in the following simple example

| period_start | period_end | 0     | 1     | 2     | 3     | 4     |
| ------------ | ---------- | ----- | ----- | ----- | ----- | ----- |
| 0            | 20         | 20    | 20    | 20    | 20    | 20    |
| 30           | 45         | 2000 | 2000 | 2000 | 2000 | 2000 |

here

- **period_start** - hour index of starting period 
- **period_end** - hour index of ending period
- 0, 1, 2,...  years

## Csv form

The folder *demand_chunks* with a file *Demand_Chunk.csv* of the same form as the excel's sheet *Demand Chunk* and one or more (depending of the number of data) additional csv files representing demand data.



