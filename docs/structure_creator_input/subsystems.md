
# Subsystems

Central technologies connected to Local Balancing Stacks.
Excel file *subsystems.xlsx* composed of the following sheets
- *GLOBAL TECHNOLOGIES*
- *TAGS*
- *SUBSYSTEMS*
- *TECHNOLOGY TO SUBSYSTEM*
- *SYSTEM TRANSMISSION FEES*

## GLOBAL TECHNOLOGIES
Central technologies in the system. Example configuration:

| global_tech_id     | technology_type       | technology_class | base_capacity | emission_fee_id | binding_id     |
| ------------------ | --------------------- | ---------------- | ------------- | --------------- | -------------- |
| POWER_GRID_EXT_GEN | KSE_VIRTUAL_GENERATOR | GENERATOR        | 1300          | ETS1            |                |
| WIND_FARM          | WIND_TURBINE          | GENERATOR        | 0             |                 | global_binding |
| SIEKIERKI          | CHP_COAL              | GENERATOR        | 2000          | ETS1            | global_binding |
| BIG_HEAT_PUMP_HS   | BIG_HEAT_PUMP         | GENERATOR        | 0             |                 |                |

where
- global_tech_id - unit name
- technology_type - technology type
- technology_class - *GENERATOR* or *STORAGE*
- base_capacity - base capacity 
- emission_fee_id - emission fee
- binding_id - capacity binding id (if present)

## TAGS
Tags for central technologies (if present)

Example

| global_tech_id     | power |
| ------------------ | ----- |
| POWER_GRID_EXT_GEN |       |
| WIND_FARM          | YES   |
| SIEKIERKI          | YES   |
| BIG_HEAT_PUMP_HS   |       |

## SUBSYSTEMS
Name, energy type of subsystems plus transmission loss for lines matching them with LBS

Example

| subsystem_id   | energy_type | transmission_loss |
| -------------- | ----------- | ----------------- |
| POWER_GRID     | EE_OUTER    | 0.04              |
| HEATING_SYSTEM | HEAT_OUTER  | 0.13              |

## TECHNOLOGY TO SUBSYSTEM

Assign technology to subsystem. Marked by 0 or 1, like in the following example:

| global_tech_id     | POWER_GRID | HEATING_SYSTEM |
| ------------------ | ---------- | -------------- |
| POWER_GRID_EXT_GEN | 1          | 0              |
| WIND_FARM          | 1          | 0              |
| SIEKIERKI          | 1          | 1              |
| BIG_HEAT_PUMP_HS   | 1          | 1              |
...

More that one association possible.

## SYSTEM TRANSMISSION FEES

Names of transmission fees for lines from the corresponding subsystems

| aggregate_id      | POWER_GRID | HEATING_SYSTEM      |
| ----------------- | ---------- | ------------------- |
| SINGLE_FAMILY_1   | G11        | HS_DISTRIBUTION_FEE |
| SINGLE_FAMILY     | G11        | HS_DISTRIBUTION_FEE |
| MULTI_FAMILY      | G12        | HS_DISTRIBUTION_FEE |
...

where:
- *POWER_GRID*, *HEATING_SYSTEM* - subsystem names
- *aggregate_id* - the corresponding aggregate

## yearly emission reduction
An excel file "yearly_emission_reduction.xlsx" with one sheet *YEARLY EMISSION REDUCTION*. Example form

| year_idx | emission_type | BOILER_GAS | GRID_CONNECTION |
| -------- | ------------- | ---------- | --------------- |
| 1        | CO2           | 0,3        | 0,5             |

where
- year_idx - year index
- emission_type - emission type
- *BOILER_GAS*, *GRID_CONNECTION* - the corresponding technologies




