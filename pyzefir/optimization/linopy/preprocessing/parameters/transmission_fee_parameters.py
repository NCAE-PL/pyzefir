from dataclasses import dataclass

from pyzefir.model.network import NetworkElementsDict
from pyzefir.optimization.linopy.preprocessing.indices import Indices
from pyzefir.optimization.linopy.preprocessing.parameters import ModelParameters


@dataclass
class TransmissionFeeParameters(ModelParameters):
    """
    Class representing the transmission fee parameters.

    This class encapsulates the parameters related to transmission fees, including
    hourly profiles and scaling factors. These parameters are essential for calculating
    the cost associated with energy transmission across the network.
    """

    def __init__(
        self,
        transmission_fees: NetworkElementsDict,
        indices: Indices,
        scale: float = 1.0,
    ) -> None:
        """
        Initializes a new instance of the class.

        Args:
            - transmission_fees (NetworkElementsDict): The transmission fee elements in the network.
            - indices (Indices): The indices used for mapping various parameters.
            - scale (float, optional): A scaling factor for the transmission fees. Defaults to 1.0.
        """
        self.fee = self.fetch_element_prop(transmission_fees, indices.TF, "fee", sample=indices.H.ii)
        """ transmission fee hourly profile; transmission_fee -> (h -> fee[y]) """
        self.fee = self.scale(self.fee, scale)  # noqa
