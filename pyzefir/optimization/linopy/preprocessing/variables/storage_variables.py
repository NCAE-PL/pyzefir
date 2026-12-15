import copy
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
    add_h_y_variable,
    add_real_h_y_variable,
)
from pyzefir.optimization.linopy.utils import (
    StorCliffordVar,
    StorFourierVar,
    extra_correction_parameters,
    get_dual_c0_d0,
    prepare_clifford_initial_data,
    prepare_initial_data,
    st_pseudo_bin,
    xr_matrix,
)


class StorageVariables(VariableGroup):
    """
    Class representing the storage variables.

    This class encapsulates the variables associated with energy storage units in the
    network, including generation, load, state of charge, and capacity metrics. These
    variables are critical for modeling the behavior and performance of storage systems
    in energy management.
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
            - model (Model): The optimization model to which the storage variables will be added.
            - indices (Indices): The indices used for mapping storage parameters across
              different time periods and storage units.
            - network (Network): The network representation that includes demand chunks and
              storage elements.
        """
        self.gen = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.STOR), len(indices.H), len(indices.Y)), 0),
                dims=["stor", "hour", "year"],
                coords=[indices.STOR.ii, indices.H.ii, indices.Y.ii],
                name="gen",
            ),
            name="S_GEN",
        )
        """ generation """
        self.gen_dch = create_dch_vars(
            model=model,
            demand_chunks=network.demand_chunks,
            energy_sources=network.storages,
            indices=indices,
            energy_source_ii=indices.STOR,
            var_name="ST_DEM_CH",
        )
        """ generation to cover demand chunks """
        self.load = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.STOR), len(indices.H), len(indices.Y)), 0),
                dims=["stor", "hour", "year"],
                coords=[indices.STOR.ii, indices.H.ii, indices.Y.ii],
                name="load",
            ),
            name="S_LOAD",
        )
        """ load """

        self.soc = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.STOR), len(indices.H), len(indices.Y)), 0),
                dims=["stor", "hour", "year"],
                coords=[indices.STOR.ii, indices.H.ii, indices.Y.ii],
                name="soc",
            ),
            name="S_SOC",
        )
        """ state of charge """

        self.cap = model.add_variables(
            lower=xr.DataArray(
                np.full((len(indices.STOR), len(indices.Y)), 0),
                dims=["stor", "year"],
                coords=[indices.STOR.ii, indices.Y.ii],
                name="cap",
            ),
            name="S_CAP",
        )
        """ capacity """

        non_aggr_stor_idx = set(indices.STOR.mapping.keys()) - {
            aggr_stor_idx for aggr_stor_idxs in indices.aggr_stor_map.values() for aggr_stor_idx in aggr_stor_idxs
        }
        indexes = list(product(non_aggr_stor_idx, indices.Y.ord))

        self.cap_plus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes), 0),
                dims=["index"],
                coords=dict(index=np.array(indexes, dtype="i,i")),
                name="cap_plus",
            ),
            name="S_CAP_PLUS",
        )
        """ capacity increase """

        self.cap_minus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes) * len(indices.Y), 0),
                dims=["index"],
                coords=dict(
                    index=np.array(
                        list(product(non_aggr_stor_idx, indices.Y.ord, indices.Y.ord)),
                        dtype="i,i,i",
                    )
                ),
                name="cap_minus",
            ),
            name="S_CAP_MINUS",
        )
        """ capacity decrease """

        self.cap_base_minus = model.add_variables(
            lower=xr.DataArray(
                np.full(len(indexes), 0),
                dims=["index"],
                coords=dict(index=np.array(indexes, dtype="i,i")),
                name="cap_base_minus",
            ),
            name="S_CAP_BASE_MINUS",
        )
        """ base capacity decrease """

        self.milp_bin = self._create_storage_binary_variables(
            model=model,
            indices=indices,
            parameters=parameters,
            method=AllowedSwitchingMethods.milp,
        )
        """ binary variables indicating if a storage unit is active in a given hour and year """

        self.fourier = StorageVariables._create_fourier_variables(model=model, indices=indices, parameters=parameters)
        self.clifford = StorageVariables._create_clifford_variables(model=model, indices=indices, parameters=parameters)

    def _create_storage_binary_variables(
        self,
        model: Model,
        indices: Indices,
        parameters: OptimizationParameters,
        method: AllowedSwitchingMethods,
    ) -> dict[tuple[int, int], Variable]:
        """
        Creates binary variables for storage units in the model based on the specified generation/load method.

        This method iterates through storage units in the provided indices, checks their corresponding
        generation/load method, and if it matches the specified method, it creates a binary decision variable
        for that storage. The variable is added to the model and stored in a dictionary with a key composed
        of the storage index and the storage type index.

        Args:
            model (Model): The MILP model to which binary variables will be added.
            indices (Indices): Contains mappings between storage indices and types.
            parameters (OptimizationParameters): Optimization parameters
            method (AllowedSwitchingMethods): The method type (e.g., MILP) that determines whether
                                                        binary variables should be created for the storage.

        Returns:
            dict[tuple[int, int], Variable]: A dictionary where the key is a tuple of the storage index and
                                            the storage type index, and the value is the corresponding binary
                                            variable added to the model.
        """
        binary_variables_dict: dict[tuple[int, int], Variable] = {}
        storage_idxs = {idx for idx, met in parameters.stor.advanced_methods.items() if met == method}
        for storage_idx in storage_idxs:
            storage_name = indices.STOR.mapping[storage_idx]
            storage_type_idx = parameters.stor.tstor[storage_idx]
            binary_variable = add_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"{storage_name}_{method}_bin",
                use_binary=True,
            )
            binary_variables_dict[(storage_idx, storage_type_idx)] = binary_variable

        return binary_variables_dict

    @staticmethod
    def _create_fourier_variables(model: Model, indices: Indices, parameters: OptimizationParameters) -> dict:
        res = dict()
        for method in AllowedSwitchingMethods.fourier_methods():
            content = StorageVariables._create_by_fourier_method(model, indices, parameters, method)
            if len(content):
                res[method] = content
        return res

    @staticmethod
    def _create_clifford_variables(model: Model, indices: Indices, parameters: OptimizationParameters) -> dict:
        res = dict()
        for method in AllowedSwitchingMethods.clifford_methods():
            content = StorageVariables._create_by_clifford_method(model, indices, parameters, method)
            if len(content):
                res[method] = content
        return res

    @staticmethod
    def _create_by_fourier_method(
        model: Model, indices: Indices, parameters: OptimizationParameters, method: str
    ) -> dict:
        fourier_variables_dict = dict()
        eps = 10 ** (-parameters.fourier.precision)
        storage_idxs = {idx for idx, met in parameters.stor.advanced_methods.items() if met == method}
        for storage_idx in storage_idxs:
            storage_name = indices.STOR.mapping[storage_idx]
            storage_type_idx = parameters.stor.tstor[storage_idx]
            gen_eff = parameters.stor.gen_eff[storage_idx]
            bin_driver = st_pseudo_bin(parameters.output_path, storage_name, gen_eff, eps=eps)
            beta_transpose = parameters.fourier.transform_transpose
            delta_max = parameters.fourier.correction
            if method == AllowedSwitchingMethods.simple_linearization and delta_max >= 1:
                delta_max *= 0.01

            xload0, xgen0, c0, d0, xbound_c0, xbound_d0, xcd_max = prepare_initial_data(
                transform=beta_transpose,
                correction=delta_max,
                driver=bin_driver,
                vec_prec=parameters.fourier.vec_precision,
            )

            cn = add_real_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"{storage_name}_{method}_c",
                lower_bound=-xbound_c0,
                upper_bound=xbound_c0,
            )
            dn = add_real_h_y_variable(
                model=model,
                indices=indices,
                var_name=f"{storage_name}_{method}_d",
                lower_bound=-xbound_d0,
                upper_bound=xbound_d0,
            )

            fourier_variables_dict[(storage_idx, storage_type_idx)] = StorFourierVar(
                cn=cn,
                dn=dn,
                xload0=xload0,
                xgen0=xgen0,
                c0=c0,
                d0=d0,
                xbound_c0=xbound_c0,
                xbound_d0=xbound_d0,
                xbound_max=xcd_max,
            )
        return fourier_variables_dict

    @staticmethod
    def _create_by_clifford_method(
        model: Model, indices: Indices, parameters: OptimizationParameters, method: str
    ) -> dict:
        clifford_variables_dict = dict()
        eps = 10 ** (-parameters.clifford.precision)
        storage_idxs = {idx for idx, met in parameters.stor.advanced_methods.items() if met == method}
        for storage_idx in storage_idxs:
            storage_name = indices.STOR.mapping[storage_idx]
            storage_type_idx = parameters.stor.tstor[storage_idx]
            gen_eff = parameters.stor.gen_eff[storage_idx]
            bin_driver = st_pseudo_bin(parameters.output_path, storage_name, gen_eff, eps=eps)
            delta_max = parameters.clifford.correction

            gamma1, gamma0 = copy.deepcopy(parameters.clifford.gamma1), copy.deepcopy(parameters.clifford.gamma0)
            if method == AllowedSwitchingMethods.clifford2:
                gamma1, gamma0 = gamma0, gamma1

            load0, gen0, xbound_c0, xbound_d0, xbound_max = prepare_clifford_initial_data(
                inv_transform1=gamma1,
                inv_transform0=gamma0,
                correction=delta_max,
                driver=bin_driver,
                prec=parameters.clifford.precision,
            )

            dual_c, dual_d = get_dual_c0_d0(
                transform1=gamma1, transform0=gamma0, x0=load0, y0=gen0, prec=parameters.clifford.vec_precision
            )
            cn, dn = None, None
            if bool(parameters.clifford.correction):
                if parameters.clifford.extended:
                    cn = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"{storage_name}_{method}_c",
                        lower_bound=-xbound_c0,
                        upper_bound=xbound_c0,
                    )
                    dn = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"{storage_name}_{method}_d",
                        lower_bound=-xbound_d0,
                        upper_bound=xbound_d0,
                    )
                else:
                    cn = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"{storage_name}_{method}_c",
                        lower_bound=-xbound_max,
                        upper_bound=xbound_max,
                    )

            en, dual_e = None, None
            fn, dual_f = None, None
            if bool(parameters.clifford.extra_correction):
                gamma_beta = (
                    -parameters.clifford.gamma_beta
                    if method == AllowedSwitchingMethods.clifford2
                    else parameters.clifford.gamma_beta
                )
                extra_bound, dual_e, dual_f = extra_correction_parameters(
                    transform1=gamma_beta,
                    transform0=parameters.clifford.beta,
                    driver=bin_driver,
                    correction=parameters.clifford.extra_correction,
                    prec=parameters.clifford.vec_precision,
                )
                en = add_real_h_y_variable(
                    model=model,
                    indices=indices,
                    var_name=f"{storage_name}_{method}_e",
                    lower_bound=-extra_bound,
                    upper_bound=extra_bound,
                )
                if parameters.clifford.extra_extended:
                    fn = add_real_h_y_variable(
                        model=model,
                        indices=indices,
                        var_name=f"{storage_name}_{method}_f",
                        lower_bound=-extra_bound,
                        upper_bound=extra_bound,
                    )

            xload0, xgen0 = xr_matrix(load0), xr_matrix(gen0)
            clifford_variables_dict[(storage_idx, storage_type_idx)] = StorCliffordVar(
                cn=cn,
                dn=dn,
                en=en,
                fn=fn,
                xload0=xload0,
                xgen0=xgen0,
                xbound_max=xbound_max,
                dual_c=dual_c,
                dual_d=dual_d,
                dual_e=dual_e,
                dual_f=dual_f,
            )
        return clifford_variables_dict
