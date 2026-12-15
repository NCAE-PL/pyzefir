
# Structure

A basic information about network elements, like generators, storages, lines etc.

## Excel form

A file "structure.xlsx" composed of the following sheets:
- *Energy Types*
- *Emission Types*
- *Emission Fees - Emission Types* 
- *Generator - Emission Fees*
- *Aggregates*
- *TechnologyStack_Buses_out*
- *Buses*
- *Lines*
- *Generators*
- *Generator Binding* 
- *Disjunctive Generation* (optional)
- *Disjunctive Capacity* (optional)
- *Storages* (optional)
- *DSR* 
- *Technology - Bus*
- *TechnologyStack - Buses*
- *TechnologyStack - Aggregate*
- *Transmission Fees* 
- *Power Reserve* 

### Energy Types
Defining energy types in the system. Example:

| name |
| ---- |
| HEAT |
| EE   |

A single column with the list of energy types

### Emission Types

Emission types, the following structure

| name | base_total_emission |
| ---- | ------------------- |
| CO2  | 1000                |
| SO2  |                     |
...

where
- *name* - emission name
- *base_total_emission* - base total emission

### Emission Fees - Emission Types

| emission_type | emission_fee |
| ------------- | ------------ |
| CO2           | ETS1         |
| CO2           | ETS2         |
| SO2           | ETS3         |
...

Matching emission fee to emission type

### Generator - Emission Fees

| generator            | emission_fee |
| -------------------- | ------------ |
| POWER_PLANT_COAL_KSE | ETS1         |
| BOILER_GAS_SF_GAS    | ETS3         |
| BOILER_GAS_SF_GAS    | ETS2         |
| CHP_COAL_KSE         | ETS1         |
...

### Aggregates
Defining aggregates (containing demand), a table of the following example form

| name          | demand_type   | n_consumers_base | average_area |
| ------------- | ------------- | ---------------- | ------------ |
| OFFICES_SHOPS | OFFICES_SHOPS | 20000            | 50           |
| SINGLE_FAMILY | SINGLE_FAMILY | 50000            |              |
| MULTI_FAMILY  | MULTI_FAMILY  | 30000            | 100          |
...

where
- *name* - aggregate name
- *demand_type* - name of the normalized demand profile
- *n_consumers_base* - number of consumers at the beginning (first year)
- *average_year* - not used in Pyzefir, some note

### TechnologyStack_Buses_out
The (output) LBS buses. The Local Balancing Stack can have several busses, including inner busses, so one have to specify the output buses for connection

| name     | EE          | HEAT       |
| -------- | ----------- | ---------- |
| MF_BASIC | MF_BASIC_EE | MF_BASIC_H |
| MF_GAS   | MF_GAS_EE   | MF_GAS_H   |
| MF_HP    | MF_HP_EE    | MF_HP_H    |
| SF_COAL  | SF_COAL_EE  | SF_COAL_H  |
| SF_GAS   | SF_GAS_EE   | SF_GAS_H   |
| SF_HP    | SF_HP_EE    | SF_HP_H    |
| OS_BASIC | OS_BASIC_EE | OS_BASIC_H |
...

where
- *name* - LBS name
- *EE*, *HEAT* energy types

### Buses

Defining the buses - base network object, where elements like generators or storages are connected and balancing equations should be satisfied.

Example configuration:

| name        | energy_type | dsr_type |
| ----------- | ----------- | -------- |
| KSE         | EE          |          |
| DH          | HEAT        |          |
| MF_BASIC_EE | EE          | dsr_1    |
| MF_BASIC_H  | HEAT        |          |
| MF_GAS_EE   | EE          |          |
| MF_GAS_H    | HEAT        |          |
...

where

- *name* - bus name
- *energy_type* - bus energy type
- *dsr_type* - dsr name (if present)

### Lines

Definition of lines. Lines are single-sided, so bus *from* and *to* should be specified. Each line matches two buses of the same energy type. If energy types are different, use converter as a connection.

Example line parametrization:

| bus_from | bus_to      | transmission_loss | max_capacity | transmission_fee |
| -------- | ----------- | ----------------- | ------------ | ---------------- |
| KSE      | MF_BASIC_EE | 0,03              | 1,00E+06     | G11              |
| KSE      | MF_GAS_EE   | 0,03              | 1,00E+06     | G11              |
| KSE      | MF_HP_EE    | 0,03              | 1,00E+06     | G11              |
| KSE      | SF_COAL_EE  | 0,03              | 1,00E+06     | G11              |
| KSE      | SF_GAS_EE   | 0,03              | 1,00E+06     |                  |
...

- *bus_from* - starting bus
- *bus_to* - end bus
- *transmission_loss* - relative transmission loss $\in [0,1]$. 
- *max_capacity* - maximum capacity available; limit for line energy transmission
- *transmission_fee* - the name of the transmission fee (if present) Transmission fees are defined in a separate sheet, described below

### Generators

Generators with the corresponding generator type and other parameters. Example configuration:

| name                 | generator_type   | min_device_nom_power | max_device_nom_power | tag | tag2 |
| -------------------- | ---------------- | -------------------- | -------------------- | ----------- | ------------ |
| POWER_PLANT_COAL_KSE | POWER_PLANT_COAL |                      |                      |             |              |
| PV_FARM_KSE          | PV_FARM          |                      |                      |             |              |
| CHP_COAL_KSE         | CHP_COAL         |                      |                      |             |              |
| CHP_BIOMASS_KSE      | CHP_BIOMASS      |                      |                      |             |              |
| HEAT_PLANT_COAL_DH   | HEAT_PLANT_COAL  |                      |                      | YES         |              |
| HEAT_PLANT_GAS_DH    | HEAT_PLANT_GAS   |                      |                      | YES         | YES          |
| PV_MF_BASIC          | SMALL_PV         | 2                    | 20                    |             |              |
...

- *name* - generator name
- *generator_type* - generator technology type
- *min_device_nom_power* - for local generators in LBS it represents the lower bound for a generator capacity 
- *max_device_nom_power* - for local generators in LBS it represents the upper bound for a generator capacity
- *tag*, *tag2*... - (optional) additional tags. One can mark if a unit corresponds to a given tag by putting "YES"

### Generator Binding

The sheet allows defining group of units with equal generation. They are marked by specifying tags they belong to; in the *Generator Binding* sheet one defines units belonging to the corresponding generator binding tag. 

Example configuration connecting two units:

| generator   | binding_name      |
| ----------- | ----------------- |
| PV_MF_BASIC | pv_static_binding |
| PV_MF_GAS   | pv_static_binding |
...

- *generator* - generator name
- *binding_name* - binding tag name

### Disjunctive Generations
Specifies units that cannot generate simultaneously in a given hour. The mechanism requires defining tag for disjunctive generation and grouping units in this tag into two categories: *left* and *right*. Total generation of units *left* is non-zero if and only if there is no generation from *right* units and vice verse.

Example configuration

| generator         | tag | label | method |
| ----------------- | --- | ----- | ------ |
| HEAT_PUMP_OS_HP   | bin | left  | even   |
| HEAT_PLANT_GAS_DH | bin | right | even   |
...

where
- *generator* - generator name
- *tag* - disjunctive generation tag describing the corresponding *left* and *right* units
- *label* - (str) subgroup label: *left* or *right*
- *method* - binary switch method use to impose disjunctive generation. The available method names are the same as for storages in Storage Types. Putting *none* or leaving empty disable the function

### Disjunctive Capacity

An analogue of disjunctive generation but for capacities. Yearly constraints: in a given year it is impossible to get non-zero capacity of *left* and *right* units. It the former is non-zero, the later is zero and vice verse.

Example sheet

| generator | tag     | label | method |
| --------- | ------- | ----- | ------ |
| PV_SF_HP  | bin_cap | left  | milp   |
| PV_OS_HP  | bin_cap | right | milp   |
...

where
- *generator* - generator name
- *tag* - disjunctive capacity tag describing the corresponding *left* and *right* units
- *label* - (str) subgroup label: *left* or *right*
- *method* - binary switch method use to impose disjunctive capacity. WARNING: only *milp* method is available (using binary variables). Putting *none* or leaving empty disable the function

### Storages

Storages in the network. The configuration similar to that of generators. Example:

| name             | storage_type       | min_device_nom_power | max_device_nom_power | tag | tag3 |
| ---------------- | ------------------ | -------------------- | -------------------- | ----------- | ------------ |
| H_STOR_DH        | BIG_HEAT_STORAGE   |                      |                      |             |              |
| EE_STOR_MF_BASIC | BATTERY_EE         | 10                   | 40                   |             |              |
| EE_STOR_MF_GAS   | BATTERY_EE         | 10                   | 40                   |             |              |
| EE_STOR_MF_HP    | BATTERY_EE         | 3                    | 3                    |             |              |
| H_STOR_MF_HP     | SMALL_HEAT_STORAGE | 20                   | 45                   | YES         |              |
| EE_STOR_SF_GAS   | BATTERY_EE         | 10                   | 40                   |             |              |
| EE_STOR_SF_HP    | BATTERY_EE         | 20                   | 45                   |             |              |
| H_STOR_SF_HP     | SMALL_HEAT_STORAGE | 10                   | 40                   |             | YES          |
| EE_STOR_OS_BASIC | BATTERY_EE         | 30                   | 30                   |             | YES          |

- *name* - storage name
- *storage_type* - storage technology type
- *min_device_nom_power* - for LBS storages minimal capacity of a single unit
- *max_device_nom_power* - for LBS storages maximal capacity of a single unit
- *tag*, *tag3*,... - (optional) - names of additional tags

### DSR
The DSR is an option of effective change demand by using artificial generators. The idea is that consumers agree for changing their profile, however, it is related with additional cost. In the code, the DSR is also called *load shifting*.

The mechanism requires several basic elements. One define the so-called *compensation_region* - hourly interval for load shifting mechanism. Next, there are two variables $shift_-$ and $shift_+$. The first is related with decreasing the demand, the second with increasing. Let *compensation_period* stands for a time interval (in hours). They compensate with some additional compensation parameter

$$ \sum_{h \in comp} shift_+(bus, h, y) = \text{compensation\_factor} \sum_{h \in comp} shift_- $$

$$ \sum_{h \in comp} shift_-(bus, h, y) \leq \text{relative\_shift\_limit} \sum_{h \in comp} load(bus, h, y) $$

$$ \sum_{h \in comp} shift_-(bus, h, y) \leq \text{absolute\_shift\_limit} $$

where $comp$ - *compensation_period*, $h$ - hour index and where *load* stands for bus load. 

Additionally, we have the following (optional) hourly constraints:

$$ shift_+(bus, h, y) \leq \text{hourly\_relative\_shift\_plus} \cdot load(bus, h, y) $$

$$ shift_-(bus, h, y) \leq \text{hourly\_relative\_shift\_minus} \cdot load(bus, h, y) $$

They are active if the parameters *hourly_relative_shift_plus*/*hourly_relative_shift_minus* are given.


The example sheet with load shifting data are of the following form:

| name  | compensation_factor | balancing_period_len | penalization_minus | penalization_plus | relative_shift_limit | abs_shift_limit | hourly_relative_shift_plus_limit | hourly_relative_shift_minus_limit |
| ----- | ------------------- | -------------------- | ------------------ | ----------------- | -------------------- | --------------- | -------------------------------- | --------------------------------- |
| dsr_1 | 0,1                 | 24                    | 0,5                | 2                 | 0,5                  | 0,5             | 0,8                              | 0,4                               |
...

where
- *name* (str) - DSR name. One can define one or more DSR (or no DSR at all)
- *compensation factor* (float $\in [0,1]$) - a coefficient which defiles the relation between increased and decreased demand; see the constraints above
- *balancing_period_len* - length of the balancing period (in hours), specifies the *compensation_period*
- *penalization_minus* - penalization cost: unit cost of lowering demand 
- *penalization_plus* - increasing demand cost
- *relative_shift_limit* - relative limit for decreasing demand (see equations above)
- *hourly_relative_shift_plus_limit* - hourly limitation for increasing demand (see equations above)
- *hourly_relative_shift_minus_limit* - hourly limitation for decreasing demand (see equations above)

### Technology - Bus

Assign technologies to corresponding buses; excel sheet of the following form

| technology           | type      | bus     |
| -------------------- | --------- | ---     |
| POWER_PLANT_COAL_KSE | GENERATOR | KSE     |
| PV_FARM_KSE          | GENERATOR | KSE     |
| CHP_COAL_KSE         | GENERATOR | DH      |
| CHP_COAL_KSE         | GENERATOR | KSE     |
| CHP_BIOMASS_KSE      | GENERATOR | DH      |
| H_STOR_OS_HP         | STORAGE.  | OS_HP_H |
...

- *technology* (str) - name of the technology (generator or storage)
- *type* (str) - specify if it is a generator or storage
- *bus* - unit bus

### TechnologyStack - Buses
Buses of Local Balancing Stacks. Example configuration:

| technology_stack | bus         |
| ---------------- | ----------- |
| MF_BASIC         | MF_BASIC_EE |
| MF_BASIC         | MF_BASIC_H  |
| MF_GAS           | MF_GAS_EE   |
| MF_GAS           | MF_GAS_H    |
| MF_HP            | MF_HP_EE    |
| MF_HP            | MF_HP_H     |
| SF_COAL          | SF_COAL_EE  |
...

- *technology_stack* - name of the LBS
- *bus* - the corresponding bus

### TechnologyStack - Aggregate

LBS to aggregate connection. An example configuration:

| technology_stack | aggregate     |
| ---------------- | ------------- |
| MF_BASIC         | MULTI_FAMILY  |
| MF_GAS           | MULTI_FAMILY  |
| MF_HP            | MULTI_FAMILY  |
| SF_COAL          | SINGLE_FAMILY |
| SF_GAS           | SINGLE_FAMILY |
| SF_HP            | SINGLE_FAMILY |
| OS_BASIC         | OFFICES_SHOPS |
| OS_HP            | OFFICES_SHOPS |
...

- *technology_stack* - LBS name
- *aggregate* - aggregate name

One or more LBS's can be connected to a single aggregate.

### Transmissions Fees

Transmissions fees for lines. Example:

| hour_idx | G11 | G12 |
| -------- | --- | --- |
| 0        | 800 | 600 |
| 1        | 800 | 600 |
| 2        | 800 | 600 |
| 3        | 800 | 600 |
| 4        | 800 | 600 |
| 5        | 800 | 600 |
| 6        | 800 | 600 |
...

where
- *hour_idx* - hour index
- *G11*, *G12*,... - names of the corresponding transmission fees. The values are the corresponding prices (per unit of transmission)

### Power Reserve

Defining a reserve in generation. For a given tag it means that certain power should be always available. The structure is the following:

| tag_name     | energy_type | power_reserve_value |
| ------------ | ----------- | ------------------- |
| example_tag  | HEAT        | 5                   |
| example_tag2 | HEAT        | 7                   |
...

- *tag_name* - name of the tag. It contains names of one or more generators
- *energy_type* - the corresponding energy type
- *power_reserve_value* - power reserve value

## Csv form

A folder "structure" containing the following files 

- *Energy_Types.csv*
- *Emission_Types.csv*
- *Emission Fees_Emission_Types.csv* 
- *Generator_Emission_Fees.csv*
- *Aggregates.csv*
- *TechnologyStack_Buses_out.csv*
- *Buses.csv*
- *Lines.csv*
- *Generators.csv*
- *Generator_Binding.csv* 
- *Disjunctive_Generation.csv* (optional)
- *Disjunctive_Capacity.csv* (optional)
- *Storages.csv* (optional)
- *DSR.csv* 
- *Technology_Bus.csv*
- *TechnologyStack_Buses.csv*
- *TechnologyStack_Aggregate.csv*
- *Transmission_Fees.csv* 
- *Power_Reserve.csv*

Each of those file is of the same form as the corresponding excel sheet described above.
















