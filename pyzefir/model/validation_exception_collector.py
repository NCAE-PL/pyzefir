from collections.abc import Iterable

from pyzefir.model.exceptions import NetworkValidatorException, NetworkValidatorExceptionGroup


class ValidationExceptionCollector(list[NetworkValidatorException]):
    """Collect network validation errors."""

    def append(self, exception: NetworkValidatorException) -> None:
        super().append(exception)

    def extend(self, exceptions: Iterable[NetworkValidatorException]) -> None:
        for exception in exceptions:
            self.append(exception)

    def raise_if_any(self) -> None:
        if self:
            raise NetworkValidatorExceptionGroup("Following errors found during network validation: ", self)

    def raise_first_if_any(self) -> None:
        if self:
            raise self[0]
