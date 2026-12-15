import logging
from collections import defaultdict

from pyzefir.optimization.linopy.constraints_builder.builder import (
    PartialConstraintsBuilder,
)

_logger = logging.getLogger(__name__)


class CapacityBindingBuilder(PartialConstraintsBuilder):
    """
    A class for building capacity binding constraints for generators in an energy model.

    This class focuses on creating constraints that ensure generators grouped under
    the same capacity binding name maintain equal capacity across specific time periods.
    It defines a method for ramp-up constraints to enforce this binding.
    """

    def build_constraints(self) -> None:
        """
        Build capacity binding constraints
        """
        _logger.info("Capacity binding constraints builder is working...")
        self.capacity_binding_constraint()
        _logger.info("Capacity binding constraints builder is finished!")

    def capacity_binding_constraint(self) -> None:
        """
        Establish capacity binding constraints for generators.

        Groups generators by capacity binding names and ensures that
        generators in the same group have equal capacity by adding
        constraints between a reference generator and others in the group.
        """
        grouped_gens = defaultdict(list)
        for gen_idx, cb_name in self.parameters.gen.capacity_binding.items():
            grouped_gens[cb_name].append(gen_idx)
        cap = self.variables.gen.cap
        for binding_name, grouped_gen in grouped_gens.items():
            if len(grouped_gen) >= 2:
                ref_gen_idx, *other_gen_idxs = grouped_gen
                ref_cap = cap.isel(gen=ref_gen_idx, year=self.indices.Y.ii[1:])
                for gen_idx in other_gen_idxs:
                    self.model.add_constraints(
                        ref_cap == cap.isel(gen=gen_idx, year=self.indices.Y.ii[1:]),
                        name=f"{ref_gen_idx}_{gen_idx}_CAPACITY_BINDING_{binding_name}_CONSTRAINT",
                    )
        _logger.debug("Build capacity binding constraints: Done")
