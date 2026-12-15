
# Storage types

Information about storage technologies. 

## Excel form

Excel file "storage_types.xlsx" composed of two sheets: obligatory **Parameters** and optional **Storage Calculation Settings**.

### Parameters
An example configuration is of the form

| storage_type       | load_efficiency | gen_efficiency | cycle_length | power_to_capacity | energy_type | energy_loss | build_time | life_time | power_utilization | tag,... |
| ------------------ | --------------- | -------------- | ------------ | ----------------- | ----------- | ----------- | ---------- | --------- | ----------------- | --------------- |
| SMALL_HEAT_STORAGE | 1               | 1              | 24           | 5                 | HEAT        | 0           | 0          | 20        | 1                 |                 |
| BIG_HEAT_STORAGE   | 1               | 1              | 2190         | 10                | HEAT        | 0,01        | 0          | 20        | 0,9               | YES             |
| BATTERY_EE         | 0               | 1              | 48           | 5                 | EE          | 0,02        | 0          | 20        |                   |                 |
...

The columns meaning:
- storage_type - (str) type of the storage
- load_efficiency - (float) efficiency coefficient related with loading
- gen_efficiency - (float) efficiency of discharging
- cycle_length - (int) length of a cycle. Reaching *cycle_length* the storage go back to its initial state
- power_to_capacity (float) - the ration storage power / storage capacity. The greater the coefficient, the more power available in a given hour
- energy_loss - (float) relative energy loss related with storing process
- build_time - (int) build time of the storage
- life_time - (int) lifetime in years of the corresponding storage
- power_utilization (float) - additional decrease of usable power for generation
- tag,... - tag or tags to be used in external libraries. The field meaningless fo Pyzefir. 

### Storage Calculation Settings
(optional)

The storage constraints in the corresponding optimization problem are linear. However, many times the resulting behavior is not good, leading to simultaneous charging and discharging. To eliminate this one could consider additional constraints enforcing that in a given hour only charging or discharging is allowed. 

In a linear optimization problem this can be achieved involving additional binary variables or linearizing the non-linear constraints. 

An example sheet has the form

| storage_type     | generation_load_method |
| ---------------- | ---------------------- |
| BIG_HEAT_STORAGE | milp                   |
| BATTERY_EE       | clifford               |
...

Here **generation_load_method** stand for the method enforcing the binary switch for the storage type **storage_type**. 

The following options are available:
- *none* or empty cell - do nothing
- *milp* - use binary variables (MILP problem)
- *simple_linearization* - linearization in small parameter using special form of real Fourier transform
- *even*, *odd* - Fourier correlation filtering methods 
- *clifford*, *clifford2* - methods based on Clifford algebras

Fourier based and Clifford based methods have they own sections [fourier] and [clifford] in the configuration file

## Csv form

A folder "Storage_Types" with two files: *Parameters.csv* and *Storage Calculation Settings.csv*. The later is optional. The structure of csv files is the same as the structure of the corresponding excel sheets described above.
