import copy

import numpy as np


def th(x: int | float) -> int:
    return 1 if x >= 0 else 0


def is_even(n: int) -> bool:
    return n % 2 == 0


def getN(T: int) -> int:
    return int(T / 2) if is_even(T) else int((T - 1) / 2)


def gamma_mat(T: int) -> np.ndarray:
    """used to reconstruct vector from the transform"""
    N = getN(T)
    return np.array([[np.cos(n * 2 * np.pi / T * t - np.pi / 2 * th(n - N - 1)) for n in range(T)] for t in range(T)])


def kr(a: int | float, b: int | float) -> int:
    """generalized Kronceker Delta also to float numbers"""
    return 1 if a == b else 0


def get_f_power(N: int, power: float) -> np.ndarray:
    res = np.zeros((N, N))
    for i in range(N):
        res[i, i] = (2 - kr(i, 0) - kr(i, N / 2)) ** power
    return res


def get_beta(N: int) -> np.ndarray:
    res = gamma_mat(N) @ get_f_power(N, 1 / 2) / np.sqrt(N)
    return res


def sym_det(mat: np.ndarray) -> np.ndarray:
    """
    Symmetrization of a matrix such that the resulting matrox is of unitary determinant
    Args:
        mat: ndarray

    Returns:
        ndarray
    """
    dim = len(mat)
    sym_mat = mat + mat.transpose()
    return sym_mat / abs(np.linalg.det(sym_mat)) ** (1 / dim)


def get_symmetric_fourier(dim: int) -> np.ndarray:
    return sym_det(get_beta(dim))


def get_n_mat(mat: np.ndarray, nb: int, diverse_matrix: bool = True) -> dict:
    res_dict = dict()
    res_dict[0] = mat
    res_mat = copy.deepcopy(mat)
    res_dict[1] = res_mat
    if nb > 1:
        for n in range(2, nb):
            if diverse_matrix:
                res_mat = res_mat @ mat
            res_dict[n] = res_mat
    return res_dict


def block_diagonal(mat: np.ndarray, nb: int, diverse_matrix: bool = True) -> np.ndarray:
    dim = len(mat)
    zero = np.zeros((dim, dim))
    zero_list = [zero] * nb
    res_list = []
    mat_all = get_n_mat(mat, nb, diverse_matrix=diverse_matrix)
    for n in range(nb):
        elem = copy.deepcopy(zero_list)
        elem[n] = mat_all[n]
        res_list.append(elem)
    return np.block(res_list)
