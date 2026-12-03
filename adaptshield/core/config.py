import math
import os
from dataclasses import dataclass


def _env_float(name: str, default: float, *, minimum: float, maximum: float) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default
    if not math.isfinite(value):
        return default
    return min(maximum, max(minimum, value))


def _env_int(name: str, default: int, *, minimum: int, maximum: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default
    return min(maximum, max(minimum, value))


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = os.getenv("ADAPTSHIELD_APP_NAME", "AdaptShield")
    app_version: str = os.getenv("ADAPTSHIELD_APP_VERSION", "0.2.0")
    threat_threshold: float = _env_float(
        "ADAPTSHIELD_THREAT_THRESHOLD", 0.65, minimum=0.0, maximum=1.0
    )
    context_window_turns: int = _env_int(
        "ADAPTSHIELD_CONTEXT_WINDOW_TURNS", 12, minimum=1, maximum=100
    )
    rule_namespace: str = os.getenv("ADAPTSHIELD_RULE_NAMESPACE", "llm_firewall")
    trusted_model_path: str | None = os.getenv("ADAPTSHIELD_TRUSTED_MODEL_PATH") or None


settings = Settings()
