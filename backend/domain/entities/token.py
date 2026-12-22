from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.core.masking import conceal

KST = ZoneInfo("Asia/Seoul")


@dataclass(frozen=True)
class Token:
    token: str
    token_type: str
    expires_in: int
    # 토큰을 발급 받은 시간
    issued_at: datetime

    # print(token) 시 원본 액세스 토큰이 실수로 노출되지 않도록 보호합니다.
    def __repr__(self) -> str:
        return (
            "Token("
            f"token={conceal(self.token)}, "
            f"token_type='{self.token_type}', "
            f"expires_in={self.expires_in}, "
            f"issued_at='{self.issued_at.astimezone(KST).isoformat()}'"
            ")"
        )
