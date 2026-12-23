from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Self

from backend.domain.entities.token import Token, TokenValidationResult
from backend.domain.gateways.auth_gateway import AuthGateway


class TokenManager:
    """
    단일 주체 토큰 관리자
    - Singleton
    - 비동기 잠금(asyncio.Lock)을 통해 동시 다발 요청에 따른 중복 발급 방지
    """

    _instance: TokenManager | None = None

    def __new__(cls, *args: object, **kwargs: object) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(
        self,
        auth_gateway: AuthGateway,
        refresh_buffer_seconds: int = 60,
    ) -> None:
        if getattr(self, "_initialized", False):
            return

        self._auth_gateway: AuthGateway = auth_gateway
        self._refresh_buffer_seconds: int = refresh_buffer_seconds
        # 현재 메모리에 보관 중인 단일 토큰(발급 전에는 None)
        self._current_token: Token | None = None
        self._lock: asyncio.Lock = asyncio.Lock()
        # 토큰 요청을 보낸 누적 횟수(단일 발급 검증·모니터링용)
        self._issue_count: int = 0
        # 초기화 완료 표식을 위한 플래그 변수
        self._initialized: bool = True

    @property
    def current_token(self) -> Token | None:
        return self._current_token

    @property
    def issue_count(self) -> int:
        return self._issue_count

    async def get_valid_token(
        self,
        check_remote: bool = False,
        now: datetime | None = None,
    ) -> Token:
        """
        항상 사용 가능한 토큰 반환
        - 캐시된 토큰이 유효하면 그대로 사용
        - 토큰이 없거나 기간이 만료(또는 버퍼 이내)인 경우, Lock 걸고 1회만 재발급
        - check_remote=True이면, 서버 검증 수행
        """
        if self._is_cached_token_usable(now=now):
            # 해당 조건을 통과하면, _current_token은 non-optional
            assert self._current_token is not None

            if not check_remote:
                return self._current_token

            if await self._auth_gateway.verify_token_remotely(self._current_token):
                return self._current_token

        # 무효한 토큰 기억
        stale_token = self._current_token
        async with self._lock:
            # 대기 중에 앞선 요청에 의해 이미 새 토큰으로 교체되었을 가능성 판정
            if self._current_token is not stale_token and self._is_cached_token_usable(
                now=now
            ):
                assert self._current_token is not None
                return self._current_token

            new_token = await self._auth_gateway.issue_token()
            self._current_token = new_token
            self._issue_count += 1

            return new_token

    async def validate_current_token(
        self,
        checked_at: datetime,
        check_remote: bool = True,
    ) -> TokenValidationResult:
        """
        캐시된 토큰의 유효성을 단계별로 검사
        - 1단계(필수): 토큰 존재 여부 및 로컬 유효 시간 검증
        - 2단계(선택): 서버 검증
        """

        # Case 0: 아직 토큰 미발급
        if self._current_token is None:
            return TokenValidationResult(
                is_valid=False,
                local_valid=False,
                remote_valid=None,
                reason="현재 발급된 토큰이 없습니다.",
                checked_at=checked_at,
                remaining_seconds=0,
            )

        remaining_seconds = self._current_token.remaining_seconds(now=checked_at)

        is_locally_valid = self._current_token.is_locally_valid(
            buffer_seconds=self._refresh_buffer_seconds,
            now=checked_at,
        )
        # Case 1: 로컬상 토큰이 만료되었거나 버퍼 이내로 임박
        if not is_locally_valid:
            return TokenValidationResult(
                is_valid=False,
                local_valid=False,
                remote_valid=None,
                reason=(
                    f"현재 토큰은 재발급 대상입니다. "
                    f"(남은 시간: {remaining_seconds}초, 버퍼 기준: {self._refresh_buffer_seconds}초)"
                ),
                checked_at=checked_at,
                remaining_seconds=remaining_seconds,
            )

        # Case 2: 로컬상 토큰 유효 & 서버 검증 미요청
        if not check_remote:
            return TokenValidationResult(
                is_valid=True,
                local_valid=True,
                remote_valid=None,
                reason="현재 토큰은 유효합니다. (단, 서버 검증은 수행하지 않았습니다.)",
                checked_at=checked_at,
                remaining_seconds=remaining_seconds,
            )

        remote_valid = await self._auth_gateway.verify_token_remotely(
            self._current_token
        )

        # Case 3: 로컬상 토큰 유효 & 서버 검증
        if remote_valid:
            return TokenValidationResult(
                is_valid=True,
                local_valid=True,
                remote_valid=True,
                reason="현재 토큰은 유효합니다.",
                checked_at=checked_at,
                remaining_seconds=remaining_seconds,
            )

        # Case 4: 로컬상 토큰 유효 & 서버 검증 실패
        return TokenValidationResult(
            is_valid=False,
            local_valid=True,
            remote_valid=False,
            reason="현재 토큰은 재발급 대상입니다. 서버에서 무효화되었습니다.",
            checked_at=checked_at,
            remaining_seconds=remaining_seconds,
        )

    async def reissue_token(self) -> Token:
        async with self._lock:
            new_token = await self._auth_gateway.issue_token()
            self._current_token = new_token
            self._issue_count += 1
            return new_token

    def _is_cached_token_usable(self, now: datetime) -> bool:
        return self._current_token is not None and self._current_token.is_locally_valid(
            buffer_seconds=self._refresh_buffer_seconds,
            now=now,
        )

    @classmethod
    def reset_instance(cls) -> None:
        """(테스트 전용) 싱글톤 인스턴스 초기화"""
        cls._instance = None
