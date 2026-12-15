import pytest
from linopy import Model
from numpy import arange, array, ndarray

from pyzefir.model.network import Network
from pyzefir.model.network_elements import Storage
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.linopy.preprocessing.opt_variables import (
    OptimizationVariables,
)
from pyzefir.optimization.linopy.preprocessing.variables.storage_variables import (
    StorageVariables,
)
from pyzefir.optimization.opt_config import OptConfig


def _test_h_y_variable(
    indices: Indices,
    network: Network,
    parameters: OptimizationParameters,
    var_name: str,
) -> None:
    """Test if a given time series variable Var[st, h, y] is correct."""

    var = getattr(
        StorageVariables(Model(), indices, network, parameters),
        var_name,
    )
    assert var.shape == (
        len(indices.STOR),
        len(indices.H),
        len(indices.Y),
    ), f"var shape {var_name}: {var.shape} is incorrect, should be {len(indices.STOR), len(indices.Y), len(indices.H)}"


def _test_cap_plus_variable(
    indices: Indices,
    network: Network,
    parameters: OptimizationParameters,
    n_global_storages: int,
) -> None:
    """Test if cap_plus variable is correct."""
    cap_plus = StorageVariables(Model(), indices, network, parameters).cap_plus
    assert cap_plus.size == n_global_storages * len(indices.Y), (
        f"cap_plus size: {cap_plus.size} is incorrect, should be {n_global_storages * len(indices.Y)}"
    )
    assert all(len(x) == 2 for x in cap_plus.indexes["index"]), "cap_plus variable shape is not correct"


def _test_cap_minus_variable(
    indices: Indices,
    network: Network,
    parameters: OptimizationParameters,
    n_global_storages: int,
) -> None:
    """Test if cap_minus variable is correct."""
    cap_minus = StorageVariables(Model(), indices, network, parameters).cap_minus
    assert cap_minus.size == n_global_storages * len(indices.Y) ** 2, (
        f"cap_minus variable size is {cap_minus.size} but expected {n_global_storages * len(indices.Y) ** 2}"
    )
    assert all(len(x) == 3 for x in cap_minus.indexes["index"]), "cap_minus variable shape is not correct"


def _test_base_cap_minus_variable(
    indices: Indices,
    network: Network,
    parameters: OptimizationParameters,
    n_global_storages: int,
) -> None:
    """Test if base_cap_minus variable is correct."""
    cap_base_minus = StorageVariables(Model(), indices, network, parameters).cap_base_minus
    assert cap_base_minus.size == n_global_storages * len(indices.Y), (
        f"cap_minus variable size is {cap_base_minus.size} but expected {n_global_storages * len(indices.Y) ** 2}"
    )
    assert all(len(x) == 2 for x in cap_base_minus.indexes["index"]), "cap_base_minus variable shape is not correct"


@pytest.mark.parametrize(
    ("y_sample", "h_sample"),
    [
        (arange(5), arange(100)),
        (array([0, 3]), arange(100)),
        (array([1, 4]), arange(2000)),
    ],
)
def test_storage_variables(
    y_sample: ndarray,
    h_sample: ndarray,
    opt_config: OptConfig,
    global_storages: dict[str, Storage],
    complete_network: Network,
) -> None:
    opt_config.year_sample, opt_config.hour_sample = y_sample, h_sample
    indices = Indices(complete_network, opt_config)

    parameters = OptimizationParameters(complete_network, indices, opt_config)

    _test_h_y_variable(indices, complete_network, parameters, var_name="gen")
    _test_h_y_variable(indices, complete_network, parameters, var_name="gen")
    _test_h_y_variable(indices, complete_network, parameters, var_name="load")
    _test_h_y_variable(indices, complete_network, parameters, var_name="soc")
    _test_cap_plus_variable(indices, complete_network, parameters, n_global_storages=len(global_storages))
    _test_cap_minus_variable(indices, complete_network, parameters, n_global_storages=len(global_storages))
    _test_base_cap_minus_variable(indices, complete_network, parameters, n_global_storages=len(global_storages))


@pytest.mark.parametrize(
    ("storage_method", "expected_variable_keys", "expected_variable_shape"),
    [
        (
            {"heat_storage_type": "milp"},
            [(0, 0), (1, 0), (2, 0), (4, 0)],
            [(8760, 5), (8760, 5), (8760, 5), (8760, 5)],
        ),
        ({"ee_storage_type": "milp"}, [(3, 1)], [(8760, 5)]),
        (
            {"heat_storage_type": "milp", "ee_storage_type": "milp"},
            [(0, 0), (1, 0), (2, 0), (3, 1), (4, 0)],
            [(8760, 5), (8760, 5), (8760, 5), (8760, 5), (8760, 5)],
        ),
        ({}, [], []),
    ],
)
def test_binary_variables(
    storage_method: dict,
    expected_variable_keys,
    expected_variable_shape,
    complete_network: Network,
    opt_config: OptConfig,
) -> None:
    for st_type_name, method in storage_method.items():
        complete_network.storage_types[st_type_name].generation_load_method = method
    indices = Indices(complete_network, opt_config)
    parameters = OptimizationParameters(complete_network, indices, opt_config)

    model = Model()
    variables = OptimizationVariables(
        model,
        complete_network,
        indices,
        opt_config,
        parameters,
    )

    assert expected_variable_keys == list(variables.stor.milp_bin.keys())
    assert expected_variable_shape == [var.shape for var in variables.stor.milp_bin.values()]
