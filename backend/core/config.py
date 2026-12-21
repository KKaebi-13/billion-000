import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class TossApiConfig:
    client_id: str
    client_secret: str
    base_url: str

    # 해당 객체를 화면에 출력할 때 파이썬이 호출하는 특수 메서드
    def __repr__(self) -> str:
        return f"TossApiConfig(base_url='{self.base_url}')"


def load_api_config() -> TossApiConfig:

    # 프로젝트 루트 경로의 .env 파일을 찾고 내부의 KEY=VALUE 항목을 환경변수로 등록
    load_dotenv()

    client_id = os.getenv("TOSS_CLIENT_ID", "").strip()
    client_secret = os.getenv("TOSS_CLIENT_SECRET", "").strip()
    base_url = (
        os.getenv("TOSS_API_BASE_URL", "https://openapi.tossinvest.com")
        .strip()
        .rstrip("/")
    )

    # 빈 값이거나 .env.example의 안내 문구인 경우, 오류를 발생시켜 실행 중지
    if not client_id or client_id == "your_client_id_here":
        raise ValueError("TOSS_CLIENT_ID가 비정상입니다.")

    if not client_secret or client_secret == "your_client_secret_here":
        raise ValueError("TOSS_CLIENT_SECRET이 비정상입니다.")

    return TossApiConfig(
        client_id=client_id,
        client_secret=client_secret,
        base_url=base_url,
    )
