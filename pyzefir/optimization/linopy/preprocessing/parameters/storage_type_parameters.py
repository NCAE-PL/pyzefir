from dataclasses import dataclass

from pyzefir.model.network import NetworkElementsDict
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.parameters import ModelParameters


@dataclass
class StorageTypeParameters(ModelParameters):
    """
    Class representing the storage type parameters.

    This class holds parameters specific to different types of storage units,
    including their capacities, costs, and efficiencies. These parameters are
    critical for evaluating the performance and economic viability of storage technologies.
    """

    def __init__(
        self,
        storage_types: NetworkElementsDict,
        indices: Indices,
        scale: float = 1.0,
    ) -> None:
        """
        Initializes a new instance of the class.

        Args:
            - storage_types (NetworkElementsDict): The types of storage in the network.
            - indices (Indices): The indices used for mapping various parameters.
            - scale (float, optional): A scaling factor for capacity costs. Defaults to 1.0.
        """
        self.max_capacity = self.fetch_element_prop(storage_types, indices.TSTOR, "max_capacity", sample=indices.Y.ii)
        """ storage max capacity in a given year """
        self.min_capacity = self.fetch_element_prop(storage_types, indices.TSTOR, "min_capacity", sample=indices.Y.ii)
        """ storage min capacity in a given year """
        self.max_capacity_increase = self.fetch_element_prop(
            storage_types, indices.TSTOR, "max_capacity_increase", sample=indices.Y.ii
        )
        """ storage capacity increase upper bound of capacity increase in a given year """
        self.min_capacity_increase = self.fetch_element_prop(
            storage_types, indices.TSTOR, "min_capacity_increase", sample=indices.Y.ii
        )
        """ storage capacity increase lower bound of capacity increase in a given year """
        self.capex = self.scale(
            self.fetch_element_prop(  # noqa
                storage_types, indices.TSTOR, "capex", sample=indices.Y.ii
            ),
            scale,
        )
        """ storage type capex per capacity unit """
        self.opex = self.scale(
            self.fetch_element_prop(storage_types, indices.TSTOR, "opex", sample=indices.Y.ii),
            scale,
        )
        """ storage type opex per capacity unit """
        self.lt = self.fetch_element_prop(
            storage_types,
            indices.TSTOR,
            "life_time",
        )
        """ storage type life time """
        self.bt = self.fetch_element_prop(
            storage_types,
            indices.TSTOR,
            "build_time",
        )
        """ storage type build time """
        self.energy_loss = self.fetch_element_prop(storage_types, indices.TSTOR, "energy_loss", sample=indices.Y.ii)
        self.tags = self.get_set_prop_from_element(storage_types, "tags", indices.TSTOR, indices.T_TAGS)
        """ storage type tags """
        self.power_utilization = self.fetch_element_prop(storage_types, indices.TSTOR, "power_utilization")
        """ storage power utilization """
