from datetime import UTC, datetime

import httpx

from backend.core.config import TossApiConfig
from backend.domain.entities.token import Token
from backend.domain.gateways.auth_gateway import AuthGateway


class TossAuthClient(AuthGateway):
    ENDPOINT = "/oauth2/token"

    def __init__(self, config: TossApiConfig, timeout_seconds: float = 10.0) -> None:
        self._config = config
        self._timeout_seconds = timeout_seconds

    async def issue_token(self) -> Token:
        url = f"{self._config.base_url}{self.ENDPOINT}"

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }
        form_data = {
            "grant_type": "client_credentials",
            "client_id": self._config.client_id,
            "client_secret": self._config.client_secret,
        }

        # Exception handling
        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                response = await client.post(url=url, headers=headers, data=form_data)
        except httpx.TimeoutException as exc:
            raise RuntimeError(
                f"[타임아웃 발생] 설정: {self._timeout_seconds}초, 내용: {exc}"
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"[네트워크 연결 실패] 내용: {exc}") from exc

        # Status code handling
        if response.status_code != 200:
            if response.status_code == 403:
                hint = "토스증권 WTS 허용 IP 등록"
            elif response.status_code in (400, 401):
                hint = "TOSS_CLIENT_ID, TOSS_CLIENT_SECRET 확인"
            else:
                hint = "기타, 토스증권 공식문서 확인"

            raise RuntimeError(
                f"[요청 실패] 코드: {response.status_code}, 결과: {response.text}, 참고: {hint}"
            )

        # Response body handling
        try:
            payload = response.json()
        except ValueError as exc:
            raise ValueError(f"[파싱 실패] 내용: {exc}") from exc

        if not isinstance(payload, dict):
            raise TypeError(f"[파싱 실패] 잘못된 응답 형식: {type(payload).__name__}")

        token = payload.get("access_token")
        token_type = payload.get("token_type", "Bearer")
        expires_in = payload.get("expires_in", 86400)

        if not token:
            raise ValueError(f"불완전한 응답: {payload}")

        return Token(
            token=str(token),
            token_type=str(token_type),
            expires_in=int(expires_in),
            issued_at=datetime.now(UTC),
        )
