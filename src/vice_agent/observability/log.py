"""Structured logging cho ViCE-Agent.

Dùng structlog để log JSON (production) hoặc pretty console (dev).
Cấu hình qua env:
    VICE_LOG_LEVEL=DEBUG|INFO|WARNING|ERROR (default INFO)
    VICE_LOG_JSON=0|1 (default 0 = pretty console)
"""

from __future__ import annotations

import logging
import os
import sys
from typing import cast

import structlog


def setup_logging(level: str | None = None, json_output: bool | None = None) -> None:
    """Cấu hình structlog + stdlib logging."""
    level = level or os.getenv("VICE_LOG_LEVEL", "INFO").upper()
    json_output = json_output if json_output is not None else os.getenv("VICE_LOG_JSON", "0") == "1"

    timestamper = structlog.processors.TimeStamper(fmt="iso")
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    renderer: structlog.types.Processor
    if json_output:
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=sys.stderr.isatty())

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        processor=renderer,
        foreign_pre_chain=shared_processors,
    )

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Lấy logger đã cấu hình."""
    return cast(structlog.stdlib.BoundLogger, structlog.get_logger(name))
