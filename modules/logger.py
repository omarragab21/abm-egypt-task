import logging
import json
import sys
from datetime import datetime, timezone
from typing import Any, Dict

class JSONFormatter(logging.Formatter):
    """Formats log records as a JSON object."""
    def format(self, record: logging.LogRecord) -> str:
        log_obj: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        
        if hasattr(record, "props"):
            log_obj.update(record.props)  # type: ignore

        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_obj)

def get_logger(name: str) -> logging.Logger:
    """Configures and returns a structured logger."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger

class StructuredLogger:
    """Adapter to allow easy property injection."""
    def __init__(self, name: str):
        self._logger = get_logger(name)

    def info(self, msg: str, **kwargs):
        self._logger.info(msg, extra={"props": kwargs})

    def error(self, msg: str, **kwargs):
        self._logger.error(msg, extra={"props": kwargs})

    def warning(self, msg: str, **kwargs):
        self._logger.warning(msg, extra={"props": kwargs})
        
    def debug(self, msg: str, **kwargs):
        self._logger.debug(msg, extra={"props": kwargs})
