import logging

import numpy as np
import xarray as xr

from pyzefir.model.exceptions import StorageValidatorException
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.constraints_builder.builder import (
    PartialConstraintsBuilder,
)
from pyzefir.optimization.linopy.utils import (
    cleaning_data,
    clifford_orthogonality,
    even_constraints,
    even_odd_validator,
    odd_constraints,
    st_pseudo_bin,
)

_logger = logging.getLogger(__name__)


class StorageConstraintsBuilder(PartialConstraintsBuilder):
    """
    Class for building storage constraints.

    This class constructs various constraints related to energy storage
    systems in an energy management model. It is responsible for ensuring
    that the state of charge, generation limits, balance, and loading cycles
    adhere to specified bounds and definitions.
    """

    def build_constraints(self) -> None:
        """
        Builds constraints including:
        - state of charge upper bound constraints
        - generation upper bound constraints
        - balance upper bound constraints
        - state of charge definition constraints
        - loading cycles constraints
        """
        _logger.info("Storage constraints builder is working...")
        self.state_of_charge_upper_bound()
        self.generation_upper_bound()
        self.balance_upper_bound()
        self.boundary_state_of_charge_values()
        self.state_of_charge_definition()
        self.loading_cycles()
        self.advanced_storage_constraints()
        _logger.info("Storage constraints builder is finished!")

    def advanced_storage_constraints(self) -> None:
        if len(self.parameters.stor.advanced_methods):
            lbs_max_params = self._max_local_stor()
            self.milp_correction_constraints(lbs_max_params)
            self.cleaning_correction_constraints(lbs_max_params)
            self.fourier_storage_correction_constraints(lbs_max_params)
            self.clifford_storage_correction_constraints(lbs_max_params)

    def state_of_charge_upper_bound(self) -> None:
        """
        Adds state of charge upper bound constraints per storage unit.

        Ensures that the state of charge does not exceed the maximum capacity
        of the storage unit multiplied by its power utilization.
        """
        for st_idx, st_name in self.indices.STOR.mapping.items():
            state_of_charge = self.variables.stor.soc.isel(stor=st_idx)
            capacity = self.variables.stor.cap.isel(stor=st_idx)
            power_utilization = self.parameters.tstor.power_utilization[self.parameters.stor.tstor[st_idx]]

            self.model.add_constraints(
                state_of_charge <= capacity * power_utilization,
                name=f"{st_name}_STATE_OF_CHARGE_UPPER_BOUND_CONSTRAINT",
            )
        _logger.debug("Build state of charge upper bound constraint: Done")

    def generation_upper_bound(self) -> None:
        """
        Adds generation upper bound constraints per generator.

        Ensures that generation from the storage unit does not exceed the
        available state of charge.
        """
        self.model.add_constraints(
            self.variables.stor.gen <= self.variables.stor.soc,
            name="STOR_GENERATION_UPPER_BOUND_CONSTRAINT",
        )
        _logger.debug("Build generation upper bound constraint: Done")

    def balance_upper_bound(self) -> None:
        """
        Adds balance upper bounds constraints per storage unit.

        Ensures that the sum of generation and load does not exceed the
        nominal power capacity of the storage unit.
        """
        for st_idx, st_name in self.indices.STOR.mapping.items():
            generation = self.expr.gen_netto_st(st_idx)
            load = self.variables.stor.load.isel(stor=st_idx)
            nom_p = self.expr.p_inst_st(st_idx)

            self.model.add_constraints(
                generation + load <= nom_p,
                name=f"{st_name}_BALANCE_UPPER_BOUND_CONSTRAINT",
            )
        _logger.debug("Build balance upper bound constraint: Done")

    def boundary_state_of_charge_values(self) -> None:
        """
        Adds boundary state of charge value constraints.

        Ensures that the state of charge is equal to 0 at the start of the
        first hour of the year and the last hour of the last year.
        """
        for st_idx, st_name in self.indices.STOR.mapping.items():
            self.model.add_constraints(
                self.variables.stor.soc.isel(stor=st_idx, hour=0, year=0) == 0,
                name=f"{st_name}_INITIAL_STATE_OF_CHARGE_CONSTRAINT",
            )
            self.model.add_constraints(
                self.variables.stor.soc.isel(stor=st_idx, hour=-1, year=-1) == 0,
                name=f"{st_name}_END_STATE_OF_CHARGE_CONSTRAINT",
            )
        _logger.debug("Build boundary state of charge values constraint: Done")

    def loading_cycles(self) -> None:
        """
        Adds loading cycles constraints.

        Ensures that the state of charge is equal to 0 at specified intervals
        defined by the loading cycles.
        """
        for st_idx, st_name in self.indices.STOR.mapping.items():
            cycle_len = self.parameters.stor.cycle_len[st_idx]
            if cycle_len is None:
                continue
            periods = np.array([[h, y] for y in self.indices.Y.ord for h in self.indices.H.ord])[::cycle_len]
            for period in periods:
                hour, year = period
                self.model.add_constraints(
                    self.variables.stor.soc.isel(stor=st_idx, hour=hour, year=year) == 0,
                    name=f"{st_name}_HOUR={hour}_YEAR={year}_LOADING_CYCLES_CONSTRAINT",
                )
        _logger.debug("Build loading cycles constraint: Done")

    def state_of_charge_definition(self) -> None:
        """
        Adds state of charge definition constraints.

        Defines the relationship between the state of charge, generation,
        load, and energy loss over time, ensuring the correct update of
        state of charge.
        """
        for st_idx, _st_name in self.indices.STOR.mapping.items():
            soc = self.variables.stor.soc.isel(stor=st_idx)
            gen = self.variables.stor.gen.isel(stor=st_idx)
            load_netto_expr = self.expr.load_netto_st(st_idx)
            type_dict = self.parameters.stor.tstor
            e_loss = self.parameters.tstor.energy_loss[type_dict[st_idx]]

            self.model.add_constraints(
                soc.isel(hour=slice(1, None, None))
                == (1 - e_loss) * soc.isel(hour=slice(None, -1, None))
                - gen.isel(hour=slice(None, -1, None))
                + load_netto_expr.isel(hour=slice(None, -1, None)),
            )

            self.model.add_constraints(
                soc.isel(hour=0, year=slice(1, None, None))
                == (1 - e_loss) * soc.isel(hour=-1, year=slice(None, -1, None))
                - gen.isel(hour=-1, year=slice(None, -1, None))
                + load_netto_expr.isel(hour=-1, year=slice(None, -1, None)),
            )
        _logger.debug("Build state of charge definition constraint: Done")

    def milp_correction_constraints(self, lbs_max_params: dict) -> None:
        """
        Adds Mixed Integer Linear Programming (MILP) correction constraints to the model
        for storage units.

        This method iterates through binary variables associated with each storage unit
        and applies two constraints:

        1. **Generation constraint**: Ensures that the generation output of the storage unit
        is bounded by a large upper value scaled by the corresponding binary variable.
        This effectively enforces that generation is active only when the binary variable
        is set to 1.

        2. **Load constraint**: Ensures that the sum of load and the scaled binary variable
        is also bounded by the upper value. This constrains the load behavior of the storage
        unit, depending on whether the binary variable is active (1) or inactive (0).

        Constraints are named according to the storage index (e.g., `"{storage_idx}_FIX_MILP_GEN_CONSTRAINT"`
        for generation and `"{storage_idx}_FIX_MILP_LOAD_CONSTRAINT"` for load) for better traceability.

        Returns:
            None
        """
        for (
            storage_idx,
            storage_type_idx,
        ), binary_variables in self.variables.stor.milp_bin.items():
            load = self.variables.stor.load.isel(stor=storage_idx)
            generation = self.expr.gen_netto_st(st_idx=storage_idx)
            upper_value = self._estimate_max_power(
                storage_idx=storage_idx,
                storage_type_idx=storage_type_idx,
                max_local_dict=lbs_max_params,
            )
            if upper_value != 0:
                self.model.add_constraints(
                    generation / upper_value <= binary_variables,
                    name=f"{storage_idx}__MILP_GEN_CONSTRAINT",
                )
                self.model.add_constraints(
                    load / upper_value + binary_variables <= 1.0,
                    name=f"{storage_idx}__MILP_LOAD_CONSTRAINT",
                )
            else:
                self.model.add_constraints(
                    generation == 0.0,
                    name=f"{storage_idx}__MILP_GEN_CONSTRAINT",
                )
                self.model.add_constraints(
                    load == 0.0,
                    name=f"{storage_idx}__MILP_LOAD_CONSTRAINT",
                )
        _logger.debug("Build milp constraints: Done")

    def cleaning_correction_constraints(self, lbs_max_params: dict) -> None:
        """primitive method of two steps iterative procedure pretending the use
        of binary variables
        Previous optimization results are required"""
        storage_idxs = {
            idx for idx, met in self.parameters.stor.advanced_methods.items() if met == AllowedSwitchingMethods.cleaning
        }
        for storage_idx in storage_idxs:
            storage_type_idx = self.parameters.stor.tstor[storage_idx]
            storage_name = self.indices.STOR.mapping[storage_idx]
            gen_eff = self.parameters.stor.gen_eff[storage_idx]
            load = self.variables.stor.load.isel(stor=storage_idx)
            gen = self.variables.stor.gen.isel(stor=storage_idx)

            upper_value = self._estimate_max_power(
                storage_idx=storage_idx,
                storage_type_idx=storage_type_idx,
                max_local_dict=lbs_max_params,
            )

            bin_driver = st_pseudo_bin(
                self.parameters.output_path, storage_name, gen_eff, eps=self.parameters.precision
            )
            load0, gen0 = cleaning_data(driver=bin_driver)

            self.model.add_constraints(
                gen <= gen0 * upper_value,
                name=f"{storage_idx}_PSEUDO_BIN_GEN_CONSTRAINT",
            )

            self.model.add_constraints(
                load <= load0 * upper_value,
                name=f"{storage_idx}_PSEUDO_BIN_LOAD_CONSTRAINT",
            )

    def fourier_storage_correction_constraints(self, max_local: dict) -> None:
        for method in AllowedSwitchingMethods.fourier_methods():
            self.fourier_storage_by_method(max_local, method)
        _logger.debug("Build Fourier storage constraints: Done")

    def clifford_storage_correction_constraints(self, max_local: dict) -> None:
        for method in AllowedSwitchingMethods.clifford_methods():
            self.clifford_storage_by_method(max_local, method)
        _logger.debug("Build Clifford storage constraints: Done")

    def fourier_storage_by_method(self, lbs_max_params: dict, method_name: str) -> None:
        storage_idxs = {idx for idx, met in self.parameters.stor.advanced_methods.items() if met == method_name}
        for storage_idx in storage_idxs:
            storage_type_idx = self.parameters.stor.tstor[storage_idx]
            load = self.variables.stor.load.isel(stor=storage_idx)
            gen = self.variables.stor.gen.isel(stor=storage_idx)
            nprec = self.parameters.fourier.precision
            eps = 10 ** (-nprec)
            numpy_beta = np.round(self.parameters.fourier.transform, nprec)

            beta = xr.DataArray(numpy_beta, dims=["hour", "mod"])
            relaxation = self.parameters.fourier.relaxation

            lamb = self._estimate_max_power(
                storage_idx=storage_idx,
                storage_type_idx=storage_type_idx,
                max_local_dict=lbs_max_params,
            )

            var_data = self.variables.stor.fourier[method_name][(storage_idx, storage_type_idx)]
            cn, dn = var_data.cn, var_data.dn
            c0, d0 = var_data.c0, var_data.d0
            load0, gen0 = var_data.xload0, var_data.xgen0
            xcd_max = var_data.xbound_max

            if lamb <= eps:
                self.model.add_constraints(gen == 0, name=f"{storage_idx}_GEN_OFF")
                self.model.add_constraints(load == 0, name=f"{storage_idx}_LOAD_OFF")
            else:
                self.model.add_constraints(
                    gen / lamb - gen0 <= dn @ beta,
                    name=f"{storage_idx}_FOURIER_GEN_CONSTRAINT",
                )
                self.model.add_constraints(
                    load / lamb - load0 <= cn @ beta,
                    name=f"{storage_idx}_FOURIER_LOAD_CONSTRAINT",
                )

                if relaxation <= eps:
                    self.model.add_constraints(
                        (dn * c0).sum("mod") + (cn * d0).sum("mod") == 0,
                        name=f"{storage_idx}_STOR_LINEARIZATION",
                    )
                else:
                    if relaxation != 1:
                        self.model.add_constraints(
                            (dn * c0).sum("mod") + (cn * d0).sum("mod") >= -xcd_max * relaxation,
                            name=f"{storage_idx}_STOR_LINEARIZATION+",
                        )
                        self.model.add_constraints(
                            (dn * c0).sum("mod") + (cn * d0).sum("mod") <= xcd_max * relaxation,
                            name=f"{storage_idx}_STOR_LINEARIZATION-",
                        )

                if method_name in AllowedSwitchingMethods.fourier_even_odd_methods():
                    even_odd_validator(self.indices.H.ord)
                    even = self.indices.H.ord[0::2]
                    odd = self.indices.H.ord[1::2]
                    name = f"{storage_idx}_STORAGE_EVEN_ODD_CONSTRAINT"

                    if method_name == AllowedSwitchingMethods.even:
                        even_constraints(
                            model=self.model,
                            cn=cn,
                            dn=dn,
                            even=even,
                            odd=odd,
                            name=name,
                        )

                    elif method_name == AllowedSwitchingMethods.odd:
                        odd_constraints(
                            model=self.model,
                            cn=cn,
                            dn=dn,
                            even=even,
                            odd=odd,
                            name=name,
                        )

    def clifford_storage_by_method(self, lbs_max_params: dict, method_name: str) -> None:
        storage_idxs = {idx for idx, met in self.parameters.stor.advanced_methods.items() if met == method_name}
        for storage_idx in storage_idxs:
            storage_type_idx = self.parameters.stor.tstor[storage_idx]
            load = self.variables.stor.load.isel(stor=storage_idx)
            gen = self.variables.stor.gen.isel(stor=storage_idx)

            lamb = self._estimate_max_power(
                storage_idx=storage_idx,
                storage_type_idx=storage_type_idx,
                max_local_dict=lbs_max_params,
            )
            var_data = self.variables.stor.clifford[method_name][(storage_idx, storage_type_idx)]
            load0, gen0 = var_data.xload0, var_data.xgen0

            if lamb <= 10 ** (-self.parameters.clifford.precision):
                self.model.add_constraints(gen == 0, name=f"{storage_idx}_GEN_OFF")
                self.model.add_constraints(load == 0, name=f"{storage_idx}_LOAD_OFF")
            else:
                corr1, corr0 = clifford_orthogonality(
                    model=self.model,
                    method_name=method_name,
                    parameters=self.parameters,
                    var_data=var_data,
                    element_index=storage_idx,
                    element_name="STOR",
                )

                self.model.add_constraints(
                    load / lamb - load0 <= corr0,
                    name=f"{storage_idx}_CLIFFORD_LOAD_CONSTRAINT",
                )
                self.model.add_constraints(
                    gen / lamb - gen0 <= corr1,
                    name=f"{storage_idx}_CLIFFORD_GEN_CONSTRAINT",
                )

    def _max_local_stor(self) -> dict[int, float]:
        """max cap for local storages as dictionary
        assumed that fraction = 1 to get max possible value
        """
        res = dict()
        for stor, max_dev in self.parameters.stor.max_device_nom_power.items():
            stor_bus = self.parameters.stor.bus[stor]
            stor_lbs = self.parameters.bus.lbs_total_mapping[stor_bus]
            aggr = self.parameters.lbs.aggr_idx[stor_lbs]
            n_cons = self.parameters.aggr.n_consumers[aggr][1:]
            max_years = (n_cons * max_dev).max()
            max_base = self.parameters.stor.base_cap[stor]
            res[stor] = max(max_years, max_base)
        return res

    def _estimate_max_power(self, storage_idx: int, storage_type_idx: int, max_local_dict: dict) -> float:
        base_cap = self.parameters.stor.base_cap[storage_idx]
        max_global_type = [cap for cap in self.parameters.tstor.max_capacity[storage_type_idx] if ~np.isnan(cap)]
        max_global_unit = [cap for cap in self.parameters.stor.unit_max_capacity[storage_idx] if ~np.isnan(cap)]
        max_global = max_global_type + max_global_unit
        if len(max_global):
            max_global = [base_cap] + max_global

        max_local = [max_local_dict[storage_idx]] if storage_idx in max_local_dict else []
        max_cap = max_global + max_local

        if len(max_cap) == 0:
            exception_str = (
                f"Max power of '{self.indices.STOR.mapping[storage_idx]}' "
                f"or type '{self.indices.TSTOR.mapping[storage_type_idx]}' has not been defined. "
                f"Define max capacity using advanced storage methods"
            )
            raise StorageValidatorException(exception_str)

        return self.parameters.stor.p2cap[storage_idx] * max(max_cap) * 1.1
