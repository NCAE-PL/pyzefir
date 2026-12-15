import logging
from pathlib import Path
from typing import Any

import numpy as np
from numpy import arange, diff, ndarray, zeros
from numpy.random import choice

_logger = logging.getLogger(__name__)


class OptConfigError(Exception):
    pass


class OptConfigErrorGroup(OptConfigError, ExceptionGroup):
    pass


class OptConfig:
    """
    Class containing the configuration for an optimization engine setup and run
    """

    def __init__(
        self,
        hours: int | ndarray,
        years: int | ndarray,
        discount_rate: ndarray | None = None,
        hour_sample: int | ndarray | None = None,
        year_sample: int | ndarray | None = None,
        sol_dump_path: Path | None = None,
        opt_logs_dump_path: Path | None = None,
        money_scale: float = 1.0,
        ens: float = np.nan,
        use_hourly_scale: bool = True,
        solver_name: str | None = None,
        solver_settings: dict[str, dict[str, Any]] | None = None,
        generator_capacity_cost: str = "brutto",
        year_aggregates: ndarray | None = None,
        discounted_objective_builders: dict[str, bool] | None = None,
        output_path: Path | None = None,
        precision: float = 1e-6,
        fourier_block_length: int | None = None,
        fourier_correction: float = 1.0,
        fourier_relaxation: float = 0.0,
        fourier_matrix_decimal_precision: int = 12,
        fourier_decimal_precision: int = 4,
        fourier_diversification: bool = True,
        fourier_dynamic_form: int = 0,
        clifford_block_length: int | None = None,
        clifford_correction: float = 0.5,
        clifford_extra_correction: float = 0.5,
        clifford_relaxation: float = 0.0,
        clifford_matrix_decimal_precision: int = 12,
        clifford_decimal_precision: int = 5,
        clifford_diversification: bool = False,
        clifford_extended: bool = False,
        clifford_extra_extended: bool = False,
        clifford_dynamic_form: int = 0,
        clifford_extra_reflection: bool = True,
    ):
        self.hours: ndarray = hours if isinstance(hours, ndarray) else arange(hours)
        """ sequence of all hours in a year """
        self.years: ndarray = years if isinstance(years, ndarray) else arange(years)
        """ sequence of all years """
        self.sol_dump_path: Path | None = sol_dump_path
        """ path where .sol file will be dumped """
        self.opt_logs_dump_path: Path | None = opt_logs_dump_path
        """ path where linopy log file will be dumped """
        self.discount_rate: ndarray = discount_rate if isinstance(discount_rate, ndarray) else zeros(years)
        """ capital discount rate """
        self.discounted_objective_builders: dict[str, bool] = discounted_objective_builders or {}
        """ flags determining whether discounting is applied by each objective builder """
        self.hour_sample: ndarray = self.get_sample(self.hours, hour_sample, use_arange=False)
        """ subsequence of hours sequence (sample of hours that will be used in the model) """
        self.year_sample: ndarray = self.get_sample(self.years, year_sample, use_arange=True)
        """ subsequence of years sequence (sample of years that will be used in the model) """
        self.money_scale = money_scale
        """ numeric scale parameter """
        self.ens = ens
        """ use ens associated with buses if not balanced """
        self.hourly_scale: float = len(self.hours) / len(self.hour_sample) if use_hourly_scale else 1.0
        """ ratio of the total number of hours to the total number of hours in given sample"""
        self.solver_name: str | None = solver_name
        """ name of the solver to be used """
        self.solver_settings: dict[str, dict[str, Any]] = solver_settings if solver_settings else {}
        self.generator_capacity_cost = generator_capacity_cost
        """ settings for the solvers """
        self.generator_capacity_cost = generator_capacity_cost
        """ generator capacity cost parameter, netto as default"""
        self.year_aggregates: ndarray | None = year_aggregates
        """ aggregation of years """
        self.output_path: Path | None = output_path
        """output path"""
        self.precision: float = precision
        """ main global precision """
        self.fourier_block_length: int | None = fourier_block_length
        """non-zero diagonal block length"""
        self.fourier_correction: float = fourier_correction
        """coefficient for Fourier constraints strength, required by method """
        self.fourier_relaxation: float = fourier_relaxation
        """ total relaxation of orthogonality constraints, from [0,1] """
        self.fourier_matrix_decimal_precision: int = fourier_matrix_decimal_precision
        """precision  - number of decimal places to round for Fourier constraints"""
        self.fourier_decimal_precision: int = fourier_decimal_precision
        """number of decimal places to round for Fourier constraints """
        self.fourier_diversification: bool = fourier_diversification
        """Additional rotations constructing sparse matrix of the Fourier transform"""
        self.fourier_dynamic_form: int = fourier_dynamic_form
        """changing iteratively Fourier transform"""
        self.clifford_block_length: int | None = clifford_block_length
        """Clifford non-zero diagonal block length"""
        self.clifford_correction: float = clifford_correction
        """coefficient for Clifford constraints strength, required by method """
        self.clifford_extra_correction: float = clifford_extra_correction
        """extra correction parameter"""
        self.clifford_relaxation: float = clifford_relaxation
        """ total Clifford relaxation of orthogonality constraints, from [0,1] """
        self.clifford_matrix_decimal_precision: int = clifford_matrix_decimal_precision
        """number of decimal places to round for Clifford constraints """
        self.clifford_decimal_precision: int = clifford_decimal_precision
        """ precision for vector remaining Clifford constraints """
        self.clifford_diversification: bool = clifford_diversification
        """Additional rotations constructing sparse matrix for Clifford form"""
        self.clifford_extended: bool = clifford_extended
        """more variables to be used"""
        self.clifford_extra_extended: bool = clifford_extra_extended
        """extended version for extra correction"""
        self.clifford_dynamic_form: int = clifford_dynamic_form
        """changing iteratively the form of Clifford algebra representation"""
        self.clifford_extra_reflection: bool = clifford_extra_reflection
        """Changing the order of gamma matrices in extra correction constraints"""
        self.validate()

    def validate(self) -> None:
        """
        This method validates parameters including:
            - validate if discount_rate, hours and years are 1D arrays
            - validate if discount_rate and years have the same shape
            - validate ens type
            - validate if money_scale is >= 1
            - validate if year_sample is consecutive
        """
        exception_list: list[OptConfigError] = []
        if not len(self.discount_rate.shape) == len(self.hours.shape) == len(self.years.shape) == 1:
            exception_list.append(OptConfigError("discount_rate, hours and years must be 1D arrays"))
        if self.discount_rate.shape != self.years.shape:
            exception_list.append(OptConfigError("discount_rate shape is different than years shape"))
        if not isinstance(self.ens, float):
            exception_list.append(
                OptConfigError(f"ens flag must be of type float, but it is {type(self.ens).__name__} instead")
            )
        if self.money_scale < 1:
            exception_list.append(OptConfigError("money scale must be greater or equal 1"))

        if not np.all(diff(self.year_sample) == 1) or self.year_sample[0] != 0:
            exception_list.append(OptConfigError("year sample must be consecutive starting from 0"))

        if self.generator_capacity_cost not in ["brutto", "netto"]:
            exception_list.append(OptConfigError("generator capacity cost should be 'brutto' or 'netto'"))

        if exception_list:
            _logger.exception("Got error in optimization configuration: %s", exception_list)
            raise OptConfigErrorGroup("Errors in configuration: ", exception_list)
        _logger.info("Optimalization configuration validation: OK")

    @staticmethod
    def get_sample(idx: ndarray, sample: int | ndarray | None, use_arange: bool = False) -> ndarray:
        if isinstance(sample, int):
            if use_arange:
                if sample <= len(idx):
                    result = arange(sample)
                else:
                    raise OptConfigError(f"year sample {sample} must be less than or equal to year shape {len(idx)}")
            else:
                result = choice(idx.shape[0], sample, replace=False)
        elif isinstance(sample, ndarray):
            result = sample
        elif sample is None:
            result = idx
        else:
            raise OptConfigError(f"sample must be {int}, {ndarray} or {None}, but is of type {type(sample)}")
        return result
