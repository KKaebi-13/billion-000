from abc import ABC, abstractmethod

from backend.domain.entities.token import Token


class AuthGateway(ABC):
    @abstractmethod
    async def issue_token(self) -> Token:
        """토스증권 서버에 OAuth 2.0 액세스 토큰 요청"""
        ...
