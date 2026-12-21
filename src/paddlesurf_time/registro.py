import structlog
from structlog.typing import FilteringBoundLogger


def registro(nivel: str) -> FilteringBoundLogger:
    return structlog.wrap_logger(
        structlog.PrintLogger(),
        wrapper_class=structlog.make_filtering_bound_logger(nivel),
        processors=[structlog.processors.add_log_level, structlog.processors.TimeStamper(fmt="iso"), structlog.processors.JSONRenderer()],
    )
