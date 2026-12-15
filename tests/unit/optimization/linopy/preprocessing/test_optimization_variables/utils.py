from pyzefir.model.network import Network
from pyzefir.optimization.linopy.preprocessing.indices import Indices


def get_generators_energy_types(
    network: Network,
    indices: Indices,
) -> dict[int, set[str]]:
    result = dict()
    for generator in network.generators.values():
        generator_idx = indices.GEN.inverse[generator.name]
        result[generator_idx] = network.generator_types[generator.energy_source_type].energy_types
    return result


def get_storages_energy_type(
    network: Network,
    indices: Indices,
) -> dict[int, str]:
    result = dict()
    for storage in network.storages.values():
        storage_idx = indices.STOR.inverse[storage.name]
        result[storage_idx] = network.storage_types[storage.energy_source_type].energy_type
    return result
