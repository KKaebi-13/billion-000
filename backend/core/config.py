import os
from dataclasses import dataclass

from dotenv import load_dotenv

from backend.core.exceptions import ConfigurationError
from backend.core.masking import conceal
from backend.core.validation import is_blank, is_defaults


@dataclass(frozen=True)
class TossApiConfig:
    client_id: str
    client_secret: str
    base_url: str
    # 토큰 만료 전 재발급을 수행하기 위한 버퍼 시간
    token_refresh_buffer_seconds: int

    def __repr__(self) -> str:
        return (
            "TossApiConfig("
            f"client_id='{conceal(self.client_id)}', "
            f"client_secret='{conceal(self.client_secret)}', "
            f"base_url='{self.base_url}', "
            f"token_refresh_buffer_seconds={self.token_refresh_buffer_seconds}"
            ")"
        )


def load_toss_api_config() -> TossApiConfig:
    load_dotenv()

    client_id_key = "TOSS_CLIENT_ID"
    client_id_defaults = "your_client_id_here"

    client_secret_key = "TOSS_CLIENT_SECRET"
    client_secret_defaults = "your_client_secret_here"

    base_url_key = "TOSS_API_BASE_URL"
    base_url_defaults = "https://openapi.tossinvest.com"

    refresh_buffer_key = "TOSS_TOKEN_REFRESH_BUFFER_SECONDS"
    refresh_buffer_defaults = "60"

    client_id = os.getenv(client_id_key, client_id_defaults).strip()
    client_secret = os.getenv(client_secret_key, client_secret_defaults).strip()
    base_url = os.getenv(base_url_key, base_url_defaults).strip().rstrip("/")
    refresh_buffer_raw = os.getenv(refresh_buffer_key, refresh_buffer_defaults).strip()

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------
    if is_defaults(client_id, client_id_defaults):
        raise ConfigurationError(f"{client_id_key} should not be defaults.")

    if is_defaults(client_secret, client_secret_defaults):
        raise ConfigurationError(f"{client_secret_key} should not be defaults.")

    try:
        refresh_buffer_seconds = int(refresh_buffer_raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"{refresh_buffer_key} should be INT.", details=f"details(exc): {exc}"
        ) from exc

    if refresh_buffer_seconds < 60:
        raise ConfigurationError(
            f"{refresh_buffer_key} should be over {refresh_buffer_defaults}"
        )

    return TossApiConfig(
        client_id=client_id,
        client_secret=client_secret,
        base_url=base_url,
        token_refresh_buffer_seconds=refresh_buffer_seconds,
    )
