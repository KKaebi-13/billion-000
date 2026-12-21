from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AccessToken:
    access_token: str
    token_type: str
    expires_in: int
    # 토큰을 성공적으로 발급 받은 시각
    issued_at: datetime
