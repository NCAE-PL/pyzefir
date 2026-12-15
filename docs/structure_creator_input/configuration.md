
# Configuration

Connection of LBS to external subsystems, like e.g. heating subsystem and connections with aggregates.

An excel file composed of the following sheets:
- *LBS TO AGGREGATE*
- *SUBSYSTEMS TO LBS*
- *LBS TO SUBSYSTEMS*

## LBS TO AGGREGATE
The first column stands for aggregate names, while the rest for LBS. The values in cells are base fractions, so numbers from 0 to 1. Leaving empty means that the aggregate will be never connected to the corresponding LBS. Zero value means no connection at the beginning (zero year, i.e. the first year of the model horizon), but a possible connection later if it is profitable.

Example configuration:

| aggregate_id      | HEAT_PUMP_LBS | BOILER_GAS_LBS | HEATING_SYSTEM_CONNECTION_LBS | HEAT_MEGA_PUMP_LBS |
| ----------------- | ------------- | -------------- | ----------------------------- | ------------------ |
| SINGLE_FAMILY_1   | 0             | 0.6            | 0.4                           | 0                  |
| SINGLE_FAMILY     | 0             | 0.3            | 0.7                           | 0                  |
| MULTI_FAMILY      |               | 0.2            | 0.8                           |                    |
...

## SUBSYSTEMS TO LBS
The first column are subsystems names, the rests are LBS.

Example:
| subsystem_id   | HEAT_PUMP_LBS | BOILER_GAS_LBS | HEATING_SYSTEM_CONNECTION_LBS | HEAT_MEGA_PUMP_LBS |
| -------------- | ------------- | -------------- | ----------------------------- | ------------------ |
| POWER_GRID     | 1             | 1              | 1                             | 1                  |
| HEATING_SYSTEM | 0             | 0              | 1                             | 0                  |

Zero means no connection, one - connection (LBS is available).

## LBS TO SUBSYSTEMS
Defining a connection from LBS to subsystems, i.e. the non-standard, opposite side.

The first column are LBS names, the rest are for subsystems. Zero and one as in the previous sheet.

Example:

| lbs                           | POWER_GRID | HEATING_SYSTEM |
| ----------------------------- | ---------- | -------------- |
| HEAT_PUMP_LBS                 | 1          | 0              |
| BOILER_GAS_LBS                | 1          | 0              |
| HEATING_SYSTEM_CONNECTION_LBS | 0          | 1              |
| HEAT_MEGA_PUMP_LBS            | 1          | 0              |

