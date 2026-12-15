from pyzefir.model.network import Network
from pyzefir.model.network_element import NetworkElement
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector


def assert_same_exception_list(actual_exception_list: list, exception_list: list) -> None:
    assert len(actual_exception_list) == len(exception_list)

    actual_exception_list.sort(key=lambda x: str(x))
    exception_list.sort(key=lambda x: str(x))

    for actual, excepted in zip(actual_exception_list, exception_list):
        assert isinstance(actual, type(excepted))
        assert str(actual) == str(excepted)


def validate_and_raise(element: NetworkElement, network: Network) -> None:
    exception_collector = ValidationExceptionCollector()
    element.validate(network, exception_collector)
    exception_collector.raise_if_any()
