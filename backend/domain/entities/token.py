from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Token:
    token: str
    token_type: str
    expires_in: int
    # 토큰을 발급 받은 시간
    issued_at: datetime
