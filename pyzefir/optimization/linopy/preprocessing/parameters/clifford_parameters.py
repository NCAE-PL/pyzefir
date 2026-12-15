from dataclasses import dataclass

from pyzefir.model.exceptions import CliffordValidatorException
from pyzefir.model.network import NetworkElementsDict
from pyzefir.model.network_elements import Generator, StorageType
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.preprocessing.clifford_utils import get_gamma
from pyzefir.optimization.linopy.preprocessing.fourier_utils import block_diagonal, get_beta, is_even
from pyzefir.optimization.linopy.preprocessing.parameters import ModelParameters
from pyzefir.optimization.linopy.preprocessing.parameters.utils import update_block_length_and_block_number
from pyzefir.optimization.linopy.preprocessing.utils import methods_present
from pyzefir.optimization.opt_config import OptConfig


@dataclass
class CliffordParameters(ModelParameters):
    """
    Class representing the matrix of the Fourier transform
    """

    def __init__(
        self,
        opt_config: OptConfig,
        generators: NetworkElementsDict[Generator],
        storage_types: NetworkElementsDict[StorageType],
    ) -> None:
        """
        Initializes a new instance of the class.

        Args:
            - config path
            - generators
            - storage_types
        """
        clifford_methods = methods_present(generators, storage_types, AllowedSwitchingMethods.clifford_methods())
        self.precision = opt_config.clifford_matrix_decimal_precision
        if bool(clifford_methods):
            n_hours = len(opt_config.hour_sample)
            CliffordParameters._validate_n_hours(n_hours)

            self.block_number, self.block_length = update_block_length_and_block_number(
                block_length=opt_config.clifford_block_length,
                n_hours=n_hours,
                default_block_number=146,
                require_even_block_length=True,
            )

            self.vec_precision = opt_config.clifford_decimal_precision
            self.relaxation = opt_config.clifford_relaxation
            self.correction = opt_config.clifford_correction
            self.extra_correction = opt_config.clifford_extra_correction
            self.diversification = opt_config.clifford_diversification
            self.extended = opt_config.clifford_extended
            self.extra_extended = opt_config.clifford_extra_extended

            if bool(self.extra_correction) or opt_config.clifford_dynamic_form > 3:
                beta_small = get_beta(self.block_length)
                self.beta = block_diagonal(beta_small, self.block_number, diverse_matrix=self.diversification)

            self.gamma0, self.gamma1 = get_gamma(
                output_path=opt_config.output_path,
                n_hours=n_hours,
                dynamic_form=opt_config.clifford_dynamic_form,
                beta=self.beta,
                block_length=self.block_length,
                diversification=self.diversification,
            )

            if bool(self.extra_correction):
                reflection = -1 if opt_config.clifford_extra_reflection else 1
                self.gamma_beta = reflection * self.gamma1 @ self.gamma0 @ self.beta

    @staticmethod
    def _validate_n_hours(n_hours) -> None:
        if not is_even(n_hours):
            raise CliffordValidatorException("Number of hours must be even for all Clifford methods")
