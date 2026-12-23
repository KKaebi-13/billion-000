from dataclasses import dataclass
from datetime import datetime, timedelta

from backend.core.masking import conceal


@dataclass(frozen=True)
class Token:
    token: str
    token_type: str
    expires_in: int
    # 토큰을 발급 받은 시각
    issued_at: datetime

    @property
    def expires_at(self) -> datetime:
        return self.issued_at + timedelta(seconds=self.expires_in)

    def remaining_seconds(self, now: datetime) -> int:
        """토큰 만료까지 남은 시간(이미 만료되었다면, 0) 반환"""
        delta_seconds = int((self.expires_at - now).total_seconds())
        return max(0, delta_seconds)

    def is_locally_valid(self, buffer_seconds: int, now: datetime) -> bool:
        """
        Validation
        - 토큰이 빈 값인지
        - 토큰이 만료되었거나 갱신 필요 시점인지
        """
        if not self.token.strip():
            return False

        return self.remaining_seconds(now=now) > buffer_seconds

    def authorization_header(self) -> str:
        return f"{self.token_type} {self.token}"

    def __repr__(self) -> str:
        return (
            "Token("
            f"token='{conceal(self.token)}', "
            f"token_type='{self.token_type}', "
            f"expires_in={self.expires_in}, "
            f"issued_at={self.issued_at.isoformat()}, "
            f"expires_at={self.expires_at.isoformat()}"
            ")"
        )


@dataclass(frozen=True)
class TokenValidationResult:
    """로컬 및 서버 유효성 검사 결과를 담는 클래스"""

    # 최종 유효 여부
    is_valid: bool
    # 로컬 유효 여부
    local_valid: bool
    # 서버 확인 결과(아직 검사를 수행하지 않은 경우 None)
    remote_valid: bool | None
    # 최종 판정이 내려진 사유
    reason: str
    # 검사 수행 시각
    checked_at: datetime
    # 검사 시점 기준 만료까지 남은 시간
    remaining_seconds: int
