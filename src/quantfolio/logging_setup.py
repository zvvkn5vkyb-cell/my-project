"""Structured logging configuration (structlog)."""

from __future__ import annotations

import logging
import sys

import structlog

from quantfolio.config import LoggingConfig


def setup_logging(cfg: LoggingConfig | None = None) -> None:
    cfg = cfg or LoggingConfig()
    level = getattr(logging, cfg.level)
    logging.basicConfig(stream=sys.stderr, level=level, format="%(message)s")
    renderer: structlog.types.Processor
    if cfg.fmt == "json":
        renderer = structlog.processors.JSONRenderer(sort_keys=True)
    else:
        renderer = structlog.dev.ConsoleRenderer()
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=True,
    )
