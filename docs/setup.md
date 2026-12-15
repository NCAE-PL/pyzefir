
# Setup

## Installation

### Create and source virtual Environment
    python -m venv .venv
    source .venv/bin/active

Current version requires python 3.11

### Install all requirements and dependencies
    pip install .
    pip install .[dev]

#### using Gurobi solver
    pip install .[dev,gurobi]

#### macOS:
    pip install ."[dev,gurobi]"

i.e. replace .[...] by ."[...]"

### Init pre-commit hook
    pre-commit install

## Preparing inut files

PyZefir input requires *.ini configuration file (described in details in a separate session), parameter csv files and zefir input files. The latter can be both in the xlsx or csv form. Using excel files, PyZefir will generate and store the corresponding csv files using location specified in the configuration file.

Below we describe pure PyZefir and structure creator input

## PyZefir input

### File structure

XLSX input

    └── /pyzefir resources/
        ├── /scenarios/
        │   ├── scenario_1.xlsx
        │   ├── scenario_2.xlsx
        │   └── ...
        ├── capacity_factors.xlsx
        ├── conversion_rate.xlsx
        ├── demand_chunks.xlsx
        ├── fuels.xlsx
        ├── generator_types.xlsx
        ├── initial_state.xlsx
        ├── storage_types.xlsx
        └── structure.xlsx

CSV input

    └── /pyzefir resources/
        ├── /capacity_factors/
        │   └── Profiles.csv
        ├── /conversion_rate/
        │   ├── HEAT_PUMP.csv
        │   ├── BOILER_COAL.csv
        │   └── ...
        ├── /demand_chunks/
        │   ├── Demand_Chunks.csv
        │   ├── chunk_period_1.csv
        │   ├── chunk_period_2.csv
        │   └── ...
        ├── /demand_types/
        │   ├── family.csv
        │   ├── multifamily.csv
        │   └── ...
        ├── /fuels/
        │   ├── Emission_Per_Unit.csv
        │   └── Energy_Per_Unit.csv
        ├── /generator_types/
        │   ├── Efficiency.csv
        │   ├── Emission_Reduction.csv
        │   ├── Generator_Type_Energy_Carrier.csv
        │   ├── Generator_Type_Energy_Type.csv
        │   ├── Generator_Types.csv
        │   └── Power_Utilization.csv
        ├── /initial_state/
        │   ├── Technology.csv
        │   └── TechnologyStack.csv
        ├── /storage_types/
        │   └── Parameters.csv
        ├── /structure/
        │   ├── Aggregates.csv
        │   ├── Buses.csv
        │   ├── DSR.csv
        │   ├── Emission_Fees_Emission_Types.csv
        │   ├── Emission_Types.csv
        │   ├── Energy_Types.csv
        │   ├── Generator_Binding.csv
        │   ├── Generator_Emission_Fees.csv
        │   ├── Generators.csv
        │   ├── Lines.csv
        │   ├── Power_Reserve.csv
        │   ├── Storages.csv
        │   ├── Technology_Bus.csv
        │   ├── TechnologyStack_Aggregate.csv
        │   ├── TechnologyStack_Buses_out.csv
        │   ├── TechnologyStack_Buses.csv
        │   └── Transmission_Fees.csv
        └── /scenario/
            ├── /scenario_name/
            │   ├── Constants.csv
            │   ├── Cost_Parameters.csv
            │   ├── Curtailment_Cost.csv
            │   ├── Element_Energy_Evolution_Limits.csv
            │   ├── Emission_Fees.csv
            │   ├── Energy_Source_Evolution_Limits.csv
            │   ├── Fractions.csv
            │   ├── Fuel_Availability.csv
            │   ├── Fuel_Prices.csv
            │   ├── Generation_Fraction.csv
            │   ├── N_Consumers.csv
            │   ├── Relative_Emission_Limits.csv
            │   └── Yearly_Demand.csv
            └── /another_scenario_name/
                └── ....

The corresponding files are described in details in sections
"Pyzefir input" and "Structure creator input"

### Run

To run optimization use

    pyzefir -c config_file.ini

where *config_file.ini* stands for the configuration file with the corresponding path.

Another CLI options:

    pyzefir -c config_file.ini --hash-commit-dump

    pyzefir -c config_file.ini --config-snapshot

    pyzefir -c config_file.ini --validate

    pyzefir -c pyzefir/config_basic.ini --validate --collect-all

    pyzefir -c pyzefir/config_basic.ini --validate --debug

where

    --hash-commit-dump writes <output_path>/git_info.txt with the PyZefir version, Git commit SHA, commit author, and Git diff. It is intended for development runs; if repository information is unavailable, the file records that fact.

    --config-snapshot is disabled by default. When enabled, PyZefir creates a self-contained snapshot in <output_path>: config.ini, year_sample.csv, hour_sample.csv, discount_rate.csv, and the CSV dump directory configured by csv_dump_path. The generated config.ini uses relative paths, input_format = csv, and output_path = ., so the output directory can be moved and used to run PyZefir again without references to the original input location.

    --validate prepares the input and validates the network without running optimization or postprocessing.

    --collect-all collects creation errors from all invalid elements. Without this option, PyZefir stops after the first invalid element.

    --debug enables DEBUG-level logging for both the console and <output_path>/cli.log. It overrides the log_level configured in config.ini.


## Structure creator input

### The structure

More user friendly way to get the following PyZefir files:
- scenario.xlsx
- initial_state.xlsx
- structure.xlsx

Requires the rest of the Pyzefir files (of the structure above) plus extra structure creator input:

    └── structure_creator_resources/
        ├── lbs/
        │   ├── boiler_coal_new_lkt.xlsx
        │   ├── boiler_gas_lkt.xlsx
        │   └── ...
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
        ├── aggregates.xlsx
        ├── configuration.xlsx
        ├── emissions.xlsx
        ├── subsystems.xlsx
        └── transmission_fees.xlsx

The input fails are described in details in the dedicated section for the structure creator.

### Run

Running the structure creator results in supplementing PyZefir input with the tree files "scenario.xlsx" (of the scenario name), "initial_state.xlsx" and "structure.xlsx".

    structure-creator --help

Usage: structure-creator [OPTIONS]
Options:

    -i, --input_path PATH     Input data for the creator.  [required]
    -o, --output_path PATH    Path to dump the results.  [required]
    -s, --scenario_name TEXT  Name of the scenario.  [required]
    -h, --n_hours INTEGER     N_HOURS constant (number of years)
    -y, --n_years INTEGER     N_YEARS constant (number of hours)
    --help                    Show this message and exit.

Example

    structure-creator -i pyzefir\resources\structure_creator_resources -o pyzefir\results -s base_scenario -h 8760 -y 20












    












