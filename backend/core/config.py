import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class TossApiConfig:
    client_id: str
    client_secret: str
    base_url: str

    def __repr__(self) -> str:
        return (
            "TossApiConfig("
            f"client_id={self.conceal(self.client_id)}, "
            f"client_secret={self.conceal(self.client_secret)}, "
            f"base_url='{self.base_url}'"
            ")"
        )

    # client_id와 client_secret은 민감 데이터이므로 글자 수만 출력
    def conceal(self, sensitive_data: str) -> str:
        return f"{len(sensitive_data)}자"


def load_toss_config() -> TossApiConfig:
    load_dotenv()

    client_id = os.getenv("TOSS_CLIENT_ID", "").strip()
    client_secret = os.getenv("TOSS_CLIENT_SECRET", "").strip()
    base_url = (
        os.getenv("TOSS_API_BASE_URL", "https://openapi.tossinvest.com")
        .strip()
        .rstrip("/")
    )

    # Validation
    if not client_id or client_id == "your_client_id_here":
        raise ValueError("[유효성 검증 실패] 변수: TOSS_CLIENT_ID")

    if not client_secret or client_secret == "your_client_secret_here":
        raise ValueError("[유효성 검증 실패] 변수: TOSS_CLIENT_SECRET")

    return TossApiConfig(
        client_id=client_id,
        client_secret=client_secret,
        base_url=base_url,
    )
