from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network_elements import EnergySourceType
from pyzefir.model.utils import AllowedSwitchingMethods, check_interval
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

_logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from pyzefir.model.network import Network


@dataclass(kw_only=True)
class StorageType(EnergySourceType):
    """
    A class that represents the StorageType in the network structure which stores parameters
    defined for a given type of storages.
    """

    energy_type: str
    """
    Name of energy type stored by the StorageType
    """
    generation_efficiency: float
    """
    Parameter describes the fraction of stored energy losses during its use
    """
    load_efficiency: float
    """
    Parameter describes the fraction of stored energy losses during charging
    """
    cycle_length: int | None = None
    """
    Number of hours after which state of charge must be 0;
    if cycle_len = 10, then soc = 0 for hours: 0, 10, 20, ...
    """
    power_to_capacity: float
    """
    Ratio of storage power to storage capacity
    """
    energy_loss: float = 0.0
    """
    energy losses associated with soc
    """
    power_utilization: float
    """
    Determines the percentage of the installed generator's rated power that
    can be used
    """
    generation_load_method: str | None = None
    """ Parameters regarding the use of a different generation counting method for this type of storage """

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
            - validates types of the following attributes StorageType class:
            - generation_efficiency
            - load_efficiency
            - cycle_length
            - power_to_capacity

        Args:
            - network (Network): network to which self is to be added.

        Raises:
            - NetworkValidatorExceptionGroup: If exception_collector contains exception.
        """
        _logger.debug("Validating storage type object: %s...", self.name)

        self._validate_energy_source_type_base(network, exception_collector)
        for attr, attr_type in [
            ("generation_efficiency", float | int),
            ("load_efficiency", float | int),
            ("cycle_length", int | None),
            ("power_to_capacity", float | int),
            ("energy_type", str),
            ("energy_loss", float | int),
            ("power_utilization", float | int),
            ("generation_load_method", str | None),
        ]:
            self._validate_attribute_type(
                attr=attr,
                attr_type=attr_type,
                exception_collector=exception_collector,
            )
        if self.energy_type not in network.energy_types:
            exception_collector.append(
                NetworkValidatorException(
                    f"Energy type {self.energy_type}"
                    " is not compliant with the network"
                    f" energy types: {sorted(network.energy_types)}"
                )
            )
        for attr in (
            "generation_efficiency",
            "load_efficiency",
            "energy_loss",
            "power_utilization",
        ):
            attr_value = getattr(self, attr)
            if not isinstance(attr_value, (float, int)):
                continue  # The attribute type error has already been collected.
            if not np.isnan(attr_value) and not check_interval(lower_bound=0, upper_bound=1, value=attr_value):
                exception_collector.append(
                    NetworkValidatorException(
                        f"The value of the {attr} is inconsistent with th expected bounds of "
                        f"the interval: 0 <= {attr_value} <= 1"
                    )
                )
        if self.generation_load_method is not None and not AllowedSwitchingMethods.has_value(
            self.generation_load_method
        ):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the generation_load_method {self.generation_load_method} is "
                    f"inconsistent with allowed values: {list(AllowedSwitchingMethods.__members__)}"
                )
            )
        _logger.debug("Storage type %s validation: Done", self.name)
