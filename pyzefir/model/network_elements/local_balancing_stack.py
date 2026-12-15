from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network_element import NetworkElement
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

if TYPE_CHECKING:
    from pyzefir.model.network import Network

_logger = logging.getLogger(__name__)


@dataclass
class LocalBalancingStack(NetworkElement):
    """
    A class that represents the LocalBalancingStack element in the network structure.

    It consists of a set of buses, that are locally balancing together.
    There must be at least one bus for every energy type defined in the network.
    """

    buses_out: dict[str, str] = field(default_factory=dict)
    """
    Dictionary mapping energy type to bus to which Aggregated load is attached.
    For every energy type there must be at least one bus in LocalBalancingStack,
    which servers as outlet.
    """
    buses: dict[str, set[str]] = field(default_factory=dict)
    """
    Dictionary mapping energy type to set of all buses of given energy type contained in self.
    Not every bus have to be in buses_out.
    """

    def _validate_buses_out(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
        - if buses_out is a correct type
        - if all buses_out are in the network
        - if all buses_out have correct energy type

        Args:
            network (Network): Network to which self is to be added
            exception_collector (ValidationExceptionCollector): List of exceptions to which new exceptions are added

        """
        if not isinstance(self.buses_out, dict):
            exception_collector.append(
                NetworkValidatorException(f"Outlet buses must be a dict, not {type(self.buses_out)}.")
            )
            return

        for energy_type, bus_name in self.buses_out.items():
            if not isinstance(bus_name, str):
                exception_collector.append(
                    NetworkValidatorException(
                        f"Outlet bus name for energy type {energy_type} must be a string, not {type(bus_name)}."
                    )
                )
                return
            if not isinstance(energy_type, str):
                exception_collector.append(
                    NetworkValidatorException(
                        f"Energy type for outlet bus {bus_name} must be a string, not {type(energy_type)}."
                    )
                )
                return

            if bus_name not in network.buses:
                exception_collector.append(
                    NetworkValidatorException(
                        f"Bus {bus_name} which is declared as an outlet bus does not exist in the network."
                    )
                )
            elif network.buses[bus_name].energy_type != energy_type:
                exception_collector.append(
                    NetworkValidatorException(
                        f"Bus {bus_name} can not be declared as an outlet bus "
                        f"for energy "
                        f"{energy_type}, since its energy type is "
                        f"{network.buses[bus_name].energy_type}."
                    )
                )
        _logger.debug("Validate buses_out: OK")

    def _validate_buses_type(self, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
            - validates if self.buses is a dict
            - validates energy types' type
            - validates if buses names collection is set
            - validates buses names type

        Args:
            exception_collector (ValidationExceptionCollector): List of exceptions to which new exceptions are added

        """
        self._validate_attribute_type(
            attr="buses",
            attr_type=dict,
            exception_collector=exception_collector,
        )
        if not isinstance(self.buses, dict):
            return
        if not all(isinstance(energy_types, str) for energy_types in self.buses):
            exception_collector.append(
                NetworkValidatorException(
                    f"All the energy types (keys of buses dict) must be a string, "
                    f"but following types are found: {[type(x).__name__ for x in self.buses]}"
                )
            )

        if not all(isinstance(buses_name_set, set) for buses_name_set in self.buses.values()):
            exception_collector.append(
                NetworkValidatorException(
                    f"Buses names collection type (values of buses dict) "
                    f"must be a set of strings, but following types are found: "
                    f"{[type(x).__name__ for x in self.buses.values()]}"
                )
            )

        if not all(
            all(isinstance(bus_names, str) for bus_names in bus_names_collection)
            for bus_names_collection in self.buses.values()
        ):
            exception_collector.append(
                NetworkValidatorException(
                    "Buses names collection type (values of buses dict) must contain strings only"
                )
            )
        _logger.debug("Validate buses type: OK")

    def _validate_buses(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
            - validates if buses energy types exist in the network
            - validates if buses exist in the network.buses
            - validates if bus' energy type match with the bus' energy type in network

        Args:
            network (Network): Network to which self is to be added
            exception_collector (ValidationExceptionCollector): List of exceptions to which new exceptions are added

        Raises:
            NetworkValidatorException: If buses attribute has not been set for LocalBalancingStack object
        """
        self._validate_buses_type(exception_collector)
        for energy_type in self.buses:
            if energy_type not in network.energy_types:
                exception_collector.append(
                    NetworkValidatorException(f"Buses energy type {energy_type} is not defined in the Network")
                )
        for energy_type, buses in self.buses.items():
            for bus_name in buses:
                if bus_name not in network.buses:
                    exception_collector.append(
                        NetworkValidatorException(f"Bus name '{bus_name}' must exist in the Network")
                    )
                elif energy_type != network.buses[bus_name].energy_type:
                    exception_collector.append(
                        NetworkValidatorException(
                            f"Energy type for {bus_name} must match with energy type for the same bus in Network"
                        )
                    )
        _logger.debug("Validate buses: OK")

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validate LocalBalancingStack element.
            - Validate buses out mapping

        Args:
            network (Network): Network to which LocalBalancingStack is
                to be added.

        Raises:
            NetworkValidatorExceptionGroup: If LocalBalancingStack is invalid.
        """
        _logger.debug("Validating local balancing stack object: %s...", self.name)
        self._validate_name_type(exception_collector)
        self._validate_buses_out(network=network, exception_collector=exception_collector)
        self._validate_buses(network=network, exception_collector=exception_collector)
        _logger.debug("Local balancing stack %s validation: Done", self.name)
