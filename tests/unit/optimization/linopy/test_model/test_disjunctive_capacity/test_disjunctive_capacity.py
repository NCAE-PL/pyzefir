import numpy as np
import pandas as pd
import pytest

from pyzefir.model.network import Network
from tests.unit.optimization.linopy.constants import N_YEARS
from tests.unit.optimization.linopy.test_model.utils import (
    create_default_opt_config,
    run_opt_engine,
    set_network_elements_parameters,
)


@pytest.mark.parametrize(
    ("disjunctive_cap", "n_consumers", "hour_sample", "expected_switch"),
    [
        (
            {
                "local_coal_heat_plant": {
                    "tag": "bin",
                    "label": "left",
                    "method": "milp",
                },
                "local_coal_heat_plant2": {
                    "tag": "bin",
                    "label": "right",
                    "method": "milp",
                },
            },
            pd.Series([100] * 5),
            np.arange(100),
            True,
        ),
        (
            {
                "local_coal_heat_plant": {
                    "tag": "bin",
                    "label": "left",
                    "method": "milp",
                },
                "local_coal_heat_plant2": {
                    "tag": "bin",
                    "label": "right",
                    "method": "milp",
                },
                "pp_coal_grid": {"tag": "bin", "label": "left", "method": "milp"},
            },
            pd.Series([100] * 5),
            np.arange(100),
            True,
        ),
    ],
    ids=["binary generation", "multi units"],
)
def test_disjunctive_capacity(
    disjunctive_cap: dict,
    n_consumers: pd.Series,
    hour_sample: np.ndarray,
    expected_switch: bool,
    network: Network,
) -> None:
    """
    test disjunctive capacity
    use generation compensation to make max generation beneficial
    later restricted by binary mechanism
    """

    set_network_elements_parameters(
        network.aggregated_consumers,
        {
            "aggr": {
                "stack_base_fraction": {"lbs": 0.45, "lbs2": 0.55},
                "n_consumers": n_consumers,
            }
        },
    )

    set_network_elements_parameters(
        network.generators,
        {
            "local_coal_heat_plant": {
                "max_device_nom_power": 10,
                "min_device_nom_power": 0,
                "base_device_nom_power": 10,
            },
            "local_coal_heat_plant2": {
                "max_device_nom_power": 10,
                "min_device_nom_power": 0,
                "base_device_nom_power": 10,
            },
            "pp_coal_grid": {"unit_max_capacity": pd.Series([np.nan] + [10000] * 4)},
        },
    )

    for gen_type in network.generator_types:
        (
            set_network_elements_parameters(
                network.generator_types,
                {gen_type: {"generation_compensation": pd.Series([9999] * N_YEARS)}},
            ),
        )

    for dis_cap, dis_data in disjunctive_cap.items():
        (
            set_network_elements_parameters(
                network.generators,
                {dis_cap: {"disjunctive_capacity": dis_data}},
            ),
        )

    opt_config = create_default_opt_config(hour_sample, np.arange(N_YEARS))
    engine = run_opt_engine(network, opt_config)

    _is_disj_generation(disjunctive_cap, engine.results.generators_results.cap, expected_switch)


def _is_disj_generation(disj_dict: dict, generation_results, expected_result: bool, tol=1e-5) -> None:
    """Check if binary generation of left and right units"""
    tags = set([tag["tag"] for tag in disj_dict.values()])
    res = []
    for tag in tags:
        left_gen_names = {
            gen for gen, data_disj in disj_dict.items() if data_disj["label"] == "left" and data_disj["tag"] == tag
        }
        right_gen_names = {
            gen for gen, data_disj in disj_dict.items() if data_disj["label"] == "right" and data_disj["tag"] == tag
        }
        left_gen = sum(generation_results[gen].values for gen in left_gen_names)[1:]
        right_gen = sum(generation_results[gen].values for gen in right_gen_names)[1:]
        res.append(abs(left_gen * right_gen).max() <= tol)
    assert np.all(np.array(res)) == expected_result
