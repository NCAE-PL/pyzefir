# Emissions

Emissions in the system. A single excel file "emissions.xlsx" with two sheets
- *EMISSION TYPE*
- *EMISSION FEES*

## EMISSION TYPE
Defining the base emission (if present)

| emission_type_id | base_emission |
| ---------------- | ------------- |
| CO2              |               |
| CO               |               |
| SOx              |               |
| NOx              |               |
| PM10             |               |
| PM2.5            |               |
| Benzo(a)piren    |               |


## EMISSION FEES
Emission fees for emission types.
The structure as follows

| emission_fee_id | emission_type_id |
| --------------- | ---------------- |
| ETS1            | CO2              |
| ETS2            | CO2              |
| ENV             | PM10             |
...

where
- emission_fee_id - emission fee
- emission_type_id - emission type