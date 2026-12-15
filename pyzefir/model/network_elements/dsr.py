from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pyzefir.model.utils import check_interval

if TYPE_CHECKING:
    from pyzefir.model.network import Network

from dataclasses import dataclass, fields

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network_element import NetworkElement
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

_logger = logging.getLogger(__name__)


@dataclass
class DSR(NetworkElement):
    name: str
    """
    Names of individual DSR
    """
    compensation_factor: float
    """
    Compensation factor in the both closed range [0,1]
    """
    balancing_period_len: int
    """
    Number of hours determining the length of the balancing period of DSR
    """
    penalization_minus: float
    """
    Penalization of demand shift minus per unit of energy [PLN / xWh]
    """
    penalization_plus: float
    """
    Penalization of demand shift plus per unit of energy [PLN / xWh]
    """
    hourly_relative_shift_plus_limit: float = 1.0
    """
    Maximum amount of energy, that can be used for load shifting compensation.
    Expressed as a fraction of a total net injection at a node per each hour.
    Default value set to 1.0 to restrict the flexibility by the maximum value of the load in a given hour
    """
    hourly_relative_shift_minus_limit: float = 1.0
    """
    Maximum amount of energy, that can be shifted in each hour.
    Expressed as a fraction of a total net injection at a node per each hour.
    Default value set to 1.0 to prevent making the resulting load smaller than zero
    """
    relative_shift_limit: float | None = None
    """
    Maximum value of shift minus expressed as a fraction of a total net injection
    at a node per balancing period (limit per sum for each balancing period, not per hour).
    Must be a number between 0 and 1.
    """
    abs_shift_limit: float | None = None
    """
    Maximum total shift per period
    """

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
            - All attributes have correct types
            - Compensation factor value in the both closed range [0,1]
            - Relative shift limit value in the both opened range (0,1)

        Args:
            network (Network): Network object to which this object belongs

        Raises:
            NetworkValidatorExceptionGroup: If any of the validation fails

        """
        _logger.debug("Validating DSR object: %s...", self.name)
        self._validate(exception_collector)
        _logger.debug("DSR %s validation: Done", self.name)

    def _validate(self, exception_collector: ValidationExceptionCollector) -> None:
        for field in fields(self):
            self._validate_attribute_type(field.name, eval(str(field.type)), exception_collector)

        if self.compensation_factor is not None and not check_interval(
            lower_bound=0, upper_bound=1, value=self.compensation_factor
        ):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the compensation_factor is inconsistent with th expected bounds of "
                    f"the interval: 0 <= {self.compensation_factor} <= 1"
                )
            )

        if self.relative_shift_limit is not None and not check_interval(
            lower_bound=0, upper_bound=1, value=self.relative_shift_limit
        ):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the relative_shift_limit is inconsistent with th expected bounds of "
                    f"the interval: 0 < {self.relative_shift_limit} < 1"
                )
            )
        if not check_interval(lower_bound=0, upper_bound=1, value=self.hourly_relative_shift_plus_limit):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the hourly_relative_shift_plus_limit is inconsistent with th expected bounds of "
                    f"the interval: 0 < {self.hourly_relative_shift_plus_limit} < 1"
                )
            )
        if not check_interval(lower_bound=0, upper_bound=1, value=self.hourly_relative_shift_minus_limit):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the hourly_relative_shift_minus_limit is inconsistent with th expected bounds of "
                    f"the interval: 0 < {self.hourly_relative_shift_minus_limit} < 1"
                )
            )
