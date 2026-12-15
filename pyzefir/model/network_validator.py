import logging
from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

from pyzefir.model.exceptions import NetworkValidatorException
from pyzefir.model.network import Network, NetworkElementsDict
from pyzefir.model.network_elements import AggregatedConsumer, Bus, Generator, Storage
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector

_logger = logging.getLogger(__name__)


class BasicValidator(ABC):
    @staticmethod
    @abstractmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        pass


class NetworkValidator:
    def __init__(self, network: Network) -> None:
        self.network = network

    def validate(self, exception_collector: ValidationExceptionCollector | None = None) -> None:
        """Collect all global network validation errors into the provided collector."""
        collector = exception_collector if exception_collector is not None else ValidationExceptionCollector()
        _logger.info("Validating network structure...")
        self._validate(
            collector,
            RelativeEmissionLimitsValidation,
            BaseTotalEmissionValidation,
            BaseCapacityValidator,
            NetworkElementsValidation,
            PowerReserveValidation,
            DsrBusesOutValidation,
            DisjunctiveValidator,
        )
        _logger.info("Network structure validation: Done.")
        if exception_collector is None:
            collector.raise_if_any()

    def _validate(
        self,
        exception_collector: ValidationExceptionCollector,
        *validators: type[BasicValidator],
    ) -> None:
        for validator in validators:
            validator.validate(self.network, exception_collector)
        if exception_collector:
            _logger.debug("Got errors validating the network: %s", exception_collector)


class DsrBusesOutValidation(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        buses_out = [bus for lbs in network.local_balancing_stacks.values() for bus in lbs.buses_out.values()]
        exception_collector.extend(
            [
                NetworkValidatorException(
                    f"DSR {bus.dsr_type} could be added to 'out' buses only, but bus {bus.name} is not an 'out' bus."
                )
                for bus in network.buses.values()
                if bus.dsr_type and bus.name not in buses_out
            ]
        )


class PowerReserveValidation(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        if PowerReserveValidation._validate_power_reserves_type(
            network.constants.power_reserves, exception_collector
        ) and set([key for value_dict in network.constants.power_reserves.values() for key in value_dict]):
            generators_with_tags = [
                network.generators[gen_name] for gen_name in network.generators if network.generators[gen_name].tags
            ]
            PowerReserveValidation._validate_power_reserves_tags(network, exception_collector)
            PowerReserveValidation._validate_energy_type_matching(network, generators_with_tags, exception_collector)
        _logger.debug("Power reserves are OK.")

    @staticmethod
    def _validate_power_reserves_type(
        power_reserves: dict[str, dict[str, float]],
        exception_collector: ValidationExceptionCollector,
    ) -> bool:
        if not (
            isinstance(power_reserves, dict)
            and all(
                isinstance(k, str)
                and isinstance(internal_dict, dict)
                and all(isinstance(kk, str) and isinstance(vv, (int, float)) for kk, vv in internal_dict.items())
                for k, internal_dict in power_reserves.items()
            )
        ):
            exception_str = "Power reserve must be type of dict[str, dict[str, float]]."
            _logger.debug(exception_str)
            exception_collector.append(NetworkValidatorException(exception_str))
            return False
        return True

    @staticmethod
    def _validate_energy_type_matching(
        network: Network,
        generators_with_tags: list[Generator],
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        for ee_type, tags in network.constants.power_reserves.items():
            for tag in tags:
                gen_with_tag = [gen for gen in generators_with_tags if tag in gen.tags]
                for gen in gen_with_tag:
                    if ee_type not in network.generator_types[gen.energy_source_type].energy_types:
                        exception_str = (
                            f"Generator: {gen.name} included in the tag: {tag} "
                            f"assigned to a given power reserve does not obtain "
                            f"the type of energy: {ee_type} that is assigned to the given power reserve."
                        )
                        _logger.debug(exception_str)
                        exception_collector.append(NetworkValidatorException(exception_str))

    @staticmethod
    def _validate_power_reserves_tags(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        power_reserve_tags = set(
            [key for value_dict in network.constants.power_reserves.values() for key in value_dict]
        )
        gen_tags = set([tag for gen_name in network.generators for tag in network.generators[str(gen_name)].tags])
        if diff := sorted(power_reserve_tags.difference(gen_tags)):
            exception_str = (
                f"All tags assigned to a given power reserve must be defined and contain only generators,"
                f" but tags {diff} do not assign to generators, were missed or extra added."
            )
            _logger.debug(exception_str)
            exception_collector.append(NetworkValidatorException(exception_str))


class RelativeEmissionLimitsValidation(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        if RelativeEmissionLimitsValidation._validate_relative_emission_limits_types(network, exception_collector):
            RelativeEmissionLimitsValidation._validate_relative_emission_limits(network, exception_collector)
        _logger.debug("Relative emission limits are OK.")

    @staticmethod
    def _validate_relative_emission_limits(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        if not all([e_type in network.constants.relative_emission_limits for e_type in network.emission_types]):
            exception_collector.append(
                NetworkValidatorException(
                    "Emission types in relative emission limits must correspond to the names "
                    "of the emission types listed in structure / Emission Types."
                )
            )
        for (
            e_type_name,
            series,
        ) in network.constants.relative_emission_limits.items():
            if not all([isinstance(v, int | float) for v in series.values]):
                exception_collector.append(
                    NetworkValidatorException(
                        f"In each column corresponding to the emission type, "
                        f"the expected value type is float or int, "
                        f"but for {e_type_name} it's {[type(v) for v in series.values]}."
                    )
                )
            elif not series.dropna().between(0, 1, inclusive="both").all():
                exception_collector.append(
                    NetworkValidatorException(
                        f"In each column corresponding to the emission type, "
                        f"the expected value must be in the range [0,1], "
                        f"but for {e_type_name} it's {str(series.values)}"
                    )
                )
            if len(series) and not pd.isnull(series.values[0]):
                exception_collector.append(
                    NetworkValidatorException(
                        f"Year indices must start with 1 - you cannot specify "
                        f"a base year index with 0 in the column, "
                        f"but for {e_type_name} base index exists in input data."
                    )
                )

    @staticmethod
    def _validate_relative_emission_limits_types(
        network: Network, exception_collector: ValidationExceptionCollector
    ) -> bool:
        if not (
            isinstance(network.constants.relative_emission_limits, dict)
            and all([isinstance(key, str) for key in network.constants.relative_emission_limits])
            and all([isinstance(data, pd.Series) for data in network.constants.relative_emission_limits.values()])
        ):
            exception_str = "Relative emission limits must be type of dict[str, pd.Series]."
            _logger.debug(exception_str)
            exception_collector.append(NetworkValidatorException(exception_str))
            return False
        return True


class BaseTotalEmissionValidation(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        if not (
            isinstance(network.constants.base_total_emission, dict)
            and all([isinstance(key, str) for key in network.constants.base_total_emission])
            and all([isinstance(v, float | int) for v in network.constants.base_total_emission.values()])
        ):
            exception_str = "Base total emission should be type of dict[str, float | int]."
            _logger.debug(exception_str)
            exception_collector.append(NetworkValidatorException(exception_str))
        _logger.debug("Base total emission is OK.")


class NetworkElementsValidation(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        network_elements_dicts = [attr for attr in vars(network).values() if isinstance(attr, NetworkElementsDict)]
        for network_dict in network_elements_dicts:
            for element in network_dict.values():
                element.validate(network, exception_collector)
        _logger.debug("Network elements are OK.")


class BaseCapacityValidator(BasicValidator):
    @staticmethod
    def _match_unit_to_stack(
        unit_dict: NetworkElementsDict[Storage] | NetworkElementsDict[Generator],
        network_buses: NetworkElementsDict[Bus],
        bus_prop: str,
        stack_bus_map: dict[str, set[str]],
        exception_collector: ValidationExceptionCollector,
    ) -> dict[str, str | None]:
        unit_stack_mapping = {}
        for unit in unit_dict.values():
            unit_buses = getattr(unit, bus_prop)
            buses = {b for b in unit_buses if b in network_buses} if isinstance(unit_buses, set) else {unit_buses}
            matching_stacks = set()
            for bus in buses:
                matched_stack = None
                for stack_name, bus_set in stack_bus_map.items():
                    if bus in bus_set:
                        matched_stack = stack_name
                        break
                matching_stacks.add(matched_stack)
            if len(matching_stacks) > 1:
                exception_str = f"Each generator ({unit.name}) must be used exactly in one or zero stacks."
                _logger.debug(exception_str)
                exception_collector.append(NetworkValidatorException(exception_str))
            else:
                unit_stack_mapping[unit.name] = matching_stacks.pop() if matching_stacks else None
        return unit_stack_mapping

    @staticmethod
    def _create_unit_to_stack_mapping(
        network: Network,
        exception_collector: ValidationExceptionCollector,
    ) -> tuple[dict[str, str | None], dict[str, str | None]]:
        stack_buses = {
            stack.name: set().union(*stack.buses.values()) for stack in network.local_balancing_stacks.values()
        }
        gen_stack_mapping = BaseCapacityValidator._match_unit_to_stack(
            unit_dict=network.generators,
            bus_prop="buses",
            network_buses=network.buses,
            stack_bus_map=stack_buses,
            exception_collector=exception_collector,
        )
        stor_stack_mapping = BaseCapacityValidator._match_unit_to_stack(
            unit_dict=network.storages,
            bus_prop="bus",
            network_buses=network.buses,
            stack_bus_map=stack_buses,
            exception_collector=exception_collector,
        )
        return gen_stack_mapping, stor_stack_mapping

    @staticmethod
    def _check_stack_base_cap(
        min_power: float | None,
        max_power: float | None,
        unit_name: str,
        aggr: AggregatedConsumer,
        base_fraction: float,
        base_cap: float,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        if min_power is None or max_power is None:
            exception_collector.append(
                NetworkValidatorException(
                    f"For units ({unit_name}) that are used in a local balancing stack, "
                    "attributes min_device_power and max_device_power must be defined"
                )
            )
        else:
            n_consumer = aggr.n_consumers[0]
            if not (
                (
                    base_fraction * n_consumer * min_power <= base_cap
                    or np.isclose(base_fraction * n_consumer * min_power, base_cap)
                )
                and (
                    base_cap <= base_fraction * n_consumer * max_power
                    or np.isclose(base_cap, base_fraction * n_consumer * max_power)
                )
            ):
                exception_collector.append(
                    NetworkValidatorException(
                        f"In energy source {unit_name}, if base capacity has been defined, "
                        f"the compound inequality must be true with numerical tolerance: "
                        f"base_fraction * n_consumers * min_device_nom_power <= base_capacity <= "
                        f"base_fraction * n_consumers * max_device_nom_power, but it is "
                        f"{base_fraction} * {n_consumer} * {min_power} "
                        f"({base_fraction * n_consumer * min_power}) <= {base_cap} "
                        f"<= {base_fraction} * {n_consumer} * {max_power} "
                        f"({base_fraction * n_consumer * max_power}) instead"
                    )
                )

    @staticmethod
    def _check_base_cap(
        unit_stack_mapping: dict[str, str | None],
        unit_dict: NetworkElementsDict[Generator] | NetworkElementsDict[Storage],
        aggregated_consumers: NetworkElementsDict[AggregatedConsumer],
        stack_aggr_map: dict[str, str],
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        for unit_name, stack in unit_stack_mapping.items():
            unit = unit_dict[unit_name]
            max_power = unit.max_device_nom_power
            min_power = unit.min_device_nom_power
            base_cap = unit.unit_base_cap
            if base_cap is None:
                exception_collector.append(
                    NetworkValidatorException(f"Base capacity for unit {unit_name} is not defined")
                )
            elif stack is not None:
                aggr = aggregated_consumers[stack_aggr_map[stack]]
                base_fraction = aggr.stack_base_fraction[stack]
                BaseCapacityValidator._check_stack_base_cap(
                    min_power=min_power,
                    max_power=max_power,
                    unit_name=unit_name,
                    aggr=aggr,
                    base_fraction=base_fraction,
                    base_cap=base_cap,
                    exception_collector=exception_collector,
                )
            else:
                if min_power is not None or max_power is not None:
                    exception_collector.append(
                        NetworkValidatorException(
                            f"For units ({unit_name}) that are not used in a local balancing stack, "
                            "attributes min_device_power and max_device_power must not be defined"
                        )
                    )

    @staticmethod
    def _create_stack_aggr_map(
        aggregated_consumers: NetworkElementsDict[AggregatedConsumer],
        exception_collector: ValidationExceptionCollector,
    ) -> dict[str, str]:
        stack_aggr_map = {}
        for aggr in aggregated_consumers.values():
            for stack in aggr.available_stacks:
                if stack in stack_aggr_map:
                    exception_str = f"Stack {stack} is connected to more than one aggregated consumer"
                    _logger.debug(exception_str)
                    exception_collector.append(NetworkValidatorException(exception_str))
                stack_aggr_map[stack] = aggr.name
        return stack_aggr_map

    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        (
            gen_stack_mapping,
            stor_stack_mapping,
        ) = BaseCapacityValidator._create_unit_to_stack_mapping(network, exception_collector)
        stack_aggr_map = BaseCapacityValidator._create_stack_aggr_map(network.aggregated_consumers, exception_collector)
        BaseCapacityValidator._check_base_cap(
            unit_stack_mapping=gen_stack_mapping,
            unit_dict=network.generators,
            aggregated_consumers=network.aggregated_consumers,
            stack_aggr_map=stack_aggr_map,
            exception_collector=exception_collector,
        )
        BaseCapacityValidator._check_base_cap(
            unit_stack_mapping=stor_stack_mapping,
            unit_dict=network.storages,
            aggregated_consumers=network.aggregated_consumers,
            stack_aggr_map=stack_aggr_map,
            exception_collector=exception_collector,
        )


class GeneratorCapacityCostValidator(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        """
        If generator_capacity_cost is set to 'netto', all generator_types must have exactly
        one energy type, if it is set to 'brutto' - no restrictions.
        """
        if network.constants.generator_capacity_cost == "netto":
            for generator_type in network.generator_types.values():
                if len(generator_type.energy_types) > 1:
                    exception_collector.append(
                        NetworkValidatorException(
                            f"generator type '{generator_type.name}' have more than one energy "
                            f"type defined, but generator_capacity_cost "
                            f"parameter is set to '{network.constants.generator_capacity_cost}'; if you want to "
                            "have generator types with more than one energy type, please set generator_capacity_cost "
                            "to 'brutto'"
                        )
                    )


class DisjunctiveValidator(BasicValidator):
    @staticmethod
    def validate(network: Network, exception_collector: ValidationExceptionCollector) -> None:
        for is_generation in (True, False):
            not_none_filter = dict()
            for gen_name, gen_data in network.generators.items():
                dis_data = gen_data.disjunctive_generation if is_generation else gen_data.disjunctive_capacity
                if dis_data is not None:
                    not_none_filter[gen_name] = dis_data

            tags = {disj_data["tag"] for gen, disj_data in not_none_filter.items()}
            for tag in tags:
                tag_filtered = {k: v for k, v in not_none_filter.items() if v["tag"] == tag}
                DisjunctiveValidator._check_disj_labels(tag, tag_filtered, exception_collector)
                DisjunctiveValidator._check_method(tag, tag_filtered, is_generation, exception_collector)
                DisjunctiveValidator._check_left_right_labels(tag, tag_filtered, exception_collector)
                DisjunctiveValidator._check_method_and_tags(tag, tag_filtered, exception_collector)

    @staticmethod
    def _check_disj_labels(
        tag_name: str, tag_filtered: dict, exception_collector: ValidationExceptionCollector
    ) -> None:
        """check if label name  is correct"""
        for gen, gen_data in tag_filtered.items():
            lab = gen_data["label"]
            if lab not in ("left", "right"):
                exception_str = (
                    f"Disjunctive generation: for unit {gen} in tag '{tag_name}' generation label '{lab}'"
                    f" is not 'left' or 'right' "
                )
                exception_collector.append(NetworkValidatorException(exception_str))

    @staticmethod
    def _check_method(
        tag_name: str,
        tag_filtered: dict,
        is_generation: bool,
        exception_collector: ValidationExceptionCollector,
    ) -> None:
        """check if method name is correct"""
        allowed_methods = (
            AllowedSwitchingMethods.all_members() if is_generation else AllowedSwitchingMethods.power_methods()
        )
        allowed_methods += [None]
        feature_name = "generation" if is_generation else "power"
        for gen, gen_data in tag_filtered.items():
            method = gen_data["method"]
            if method not in allowed_methods:
                exception_str = (
                    f"Disjunctive {feature_name}: for unit {gen} in tag '{tag_name}' the method '{method}'"
                    f" is not allowed"
                )
                exception_collector.append(NetworkValidatorException(exception_str))

    @staticmethod
    def _check_left_right_labels(
        tag_name: str, tag_filtered: dict, exception_collector: ValidationExceptionCollector
    ) -> None:
        """check if a rag contains non-zero number of left and right units"""
        left = {gen_name for gen_name, gen_data in tag_filtered.items() if gen_data["label"] == "left"}
        right = {gen_name for gen_name, gen_data in tag_filtered.items() if gen_data["label"] == "right"}
        if len(left) == 0:
            exception_str = f"Disjunctive generation: no 'left' units for tag '{tag_name}' "
            exception_collector.append(NetworkValidatorException(exception_str))
        if len(right) == 0:
            exception_str = f"Disjunctive generation: no 'right' units for tag '{tag_name}' "
            exception_collector.append(NetworkValidatorException(exception_str))

    @staticmethod
    def _check_method_and_tags(
        tag_name: str, tag_filtered: dict, exception_collector: ValidationExceptionCollector
    ) -> None:
        """one method for ech tag"""
        methods = list({v["method"] for v in tag_filtered.values()})
        if len(methods) != 1:
            exception_str = f"For tag {tag_name} the number of methods is {len(methods)}"
            exception_collector.append(NetworkValidatorException(exception_str))
