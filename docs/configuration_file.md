# Confguration file

The configuration file *.ini is composed of several sections. 

## Section [input]

- input\_path - path to input files, defining the parametrization. Input data for network elements like generators, storages, lines, buses, etc.
- input_format - format of the input files. There are two possibilities: *xlsx* and *csv*; *xlsx* by default. The first is the excel format, more user friendly. The second is the original PyZefir input. Choosing xlsx the csv input will be generated running the program. WARNING: choosing *csv* one have to disable the option *sol_dump_path* in the [output] section described below
- scenario - the name of the scenario, should be compatible with the initial data

## Section [output]

- output_path - path to results directory
- sol_dump_path - path where to save *.sol file of the solver
- opt_logs_path - path where to save Gurobi log file
- csv_dump_path - path where to save csv files, the conversion from .csv to .xlsx input data files. WARNING: choosing input\_format = csv *csv_dump_path* should not be present.
- xlsx_results = true if results may be also dumped to xlsx files, otherwise false
- feather_results = true if results may be also dumped to feather files, otherwise false
- Gurobi_parameters_path = path where to save Gurobi parameters (works only with Gurobi solver)(optional)

## Section [parameters]

- hour_sample = path *.csv file containing hour_sample vector
- year_sample = path *.csv file containing year_sample vector
- discount_rate = path *.csv file containing discount_rate vector

## Section [optimization]

- binary_fraction = true if fraction have to be treated as binary, otherwise false
- money_scale = numeric scale value
- use_hourly_scale = true if use cost scaling based on the number of years else false. The scaling is to compensate the effect of incomplete sampling, e.g restricting to four weeks in a year
- ens_penalty_cost = ENS penalization: zero or not present to disable ens function. The *ens_penalty_cost* stands for relative ens penalty cost; the ENS is first estimated automatically taking the highest cost in each category (e.g. capex, opex, fuel etc) and then *ens_penalty_cost* provides the relative coefficient multiplying the cost. WARNING: the value greater than one is expect; however the smaller is not disallowed
- solver = solver name to be used for optimization, e.g. gurobi, cplex, glpk, highs. The solver should be installed.
- generator_capacity_cost = brutto / netto; brutto by default. The coefficient is related with additonal *netto *mechanism for capex and opex of generators (but no storages). Choosing *netto* the capacity cost includes efficiency coefficient, *brutto* means no additional efficient coefficient involved. For instance, for 10 MW unit with 90% efficiency in the netto mechanism the capex/opex are from 9 MW, while for brutto they correspond to the whole power 10 MW.  
- n_years_aggregation = number of years to aggregate (integer optional, default: 1). The parameter defining option of aggregating to artificial years. For instance, letting *n_years_aggregation* = 5 means that one year in the model will correspond to five real years. The n\_years\_aggregation is then a way to reduce the size of optimization problem
- aggregation_method = aggregation method (last, mean, combined) (optional, default: last). The aggregation method. WARNING: only *last* and *combined *methods are fully compatible with discounting mechanism
- network_validation_raise_exceptions = false - option for ignoring network validation options
- precision = (float = 1e-6) base precision for preparing input data from output result; for advanced numerical methods for iterative optimization used to avoid the need of binary variables

## Section [ discounted_objective_builders ]

In this section one can specify which objective builders should be discounted using discount rate mechanism. By default, all they are affected meaning all they correspond to tru value

- CurtailedEnergyCostObjectiveBuilder (true by default) - discount dump energy cost, i.e. the cost related with waste energy
- DsrPenaltyObjectiveBuilder (true by default) - discount DSR mechanism (load shifting) - the cost of load shifting
- EmissionFeeObjectiveBuilder (true by default) discount emission fees
- EnsPenaltyCostObjectiveBuilder (true by default) - discount ENS penalty cost: the cost related with imbalance
- GenerationCompensationObjectiveBuilder (true by default) - discount Generation Compensation mechanism 
- OpexObjectiveBuilder (true by default) - discount opex objective builders
- TransmissionFeeObjectiveBuilder  (true by default)  - discount transmission cost objective builders, the cost related with transmission fees on lines
- VarCostObjectiveBuilder (true by default) - discount variable costs, costs related with fuel

## Section [create]

The section for *structure creator, *helping to prepare more user friendly PyZefir input. Structure creator input files must be found at input_path/structure_creator_resources.

- n_years = number of years
- n_hours = number of hours
- input_path = path to creator input files

## Section [debug]

- format_network_exceptions = if false then exceptions are not handled by an exception formatter
- log_level = logging level, use one from: CRITICAL, ERROR, WARNING, INFO, DEBUG

## Section [solver name]

Section dedicated solver, available sections are [gurobi, cplex, glpk, highs]. For instance, using highs one can define a section [highs] with the corresponding solvers parameters. The same for gurobi. Below some examples:

### Section [highs]

- ParamName = ParamValue # for example: MIPGap = 1/FloatParam = 1.0/StrParam = "string"
- Param2Name = Param2Value ...

### Section [gurobi]

- Method=2
- Preseove = 2 ...

## Iterative optimization sections [fourier, clifford]

Optional sections.

Iterative linearization mechanism preventing simultaneous generation and load for storages and binary switch for *disjunctive_generation*. 
Pure LP methods free of binary variables and non-linear terms. Instead, multiple PyZefir runs are needed.
The allowed parameters are described in details in the dedicated manual, here only a brief introduction

### Section [fourier]

Iterative linearization methods base on a real discrete Fourier transform built out of sparse orthogonal matrices. Allowed method names: *simple_linearization, *even* and *odd*. 
The configuration parameters are the following:

- block_length = (int | None = will be set automatically). Dimension of a non-zero block-diagonal sparse matrix
- correction = (float) range of the Fourier correction; method dependent parameter
- matrix_decimal_precision = decimal precision for matrix operations with the transform 
- decimal_precision = base precision of the orthogonality constraints
- relaxation = (int from [0,1]) - relative relaxation of the orthogonality constraints. 
- diversification - more sophisticated version of the transform sparse matrix
- dynamic_form (0 or 1) - if nonzero then additional transformations of the transform from iteration to iteration

### Section [clifford]

Iterative linearization methods based on Clifford algebras. Allowed methods are *clifford* and *clifford2*. The configuration parameters are the same as in case of [fourier] except different defaults, more options for dynamic_form and some new options impossible for  pure Fourier methods

The new options are related with *extended* and *extra algorithms* to improve the optimization:

- extended - (bool) - double the number of variables to get better flexibility
- extra_correction (float) - if non-zero the using additional *extra* algorithm. Strength of the corresponding correction
- extra_extended (bool) - if true, double the number of variables of *extra* algorithm
- extra_reflection (bool) - an additional sign change in terms of extra algorithm












