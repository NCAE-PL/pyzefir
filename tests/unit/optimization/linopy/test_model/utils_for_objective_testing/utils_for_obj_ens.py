import numpy as np

from pyzefir.optimization.linopy.objective_builder.ens_penalty_builder import (
    EnsPenaltyCostObjectiveBuilder,
)
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.results import Results


def objective_ens(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    if not parameters.scenario_parameters.ens_penalty_cost:
        return 0.0

    et_penalty_cost = EnsPenaltyCostObjectiveBuilder(
        indices,
        parameters,
        None,
        None,
    )._get_ens_penalty()

    discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

    year_aggregation = indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy()

    expr = 0.0

    for et, penalty_cost in et_penalty_cost.items():
        bus_et = np.array(list({indices.BUS.mapping[bus] for bus, e_type in parameters.bus.et.items() if et == e_type}))

        expr += sum(
            sum(results.bus_results.bus_ens[bus][year].sum() for bus in bus_et)
            * penalty_cost
            * year_aggregation[year]
            * discount_factor[year]
            for year in indices.Y.ii
        )

    return expr
