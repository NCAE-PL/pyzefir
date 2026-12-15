from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import pandas as pd

from pyzefir.model.utils import validate_series
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

if TYPE_CHECKING:
    from pyzefir.model.network import Network

from dataclasses import dataclass

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network_element import NetworkElement

_logger = logging.getLogger(__name__)


@dataclass
class GenerationFraction(NetworkElement):
    tag: str
    """Identifier tag for generator | storage."""

    sub_tag: str
    """Sub-identifier tag for generator | storage"""

    fraction_type: str
    """Type of generation fraction, indicating the shape of the fraction (yearly, hourly)"""

    energy_type: str
    """Names of energy types produced by the GeneratorType"""

    min_generation_fraction: pd.Series
    """Minimum generation fraction as a Pandas Series in range [0, 1] in network years shape"""

    max_generation_fraction: pd.Series
    """Maximum generation fraction as a Pandas Series in range [0, 1] in network years shape"""

    def validate(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        Validation procedure checking:
        - if network doesn't contain any generator type and generator type is None


        Method validate runs following validate methods:
        - _validate_base_energy_source

        Args:
            network (Network): Network to which GenerationFraction is to be added.

        Raises:
            NetworkValidatorExceptionGroup: If GenerationFraction is invalid.
        """

        _logger.debug("Validating generation fraction object: %s...", self.name)

        self._validate_types(exception_collector)
        self._validate_energy_type(network, exception_collector)
        self._validate_fraction_series(network, exception_collector)
        self._validate_tags(network, exception_collector)
        _logger.debug("Generation fraction %s validation: Done", self.name)

    def _validate_types(self, exception_collector: ValidationExceptionCollector) -> None:
        for attr, attr_type in [
            ("tag", str),
            ("sub_tag", str),
            ("fraction_type", str),
            ("energy_type", str),
            ("min_generation_fraction", pd.Series),
            ("max_generation_fraction", pd.Series),
        ]:
            self._validate_attribute_type(
                attr=attr,
                attr_type=attr_type,
                exception_collector=exception_collector,
            )

    def _validate_fraction_series(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        for name, fraction_series in (
            ("min_generation_fraction", self.min_generation_fraction),
            ("max_generation_fraction", self.max_generation_fraction),
        ):
            validate_series(
                name=name,
                series=fraction_series,
                length=network.constants.n_years,
                exception_collector=exception_collector,
                values_type=float,
                allow_null=True,
            )
            if not ((fraction_series >= 0.0) & (fraction_series <= 1.0) | fraction_series.isna()).all():
                exception_collector.append(
                    NetworkValidatorException(
                        f"Invalid fraction series '{name}': all passed values must be between 0.0 and 1.0"
                    )
                )

    def _validate_energy_type(self, network: Network, exception_collector: ValidationExceptionCollector) -> None:
        if self.energy_type not in network.energy_types:
            exception_collector.append(
                NetworkValidatorException(
                    f"Energy type {self.energy_type} not found in the "
                    f"Network energy types: {[e for e in network.energy_types]}"
                )
            )

    def _validate_tags(
        self,
        network: Network,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        tags: set[str] = set()
        tags_energy_types: set[str] = set()
        for generator in network.generators.values():
            for tag in generator.tags:
                tags.add(tag)
            tags_energy_types.update(network.generator_types[generator.energy_source_type].energy_types)
        for storage in network.storages.values():
            for tag in storage.tags:
                tags.add(tag)
            tags_energy_types.add(network.storage_types[storage.energy_source_type].energy_type)

        for tag in (self.tag, self.sub_tag):
            if tag not in tags:
                exception_collector.append(
                    NetworkValidatorException(f"Provided tag {tag} not found in any generator or storage in Network.")
                )
        if self.energy_type not in tags_energy_types:
            exception_collector.append(
                NetworkValidatorException(
                    f"Energy type {self.energy_type} do not match to generator or storage in "
                    f"Network related with {self.tag} or {self.sub_tag}"
                )
            )
