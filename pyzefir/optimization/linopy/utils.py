import copy
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from bidict import bidict
from linopy import LinearExpression, Model, Variable

from pyzefir.model.exceptions import FourierValidatorException, StorageValidatorException
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.preprocessing.fourier_utils import is_even
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.opt_parameters import OptimizationParameters
from pyzefir.optimization.linopy.preprocessing.parameters.generator_parameters import (
    GeneratorParameters,
)
from pyzefir.optimization.linopy.preprocessing.parameters.generator_type_parameters import (
    GeneratorTypeParameters,
)


@dataclass
class StorCliffordVar:
    cn: Variable | None = None
    dn: Variable | None = None
    en: Variable | None = None
    fn: Variable | None = None
    xgen0: xr.DataArray | None = None
    xload0: xr.DataArray | None = None
    xbound_max: xr.DataArray | None = None
    dual_c: np.ndarray | None = None
    dual_d: np.ndarray | None = None
    dual_e: np.ndarray | None = None
    dual_f: np.ndarray | None = None


@dataclass
class CliffDisjGenVar:
    cn: Variable | None = None
    dn: Variable | None = None
    en: Variable | None = None
    fn: Variable | None = None
    xleft0: xr.DataArray | None = None
    xright0: xr.DataArray | None = None
    xbound_max: xr.DataArray | None = None
    dual_c: np.ndarray | None = None
    dual_d: np.ndarray | None = None
    dual_e: np.ndarray | None = None
    dual_f: np.ndarray | None = None


@dataclass
class DisjGenVar:
    cn: Variable | None = None
    dn: Variable | None = None
    xleft0: xr.DataArray | None = None
    xright0: xr.DataArray | None = None
    c0: np.ndarray | None = None
    d0: np.ndarray | None = None
    xbound_c0: xr.DataArray | None = None
    xbound_d0: xr.DataArray | None = None
    xbound_max: xr.DataArray | None = None


@dataclass
class StorFourierVar:
    cn: Variable | None = None
    dn: Variable | None = None
    xgen0: xr.DataArray | None = None
    xload0: xr.DataArray | None = None
    c0: np.ndarray | None = None
    d0: np.ndarray | None = None
    xbound_c0: xr.DataArray | None = None
    xbound_d0: xr.DataArray | None = None
    xbound_max: xr.DataArray | None = None


def get_generator_types_capacity_multipliers(
    generator_capacity_cost: str,
    tgen: GeneratorTypeParameters,
) -> dict[int, float]:
    """
    Mapping capacity multiplier to a generator type

    Capacity multiplier is simply an efficiency for a given generator type if generator_capacity_cost
    is set to 'netto' and 1.0 if it is set to 'brutto'.
    """
    if generator_capacity_cost == "brutto":
        return {tgen_idx: 1.0 for tgen_idx in tgen.eff}
    elif generator_capacity_cost == "netto":
        return {tgen_idx: list(tgen_eff.values())[0].mean() for tgen_idx, tgen_eff in tgen.eff.items()}
    else:
        raise RuntimeError(
            f"incorrect generator_capacity_cost, given {generator_capacity_cost}, but expected 'brutto' or 'netto'"
        )


def get_generators_capacity_multipliers(
    generator_capacity_cost: str,
    tgen: GeneratorTypeParameters,
    gen: GeneratorParameters,
) -> dict[int, float]:
    """
    Mapping capacity multiplier to a generator

    Capacity multiplier is simply an efficiency for a given generator if generator_capacity_cost
    is set to 'netto' and 1.0 if it is set to 'brutto',
    """
    if generator_capacity_cost == "brutto":
        return {gen_idx: 1.0 for gen_idx in gen.tgen}
    elif generator_capacity_cost == "netto":
        return {gen_idx: list(tgen.eff[gen.tgen[gen_idx]].values())[0].mean() for gen_idx in gen.tgen}
    raise RuntimeError(
        f"incorrect generator_capacity_cost, given {generator_capacity_cost}, but expected 'brutto' or 'netto'"
    )


def calculate_storage_adjusted_generation(
    generation_result_df: pd.DataFrame,
    storages_generation_efficiency: dict[int, float],
    storages_idxs: bidict[int, str | int],
) -> dict[str, pd.DataFrame]:
    """
    Adjusts generation results for each storage by applying storage efficiency factors.

    This function takes a DataFrame containing generation results.
    Each storage's generation data is adjusted by multiplying it with the corresponding
    efficiency factor. The function returns a dictionary where each key is the storage name and the
    corresponding value is a DataFrame with the adjusted generation data for that storage.

    Args:
        generation_result_df (pd.DataFrame):
            A DataFrame containing generation results with an index of 'stor' (storage name)
            and other relevant data.

        storages_generation_efficiency (dict[int, float]):
            A dictionary mapping storage IDs (int) to their corresponding efficiency factors (float).

        storages_idxs (dict[int, str]):
            A dictionary mapping storage IDs (int) to human-readable storage names (str).

    Returns:
        dict[str, pd.DataFrame]:
            A dictionary where each key is a storage name (str), and each value is a DataFrame
            with the generation results adjusted by the storage's efficiency factor.
    """
    storage_name_storage_gen_eff_dict = {
        storages_idxs[idx]: storages_generation_efficiency[idx] for idx in storages_generation_efficiency
    }
    generation_dict = {
        stor_name: df.reset_index(["stor"], drop=True).unstack().droplevel(0, axis=1)
        * storage_name_storage_gen_eff_dict[stor_name]
        for stor_name, df in generation_result_df.groupby("stor")
    }
    return generation_dict


def disj_by_method(data_dict: dict, method: str) -> dict:
    """
    For disjunctive methods
    Prepares the dictionary corresponding to a given method
    """
    return {k: v for k, v in data_dict.items() if v["method"] == method}


def gen_normalization(elem: tuple, tol=1e-4) -> float:
    """
    Binary switch from the output of previous optimization
    The function trat compares two arguments of a given tuple
    and projects onto 0 and 1
    """
    y, x = abs(elem[0]), abs(elem[1])
    if y + x < tol:
        return 0.0
    else:
        return 1.0 if y >= x else 0.0


def cleaning_data(driver: pd.DataFrame) -> (xr.DataArray, xr.DataArray):
    """
    Purifies the result for cleaning method projecting onto 0 or 1 and transforming to xarray
    """
    years = list(driver.columns)[1:]
    base_gen1 = driver[years]
    base_gen2 = 1.0 - base_gen1
    xbase_gen1 = xr.DataArray(base_gen1, dims=["hour", "year"])
    xbase_gen2 = xr.DataArray(base_gen2, dims=["hour", "year"])
    return xbase_gen2, xbase_gen1


def xr_matrix(matrix: pd.DataFrame | np.ndarray, dim1="hour", dim2="year") -> xr.DataArray:
    """The function converts matrix i the form of pandas data frame to xarray
    Args:
        matrix - pd.DataFrame,
        dim1 - xarray dimension, hours by default
        dim2 - xarray dimension, years by default
    Result:
        xr.DataArray
    """
    return xr.DataArray(matrix, dims=[dim1, dim2])


def xr_reduce(dual_vec: np.ndarray | list, hour_number: int) -> xr.DataArray:
    """
    Converts dual vec to x-array preserving only year index
    Simple x-array with only one value duplicated by the number of years
    """
    return xr.DataArray(np.array([dual_vec] * hour_number), dims=["mod", "year"])


def xr_max_dual(
    dual_vec1: pd.DataFrame, dual_vec2: pd.DataFrame, correction: float, n_hours: int
) -> (xr.DataArray, xr.DataArray, xr.DataArray):
    """
    Calculate max for each year taking the results of two transformed vector
    - the maximum separately for the dual_vec1 and dual_vec2 as xarray
    - the total maximum taking bout of them, for each ear separately
    """
    max_vec1 = abs(np.asarray(dual_vec1)).max(axis=0) * correction
    max_vec2 = abs(np.asarray(dual_vec2)).max(axis=0) * correction
    max_vec = list(np.maximum.reduce([max_vec1, max_vec2]))
    return xr_reduce(max_vec1, n_hours), xr_reduce(max_vec2, n_hours), xr_reduce(max_vec, n_hours)


def prepare_initial_data(
    transform: np.ndarray, driver: pd.DataFrame, correction, vec_prec: int
) -> (
    xr.DataArray,
    xr.DataArray,
    np.ndarray,
    np.ndarray,
    xr.DataArray,
    xr.DataArray,
    xr.DataArray,
):
    """for fourier based linearization method;
    basa data from the driver
    """
    years = list(driver.columns)[1:]
    y0 = driver[years]
    x0 = 1.0 - y0
    d0 = (transform @ y0).round(vec_prec)
    c0 = (transform @ x0).round(vec_prec)
    xmax_c0, xmax_d0, xmax_cd0 = xr_max_dual(c0, d0, correction, len(driver.index))
    return xr_matrix(x0), xr_matrix(y0), np.asarray(c0), np.asarray(d0), xmax_c0, xmax_d0, xmax_cd0


def prepare_clifford_initial_data(
    inv_transform1: np.ndarray,
    inv_transform0: np.ndarray,
    driver: pd.DataFrame,
    correction,
    prec: int,
) -> (
    pd.DataFrame,
    pd.DataFrame,
    xr.DataArray,
    xr.DataArray,
    xr.DataArray,
):
    """for Clifford based linearization methods;
    used initially for storage, so gen - load convention
    can be used for disjunctive generation
    """
    years = list(driver.columns)[1:]
    y0 = driver[years]
    x0 = 1.0 - y0
    d0 = (inv_transform1 @ y0).round(prec)
    c0 = (inv_transform0 @ x0).round(prec)
    xmax_c0, xmax_d0, xmax_cd0 = xr_max_dual(c0, d0, correction, len(driver.index))
    return x0, y0, xmax_c0, xmax_d0, xmax_cd0


def get_dual_c0_d0(
    transform1: np.ndarray, transform0: np.ndarray, x0: pd.DataFrame, y0: pd.DataFrame, prec: int
) -> (np.ndarray, np.ndarray):
    """
    Dual vector parameters for non-extended and extended version of Clifford constraints;
    related with the corresponding variables c, d
    Args:
        transform1, transform0 - gamma matrices
        x0,y0 - driver parameters; from previous optimization
    Results:
        Vector parameters for the corresponding constraints as numpy arrays
    """
    dual_c = (transform1 @ x0 + transform0 @ y0).round(prec)
    dual_d = (-transform0 @ x0 + transform1 @ y0).round(prec)
    return np.asarray(dual_c), np.asarray(dual_d)


def xr_round(matrix: np.ndarray, prec: int, dim1="hour", dim2="mod") -> xr.DataArray:
    return xr.DataArray(np.round(matrix, prec), dims=[dim1, dim2])


def extra_correction_parameters(
    transform1: np.ndarray, transform0: np.ndarray, driver: pd.DataFrame, correction: float, prec: int
) -> (xr.DataArray, np.ndarray, np.ndarray):
    """
    Dual vector parameters for <extra> non-extended and extended version of Clifford constraints;
    related with the corresponding variables e, f
    Args:
        transform1, transform0 - gamma matrices
        x0,y0 - driver parameters; from previous optimization
    Results:
        Vector parameters for the corresponding constraints as numpy arrays
    """
    x0, y0, _, _, xmax_e0 = prepare_clifford_initial_data(transform1, transform0, driver, correction, prec)
    dual_e = (transform1.transpose() @ x0 + transform0.transpose() @ y0).round(prec)
    dual_f = (transform0.transpose() @ x0 - transform1.transpose() @ y0).round(prec)
    return xmax_e0, np.asarray(dual_e), np.asarray(dual_f)


def st_pseudo_bin(zefir_output_path: Path, storage_name: str, gen_eff: float, eps: float) -> pd.DataFrame:
    """Pseudo bin series: 1 if gen > load, 0 otherwise"""
    csv_name = storage_name + ".csv"
    res_csv_path = zefir_output_path / "csv" / "storages_results"

    gen_path = res_csv_path / "generation" / csv_name
    if not gen_path.is_file():
        raise StorageValidatorException(f"Previous generation result for {storage_name} not found")
    load_path = res_csv_path / "load" / csv_name
    if not load_path.is_file():
        raise StorageValidatorException(f"Previous generation result for {storage_name} not found")

    gen = pd.read_csv(gen_path)
    load = pd.read_csv(load_path)

    years = list(gen)[1:]
    res_add = pd.DataFrame(
        {
            y: np.array(
                [
                    gen_normalization((g_int, l_int), eps)
                    for g_int, l_int in zip(gen[y].values / gen_eff, load[y].values, strict=True)
                ]
            )
            for y in years
        }
    )
    return pd.concat([gen[["Hour"]], res_add], axis=1)


def disjunctive_gen_pseudo_bin(output_path: Path, unit_data: dict, indices: Indices, eps=1e-6) -> pd.DataFrame:
    """Read results based on previous optimization"""
    res_csv_path = output_path / "csv" / "generators_results" / "generation"

    left_names = {indices.GEN.mapping[gen_name] + ".csv" for gen_name in unit_data["left"]}
    right_names = {indices.GEN.mapping[gen_name] + ".csv" for gen_name in unit_data["right"]}

    left_generations = [pd.read_csv(res_csv_path / el) for el in left_names]
    right_generations = [pd.read_csv(res_csv_path / el) for el in right_names]

    years = indices.Y.ord

    left_total_generation = sum([el.values[:, 1:] for el in left_generations])
    right_total_generation = sum([el.values[:, 1:] for el in right_generations])

    res_add = pd.DataFrame(
        {
            y: np.array(
                [
                    gen_normalization((s, g), eps)
                    for s, g in zip(left_total_generation[:, y], right_total_generation[:, y], strict=True)
                ]
            )
            for y in years
        }
    )
    return pd.concat([left_generations[0][["Hour"]], res_add], axis=1)


def even_odd_validator(sample: np.ndarray) -> None:
    if not is_even(len(sample)):
        raise FourierValidatorException("For even-odd methods the number of hours should be even")


def even_constraints(
    model: Model,
    cn: Variable,
    dn: Variable,
    even: np.ndarray,
    odd: np.ndarray,
    name: str,
) -> None:
    """
    <Even> version if Fourier correlation constraints;
    Relations between even and odd modes of the transform to impose binary behavior of the optimization result
    """
    model.add_constraints(cn.isel(mod=even) == -dn.isel(mod=odd), name=f"{name}_FIRST_EVEN")

    model.add_constraints(dn.isel(mod=even) == cn.isel(mod=odd), name=f"{name}_SECOND_EVEN")


def odd_constraints(
    model: Model,
    cn: Variable,
    dn: Variable,
    even: np.ndarray,
    odd: np.ndarray,
    name: str,
) -> None:
    """
    <Odd> version if Fourier correlation constraints;
    Relations between even and odd modes of the transform to impose binary behavior of the optimization result
    """
    model.add_constraints(cn.isel(mod=even) == dn.isel(mod=odd), name=f"{name}_FIRST_ODD")

    model.add_constraints(dn.isel(mod=even) == -cn.isel(mod=odd), name=f"{name}_SECOND_ODD")


def clifford_orthogonality(
    model: Model,
    method_name: str,
    parameters: OptimizationParameters,
    var_data: StorCliffordVar | CliffDisjGenVar,
    element_index: str,
    element_name: str,
) -> (LinearExpression, LinearExpression):
    """
    Main orthogonality constraints using gamma matrices (representation of Clifford algebras)
    Different versions depending on the configuration file
    Standard version:
    - based on gamma0 and gamma1 matrices of Clifford representation
    - using cn variables - non-extended version
    - using cn and dn variables - extended version
    Extra version:
    - using beta and gamma1 @ gamma0 @ beta as the corresponding transforms
    - using en variables in a non-extended version
    - using en and fn variables in a extended version
    Result:
        Linear expressions constraining the variables
    """

    numpy_gamma1, numpy_gamma0 = copy.deepcopy(parameters.clifford.gamma1), copy.deepcopy(parameters.clifford.gamma0)
    if method_name == AllowedSwitchingMethods.clifford2:
        numpy_gamma1, numpy_gamma0 = numpy_gamma0, numpy_gamma1

    nprec = parameters.clifford.precision
    eps = 10 ** (-nprec)
    gamma1, gamma0 = xr_round(numpy_gamma1, nprec), xr_round(numpy_gamma0, nprec)

    cn, dn, en, fn = var_data.cn, var_data.dn, var_data.en, var_data.fn
    dual_c, dual_d = var_data.dual_c, var_data.dual_d
    dual_e, dual_f = var_data.dual_e, var_data.dual_f
    bound = var_data.xbound_max

    corr1, corr0 = 0.0, 0.0
    relaxation = parameters.clifford.relaxation
    if bool(parameters.clifford.correction):
        lin_expr = (cn * dual_c).sum("mod")
        corr0 += cn @ gamma0
        corr1 += cn @ gamma1
        if parameters.clifford.extended:
            corr0 += dn @ gamma1
            corr1 += -dn @ gamma0
            lin_expr += (dn * dual_d).sum("mod")

        if parameters.clifford.relaxation <= eps:
            model.add_constraints(
                lin_expr == 0,
                name=f"{element_index}_{element_name}_CLIFF_LINEARIZATION",
            )
        else:
            if relaxation != 1:
                model.add_constraints(
                    lin_expr >= -bound.isel(mod=0) * relaxation,
                    name=f"{element_index}_{element_name}_CLIFF_LINEARIZATION_REL+",
                )
                model.add_constraints(
                    lin_expr <= bound.isel(mod=0) * relaxation,
                    name=f"{element_index}_{element_name}_CLIFF_LINEARIZATION_REL-",
                )
    if bool(parameters.clifford.extra_correction):
        gamma_beta_init = (
            -parameters.clifford.gamma_beta
            if method_name == AllowedSwitchingMethods.clifford2
            else parameters.clifford.gamma_beta
        )
        gamma_beta = xr_round(gamma_beta_init, nprec)
        beta = xr_round(parameters.clifford.beta, nprec)
        corr0 += en @ beta
        corr1 += en @ gamma_beta
        model.add_constraints(
            (en * dual_e).sum("mod") == 0,
            name=f"{element_index}_{element_name}_EXTRA_CORRELATION_CLIFFORD_CONSTRAINT",
        )
        if parameters.clifford.extra_extended:
            corr0 += -fn @ gamma_beta
            corr1 += fn @ beta
            model.add_constraints(
                (fn * dual_f).sum("mod") == 0,
                name=f"{element_index}_{element_name}_EXTRA_EXTENDED_CORRELATION_CLIFFORD_CONSTRAINT",
            )

    return corr1, corr0
