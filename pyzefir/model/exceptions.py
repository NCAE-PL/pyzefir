class NetworkValidatorException(Exception):
    pass


class NetworkValidatorExceptionGroup(NetworkValidatorException, ExceptionGroup):
    pass


class DisjunctiveValidatorException(Exception):
    pass


class FourierValidatorException(Exception):
    pass


class CliffordValidatorException(Exception):
    pass


class StorageValidatorException(Exception):
    pass
