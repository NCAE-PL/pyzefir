
# Structure creator scenarios

Scenarios have the following structure:

        ├── scenarios/
        │   └── base_scenario/
        │       ├── fractions/
        │       │   ├── boiler_coal_new_lkt.xlsx
        │       │   ├── boiler_gas_lkt.xlsx
        │       │   └── ...
        │       ├── cost_parameters.xlsx
        │       ├── fuel_parameters.xlsx
        │       ├── generation_fraction.xlsx
        │       ├── n_consumers.xlsx
        │       ├── relative_emission_limits.xlsx
        │       ├── technology_cap_limits.xlsx
        │       ├── technology_type_cap_limits.xlsx
        │       └── yearly_demand.xlsx

Where *base_scenario* is an example scenario name, i.e. a folder named after the corresponding scenario. It contains a subfolder *fractions* with excel files and several additional files.

Below we discuss them in details.

## fractions
Defining fraction constraints. A folder with one ore more excel files of the name of the corresponding LBS. For each of them define fraction constraints.

The xlsx files have the following sheets
- *max_fraction* - specifying maximum fraction
- *min_fraction* - minimum fraction
- *max_fraction_increase* - max fraction increase year by year
- *max_fraction_decrease* - max fraction decrease year by year

Each sheet is of the form of a table, where the first column are the aggregate names, while the rest stand for year, starting from the first optimization year (marked by 1).

In zero year all fractions are base fractions and they are not optimized.

Example structure

| aggregate        | 1           | 2 | 3 | 4 | 5           |
| ---------------- | ----------- | - | - | - | ----------- |
| SINGLE_FAMILY_AB | 0,003776782 |   |   |   | 0,003776782 |
| SINGLE_FAMILY_C  | 0,007323492 |   |   |   | 0,007323492 |
| SINGLE_FAMILY_D  | 0,006521293 |   |   |   | 0,006521293 |
| SINGLE_FAMILY_EF | 0,006461884 |   |   |   | 0,006461884 |
| MULTI_FAMILY_AB  | 0           |   |   |   | 0           |
| MULTI_FAMILY_C   | 0,000115667 |   |   |   | 0,000115667 |
| MULTI_FAMILY_D   | 0,00E+00    |   |   |   | 0,00E+00    |
| MULTI_FAMILY_EF  | 0,00053996  |   |   |   | 0,00053996  |
| SHOP_SERVICE_AB  | 0           |   |   |   | 0           |
| SHOP_SERVICE_C   | 0,000369807 |   |   |   | 0,000369807 |
| SHOP_SERVICE_D   | 0,001752507 |   |   |   | 0,001752507 |
| SHOP_SERVICE_EF  | 0,004701491 |   |   |   | 0,004701491 |
| OFFICE_AB        | 0           |   |   |   | 0           |
| OFFICE_C         | 0,000524608 |   |   |   | 0,000524608 |
| OFFICE_D         | 0,000349839 |   |   |   | 0,000349839 |
| OFFICE_EF        | 0,003579712 |   |   |   | 0,003579712 |
| OTHER_AB         | 0           |   |   |   | 0           |
| OTHER_C          | 0           |   |   |   | 0           |
| OTHER_D          | 0,000131076 |   |   |   | 0,000131076 |
| OTHER_EF         | 0,002097459 |   |   |   | 0,002097459 |

## cost parameters

Excel file "cost_parameters.xlsx" with the following sheets:
- *CAPEX* - capex data
- *OPEX* - opex data
- *emission_fees* - yearly emission fees
- *curtailement* - curtailment price per year

The prices are per unit of generation e.g. MWh. Below are example configurations

### CAPEX

| technology_type        | 0       | 1 | 2 | 5 | 19      |
| ---------------------- | ------- | - | - | - | ------- |
| BIOMASS_BOILER         | 510592  |   |   |   | 510592  |
| COAL_BOILER_OLD        | 400000  |   |   |   | 400000  |
| COAL_BOILER_EKOPROJEKT | 576560  |   |   |   | 576560  |
| GAS_BOILER             | 258764  |   |   |   | 258764  |
| ELECTRIC_HEATER        | 265485  |   |   |   | 265485  |
| HEAT_PUMP_INDIVIDUAL   | 6509000 |   |   |   | 6509000 |

The holes in data will be interpolated automatically. The same for rest of the costs.

### OPEX

| technology_type        | 0     | 1 | 2 | 5 | 19    |
| ---------------------- | ----- | - | - | - | ----- |
| BIOMASS_BOILER         | 7500  |   |   |   | 7500  |
| COAL_BOILER_OLD        | 7500  |   |   |   | 7500  |
| COAL_BOILER_EKOPROJEKT | 7500  |   |   |   | 7500  |
| GAS_BOILER             | 7500  |   |   |   | 7500  |
| ELECTRIC_HEATER        | 0     |   |   |   | 0     |
| HEAT_PUMP_INDIVIDUAL   | 10000 |   |   |   | 10000 |

### emission_fees

| emission_fee | 0   | 1 | 4   | 8   | 19  |
| ------------ | --- | - | --- | --- | --- |
| ETS1         | 360 |   |     | 600 | 900 |
| ETS2         | 0   | 0 | 150 | 300 | 450 |

### curtailment

| technology_type          | 0  | 3  |
| ------------------------ | -- | -- |
| DISTRICT_HEAT_COAL_SMALL | 10 | 50 |
| DISTRICT_HEAT_COAL_MID   | 10 | 50 |

## number of consumers
The excel "n_consumers.xlsx" specifying number of consumers for all years including base year (marked as zero). Example

| aggregate        | 0     | 19    |
| ---------------- | ----- | ----- |
| SINGLE_FAMILY_AB | 4302  | 4302  |
| SINGLE_FAMILY_C  | 22253 | 22253 |
| SINGLE_FAMILY_D  | 59115 | 59115 |
| SINGLE_FAMILY_EF | 19513 | 19513 |
| MULTI_FAMILY_AB  | 641   | 641   |
| MULTI_FAMILY_C   | 2272  | 2272  |
| MULTI_FAMILY_D   | 4311  | 4311  |
| MULTI_FAMILY_EF  | 732   | 732   |
| SHOP_SERVICE_AB  | 178   | 178   |
| SHOP_SERVICE_C   | 4053  | 4053  |
| SHOP_SERVICE_D   | 5644  | 5644  |
| SHOP_SERVICE_EF  | 2065  | 2065  |
| OFFICE_AB        | 52    | 52    |
| OFFICE_C         | 86    | 86    |
| OFFICE_D         | 844   | 844   |
| OFFICE_EF        | 440   | 440   |
| OTHER_AB         | 916   | 916   |
| OTHER_C          | 24194 | 24194 |
| OTHER_D          | 41513 | 41513 |
| OTHER_EF         | 16698 | 16698 |

The first column are aggregate names, while the rest the number of aggregate. The compact form above means the same number for all years. One can also define it filling the corresponding cells year by year.

## relative emission limits
An excel file with a single sheet *relative_emission_limits* of the form

| emission_type | 0   | 19 |
| ------------- | --- | -- |
| CO2           | 100 | 50 |
| CO            | 100 | 50 |
| SOx           | 100 | 50 |
| NOx           | 100 | 50 |
| PM10          | 50  | 25 |
| PM2.5         |     |    |
| Benzo(a)piren | 10  | 10 |

The first column are the emission types, the rest yearly values for relative emission limits with respect to the base total emission in the "emissions.xlsx" file described below.

## technology cap limits
Limitations for units (generators, storages). Yearly data starting from the first optimization year, so excluding the base year.

The excel file *technology_cap_limits.xlsx* composed of the following four sheets
- *max_capacity* - defining maximum capacity
- *min_capacity* - minimum capacity
- *max_capacity_increase* - max yearly capacity increase
- *min_capacity_increase* - min yearly capacity increase

All the are of the following form

| technology_name | 1    | 2    | 5    | 19   |
| --------------- | ---- | ---- | ---- | ---- |
| HEAT_PLANT_COAL |      |      |      |      |
| KSE             | 1200 | 1200 | 1200 | 1200 |

Skipping the columns means interpolation in the middle

## technology type cap limits
An excel "technology_type_cap_limits.xlsx". Similar as before, but now for technology types. In particular, the same number of sheets

- *max_capacity* - defining maximum capacity
- *min_capacity* - minimum capacity
- *max_capacity_increase* - max yearly capacity increase
- *min_capacity_increase* - min yearly capacity increase

Defining for technology types means that the limit is for all the corresponding units (all units of the same technology type).

## yearly demand
Structure creator way of defining demand. The excel file "yearly_demand.xlsx" with sheets named after the corresponding energy type.

For instance, if there is an energy type "HEAT_USABLE" there is a sheet of that name, and, for instance

| aggregate        | 0      | 19     |
| ---------------- | ------ | ------ |
| SINGLE_FAMILY_AB | 10,13  | 10,13  |
| SINGLE_FAMILY_C  | 10,92  | 10,92  |
| SINGLE_FAMILY_D  | 18,96  | 18,96  |
| SINGLE_FAMILY_EF | 24,6   | 24,6   |
| MULTI_FAMILY_AB  | 350,76 | 350,76 |
| MULTI_FAMILY_C   | 480    | 480    |
| MULTI_FAMILY_D   | 744    | 744    |
| MULTI_FAMILY_EF  | 1260   | 1260   |
| SHOP_SERVICE_AB  | 24,5   | 24,5   |
| SHOP_SERVICE_C   | 65,6   | 65,6   |
| SHOP_SERVICE_D   | 73,63  | 73,63  |
| SHOP_SERVICE_EF  | 67,2   | 67,2   |

Skipping 1...18 years means automatic filling. In this case, it is using the same value from 0 to 19 (for a certain aggregate).







