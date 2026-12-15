import numpy as np

from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.results import Results


def objective_generation_compensation(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    gen_to_type_dict = {
        k: v for k, v in parameters.gen.tgen.items() if v in parameters.tgen.generation_compensation.keys()
    }

    hourly_scale = parameters.scenario_parameters.hourly_scale
    unit_map = indices.GEN.mapping

    discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

    expr = 0.0

    for gen_idx, tgen_idx in gen_to_type_dict.items():
        compensation = (
            parameters.tgen.generation_compensation[tgen_idx]
            * indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy()
            * discount_factor
        )

        generation = np.asarray(results.generators_results.gen[unit_map[gen_idx]].sum(axis=0))

        expr -= np.dot(compensation, generation) * hourly_scale

    return expr
