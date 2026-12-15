
# Overview

## Indices, Parameters and Variables

For optimization, it is customary to prepare new parameters based on network structure. The main reason is indexing. For vectorized constraints integer indices are desirable. Another thing is a class for optimization variables. The following additional classes were introduced: 

- *OptConfig* - optimization equivalent of *ConfigParams* class
- *IndexingSet* - dictionaries for indexing (string labels to integers, integers to string labels)
- *OptimizationParameters* - Network elements in the more convenient form (e.g. different labels) and various different parametric structures to be used constructing optimization model, like matrices, dictionaries etc.
- *OptimizationVariables* - optimization Linopy Variables

## Optimization model

Building optimization model *Linopy* is used. It is fast loading the data and allows advanced vectorization for constraints. The main benefit however, is the possibility of using various solvers. They can be defined in the configuration file (see the corresponding description for more details).

The constraint equations are grouped into several constraints builders. Each of them is a class, storing information about certain constraints. We have the following constraints builders (below the names of the corresponding classes):

- DisjunctiveGenerationBuilder,
- ScenarioConstraintsBuilder,
- BalancingConstraintsBuilder,
- FractionConstraintsBuilder,
- LineFlowConstraintsBuilder,
- GenerationConstraintsBuilder,
- StorageConstraintsBuilder,
- RampConstraintsBuilder,
- CapacityEvolutionConstrBuilder,
- CapacityBindingBuilder,
- CapacityBoundsConstraintsBuilder,
- GenerationFractionConstraintsBuilder.

For the objective, we also have separate builders. They are used to construct elements of the objective function.

- CapexObjectiveBuilder,
- VarCostObjectiveBuilder,
- EnsPenaltyCostObjectiveBuilder,
- OpexObjectiveBuilder,
- EmissionFeeObjectiveBuilder,
- TransmissionFeeObjectiveBuilder,
- DsrPenaltyObjectiveBuilder,
- CurtailedEnergyCostObjectiveBuilder,
- GenerationCompensationObjectiveBuilder.

They are discussed in details in the corresponding sections.

