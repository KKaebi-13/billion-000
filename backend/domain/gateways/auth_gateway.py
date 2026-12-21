# 추상 클래스를 만드는 파이썬 표준 모듈
from abc import ABC, abstractmethod

from backend.domain.entities.token import AccessToken


class AuthGateway(ABC):
    @abstractmethod
    async def issue_token(self) -> AccessToken:
        """토스증권 서버에 OAuth 2.0 액세스 토큰 발급 요청"""
        ...
