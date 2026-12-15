import numpy as np
import xarray as xr
from linopy import Model, Variable

from pyzefir.optimization.linopy.preprocessing.indices import Indices


def add_h_y_variable(model: Model, indices: Indices, var_name: str, use_binary: bool = False) -> Variable:
    """
    Add Var[hour, year] to the model.

    Args:
        - model (Model): The optimization model to which the variable will be added.
        - indices (Indices): The indices used for mapping the variable across hours and years.
        - var_name (str): The name of the variable to be created.
        - use_binary (bool): If to use binary. Defaults to False.

    Returns:
        - Variable: The newly created variable with dimensions for hours and years.
    """
    if use_binary:
        return model.add_variables(
            coords=[indices.H.ii, indices.Y.ii],
            dims=["hour", "year"],
            name=var_name,
            binary=True,
        )
    return model.add_variables(
        lower=xr.DataArray(
            np.full((len(indices.H), len(indices.Y)), 0),
            dims=["hour", "year"],
            coords=[indices.H.ii, indices.Y.ii],
        ),
        name=var_name,
    )


def add_binary_y_variable(model: Model, indices: Indices, var_name: str) -> Variable:
    """
    Add Var[year] to the model. For Disjunctive Capacity function

    Args:
        - model (Model): The optimization model to which the variable will be added.
        - indices (Indices): The indices used for mapping the variable across years.
        - var_name (str): The name of the variable to be created.

    Returns:
        - Variable: The newly created variable with dimensions for hours and years.
    """
    return model.add_variables(
        coords=[indices.Y.ii[1:]],
        dims=["year"],
        name=var_name,
        binary=True,
    )


def add_real_h_y_variable(
    model: Model,
    indices: Indices,
    var_name: str,
    range_multiplier: float | int = 1,
    lower_bound: float | xr.DataArray = -np.inf,
    upper_bound: float | xr.DataArray = np.inf,
    dim_name="mod",
) -> Variable:
    """add real Var[h, y] to the model"""
    dim = int(len(indices.H) * range_multiplier)
    h_range = np.array(range(dim))
    return model.add_variables(
        lower=xr.DataArray(
            np.full((dim, len(indices.Y)), lower_bound),
            dims=[dim_name, "year"],
            coords=[h_range, indices.Y.ii],
        ),
        upper=upper_bound,
        name=var_name,
    )
