import numpy as np

from pyzefir.model.network import NetworkElementsDict
from pyzefir.model.network_elements.energy_source_types.generator_type import (
    GeneratorType,
)
from pyzefir.model.network_elements.energy_source_types.storage_type import StorageType
from pyzefir.model.network_elements.energy_sources.generator import Generator
from pyzefir.model.network_elements.energy_sources.storage import Storage


def create_unique_array_of_tags(
    gen_items: list[Generator | GeneratorType],
    storage_items: list[Storage | StorageType],
) -> np.ndarray:
    """
    Creates unique array of tags from a list of generators and storages.

    Args:
        - gen_items (list[Generator | GeneratorType]): list of generator objects
        - storage_items (list[Storage | StorageType]): list of storage objects

    Returns:
        - np.ndarray: unique array of tags
    """
    gen_tags = [t for ele in gen_items for t in ele.tags]
    stor_tags = [t for ele in storage_items for t in ele.tags]
    return np.unique(gen_tags + stor_tags)


def methods_present(
    generators: NetworkElementsDict[Generator], storage_types: NetworkElementsDict[StorageType], filter: list[str]
) -> set[str]:
    """
    Check if iterative technics based on Fourier transform or Clifford algebras are present
    in the network to avoid preparing large matrices if they are not needed
    Check storage types and disjunctive generation for generators
    Return set of the methods if found at leas one unit satisfying methods in the filter
    """
    from_storages = set({v.generation_load_method for v in storage_types.values()}).intersection(set(filter))
    dis_gen = [v.disjunctive_generation for v in generators.values() if v.disjunctive_generation is not None]
    from_generators = set([el["method"] for el in dis_gen]).intersection(set(filter))
    return from_storages.union(from_generators)
