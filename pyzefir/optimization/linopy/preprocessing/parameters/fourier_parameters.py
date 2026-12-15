from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pyzefir.model.network import NetworkElementsDict
from pyzefir.model.network_elements import Generator, StorageType
from pyzefir.model.utils import AllowedSwitchingMethods
from pyzefir.optimization.linopy.preprocessing.fourier_utils import (
    block_diagonal,
    get_beta,
    get_symmetric_fourier,
)
from pyzefir.optimization.linopy.preprocessing.parameters import ModelParameters
from pyzefir.optimization.linopy.preprocessing.parameters.utils import (
    update_block_length_and_block_number,
)
from pyzefir.optimization.linopy.preprocessing.utils import methods_present
from pyzefir.optimization.opt_config import OptConfig


@dataclass
class FourierParameters(ModelParameters):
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
        fourier_methods = methods_present(generators, storage_types, AllowedSwitchingMethods.fourier_methods())
        self.precision = opt_config.fourier_matrix_decimal_precision
        if bool(fourier_methods):
            n_hours = len(opt_config.hour_sample)
            self.block_number, self.block_length = update_block_length_and_block_number(
                block_length=opt_config.fourier_block_length, n_hours=n_hours, default_block_number=60
            )
            self.vec_precision = opt_config.fourier_decimal_precision
            self.relaxation = opt_config.fourier_relaxation
            self.correction = opt_config.fourier_correction
            self.diversification = opt_config.fourier_diversification
            # constructing the transform
            beta_small = self.get_beta_small(
                output_path=opt_config.output_path, modifications=opt_config.fourier_dynamic_form
            )
            self.transform = block_diagonal(beta_small, self.block_number, diverse_matrix=self.diversification)
            self.transform_transpose = self.transform.transpose()

    def get_beta_small(self, output_path: Path, modifications: int) -> np.ndarray:
        file_path = output_path / "data_fourier.npy"
        beta = get_beta(self.block_length)
        if bool(modifications) and file_path.exists():
            small_mat = np.load(file_path)
            if self.block_length == small_mat.shape[0]:
                sym_beta = get_symmetric_fourier(self.block_length)
                inverse_sym_beta = np.linalg.inv(sym_beta)
                if modifications == 1:
                    small_mat = sym_beta @ small_mat @ inverse_sym_beta
        else:
            small_mat = beta
            if bool(modifications):
                np.save(file_path, small_mat, allow_pickle=True)
        return small_mat
