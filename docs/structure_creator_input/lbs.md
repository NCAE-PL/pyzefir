
# LBS

The structure of Local Balancing Stacks. One or more excel files, each defining a balancing stack.

The idea behind creating that files is defining multiple LBS's with the same technologies, connected to different aggregates. For instance, in a single file one can define homes of different thermomodernization class, so different energy profiles, yearly demand etc. With the same technology staff, it is easier to create the model.

In general, the structure creator LBS file takes a form of excel file with the following sheets
- *TECHNOLOGIES*
- *TAGS*
- *CAPACITY_BOUNDS*
- *LINES*
- *BUSES*
- *TECHNOLOGY TO BUS*
- *BASE CAP*
- *MIN CAP*
- *MAX CAP*

## Technologies
Specify the technologies to be used. Example sheet

| technology_id | technology_type    | technology_class | emission_fee_id | binding_id   |
| ------------- | ------------------ | ---------------- | --------------- | ------------ |
| PC            | HEAT_PUMP          | GENERATOR        |                 | heat_binding |
| kse           | GRID_CONNECTION    | GENERATOR        |                 |              |
| heat_stor     | HEAT_STORAGE_SMALL | STORAGE          |                 |              |
| ee_stor       | EE_BATERY          | STORAGE          |                 |              |
| pv            | PV                 | GENERATOR        |                 | heat_binding |
| klima         | AIR_CONDITION      | GENERATOR        |                 |              |

where
- technology_id - technology name. In general can be different than the unit name (generator or storage) to distinguish between different units
- technology_type - generator or storage type
- technology_class - specify if a unit is generator or storage
- emission_fee_id - emission fee
- binding_id - units marked by this ID will have equal capacity

## TAGS

Specify unit tags

Example:

| technology_id | oze | stor_tag_exstra_heat |
| ------------- | --- | -------------------- |
| PC            |     |                      |
| kse           |     |                      |
| heat_stor     |     | YES                  |
| ee_stor       |     | YES                  |
| pv            | YES |                      |
| klima         |     |                      |
...

## CAPACITY_BOUNDS
Optional sheet.
Data for capacity bound function (see the corresponding description in PyZefir input)

Example:
| left_tech_id | right_tech_id | sense | left_coeff | aggr              |
| ------------ | ------------- | ----- | ---------- | ----------------- |
| klima        | pv            | LEQ   | 0,9        | MULTI_FAMILY_HAHA |

## LINES
Optional sheet. Internal lines inside LBS. Example configuration:

| bus_from_id | bus_to_id | energy_type | local_transmission_loss | local_transmission_fee |
| ----------- | --------- | ----------- | ----------------------- | ---------------------- |
| pv_ee       | out_ee    | EE_INNER    | 0,14                    | G11                    |

## BUSES
Balancing stack buses. At least one bus for each energy type of the demand.

Example:

| bus_id  | energy_type | bus_type |
| ------- | ----------- | -------- |
| out_ee  | EE_INNER    | OUTPUT   |
| pv_ee   | EE_INNER    | INNER    |
| kse_ee  | EE_OUTER    | INPUT    |
| pc_bus  | HEAT_INNER  | OUTPUT   |
| COLD_IN | COLD_INNER  | OUTPUT   |

where
- *bus_id* - the name of the bus
- *energy_type* - the corresponding energy type
- *bus_type* - three options: 1. *OUTPUT* - bus associated with aggregated consumer (demand), 2. *INPUT* - bus for external line, like connection to central heating/electric power system, 3. *INNER* - inner auxiliary bus/buses for more complex LBS. They allow using internal lines, additional structure, etc.

## TECHNOLOGY TO BUS
Technology - bus association.

| technology_id | out_ee | pv_ee | kse_ee | pc_bus | COLD_IN |
| ------------- | ------ | ----- | ------ | ------ | ------- |
| PC            | 1      | 0     | 0      | 1      | 0       |
| kse           | 1      | 0     | 1      | 0      | 0       |
| heat_stor     | 0      | 0     | 0      | 1      | 0       |
| ee_stor       | 1      | 0     | 0      | 0      | 0       |
| pv            | 0      | 1     | 0      | 0      | 0       |
| klima         | 0      | 0     | 0      | 0      | 1       |

where
- 0 - no connection
- 1 - technology connected to the bus

## BASE CAP
Base capacity at the beginning.

Example:

| technology_id | SINGLE_FAMILY_1 | SINGLE_FAMILY |
| ------------- | --------------- | ------------- |
| PC            | 0,007           | 0,011         |
| kse           | 0,03            | 0,03          |
| heat_stor     | 0,018           | 0             |
| ee_stor       | 0               | 0,016         |
| pv            | 0,01            | 0,015         |
| klima         | 0,005           | 0,008         |

## MIN CAP
Minimum capacity for optimization

Example

| technology_id | SINGLE_FAMILY_1 | SINGLE_FAMILY |
| ------------- | --------------- | ------------- |
| PC            | 0               | 0             |
| kse           | 0               | 0             |
| heat_stor     | 0               | 0             |
| ee_stor       | 0               | 0             |
| pv            | 0               | 0             |
| klima         | 0               | 0             |

## MAX CAP

Upper bound for capacity for LBS technologies

Example

| technology_id | SINGLE_FAMILY_1 | SINGLE_FAMILY |
| ------------- | --------------- | ------------- |
| PC            | 0,011           | 0,017         |
| kse           | 0,03            | 0,03          |
| heat_stor     | 0,018           | 0,02          |
| ee_stor       | 0,015           | 0,016         |
| pv            | 0,015           | 0,015         |
| klima         | 0,01            | 0,01          |







