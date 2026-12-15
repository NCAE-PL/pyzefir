from pyzefir.model.network import NetworkElementsDict
from pyzefir.model.network_elements import DemandChunk, EnergySource
from pyzefir.optimization.linopy.preprocessing.indices import IndexingSet, Indices


def update_block_length_and_block_number(
    block_length: int, n_hours: int, default_block_number: int, require_even_block_length: bool = False
) -> (int, int):
    """
    Block number and bock length for a sparse matrix
    Default block number when block_length is None
    If the matrix is small, with number of hours smaller than default_block_number
    then no sparse matrix meaning that block number = 1
    """
    if n_hours <= default_block_number:
        return 1, n_hours
    else:
        block_number = n_hours // block_length if block_length is not None else default_block_number
        return decompose_closest(n_hours, block_number, require_even_block_length)


def decompose_closest(
    n_hours: int, initial_block_number: int, require_even_block_length: bool = False
) -> tuple[int, int]:
    """
    Function for determining the block length from a block number, such that
    block_length x block_number = n_hours

    If the initial_block_number cannot satisfy the relation above, then search for a different closest
    possible value

    If the block number satisfies the relation, block number and the corresponding block length
    are given

    require_even_block_length == True then search for even block length

    Arguments:
        n_hours - number of hours (timestamps)
        initial_block_number - initial block length in the sparse matrix
    Results:
    (block_number, block_length)
    """
    best_pair = None
    min_diff = float("inf")

    i = 1
    while i * i <= n_hours:
        even_as_zero = i % 2 if require_even_block_length else 0
        if n_hours % i == 0 and even_as_zero == 0:
            j = n_hours // i

            diff_i = abs(i - initial_block_number)
            if diff_i < min_diff:
                min_diff = diff_i
                best_pair = (i, j)

            diff_j = abs(j - initial_block_number)
            if diff_j < min_diff:
                min_diff = diff_j
                best_pair = (j, i)
        i += 1

    return best_pair


def get_demand_chunk_unit_indices(
    indices: Indices,
    energy_sources: NetworkElementsDict[EnergySource],
    energy_source_ii: IndexingSet,
    demand_chunks: NetworkElementsDict[DemandChunk],
) -> dict[int, set[int]]:
    """
    Get demand chunk unit (generators or storages) indices.

    This function retrieves the indices of demand chunks associated with given energy sources.
    It maps energy source indices to sets of demand chunk indices based on tags.

    Args:
        - indices (Indices): Object containing inverse mappings for demand chunks.
        - energy_sources (NetworkElementsDict[EnergySource]): Dictionary of energy sources network elements.
        - energy_source_ii (IndexingSet): Object for energy sources.
        - demand_chunks (NetworkElementsDict[DemandChunk]): Dictionary of demand chunks network elements.

    Returns:
        - dict[int, set[int]]: Dictionary mapping energy source indices to sets of demand chunk indices.
    """

    result: dict[int, set[int]] = dict()
    for energy_source in energy_sources.values():
        energy_source_dem_ch_indices = {
            indices.DEMCH.inverse[dem_chunk.name]
            for dem_chunk in demand_chunks.values()
            if dem_chunk.tag in energy_source.tags
        }
        if energy_source_dem_ch_indices:
            result[energy_source_ii.inverse[energy_source.name]] = energy_source_dem_ch_indices
    return result
