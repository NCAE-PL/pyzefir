import copy
from collections import defaultdict
from collections.abc import Iterable
from itertools import product

import numpy as np
import xarray as xr
from linopy import Model, Variable

from pyzefir.model.network import Network
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import (
    OptimizationParameters,
)
from pyzefir.optimization.linopy.preprocessing.variables import VariableGroup
from pyzefir.optimization.linopy.preprocessing.variables.demand_chunks import (
    create_dch_vars,
)
from pyzefir.optimization.linopy.preprocessing.variables.utils import (
    add_binary_y_variable,
    add_h_y_variable,
    add_real_h_y_variable,
)
from pyzefir.optimization.linopy.utils import (
    CliffDisjGenVar,
    DisjGenVar,
    disj_by_method,
    disjunctive_gen_pseudo_bin,
    extra_correction_parameters,
    get_dual_c0_d0,
    prepare_clifford_initial_data,
    prepare_initial_data,
    xr_matrix,
)


class GeneratorVariables(VariableGroup):
    """
    Class representing the generator variables.

    This class encapsulates the variables related to generators in the energy
    network, including generation amounts, capacities, and changes in capacities
    over time. These variables are critical for modeling the performance and
    constraints of various generator types in response to energy demands.
    """

    def __init__(
        self,
        model: Model,
        indices: Indices,
        network: Network,
        parameters: OptimizationParameters,
    ) -> None:
        """
        Initializes a new instance of the class.

        Args:
            - model (Model): The optimization model to which the variables will be added.
            - indices (Indices): The indices used for mapping generator and year parameters.
            - network (Network): The network representation that includes generator details
              and relationships with demand chunks.
        """
        self.gen = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.GEN), len(indices.H), len(indices.Y)), 0),
                dims=["gen", "hour", "year"],
                coords=[indices.GEN.ii, indices.H.ii, indices.Y.ii],
                name="gen",
            ),
            name="G_GEN",
        )
        """ generation """
        self.gen_et = self._create_generation_variable(network, indices, model, "GEN_ET")

        self.gen_reserve_et = self._create_gen_et_reserve(network, indices, model)
        """ frozen part of generation associated with power reserve"""

        """ generation to cover demand chunks """
        self.gen_dch = create_dch_vars(
            model=model,
            demand_chunks=network.demand_chunks,
            energy_sources=network.generators,
            indices=indices,
            energy_source_ii=indices.GEN,
            var_name="G_DEM_CH",
        )
        """ energy_type -> dump[energy_type] """
        disabled_dump_idxs = {
            gen_idx
            for gen_idx in network.generators
            if network.generator_types[network.generators[gen_idx].energy_source_type].disable_dump_energy
        }
        self.dump_et = self._create_generation_variable(network, indices, model, "DUMP_ET", disabled_dump_idxs)
        """ capacity """
        self.cap = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.GEN), len(indices.Y)), 0),
                dims=["gen", "year"],
                coords=[indices.GEN.ii, indices.Y.ii],
            ),
            name="G_CAP",
        )
        non_aggr_gen_idx = set(indices.GEN.mapping.keys()) - {
            aggr_gen_idx for aggr_gen_idxs in indices.aggr_gen_map.values() for aggr_gen_idx in aggr_gen_idxs
        }
        indexes = list(product(non_aggr_gen_idx, indices.Y.ord))
        """ capacity increase """
        self.cap_plus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes), 0),
                dims=["index"],
                coords=dict(index=np.array(indexes, dtype="i,i")),
            ),
            name="G_CAP_PLUS",
        )
        self.cap_minus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes) * len(indices.Y), 0),
                dims=["index"],
                coords=dict(
                    index=np.array(
                        [index + (year,) for index, year in product(indexes, indices.Y.ii)],
                        dtype="i,i,i",
                    ),
                ),
            ),
            name="G_CAP_MINUS",
        )
        self.cap_base_minus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes), 0),
                dims=["index"],
                coords=dict(index=np.array(indexes, dtype="i,i")),
            ),
            name="G_CAP_BASE_MINUS",
        )
        """ base capacity decrease """

        self.disj_gen = GeneratorVariables._create_dis_gen_variables(
            model=model,
            indices=indices,
            parameters=parameters,
        )

        self.disj_capacity = GeneratorVariables._create_dis_capacity_variables(
            model=model,
            indices=indices,
            parameters=parameters,
        )

    @staticmethod
    def _create_generation_variable(
        network: Network,
        indices: Indices,
        model: Model,
        var_name: str,
        exception: Iterable | None = None,
    ) -> dict[int, dict[str, Variable]]:
        """
        Create generation variable. (gen_idx -> energy_type -> Var[h, y])

        Args:
            - network (Network): network representation of the model
            - indices (Indices): indices of the new variable
            - model (Model): model
            - var_name (str): name of the variable

        Returns:
            - dict[int, dict[str, Variable]]: dict of created variables
        """
        result: defaultdict[int, dict[str, Variable]] = defaultdict(dict)
        for gen_obj in network.generators.values():
            if exception is None or gen_obj.name not in exception:
                gen_idx = indices.GEN.inverse[gen_obj.name]
                for et in network.generator_types[gen_obj.energy_source_type].energy_types:
                    result[gen_idx][et] = add_h_y_variable(model, indices, var_name=f"{var_name}_{gen_obj.name}_{et}")
        return dict(result)

    @staticmethod
    def _create_gen_et_reserve(
        network: Network,
        indices: Indices,
        model: Model,
    ) -> dict[int, dict[int, dict[str, Variable]]]:
        """
        Create generation variable for reserves, which maps tag_idx to gen_idx to energy_type to Var[h, y].
        The reason for this is the fact, that every power reserve "frozen generation" is determined by tag idx
        generator idx and energy type.

        Args:
            - network (Network): network representation of the model
            - indices (Indices): indices of the new variable
            - model (Model): model

        Returns:
            - dict[int, dict[int, dict[str, Variable]]]: dict of created variables
        """
        result: dict[int, dict[int, dict[str, Variable]]] = defaultdict(lambda: defaultdict(dict))
        for gen_name, gen_obj in network.generators.items():
            gen_idx = indices.GEN.inverse[gen_name]
            for et, power_reserve_data in network.constants.power_reserves.items():
                for tag in power_reserve_data:
                    if tag in gen_obj.tags:
                        result[indices.TAGS.inverse[tag]][gen_idx][et] = add_h_y_variable(
                            model,
                            indices,
                            var_name=f"GEN_RESERVE_ET_{tag}_{gen_obj.name}_{et}",
                        )
        return result

    @staticmethod
    def _create_dis_gen_variables(model: Model, indices: Indices, parameters: OptimizationParameters) -> dict:
        res = dict()
        milp_tags_to_units = disj_by_method(parameters.gen.disjunctive_generation, AllowedSwitchingMethods.milp)
        for tag in milp_tags_to_units:
            res[tag] = add_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"DISJUNCTIVE_GEN_TAG_{tag}_bin",
                use_binary=True,
            )

        for method in AllowedSwitchingMethods.fourier_methods():
            res.update(
                GeneratorVariables._fourier_disjunctive_var_and_data(
                    model=model,
                    indices=indices,
                    parameters=parameters,
                    method_name=method,
                )
            )

        for method in AllowedSwitchingMethods.clifford_methods():
            res.update(
                GeneratorVariables._clifford_disjunctive_var_and_data(
                    model=model,
                    indices=indices,
                    parameters=parameters,
                    method_name=method,
                )
            )
        return res

    @staticmethod
    def _create_dis_capacity_variables(model: Model, indices: Indices, parameters: OptimizationParameters) -> dict:
        res = dict()
        milp_tags_to_units = disj_by_method(parameters.gen.disjunctive_capacity, AllowedSwitchingMethods.milp)
        for tag in milp_tags_to_units:
            res[tag] = add_binary_y_variable(
                model=model,
                indices=indices,
                var_name=f"DISJUNCTIVE_CAPACITY_TAG_{tag}_bin",
            )
        return res

    @staticmethod
    def _fourier_disjunctive_var_and_data(
        model: Model,
        indices: Indices,
        parameters: OptimizationParameters,
        method_name: str,
    ) -> dict:
        res = dict()
        eps = 10 ** (-parameters.fourier.precision)
        filtered_by_method = disj_by_method(parameters.gen.disjunctive_generation, method_name)
        for tag, unit_data in filtered_by_method.items():
            bin_driver = disjunctive_gen_pseudo_bin(parameters.output_path, unit_data, indices, eps=eps)
            correction = parameters.fourier.correction
            if method_name == AllowedSwitchingMethods.simple_linearization and correction >= 1:
                correction *= 0.01

            xright0, xleft0, c0, d0, xbound_c0, xbound_d0, xcd_max = prepare_initial_data(
                transform=parameters.fourier.transform_transpose,
                correction=correction,
                driver=bin_driver,
                vec_prec=parameters.fourier.vec_precision,
            )

            disj_gen_c = add_real_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"tag_{tag}_method_{method_name}_disj_gen_c",
                lower_bound=-xbound_c0,
                upper_bound=xbound_c0,
            )
            disj_gen_d = add_real_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"tag_{tag}_method_{method_name}_disj_gen_d",
                lower_bound=-xbound_d0,
                upper_bound=xbound_d0,
            )

            res[tag] = DisjGenVar(
                cn=disj_gen_c,
                dn=disj_gen_d,
                xleft0=xleft0,
                xright0=xright0,
                c0=c0,
                d0=d0,
                xbound_c0=xbound_c0,
                xbound_d0=xbound_d0,
                xbound_max=xcd_max,
            )

        return res

    @staticmethod
    def _clifford_disjunctive_var_and_data(
        model: Model,
        indices: Indices,
        parameters: OptimizationParameters,
        method_name: str,
    ) -> dict:
        res = dict()
        eps = 10 ** (-parameters.clifford.precision)
        filtered_by_method = disj_by_method(parameters.gen.disjunctive_generation, method_name)

        for tag, unit_data in filtered_by_method.items():
            bin_driver = disjunctive_gen_pseudo_bin(parameters.output_path, unit_data, indices, eps=eps)

            gamma1, gamma0 = copy.deepcopy(parameters.clifford.gamma1), copy.deepcopy(parameters.clifford.gamma0)
            if method_name == AllowedSwitchingMethods.clifford2:
                gamma1, gamma0 = gamma0, gamma1

            right0, left0, xbound_c0, xbound_d0, xbound_max = prepare_clifford_initial_data(
                inv_transform1=gamma1,
                inv_transform0=gamma0,
                correction=parameters.clifford.correction,
                driver=bin_driver,
                prec=parameters.clifford.precision,
            )

            dual_c, dual_d = get_dual_c0_d0(
                transform1=gamma1, transform0=gamma0, x0=right0, y0=left0, prec=parameters.clifford.vec_precision
            )

            cliff_disj_gen_c, cliff_disj_gen_d = None, None
            if bool(parameters.clifford.correction):
                if parameters.clifford.extended:
                    cliff_disj_gen_c = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"tag_{tag}_method_{method_name}_cliff_disj_gen_c",
                        lower_bound=-xbound_c0,
                        upper_bound=xbound_c0,
                    )
                    cliff_disj_gen_d = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"tag_{tag}_method_{method_name}_cliff_disj_gen_d",
                        lower_bound=-xbound_d0,
                        upper_bound=xbound_d0,
                    )
                else:
                    cliff_disj_gen_c = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"tag_{tag}_method_{method_name}_cliff_disj_gen_c",
                        lower_bound=-xbound_max,
                        upper_bound=xbound_max,
                    )

            cliff_disj_gen_e, dual_e = None, None
            cliff_disj_gen_f, dual_f = None, None
            if bool(parameters.clifford.extra_correction):
                gamma_beta = (
                    -parameters.clifford.gamma_beta
                    if method_name == AllowedSwitchingMethods.clifford2
                    else parameters.clifford.gamma_beta
                )
                extra_bound, dual_e, dual_f = extra_correction_parameters(
                    transform1=gamma_beta,
                    transform0=parameters.clifford.beta,
                    driver=bin_driver,
                    correction=parameters.clifford.extra_correction,
                    prec=parameters.clifford.vec_precision,
                )
                cliff_disj_gen_e = add_real_h_y_variable(
                    model=model,
                    indices=indices,
                    var_name=f"tag_{tag}_method_{method_name}_cliff_disj_gen_e",
                    lower_bound=-extra_bound,
                    upper_bound=extra_bound,
                )
                if parameters.clifford.extra_extended:
                    cliff_disj_gen_f = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"tag_{tag}_method_{method_name}_cliff_disj_gen_f",
                        lower_bound=-extra_bound,
                        upper_bound=extra_bound,
                    )

            xright0, xleft0 = xr_matrix(right0), xr_matrix(left0)
            res[tag] = CliffDisjGenVar(
                cn=cliff_disj_gen_c,
                dn=cliff_disj_gen_d,
                en=cliff_disj_gen_e,
                fn=cliff_disj_gen_f,
                xleft0=xleft0,
                xright0=xright0,
                xbound_max=xbound_max,
                dual_c=dual_c,
                dual_d=dual_d,
                dual_e=dual_e,
                dual_f=dual_f,
            )

        return res
