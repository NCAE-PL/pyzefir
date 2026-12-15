import numpy as np

from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.results import Results


def objective_dsr(
    indices: Indices,
    parameters: OptimizationParameters,
    results: Results,
) -> float:
    if len(parameters.bus.dsr_type):
        shift_minus = results.bus_results.shift_minus
        shift_plus = results.bus_results.shift_plus
        penalization = parameters.dsr.penalization_minus
        penalization_plus = parameters.dsr.penalization_plus
        bus_parameters = parameters.bus

        discount_factor = np.cumprod((1 + parameters.scenario_parameters.discount_rate) ** (-1))

        year_aggregation = indices._YEAR_AGGREGATION_DATA_ARRAY.to_numpy()

        return sum(
            np.asarray(shift_minus[indices.BUS.mapping[bus_idx]] * year_aggregation * discount_factor).sum()
            * penalization[dsr_idx]
            + np.asarray(shift_plus[indices.BUS.mapping[bus_idx]] * year_aggregation * discount_factor).sum()
            * penalization_plus[dsr_idx]
            for bus_idx, dsr_idx in bus_parameters.dsr_type.items()
        )

    return 0.0
