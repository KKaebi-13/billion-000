import os
from dataclasses import dataclass

from dotenv import load_dotenv

from backend.core.exceptions import ConfigurationError
from backend.core.masking import conceal


@dataclass(frozen=True)
class TossApiConfig:
    client_id: str
    client_secret: str
    base_url: str
    # 토큰 만료 전 재발급을 위한 버퍼 시간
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


def load_toss_config() -> TossApiConfig:
    load_dotenv()

    client_id = os.getenv("TOSS_CLIENT_ID", "").strip()
    client_secret = os.getenv("TOSS_CLIENT_SECRET", "").strip()
    base_url = (
        os.getenv("TOSS_API_BASE_URL", "https://openapi.tossinvest.com")
        .strip()
        .rstrip("/")
    )
    refresh_buffer_raw = os.getenv("TOSS_TOKEN_REFRESH_BUFFER_SECONDS", "60").strip()

    # Validation
    if not client_id or client_id == "your_client_id_here":
        raise ConfigurationError("[Validation Failed] TOSS_CLIENT_ID")

    if not client_secret or client_secret == "your_client_secret_here":
        raise ConfigurationError("[Validation Failed] TOSS_CLIENT_SECRET")

    try:
        refresh_buffer_seconds = int(refresh_buffer_raw)
    except ValueError as exc:
        raise ConfigurationError(
            "[Validation Failed] TOSS_TOKEN_REFRESH_BUFFER_SECONDS: 정수가 아닙니다."
        ) from exc

    if refresh_buffer_seconds < 60:
        raise ConfigurationError(
            "[Validation Failed] TOSS_TOKEN_REFRESH_BUFFER_SECONDS: 60보다 작습니다."
        )

    return TossApiConfig(
        client_id=client_id,
        client_secret=client_secret,
        base_url=base_url,
        token_refresh_buffer_seconds=refresh_buffer_seconds,
    )
