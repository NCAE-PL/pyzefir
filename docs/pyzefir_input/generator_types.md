
# Generator types
Data specifying generator types - properties of generator and converter technologies, not just single units

## Excel form

The excel file "generator_types.xlsx" is composed of the following sheets:
 - **Generator Types**
 - **Efficiency**
 - **Emission Reduction**
 - **Generator Type - Energy Carrier**
 - **Generator Type - Energy Type**
 - **Power Utilization**
 - **Minimal Power Utilization**

  They are the following:

  ### Generator Types

 The structure is as in the following example:

 | name            | ramp_down | ramp_up | build_time | life_time | power_utilization | minimal_power_utilization | disable_dump_energy | tag1 | tag2 |
| --------------- | --------- | ------- | ---------- | --------- | ----------------- | ------------------------- | ------------------- | --------------- | --------------- |
| BOILER_GAS      | 0,87      | 0,9     | 0          | 20        |                   |                           |                     |                 |                 |
| BOILER_COAL     | 0,88      | 0,9     | 0          | 20        | 0,9               | 0,1                       |                     | YES             |                 |
| HEAT_PLANT_COAL |           | 0,9     | 0          | 20        | 0,89              |                           |                     |                 | YES             |
| HEAT_PLANT_GAS  |           | 0,9     | 0          | 20        | 0,88              |                           |                     |                 |                 |
| CHP_COAL        |           | 0,9     | 0          | 20        | 0,92              |                           | YES                 | YES             |                 |
| CHP_BIOMASS     | 0,9       |         | 0          | 20        | 0,7               |                           |                     |                 |                 |

...

The headers are
 - name - (str) technology name
 - ramp_down - (float) limitation of decreasing generation from the previous hour to the next
  - ramp_up - (float) limitation of increasing generation from the previous hour to the next
  - build_time - (int) built time of a given technology
  - life_time - (int) technology life time
  - disable_dump_energy (bool) - if true then preventing using dump energy, i.e. any energy lost on unit
  - power_utilization - (float) $\in [0,1]$ additional limit preventing the generation to be greater than power_utilization $\cdot$ capacity
  - minimal_power_utilization - (float) $\in [0,1]$ additional limit preventing the generation to be lower than power_utilization $\cdot$ capacity
  - tag1, tag2,... - additional tags to be used by external libraries (like *Plotter*). Meaningless from *Pyzefir* perspective.
  
  Warning: It is possible also to define power_utilization and minimal_power_utilization in a separate sheet (described below). If so, the corresponding name should not be present.


  ### Efficiency

The sheet is built out of three columns. For example

| generator_type  | energy_type | efficiency |
| --------------- | ----------- | ---------- |
| BOILER_GAS      | HEAT        | 0.85       |
| BOILER_COAL     | HEAT        | 0.83       |
| HEAT_PLANT_COAL | HEAT        | 0.85       |
| HEAT_PLANT_GAS  | HEAT        | 0.92       |
...

- generator_typ (str) - the name of generator type
- energy_type (str) - the corresponding energy type
- efficiency (float) - efficiency coefficient

  ### Generator Type - Energy Carrier
Here one can define the sort of fuel for dispatchable units or capacity factors for non-dispatchable units.

The structure is composed from three columns:
- generator_type (str)
- fuel_name (str) - name of the fuel if affected
- capacity_factor_name - name of the capacity factor (for non-dispatchable units like PV)

Example:

| generator_type  | fuel_name | capacity_factor_name |
| --------------- | --------- | -------------------- |
| BOILER_GAS      | GAS       |                      |
| BOILER_COAL     | COAL      |                      |
| HEAT_PLANT_COAL | COAL      |                      |
| HEAT_PLANT_GAS  | GAS       |                      |
| CHP_COAL        | COAL      |                      |
| CHP_BIOMASS     | BIOMASS   |                      |
| SMALL_PV        |           | SUN                  |
| PV_FARM         |           | SUN                  |
...

 ### Generator Type - Energy Type

 The structure composed from two columns: **generator_type** and the the corresponding energy type **energy_type**. Example configuration:

| generator_type  | energy_type |
| --------------- | ----------- |
| BOILER_GAS      | HEAT        |
| BOILER_COAL     | HEAT        |
| HEAT_PLANT_COAL | HEAT        |
| HEAT_PLANT_GAS  | HEAT        |
| CHP_COAL        | HEAT        |
| CHP_COAL        | EE          |
...

### Power Utilization 
Optional sheet of power hourly power utilization. The first column **hour_idx** specifies the hour index (timestamp) while tre rest are for values of power utilization for the corresponding technology. Example configuration

| hour_idx | BOILER_GAS | PV_FARM | HEAT_PUMP |
| -------- | ---------- | ------- | --------- |
| 0        | 0,85       | 0,9     | 0,9       |
| 1        | 0,85       | 0,9     | 0,9       |
| 2        | 0,85       | 0,9     | 0,8       |
| 3        | 0,85       | 0,9     | 0,9       |
| 4        | 0,85       | 0,9     | 0,9       |
| 5        | 0,85       | 0,9     | 0,7       |
| 6        | 0,85       | 0,9     | 0,9       |
| 7        | 0,80       | 0,9     | 0,9       |
| 8        | 0,85       | 0,9     | 0,9       |
...

Warning: power utilization should not be defined earlier in **Generator Types**. 

### Minimal Power Utilization 
Optional sheet of power hourly power utilization. The first column **hour_idx** specifies the hour index (timestamp) while tre rest are for values of minimal power utilization for the corresponding technology. Example configuration


| hour_idx | BOILER_GAS | PV_FARM | HEAT_PUMP |
| -------- | ---------- | ------- | --------- |
| 0        | 0,2        | 0,25     | 0,22       |
| 1        | 0,2        | 0,2     | 0,2       |
| 2        | 0,2        | 0,13     | 0,2       |
| 3        | 0,2        | 0,2     | 0,2       |
| 4        | 0,2        | 0,2     | 0,2       |
| 5        | 0,2        | 0,2     | 0,2       |
| 6        | 0,3        | 0,2     | 0,2       |
| 7        | 0,2        | 0,2     | 0,2       |
...

Warning: power utilization should not be defined earlier in **Generator Types**. 

## Csv form

The folder "generator_types" with .csv files of the form of the corresponding excel sheets discussed above. That is, the input consists the following files:
 - **Generator_Types.csv**
 - **Efficiency.csv**
 - **Emission_Reduction.csv**
 - **Generator_Type_Energy_Carrier.csv**
 - **Generator_Type_Energy_Type.csv**
 - **Power_Utilization.csv**
 - **Minimal_Power_Utilization.csv**

