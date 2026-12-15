import numpy as np

from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.results import Results


def objective_curtailment_cost(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    hourly_scale = parameters.scenario_parameters.hourly_scale
    curtailment_cost = parameters.tgen.energy_curtailment_cost

    discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

    gen_idx_to_tgen_idx = {
        gen_idx: tgen_idx for gen_idx, tgen_idx in parameters.gen.tgen.items() if tgen_idx in curtailment_cost
    }

    result = 0.0

    for gen_idx, tgen_idx in gen_idx_to_tgen_idx.items():
        for et in parameters.gen.ett[gen_idx]:
            dump_et = (
                results.generators_results.dump_et[indices.GEN.mapping[gen_idx]][et]
                * indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy()
                * discount_factor
            ).sum(axis=0)

            result = dump_et @ curtailment_cost[tgen_idx] * hourly_scale + result

    return result
