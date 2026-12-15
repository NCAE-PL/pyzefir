import logging

import numpy as np
import xarray as xr

from pyzefir.model.exceptions import DisjunctiveValidatorException
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.constraints_builder.builder import (
    PartialConstraintsBuilder,
)
from pyzefir.optimization.linopy.utils import (
    cleaning_data,
    clifford_orthogonality,
    disj_by_method,
    disjunctive_gen_pseudo_bin,
    even_constraints,
    even_odd_validator,
    odd_constraints,
)

_logger = logging.getLogger(__name__)


class DisjunctiveGenerationBuilder(PartialConstraintsBuilder):
    """
    A class for building capacity binding constraints for generators in an energy model.

    This class focuses on creating constraints that ensure generators grouped under
    the same capacity binding name maintain equal capacity across specific time periods.
    It defines a method for ramp-up constraints to enforce this binding.
    """

    def build_constraints(self) -> None:
        """
        Build capacity binding constraints
        """
        _logger.info("Disjunctive generation constraints builder is working...")
        max_local = self._max_local_gen()
        self.binary_disjunctive_generation_constraints(max_local)
        self.binary_disjunctive_capacity_constraints(max_local)
        self.cleaning_disjunctive_generation_constraints(max_local)
        self.fourier_disjunctive_generation_constraints(max_local)
        self.clifford_disjunctive_generation_constraints(max_local)
        _logger.info("Disjunctive generation constraints builder is finished!")

    def binary_disjunctive_generation_constraints(self, max_local: dict) -> None:
        """
        Prevents simultaneous generation of units in a given tag
        Either left units or right units to be used
        """
        by_milp_method = disj_by_method(self.parameters.gen.disjunctive_generation, AllowedSwitchingMethods.milp)
        for tag, unit_data in by_milp_method.items():
            left_idxs, right_idxs = list(unit_data["left"]), list(unit_data["right"])
            upper_value = self._estimate_max_gen(max_local, left_idxs, right_idxs)
            bin_var = self.variables.gen.disj_gen[tag]

            gen_left = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in left_idxs)
            gen_right = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in right_idxs)
            if upper_value != 0:
                self.model.add_constraints(
                    gen_left / upper_value <= bin_var,
                    name=f"{tag}__MILP_GEN_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    gen_right / upper_value + bin_var <= 1.0,
                    name=f"{tag}__MILP_GEN_DISJ_CONSTRAINT_RIGHT",
                )
            else:
                self.model.add_constraints(
                    gen_left == 0.0,
                    name=f"{tag}__MILP_ZERO_GEN_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    gen_right == 0.0,
                    name=f"{tag}__MILP_ZERO_GEN_DISJ_CONSTRAINT_RIGHT",
                )

    def binary_disjunctive_capacity_constraints(self, max_local: dict) -> None:
        """
        Prevents simultaneous non-zero capacity of units in a given tag
        Either left units or right units to be used
        """
        by_milp_method = disj_by_method(self.parameters.gen.disjunctive_capacity, AllowedSwitchingMethods.milp)
        for tag, unit_data in by_milp_method.items():
            left_idxs, right_idxs = list(unit_data["left"]), list(unit_data["right"])
            upper_value = self._estimate_max_gen(max_local, left_idxs, right_idxs)
            bin_var = self.variables.gen.disj_capacity[tag]
            years = self.indices.Y.ii[1:]

            cap_left = sum(self.variables.gen.cap.isel(gen=gen_idx, year=years) for gen_idx in left_idxs)
            cap_right = sum(self.variables.gen.cap.isel(gen=gen_idx, year=years) for gen_idx in right_idxs)

            if upper_value != 0:
                self.model.add_constraints(
                    cap_left / upper_value <= bin_var,
                    name=f"{tag}__MILP_CAPACITY_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    cap_right / upper_value + bin_var <= 1.0,
                    name=f"{tag}__MILP_CAPACITY_DISJ_CONSTRAINT_RIGHT",
                )
            else:
                self.model.add_constraints(
                    cap_left == 0.0,
                    name=f"{tag}__MILP_ZERO_CAPACITY_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    cap_right == 0.0,
                    name=f"{tag}__MILP_ZERO_CAPACITY_DISJ_CONSTRAINT_RIGHT",
                )

    def cleaning_disjunctive_generation_constraints(self, max_local: dict) -> None:
        by_cleaning_method = disj_by_method(self.parameters.gen.disjunctive_generation, "cleaning")
        for tag, unit_data in by_cleaning_method.items():
            left_idxs, right_idxs = list(unit_data["left"]), list(unit_data["right"])
            upper_value = self._estimate_max_gen(max_local, left_idxs, right_idxs)

            bin_driver = disjunctive_gen_pseudo_bin(
                self.parameters.output_path, unit_data, self.indices, self.parameters.precision
            )
            gen_right0, gen_left0 = cleaning_data(driver=bin_driver)

            gen_left = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in left_idxs)
            gen_right = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in right_idxs)

            self.model.add_constraints(
                gen_left <= gen_left0 * upper_value,
                name=f"CLEANING_DISJUNCTIVE_GEN_{tag}_LEFT_CONSTRAINT",
            )

            self.model.add_constraints(
                gen_right <= gen_right0 * upper_value,
                name=f"CLEANING_DISJUNCTIVE_GEN_{tag}_RIGHT_CONSTRAINT",
            )

    def fourier_disjunctive_generation_constraints(self, max_local: dict) -> None:
        for method in AllowedSwitchingMethods.fourier_methods():
            self.fourier_by_method(max_local, method)

    def fourier_by_method(self, max_local: dict, method_name: str) -> None:
        by_method = disj_by_method(self.parameters.gen.disjunctive_generation, method_name)
        for tag, unit_data in by_method.items():
            left_idxs, right_idxs = list(unit_data["left"]), list(unit_data["right"])
            upper_value = self._estimate_max_gen(max_local, left_idxs, right_idxs)
            var_data = self.variables.gen.disj_gen[tag]

            gen_right0, gen_left0 = var_data.xright0, var_data.xleft0

            gen_left = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in left_idxs)
            gen_right = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in right_idxs)

            cn = var_data.cn
            dn = var_data.dn
            c0, d0 = var_data.c0, var_data.d0
            xcd_max = var_data.xbound_max
            nprec = self.parameters.fourier.precision
            beta = np.round(self.parameters.fourier.transform, nprec)
            xbeta = xr.DataArray(beta, dims=["hour", "mod"])
            eps = 10 ** (-nprec)
            relaxation = self.parameters.fourier.relaxation

            if upper_value <= eps:
                self.model.add_constraints(
                    gen_left == 0.0,
                    name=f"{tag}__ZERO_GEN_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    gen_right == 0.0,
                    name=f"{tag}__ZERO_GEN_DISJ_CONSTRAINT_RIGHT",
                )
            else:
                self.model.add_constraints(
                    gen_right / upper_value - gen_right0 <= cn @ xbeta,
                    name=f"{tag}_RIGHT_DISJ_GEN_FOURIER_CONSTRAINT",
                )
                self.model.add_constraints(
                    gen_left / upper_value - gen_left0 <= dn @ xbeta,
                    name=f"{tag}_LEFT_DISJ_GEN_FOURIER_CONSTRAINT",
                )

                if relaxation <= eps:
                    self.model.add_constraints(
                        (c0 * dn).sum("mod") + (d0 * cn).sum("mod") == 0,
                        name=f"{tag}_DISJ_GEN_BASE_FOURIER_CONSTRAINT",
                    )
                else:
                    if relaxation != 1:
                        self.model.add_constraints(
                            (c0 * dn).sum("mod") + (d0 * cn).sum("mod") >= -xcd_max * relaxation,
                            name=f"{tag}_DISJ_GEN_BASE_RELAXATION_MINUS",
                        )
                        self.model.add_constraints(
                            (c0 * dn).sum("mod") + (d0 * cn).sum("mod") <= xcd_max * relaxation,
                            name=f"{tag}_DISJ_GEN_BASE_RELAXATION_PLUS",
                        )

                if method_name in AllowedSwitchingMethods.fourier_even_odd_methods():
                    even_odd_validator(self.indices.H.ord)
                    even = self.indices.H.ord[0::2]
                    odd = self.indices.H.ord[1::2]
                    name = f"{tag}_DISJ_GEN_EVEN_ODD_CONSTRAINT"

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

    def clifford_disjunctive_generation_constraints(self, max_local: dict) -> None:
        for method in AllowedSwitchingMethods.clifford_methods():
            self.clifford_by_method(max_local, method)

    def clifford_by_method(self, max_local: dict, method_name: str) -> None:
        by_method = disj_by_method(self.parameters.gen.disjunctive_generation, method_name)
        for tag, unit_data in by_method.items():
            left_idxs, right_idxs = list(unit_data["left"]), list(unit_data["right"])
            upper_value = self._estimate_max_gen(max_local, left_idxs, right_idxs)
            var_data = self.variables.gen.disj_gen[tag]

            gen_right0, gen_left0 = var_data.xright0, var_data.xleft0

            gen_left = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in left_idxs)
            gen_right = sum(self.variables.gen.gen.isel(gen=gen_idx) for gen_idx in right_idxs)

            if upper_value <= 10 ** (-self.parameters.clifford.precision):
                self.model.add_constraints(
                    gen_left == 0.0,
                    name=f"{tag}__CLIFF_ZERO_GEN_DISJ_CONSTRAINT_LEFT",
                )
                self.model.add_constraints(
                    gen_right == 0.0,
                    name=f"{tag}__CLIFF_ZERO_GEN_DISJ_CONSTRAINT_RIGHT",
                )
            else:
                corr1, corr0 = clifford_orthogonality(
                    model=self.model,
                    method_name=method_name,
                    parameters=self.parameters,
                    var_data=var_data,
                    element_index=tag,
                    element_name="DIS_GEN",
                )

                self.model.add_constraints(
                    gen_right / upper_value - gen_right0 <= corr0,
                    name=f"{tag}_CLIFF_RIGHT_DISJ_GEN_CLIFFORD_CONSTRAINT",
                )
                self.model.add_constraints(
                    gen_left / upper_value - gen_left0 <= corr1,
                    name=f"{tag}_CLIFF_LEFT_DISJ_GEN_CLIFFORD_CONSTRAINT",
                )

    def _estimate_max_gen(self, max_local: dict, left_idxs: list[int], right_idxs: list[int]) -> float:
        max_left = np.array([self._estimate_max_power(idx, max_local) for idx in left_idxs]).max()
        max_right = np.array([self._estimate_max_power(idx, max_local) for idx in right_idxs]).max()
        return max(max_left, max_right)

    def _max_local_gen(self) -> dict[int, float]:
        """max cap for local generators as dictionary
        assumed that fraction = 1 to get max possible value
        """
        res = dict()
        for gen, max_dev in self.parameters.gen.max_device_nom_power.items():
            gen_buses = self.parameters.gen.buses[gen]
            gen_lbs = {self.parameters.bus.lbs_total_mapping[bus] for bus in gen_buses}
            if len(gen_lbs) != 1:
                raise ValueError("Incorrect lbs to bus mapping")
            gen_lbs = list(gen_lbs)[0]
            aggr = self.parameters.lbs.aggr_idx[gen_lbs]
            n_cons = self.parameters.aggr.n_consumers[aggr][1:]
            max_years = (n_cons * max_dev).max()
            max_base = self.parameters.gen.base_cap[gen]
            res[gen] = max(max_years, max_base)
        return res

    def _estimate_max_power(self, gen_idx: int, max_local_dict: dict) -> float:
        tgen_idx = self.parameters.gen.tgen[gen_idx]
        base_cap = self.parameters.gen.base_cap[gen_idx]
        max_global_type = [cap for cap in self.parameters.tgen.max_capacity[tgen_idx] if ~np.isnan(cap)]
        max_global_unit = [cap for cap in self.parameters.gen.unit_max_capacity[gen_idx] if ~np.isnan(cap)]
        max_global = max_global_type + max_global_unit
        if len(max_global):
            max_global = [base_cap] + max_global

        max_local = [max_local_dict[gen_idx]] if gen_idx in max_local_dict else []
        max_cap = max_global + max_local

        if len(max_cap) == 0:
            exception_str = (
                f"Max power of '{self.indices.GEN.mapping[gen_idx]}' "
                f"or type '{self.indices.TGEN.mapping[tgen_idx]}' has not been defined. "
                f"Define max capacity using disjunctive generation"
            )
            raise DisjunctiveValidatorException(exception_str)

        return max(max_cap) * 1.1
