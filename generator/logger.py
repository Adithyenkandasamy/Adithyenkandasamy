"""Structured logging with automatic secret redaction for ADITHYEN® Digital Playground."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

_SECRET_RE = re.compile(r"(gh[pousr]_[A-Za-z0-9_]+|gsk_[A-Za-z0-9_]+|AIza[0-9A-Za-z\-_]+)")


def _redact(text: str) -> str:
    return _SECRET_RE.sub("[REDACTED]", text)


class _StructuredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "module": record.name,
            "msg": _redact(record.getMessage()),
        }
        extra_fields = getattr(record, "fields", None)
        if isinstance(extra_fields, dict):
            payload["fields"] = {k: _redact(str(v)) for k, v in extra_fields.items()}
        return json.dumps(payload, ensure_ascii=False)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(_StructuredFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
