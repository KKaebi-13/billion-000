from abc import ABC, abstractmethod

from backend.domain.entities.token import Token


class AuthGateway(ABC):
    @abstractmethod
    async def issue_token(self) -> Token:
        """OAuth 2.0 액세스 토큰 요청"""
        ...

    @abstractmethod
    async def verify_token_remotely(self, token: Token) -> bool:
        """발급 받은 토큰이 외부 서버에서 유효하게 인증되면 True, 만료 또는 무효화되었으면 False"""
        ...
