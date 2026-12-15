from types import SimpleNamespace

import numpy as np
import pytest

from pyzefir.optimization.linopy.objective_builder.curtailed_energy_cost import (
    CurtailedEnergyCostObjectiveBuilder,
)
from pyzefir.optimization.linopy.objective_builder.dsr_penalty_objective_builder import DsrPenaltyObjectiveBuilder
from pyzefir.optimization.linopy.objective_builder.emission_fee_objective_builder import EmissionFeeObjectiveBuilder
from pyzefir.optimization.linopy.objective_builder.ens_penalty_builder import EnsPenaltyCostObjectiveBuilder
from pyzefir.optimization.linopy.objective_builder.generation_compensation_objective_builder import (
    GenerationCompensationObjectiveBuilder,
)
from pyzefir.optimization.linopy.objective_builder.opex_objective_builder import OpexObjectiveBuilder
from pyzefir.optimization.linopy.objective_builder.transmission_fee_objective_builder import (
    TransmissionFeeObjectiveBuilder,
)
from pyzefir.optimization.linopy.objective_builder.var_cost_objective_builder import VarCostObjectiveBuilder


OBJECTIVE_BUILDERS = (
    CurtailedEnergyCostObjectiveBuilder,
    DsrPenaltyObjectiveBuilder,
    EmissionFeeObjectiveBuilder,
    EnsPenaltyCostObjectiveBuilder,
    GenerationCompensationObjectiveBuilder,
    OpexObjectiveBuilder,
    TransmissionFeeObjectiveBuilder,
    VarCostObjectiveBuilder,
)


@pytest.mark.parametrize("builder_class", OBJECTIVE_BUILDERS)
@pytest.mark.parametrize("enabled, expected", [(True, [1 / 1.1, 1 / 1.1**2]), (False, [1.0, 1.0])])
def test_discount_factor_respects_objective_builder_setting(
    builder_class: type, enabled: bool, expected: list[float]
) -> None:
    indices = SimpleNamespace(Y=SimpleNamespace(ii=np.array([0, 1])))
    parameters = SimpleNamespace(
        scenario_parameters=SimpleNamespace(
            discount_rate=np.array([0.1, 0.1]),
            discounted_objective_builders={builder_class.__name__: enabled},
        )
    )
    builder = builder_class(indices, parameters, SimpleNamespace(), None)

    assert builder.discount_factor().values == pytest.approx(expected)


@pytest.mark.parametrize("builder_class", OBJECTIVE_BUILDERS)
def test_discount_factor_is_enabled_by_default(builder_class: type) -> None:
    indices = SimpleNamespace(Y=SimpleNamespace(ii=np.array([0, 1])))
    parameters = SimpleNamespace(
        scenario_parameters=SimpleNamespace(discount_rate=np.array([0.1, 0.1]), discounted_objective_builders={})
    )
    builder = builder_class(indices, parameters, SimpleNamespace(), None)

    assert builder.discount_factor().values == pytest.approx([1 / 1.1, 1 / 1.1**2])
