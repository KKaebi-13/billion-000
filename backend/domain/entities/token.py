from dataclasses import dataclass
from datetime import datetime, timedelta

from backend.core.masking import conceal
from backend.core.validation import is_blank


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

    @property
    def authorization_header(self) -> str:
        return f"{self.token_type} {self.token}"

    def remaining_seconds(self, checks_at: datetime) -> int:
        """토큰 만료까지 남은 시간(이미 만료된 경우, 0) 반환"""
        delta_seconds = int((self.expires_at - checks_at).total_seconds())
        return max(0, delta_seconds)

    def is_locally_valid(
        self, checks_at: datetime, refresh_buffer_seconds: int
    ) -> bool:
        """
        Validation
        - 토큰이 빈 값인지
        - 토큰이 갱신 대상인지
        """
        if is_blank(self.token):
            return False

        return self.remaining_seconds(checks_at) > refresh_buffer_seconds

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
    """Validation 검사 결과를 담는 클래스"""

    # 최종 판정
    is_valid: bool
    # 로컬 유효 여부
    local_valid: bool
    # 서버 확인 결과(아직 검사를 수행하지 않은 경우, None)
    remote_valid: bool | None
    # 최종 판정의 근거
    reason: str
    # 검사 수행 시각
    checks_at: datetime
    # 검사 시점부터 만료까지 남은 시간
    remaining_seconds: int
