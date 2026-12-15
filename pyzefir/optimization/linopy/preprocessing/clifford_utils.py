from pathlib import Path

import numpy as np

from pyzefir.optimization.linopy.preprocessing.fourier_utils import (
    block_diagonal,
    get_beta,
    is_even,
)
from pyzefir.optimization.linopy.preprocessing.parameters.utils import decompose_closest


def get_simple_clifford_matrix(dim: int) -> np.ndarray:
    identity = np.identity(dim // 2)
    zero = np.zeros_like(identity)
    return np.block([[zero, identity], [identity, zero]])


def matrix_from_file(file_path: Path, block_length: int, modifications: int) -> np.ndarray:
    small_mat = np.load(file_path)
    if bool(modifications) and block_length == small_mat.shape[0]:
        beta = get_beta(block_length)
        if modifications == 1:
            small_mat = -small_mat
        elif modifications == 2:
            small_mat = beta @ small_mat @ beta.transpose()
        elif modifications == 3:
            small_mat = -beta @ small_mat @ beta.transpose()
        np.save(file_path, small_mat, allow_pickle=True)
    return small_mat


def clifford_element(
    block_length: int, block_number: int, diverse_matrix: bool, file_path: Path, modifications: int
) -> np.ndarray:
    """
    Involutory matrix for Clifford representation
    Args:
        block_length: length of the block
        block_number: block number
        diverse_matrix: bool - more complex sparse matrix

    Returns:
        ndarray
    """

    if bool(modifications) and file_path.exists():
        small_mat = matrix_from_file(file_path, block_length, modifications)
    else:
        if is_even(block_length):
            b0 = get_simple_clifford_matrix(block_length)
        else:
            b0_inner = get_simple_clifford_matrix(block_length - 1)
            b0 = np.identity(block_length)
            b0[1:, 1:] = b0_inner
        beta = get_beta(block_length)
        small_mat = beta @ b0 @ beta.transpose()
        if bool(modifications):
            np.save(file_path, small_mat, allow_pickle=True)

    return block_diagonal(small_mat, block_number, diverse_matrix=diverse_matrix)


def gen_cliff_matrices(
    sample_length: int,
    init_block_length: int,
    diversification: bool,
    output_dir: Path,
    modifications: int,
) -> (np.ndarray, np.ndarray):
    """
        A non-trivial representation of Clifford algebra - pait of two matrices in result
    Args:
        sample_length (int):
        init_block_length (int):
        diversification (bool) - more complex form of the sparse matrix with extra rotations

    Returns:
        (np.ndarray, np.ndarray):

    """
    dim = sample_length // 2
    if init_block_length == 2:
        bmat = np.identity(dim)
    else:
        block_length = init_block_length // 2
        block_number = dim // block_length
        block_number, block_length = decompose_closest(dim, block_number)

        file_path = output_dir / "gamma_core.npy"
        bmat = clifford_element(
            block_length=block_length,
            block_number=block_number,
            diverse_matrix=diversification,
            file_path=file_path,
            modifications=modifications,
        )

    zero = np.zeros_like(bmat)
    mat1 = np.block([[-bmat, zero], [zero, bmat]])
    mat2 = np.block([[zero, bmat], [bmat, zero]])
    return mat1, mat2


def get_gamma(
    output_path: Path, n_hours: int, dynamic_form: int, beta: np.ndarray, block_length: int, diversification: bool
) -> (np.ndarray, np.ndarray):
    """
    Calculate a pair of Clifford gamma matrices
    If dynamic_form = 0 do not use previous optimization results. If not, four additional possibilities

    - if  dynamic_form < 4 then store the compact core the same for both matrices and making
        the following changes in each iteration

                dynamic_form = 1 - reflection
                dynamic_form = 2 - rotation
                dynamic_form = 3 - reflection and rotation

    - if dynamic_form > 3 stores the whole form of gamma matrices, modifying them by
            dynamic_form = 4 - reflection and beta-rotation
            dynamic form = 5 - reflection, rotation and matrix exchange

    Returns two gamma matrices
    """
    gamma0_path = output_path / "gamma0.npy"
    gamma1_path = output_path / "gamma1.npy"
    if dynamic_form > 3:
        if gamma0_path.exists() and gamma1_path.exists():
            gamma0 = -beta @ np.load(gamma0_path) @ beta.transpose()
            gamma1 = -beta @ np.load(gamma1_path) @ beta.transpose()
            if dynamic_form == 5:
                gamma0, gamma1 = gamma1, gamma0
        else:
            gamma0, gamma1 = gen_cliff_matrices(
                n_hours,
                init_block_length=block_length,
                diversification=diversification,
                output_dir=output_path,
                modifications=0,
            )
        np.save(gamma0_path, gamma0, allow_pickle=True)
        np.save(gamma1_path, gamma1, allow_pickle=True)
    else:
        gamma0, gamma1 = gen_cliff_matrices(
            n_hours,
            init_block_length=block_length,
            diversification=diversification,
            output_dir=output_path,
            modifications=dynamic_form,
        )
    return gamma0, gamma1
