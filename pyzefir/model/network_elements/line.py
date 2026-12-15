from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network_element import NetworkElement
from pyzefir.model.utils import check_interval
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

if TYPE_CHECKING:
    from pyzefir.model.network import Network

_logger = logging.getLogger(__name__)


@dataclass(kw_only=True)
class Line(NetworkElement):
    """
    A class that represents the Line element in the network structure
    """

    energy_type: str
    """
    Unique name of Line's energy type
    """
    fr: str
    """
    Unique name of Bus from which this line departs
    """
    to: str
    """
    Unique name of Bus this line enters
    """
    transmission_loss: float
    """
    Losses of energy on a line parameter from [0,1]
    """
    max_capacity: float
    """
    Maximal amount of energy, that can flow through the line in one hour
    """
    transmission_fee: str | None = None
    """
    Name of the TransmissionFee element that defines the fee for transmission of energy
    """

    def _validate_energy_type(
        self,
        network: Network,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        if self.energy_type not in network.energy_types:
            exception_collector.append(
                NetworkValidatorException(
                    f"Energy type of line {self.energy_type} not found in the "
                    f"Network energy types: {sorted([e for e in network.energy_types])}"
                )
            )
        _logger.debug("Validate energy type: OK")

    def _validate_line_connections(
        self,
        network: Network,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        def _validate_line_connection(
            connected_bus_name: str,
            line_type_name: str,
        ) -> bool:
            """

            Returns: True if line bus is in Network buses

            """
            if not isinstance(connected_bus_name, str):
                exception_collector.append(
                    NetworkValidatorException(f"Line {line_type_name.capitalize()} must be of type string")
                )
                return False
            if connected_bus_name not in network.buses:
                exception_collector.append(
                    NetworkValidatorException(
                        f"Cannot set the {line_type_name} of the line to bus "
                        f"{connected_bus_name}. Bus {connected_bus_name} "
                        f"does not exist in the network"
                    )
                )
                return False
            if network.buses[connected_bus_name].energy_type != self.energy_type:
                exception_collector.append(
                    NetworkValidatorException(
                        f"Cannot set {line_type_name} of the line to bus {connected_bus_name}. "
                        f"Bus {connected_bus_name} energy type is "
                        f"{network.buses[connected_bus_name].energy_type}, "
                        f"which is different from the line energy type: {self.energy_type}."
                    )
                )

            return True

        is_line_fr_connected = _validate_line_connection(self.fr, "beginning")
        is_line_to_connected = _validate_line_connection(self.to, "end")

        if (
            is_line_fr_connected
            and is_line_to_connected
            and network.buses[self.fr].energy_type != network.buses[self.to].energy_type
        ):
            exception_collector.append(
                NetworkValidatorException(
                    f"Cannot add a line between buses {self.fr} and "
                    f"{self.to} with different energy types "
                    f"{network.buses[self.fr].energy_type} != "
                    f"{network.buses[self.to].energy_type}"
                )
            )
        _logger.debug("Validate line connections: OK")

    def _validate_transmission_loss(
        self,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        if not isinstance(self.transmission_loss, float | int):
            exception_collector.append(
                NetworkValidatorException(
                    f"Transmission loss must be of type float, but is {type(self.transmission_loss)} instead"
                )
            )
            return None

        if not check_interval(lower_bound=0, upper_bound=1, value=self.transmission_loss):
            exception_collector.append(
                NetworkValidatorException(
                    f"The value of the transmission_loss is inconsistent with th expected bounds of "
                    f"the interval: 0 <= {self.transmission_loss} <= 1"
                )
            )
        _logger.debug("Validate transmission loss: OK")

    def _validate_max_capacity(
        self,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        if not isinstance(self.max_capacity, float | int):
            exception_collector.append(
                NetworkValidatorException(
                    f"Max capacity must be of type float, but is {type(self.max_capacity)} instead"
                )
            )
        _logger.debug("Validate max capacity: OK")

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validate Line element.
            - if attributes have correct types
            - if energy type is in network's energy types
            - if line has proper fr and to connections:
                - connected bus is in the network
                - bus energy type is compliant with line energy type
            - if transmission loss has value between 0 and 1
            - if transmission fee is in network's transmission fees

        Args:
            network (Network): Network to which Line is to be added.

        Raises:
            NetworkValidatorExceptionGroup: If Line is invalid.
        """
        _logger.debug("Validating line object: %s...", self.name)

        self._validate_name_type(exception_collector)
        self._validate_energy_type(network, exception_collector)
        self._validate_line_connections(network, exception_collector)
        self._validate_transmission_loss(exception_collector)
        self._validate_max_capacity(exception_collector)

        if self.transmission_fee is not None and self.transmission_fee not in network.transmission_fees:
            exception_collector.append(
                NetworkValidatorException(
                    f"Cannot set a transmission fee for the line. "
                    f"Transmission fee {self.transmission_fee} does not exist in the network"
                )
            )
        _logger.debug("Line %s validation: Done", self.name)
