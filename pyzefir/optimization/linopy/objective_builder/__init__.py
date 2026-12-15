from abc import abstractmethod

import numpy as np
import xarray as xr
from linopy import LinearExpression, Model

from pyzefir.optimization.linopy.expression_handler import ExpressionHandler
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.linopy.preprocessing.opt_variables import (
    OptimizationVariables,
)


class ObjectiveBuilder:
    def __init__(
        self,
        indices: Indices,
        parameters: OptimizationParameters,
        variables: OptimizationVariables,
        model: Model,
    ) -> None:
        self.indices = indices
        self.parameters = parameters
        self.variables = variables
        self.model = model
        self.expr = ExpressionHandler(indices, variables, parameters)

    def discount_factor(self) -> xr.DataArray:
        """Return the discount factor configured for this objective builder.

        Discounting is enabled by default to preserve the behavior of configurations
        that do not contain the ``discounted_objective_builders`` section.
        """
        scenario_parameters = self.parameters.scenario_parameters
        discount_rate = scenario_parameters.discount_rate
        if scenario_parameters.discounted_objective_builders.get(type(self).__name__, True):
            return self.expr.discount_factor_array(discount_rate)
        return self.expr.discount_factor_array(np.zeros_like(discount_rate))

    @abstractmethod
    def build_expression(self) -> LinearExpression:
        pass
