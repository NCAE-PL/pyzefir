
# Aggregate consumers
Main parameters of aggregate consumers including 
number of buildings and demand profile name. Excel file "aggregates.xlsx"
with single sheet "AGGREGATES_PARAMETERS" of the following form

| aggregate_id      | n_buildings | demand_profile_type |
| ----------------- | ----------- | ------------------- |
| SINGLE_FAMILY_1   | 100         | SINGLE_FAMILY       |
| SINGLE_FAMILY     | 200         | SINGLE_FAMILY       |
| MULTI_FAMILY      | 300         | MULTI_FAMILY        |
...

where
- *aggregate_id* - aggregate name
- *n_buildings* - number of buildings. WARNING: *n_buildings* should be the same as the zero year value of *n_consumers* from the scenario file
- *demand_profile_type* - name of the demand profile type