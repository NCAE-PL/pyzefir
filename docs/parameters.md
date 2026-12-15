
# Parameters

The parameter are set of three .csv files specifying hour and
year sample, i.e. the number of years and hours and discount rates.

They names can be arbitrary, but they paths should be specified
in *parameters* section in the configuration file.

See "Configuration file" for more details.

## hour sample
The number of hour in a model. Can be the hole year, i.e. 8760
timestamps or smaller sample (some hours in year). 

A csv file is a vector with the corresponding timestamps.

Example csv content:
0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
...

## year sample

Csv vector of years. In contrast to hours, there should be no
gap here, like e.g. {0,1,3,4} - the correct configuration is 
{0,1,2,3,4}, etc.

Example csv content:
0, 1, 2, 3, 4
...

## discount rate

A discount for calculating costs. It expresses the decline of purchasing power
of money. The number of values should be equal the number of years.

Example csv content:
0.0, 0.5, 0.5, 0.6, 0.6
...


