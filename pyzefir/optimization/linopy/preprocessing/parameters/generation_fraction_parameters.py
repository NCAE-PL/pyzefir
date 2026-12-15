from dataclasses import dataclass

from pyzefir.model.network import NetworkElementsDict
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.parameters import ModelParameters


@dataclass
class GenerationFractionParameters(ModelParameters):
    """
    Class representing the generation fraction parameters, including tags, subtags, and generation fractions.

    This class encapsulates parameters related to generation fractions for various energy types, including minimum
    and maximum generation fractions. It facilitates access to these parameters for energy modeling and analysis.
    """

    def __init__(self, generation_fractions: NetworkElementsDict, indices: Indices) -> None:
        """
        Initializes a new instance of the class.

        Args:
            - generation_fractions (NetworkElementsDict): Dictionary containing generation fraction elements.
            - indices (Indices): Indices for accessing properties within the generation fractions.
        """
        self.tag = self.get_index_from_prop(generation_fractions, indices.GF, indices.TAGS, "tag")
        self.sub_tag = self.get_index_from_prop(generation_fractions, indices.GF, indices.TAGS, "sub_tag")
        self.et = self.get_index_from_prop(generation_fractions, indices.GF, indices.ET, "energy_type")
        self.fraction_type = self.fetch_element_prop(generation_fractions, indices.GF, "fraction_type")
        self.min_generation_fraction = self.fetch_element_prop(
            generation_fractions, indices.GF, "min_generation_fraction", indices.Y.ii
        )
        self.max_generation_fraction = self.fetch_element_prop(
            generation_fractions, indices.GF, "max_generation_fraction", indices.Y.ii
        )
