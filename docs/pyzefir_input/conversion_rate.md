# Conversion rate

Converters like e.g. heat pump. 
Each converter is a device transforming energy types.
They can be used matching buses of different energy types.

## Excel form

A file "conversion_rate.xlsx" specifying converter's input. It defines the corresponding energy type
and hourly conversion rates coefficients. 

The file contain one or more sheets named after converter generation types. 
For instance, for a generator type *HEAT_PUMP* one has the following, example sheet:

**Sheet name** = *HEAT_PUMP*

| hour_idx | EE   |
| -------- | ---- |
| 0        | 2,58 |
| 1        | 2,59 |
| 2        | 2,59 |
| 3        | 2,59 |
| 4        | 2,59 |
| 5        | 2,59 |
...

Here *EE* is an example energy type of the conversion rate. The data in the column *EE* are hourly values of the conversion rate - how much in the output one can get from an input unit of energy. For heat pumps the coefficient is greater than one (at least for most hours) because a unit of electric power transforms into more units of heat.


## Csv form

A folder *conversion_rate* containing csv files named by the name of a given conversion type. So for only one converter *HEAT_PUMP* one prepares a single csv file *HEAT_PUMP.csv*. The structure of each of those files is exactly as in the excel sheet described above.


