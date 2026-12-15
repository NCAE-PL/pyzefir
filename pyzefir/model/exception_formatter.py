from collections import defaultdict
from logging import Logger


class NetworkExceptionFormatter:
    def __init__(self, exc: Exception) -> None:
        self.exc, self.msg = self.sort_exceptions(exc)
        self.is_exception_group = isinstance(exc, ExceptionGroup)

    @staticmethod
    def sort_exceptions(exc: Exception) -> tuple[dict[str, list[Exception]], str]:
        if not isinstance(exc, ExceptionGroup):
            return {exc.__class__.__name__: [exc]}, exc.args[0]

        exceptions_dict = defaultdict(list)
        for e in exc.exceptions:
            exceptions_dict[e.__class__.__name__].append(e)
        return dict(exceptions_dict), exc.message

    def format(self, logger: Logger) -> None:
        if self.is_exception_group:
            logger.error(self.msg)
        for exc_class, exc_list in self.exc.items():
            logger.error(f"{exc_class:#^100}")
            for exc in exc_list:
                if not isinstance(exc, ExceptionGroup):
                    logger.error(f"{exc.args[0]}")
                    continue
                logger.error(f"{exc.message}")
                for e_sub in exc.exceptions:
                    logger.error(f"\t\t{e_sub.args[0]}")
