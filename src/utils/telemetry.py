import json
import logging
import time
import uuid
from contextvars import ContextVar
from functools import wraps
from typing import Callable, Any, Dict
from datetime import datetime

# ---------------------------
# Logging Setup
# ---------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------
# Context
# ---------------------------
_current_trace_id: ContextVar[str | None] = ContextVar("current_trace_id", default=None)

ENV = "dev"

# ---------------------------
# Core Utilities
# ---------------------------
def generate_trace_id() -> str:
    return str(uuid.uuid4())


def get_trace_id() -> str:
    trace_id = _current_trace_id.get()
    if trace_id is None:
        trace_id = generate_trace_id()
        _current_trace_id.set(trace_id)
    return trace_id


def set_trace_id(trace_id: str | None = None) -> str:
    trace_id = trace_id or generate_trace_id()
    _current_trace_id.set(trace_id)
    return trace_id


def clear_trace_id() -> None:
    _current_trace_id.set(None)


# ---------------------------
# Safe Serialization
# ---------------------------
def safe_serialize(obj):
    try:
        return obj.__dict__
    except Exception:
        return str(obj)


# ---------------------------
# Core Logging Function
# ---------------------------
def log_event(
    *,
    trace_id: str,
    step_name: str,
    level: str = "INFO",
    event: str,
    span: str = None,
    status: str = None,
    latency_ms: float = None,
    input_data: Dict[str, Any] = None,
    output_data: Dict[str, Any] = None,
    error: str = None,
    metadata: Dict[str, Any] = None,
):
    log = {
        "timestamp": datetime.utcnow().isoformat(),
        "level": level,
        "service": step_name,
        "environment": ENV,
        "trace_id": trace_id,
        "span": span,
        "event": event,
        "status": status,
        "latency_ms": latency_ms,
        "input": input_data,
        "output": output_data,
        "error": error,
        "metadata": metadata or {}
    }

    logger.info(json.dumps(log, default=safe_serialize))


# ---------------------------
# Decorator for Steps
# ---------------------------
def telemetry_step(trace_id: str):
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()

            try:
                result = func(*args, **kwargs)
                duration = (time.time() - start_time) * 1000

                log_event(
                    trace_id=trace_id,
                    step_name=func.__name__,
                    event="step_complete",
                    span=func.__name__,
                    status="success",
                    latency_ms=round(duration, 2),
                    input_data={
                        "args": str(args[1:]) if len(args) > 1 else None,
                    },
                    output_data={
                        "result_preview": str(result)[:200]
                    }
                )

                return result

            except Exception as e:
                duration = (time.time() - start_time) * 1000

                log_event(
                    level="ERROR",
                    event="step_failed",
                    span=span_name,
                    status="error",
                    latency_ms=round(duration, 2),
                    error=str(e)
                )

                raise

        return wrapper
    return decorator