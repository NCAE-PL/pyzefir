from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pandas as pd

from pyzefir.model.network_element import NetworkElement
from pyzefir.model.utils import validate_series
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

_logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from pyzefir.model.network import Network


@dataclass
class CapacityFactor(NetworkElement):
    """
    A class that represents the CapacityFactor in the network structureCapacity which defines generation profile
    from 1 unit of power for various non-dispatchable generators (i.e. pv, wind, ...).
    """

    profile: pd.Series
    """
    An hourly data series representing capacity factor
    """

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
        - if profile is not none and is correct type

        Args:
            network (Network): network to which the CapacityFactor belongs
        """
        _logger.debug("Validating capacity factor object: %s...", self.name)
        self._validate_name_type(exception_collector)
        validate_series(
            name="Profile",
            series=self.profile,
            length=network.constants.n_hours,
            exception_collector=exception_collector,
            allow_null=False,
        )

        _logger.debug("Capacity factor %s validation: Done", self.name)
