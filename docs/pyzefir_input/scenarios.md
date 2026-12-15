
# Scenarios

## Excel form

A folder containing one or more excel files of *scenario.xlsx* name. It is composed of the following sheets:

- *Energy Source Evolution Limits*
- *Element Energy Evolution Limits*
- *Yearly Demand*
- *Cost Parameters*
- *Fuel Prices*
- *Fuel Availability*
- *Generation Compensation*
- *Relative Emission Limits*
- *Constants*
- *Fractions*
- *Emission Fees*
- *N Consumers*
- *Generation Fraction*
- *ENS_Penalization*
- *Curtailment_Cost*
- *Yearly Emission Reduction*
- *Capacity Bounds*

### Energy Source Evolution Limits

Capacity bound for central (non-LBS) units, like e.g. central heating. 

Example configuration

| year_idx | technology_type | max_capacity | min_capacity | max_capacity_increase | min_capacity_increase |
| -------- | --------------- | ------------ | ------------ | --------------------- | --------------------- |
| 1        | BOILER_GAS      |              |              |                       |                       |
| 2        | BOILER_GAS      |              |              |                       |                       |
| 3        | BOILER_GAS      |              |              |                       |                       |
| 4        | BOILER_GAS      |              |              |                       |                       |
| 1        | BOILER_COAL     |              |              |                       |                       |
| 2        | BOILER_COAL     |              |              |                       |                       |
| 3        | BOILER_COAL     |              |              |                       |                       |
| 4        | BOILER_COAL     |              |              |                       |                       |


- *year_idx* - index of year. Note that capacity is not optimized in the first zero year.
- *technology_type* - technology type index,
- *max_capacity* - maximum capacity in a given year
- *min_capacity* - minimum capacity in a given year
- *max_capacity_increase* - maximum capacity increase (year by year)
- *min_capacity_increase* - minimum capacity increase (year by year)

Leaving empty cell means no restriction in a certain year

### Element Energy Evolution Limits

Capacity bound for local (LBS) units. These includes local technologies like e.g. (local) heat pump, PV, etc.

The structure similar to that of central units. Example:

| year_idx | technology_name      | max_capacity | min_capacity | max_capacity_increase | min_capacity_increase |
| -------- | -------------------- | ------------ | ------------ | --------------------- | --------------------- |
| 1        | POWER_PLANT_COAL_KSE | 100   |              |                       |                       |
| 2        | POWER_PLANT_COAL_KSE | 50    |              |                       |                       |
| 3        | POWER_PLANT_COAL_KSE |              |              |                       |                       |
| 4        | POWER_PLANT_COAL_KSE |              |              |                       |                       |
| 1        | PV_FARM_KSE          |              |              |                       |                       |
| 2        | PV_FARM_KSE          |              |              |                       |                       |
| 3        | PV_FARM_KSE          |              |              |                       |                       |
| 4        | PV_FARM_KSE          |              |              |                       |                       |

- *year_idx* - index of year. Note that capacity is not optimized in the first zero year.
- *technology_name* - unit name (generator or storage),
- *max_capacity* - maximum capacity in a given year
- *min_capacity* - minimum capacity in a given year
- *max_capacity_increase* - maximum capacity increase (year by year)
- *min_capacity_increase* - minimum capacity increase (year by year)

Leaving empty cell mean no the corresponding constraint

### Yearly Demand

Yearly demand for a given aggregate. The true demand in optimization model is a product of yearly demand, the corresponding demand profile and number of consumers. Example configuration of *Yearly Demand* sheet:

| aggregate     | energy_type | year_idx | value |
| ------------- | ----------- | -------- | ----- |
| OFFICES_SHOPS | HEAT        | 0        | 50    |
| OFFICES_SHOPS | HEAT        | 1        | 47,50 |
| OFFICES_SHOPS | HEAT        | 2        | 45    |
| OFFICES_SHOPS | HEAT        | 3        | 42,50 |
| OFFICES_SHOPS | HEAT        | 4        | 40    |
| OFFICES_SHOPS | EE          | 0        | 50    |
| OFFICES_SHOPS | EE          | 1        | 52,50 |
| OFFICES_SHOPS | EE          | 2        | 55    |
| OFFICES_SHOPS | EE          | 3        | 57,50 |
...

- *aggregate* - aggregate name
- *energy_type* - the corresponding energy type
- *year_idx*  - year index
- *value* - the value of yearly demand

### Cost parameters

Costs per unit capacity, including capex and opex prices.

Example configuration:

| year_idx | technology_type | CAPEX         | OPEX         |
| -------- | --------------- | ------------- | ------------ |
| 0        | BOILER_GAS      | 10000         | 1000         |
| 1        | BOILER_GAS      | 10000         | 1000         |
| 2        | BOILER_GAS      | 10000         | 1000         |
| 3        | BOILER_GAS      | 11000         | 1200         |
...

- *year_index* - a given year
- *technology type* - name of a given technology type
- *CAPEX* - capex cost per unit capacity. For the first "0" year it is a non-issue, since capacity is not optimized in this year
- *OPEX* - opex cost per unit capacity

### Fuel Prices

Costs per unit consumption of a given fuel. Example:

| year_idx | GAS | COAL | BIOMASS |
| -------- | --- | ---- | ------- |
| 0        | 15  | 11   | 12      |
| 1        | 16  | 14   | 12      |
| 2        | 18  | 17   | 13      |
| 3        | 21  | 24   | 14      |
| 4        | 21  | 24   | 14      |
...

### Fuel Availability
An option to define fuel (total) fuel availability for a given year. Example:

| year_idx | GAS               | COAL              | BIOMASS           |
| -------- | ----------------- | ----------------- | ----------------- |
| 0        | 10.000.000,000000 | 10.000.000,000000 | 10.000.000,000000 |
| 1        | 10.000.000,000000 | 10.000.000,000000 | 10.000.000,000000 |
| 2        | 10.000.000,000000 | 10.000.000,000000 | 10.000.000,000000 |
| 3        | 10.000.000,000000 | 10.000.000,000000 | 10.000.000,000000 |
| 4        | 10.000.000,000000 | 10.000.000,000000 |                   |
...

Leaving empty cell/cells means no availability constraints

### Generation Compensation

An option to define negative contribution to the objective function, proportional to the compensation price and generation of the corresponding unit. Example configuration for BOILER_GAS:

| year_idx | BOILER_GAS |
| -------- | ---------- |
| 0        | -250000    |
| 1        | 830000     |
| 2        | -550000    |
| 3        | 970000     |
| 4        | 1000.      |
...

The second column are the compensation prices. The negative sign here means *positive* contribution to the objective. These are yearly prices. 

The mechanism cab be used to model combined heat and power plants, as well as simple mechanism of selling energy.

### Relative Emission Limits

Relative limitations (with respect to a base year) of a given emission. Example configuration

| year_idx | CO2 | SO2 |
| -------- | --- | --- |
| 1        |     |     |
| 2        |     |     |
| 3        |     |     |
| 4        |     |     |
...

### Constants

Number of hours and year in the model. Example:

| constants_name | constants_value |
| -------------- | --------------- |
| N_HOURS        | 8760            |
| N_YEARS        | 5               |

It means considering five years with full hour sample - 8760 hours in year.

### Fractions

FOr fraction constraints.

Example

| technology_stack | aggregate     | year | min_fraction | max_fraction | max_fraction_increase | max_fraction_decrease |
| ---------------- | ------------- | ---- | ------------ | ------------ | --------------------- | --------------------- |
| SF_COAL          | SINGLE_FAMILY | 1    | 1            | 1            | 1                     | 1                     |
| SF_COAL          | SINGLE_FAMILY | 2    | 1            | 1            | 1                     | 1                     |
| OS_BASIC         | OFFICES_SHOPS | 1    | 0,90         | 0,90         | 1                     | 1                     |
| OS_BASIC         | OFFICES_SHOPS | 2    | 0,40         | 0,40         | 1                     | 1                     |
| OS_BASIC         | OFFICES_SHOPS | 3    | 1            | 1            | 1                     | 1                     |
| OS_HP            | OFFICES_SHOPS | 2    | 0,60         | 0,60         | 1                     | 1                     |

where

- *technology_stack* - LBS name (Local Balancing Stack name)
- *aggregate* - the connected aggregate
- *year* -  year index
- *min_fraction* - minimum fraction in a given year
- *max_fraction* - maximum fraction in a given year
- *max_fraction_increase* - maximum fraction increase in the corresponding year
- *max_fraction_decrease* - maximum fraction decrease in the corresponding year

### Emission Fees

Yearly emission fees. Example:

| year_idx | ETS1    | ETS2   | ETS3  |
| -------- | ------- | ------ | ----- |
| 0        | 1088.57 | 335.29 | 24.14 |
| 1        | 1420.57 | 558.56 | 50.92 |
| 2        | 1930.95 | 571    | 33.12 |
| 3        | 1459.87 | 367.04 | 48    |
| 4        | 1124.23 | 624.35 | 23.42 |
...

The names *ETS1*, *ETS2*, *ETS3* are emission fee names.

### N Consumers

Number of consumers in a given aggregate. Example:

| year_idx | SINGLE_FAMILY |
| -------- | ------------- |
| 0        | 1000         |
| 1        | 1500         |
| 2        | 2000         |
| 3        | 2500         |
| 4        | 3000         |
...

### Generation Fraction

Relation between generations of units (generators or storages) in two groups, marked by two tags: *tag* and *subtag*. Using this, it is possible to define constraints for them. There are two possibilities: hourly and yearly constraints. For hourly constraints one has

$$ gen(tag, h ,y) \geq min\_fraction \, \, gen(subtag, h ,y), $$
$$ gen(tag, h ,y) \leq max\_fraction \, \, gen(subtag, h ,y), $$

where
- gen(tag, h ,y) - generation of units withing *tag* in hour *h* and year *y*
- gen(tag, h ,y) - generation of units withing *tag* in hour *h* and year *y*

Alternatively, one can defined yearly version of the constraints

$$ \sum_h gen(tag, h ,y) \geq min\_fraction \, \, \sum_h gen(subtag, h ,y), $$
$$ \sum_h gen(tag, h ,y) \leq max\_fraction \, \, \sum_h gen(subtag, h ,y), $$

where $\sum_h$ stands for sum of all hours in year.

An example excel sheet:

| name                        | tag         | subtag       | year | type   | energy_type | min_generation_fraction | max_generation_fraction |
| --------------------------- | ----------- | ------------ | ---- | ------ | ----------- | ----------------------- | ----------------------- |
| example_generation_fraction | example_tag | example_tag2 | 0    | yearly | HEAT        | 0                       | 0,9                     |
| example_generation_fraction | example_tag | example_tag2 | 2    | yearly | HEAT        | 0                       | 0,8                     |
...

where

- *name* - name of generation fraction group
- *tag* - name of tag
- *subtag* - name of subtag
- *year* - year
- *type* - generation fraction type. Two options possible: *yearly* and *hourly* (see the constraints above)
- *energy_type* - energy type
- *min_generation_fraction* - min coefficient in the corresponding relations between units from tag and subtag (see equations above)
- *max_generation_fraction* - max coefficient in the corresponding relations between units from tag and subtag (see equations above)


### ENS_Penalization

USing artificial generators to compensate lack of power in bus. Switching on that ENS generators, one pays extra costs. The costs are estimated automatically, taking into account the highest price from all available categories, like e.g. capex, opex, variable costs related with fuel consumption etc. The idea is to make the ENS cost so high to prevent using ENS unless they are absolutely necessary. 

In order to do so one need to specify an additional parameter, *ens_penalty_cost*. It is dimensionless multiplier changing the value of automatically estimated ENS cost. It can be define if configuration file defining a non-zero *ens_penalty_cost* A recommended value is 1.0 or a little bit greater.

Alternatively, one can use *ENS_Penalization* sheet to define ENS penalization per energy type. It is better if one wish to use different ENS penalization for different energy types.

An example configuration:

| energy_type | penalization |
| ----------- | ------------ |
| HEAT        | 1,5          |
| EE          | 1            |
...

The first column are energy types, the second the values of dimensionless penalization multiplier.

### Curtailment_Cost

Cost of wasting energy (dump energy). An additional mechanism preventing wasting energy on generators. 

Example:

| year_idx | POWER_PLANT_COAL | HEAT_PLANT_COAL |
| -------- | ---------------- | --------------- |
| 0        | 10               | 50              |
| 1        | 20               | 50              |
| 2        | 30               | 50              |
| 3        | 10               | 50              |
| 4        | 40               | 44,50           |

The first column stands for years. Starting from the second, one defines a curtailment price per unit of energy for a given generator type.

### Yearly Emission Reduction

An option to define emission reduction, i.e. a dimensionless coefficient (from 0 to 1) defining decreasing of the emission for a given generator technology type.

Example:

| year_idx | emission_type | BOILER_COAL | CHP_COAL |
| -------- | ------------- | ----------- | -------- |
| 1        | CO2           | 0,3         |          |
| 2        | CO2           | 0,3         |          |
| 3        | CO2           | 0,4         |          |
| 4        | CO2           | 0,4         |          |
| 1        | SO2           | 0,2         | 0,4      |
| 2        | SO2           | 0,2         | 0,4      |
| 3        | SO2           | 0,3         | 0,4      |
| 4        | SO2           | 0,3         | 0,4      |
...

where
- *year_idx* - year index
- *emission_type* - emission type
- *BOILER_COAL*, *CHP_COAL* - generator types and the corresponding yearly values of emission reduction

### Capacity Bounds

A relation between capacities for different generators. Two types of relations are possible EQ $=$ and LEQ $\leq$.

Example excel sheet

| name                 | left_technology_name | sense | right_technology_name | left_coeff |
| -------------------- | -------------------- | ----- | --------------------- | ---------- |
| capa_bounds_gens     | BOILER_COAL_SF_COAL  | EQ    | CHP_COAL_KSE          | 0,7        |
| capa_bounds_gen_stor | EE_STOR_SF_GAS       | LEQ   | PV_OS_HP              |            |
...

where
- *name* - name of the capacity bound (its label)
- *left_technology_name* - name of the generator on the left of the relation
- *right_technology_name* - name of the generator on the right of the relation
- *sense*: relation type, *EQ* ($=$) or *LEQ* ($\leq$)
- *left_coeff* - additional multiplier on the left

In particular, the for the table above on has the following relations
$$ 0.7 \, CAP(BOILER\_COAL\_SF\_COAL) = CAP(CHP\_COAL\_KSE), $$
$$ CAP(EE\_STOR\_SF\_GAS) \leq CAP(PV\_OS\_HP) $$

## CSV form

In a folder "scenarios" a subdirectory with the scenario name, containing csv files. Each of them has the form of the corresponding excel sheet discussed above:

- *Energy_Source_Evolution_Limits.csv*
- *Element_Energy_Evolution_Limits.csv*
- *Yearly_Demand.csv*
- *Cost_Parameters.csv*
- *Fuel_Prices.csv*
- *Fuel_Availability.csv*
- *Generation_Compensation.csv*
- *Relative_Emission_Limits.csv*
- *Constants.csv*
- *Fractions.csv*
- *Emission_Fees.csv*
- *N_Consumers.csv*
- *Generation_Fraction.csv*
- *ENS_Penalization.csv*
- *Curtailment_Cost.csv*
- *Yearly_Emission_Reduction.csv*
- *Capacity_Bounds.csv*
