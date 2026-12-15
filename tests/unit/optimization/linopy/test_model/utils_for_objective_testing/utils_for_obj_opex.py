import numpy as np
import pandas as pd

from pyzefir.optimization.linopy.preprocessing.indices import IndexingSet, Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.linopy.utils import get_generators_capacity_multipliers
from pyzefir.optimization.results import Results


def objective_opex(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    return generator_opex(indices, parameters, results) + storage_opex(
        indices,
        parameters,
        results,
    )


def generator_opex(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

    return _opex_expression(
        indices.GEN,
        results.generators_results.cap,
        parameters.gen.tgen,
        parameters.tgen.opex,
        year_aggregation=indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy(),
        discount_factor=discount_factor,
        multipliers=get_generators_capacity_multipliers(
            parameters.scenario_parameters.generator_capacity_cost,
            parameters.tgen,
            parameters.gen,
        ),
    )


def storage_opex(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

    return _opex_expression(
        indices.STOR,
        results.storages_results.cap,
        parameters.stor.tstor,
        parameters.tstor.opex,
        year_aggregation=indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy(),
        discount_factor=discount_factor,
    )


def _opex_expression(
    unit_index: IndexingSet,
    cap: dict[str, pd.DataFrame],
    type_gen: dict,
    opex: np.ndarray,
    year_aggregation: np.ndarray,
    discount_factor: np.ndarray,
    multipliers: dict[int, float] | None = None,
) -> float:
    result = 0.0

    for u_idx in unit_index.ord:
        base_opex = (
            opex[type_gen[u_idx]] * cap[unit_index.mapping[u_idx]]["cap"].values * year_aggregation * discount_factor
        ).sum()

        result += base_opex * multipliers[u_idx] if multipliers is not None else base_opex

    return result
