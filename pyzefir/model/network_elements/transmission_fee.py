from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pandas as pd

from pyzefir.model.network_element import NetworkElement
from pyzefir.model.utils import validate_series
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

if TYPE_CHECKING:
    from pyzefir.model.network import Network

_logger = logging.getLogger(__name__)


@dataclass(kw_only=True)
class TransmissionFee(NetworkElement):
    """
    A class that represents the TransmissionFee element in the network structure
    """

    fee: pd.Series
    """
    Hourly fee for transmission of energy
    """

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validates the TransmissionFee element
            - if the fee is a correct pd.Series

        Args:
            network (Network): Network to which Line is to be added.

        Raises:
            NetworkValidatorExceptionGroup: If any of the validations fails.
        """
        _logger.debug("Validating transmission fee element object: %s...", self.name)
        validate_series(
            name="TransmissionFee",
            series=self.fee,
            length=network.constants.n_hours,
            exception_collector=exception_collector,
            allow_null=False,
        )

        _logger.debug("Transmission fee %s validation: Done", self.name)
