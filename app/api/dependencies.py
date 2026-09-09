from dataclasses import dataclass

from app.config import get_required_env


@dataclass(frozen=True)
class AppConfig:
    openrouter_api_key_configured: bool
    openrouter_model_configured: bool


def get_app_config() -> AppConfig:
    """Return non-sensitive application configuration readiness."""

    try:
        get_required_env("OPENROUTER_API_KEY")
        api_key_configured = True
    except RuntimeError:
        api_key_configured = False

    try:
        get_required_env("OPENROUTER_MODEL")
        model_configured = True
    except RuntimeError:
        model_configured = False

    return AppConfig(
        openrouter_api_key_configured=api_key_configured,
        openrouter_model_configured=model_configured,
    )
