from datetime import datetime, timezone

import httpx

from backend.core.config import TossApiConfig
from backend.domain.entities.token import AccessToken
from backend.domain.gateways.auth_gateway import AuthGateway


class AuthClient(AuthGateway):
    ENDPOINT = "/oauth2/token"

    def __init__(self, config: TossApiConfig, timeout_seconds: float = 10.0) -> None:
        self._config = config
        self._timeout_seconds = timeout_seconds

    async def issue_token(self) -> AccessToken:
        url = f"{self._config.base_url}{self.ENDPOINT}"

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }
        form_data = {
            "grant_type": "client_credentials",
            "client_id": self._config.client_id,
            "client_secret": self._config.client_secret,
        }

        # 예외 처리
        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                response = await client.post(url=url, headers=headers, data=form_data)
        except httpx.TimeoutException as exc:
            raise RuntimeError(f"타임아웃: {self._timeout_seconds}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"네트워크 연결 실패: {exc}") from exc

        if response.status_code != 200:
            if response.status_code == 403:
                hint = " -> 현재 Wi-Fi 공인 IPv4가 토스증권 WTS 허용 IP에 등록되어 있는지 확인"
            elif response.status_code in (400, 401):
                hint = " -> .env 파일의 TOSS_CLIENT_ID / TOSS_CLIENT_SECRET 값 확인"
            else:
                hint = ""

            raise RuntimeError(
                f"토큰 발급 실패 (HTTP {response.status_code}): {response.text}{hint}"
            )

        # 응답 처리
        try:
            payload = response.json()
        except ValueError as exc:
            raise RuntimeError("JSON -> Dictionary 변환 실패: {exc}") from exc

        access_token = payload.get("access_token")
        token_type = payload.get("token_type", "Bearer")
        expires_in = payload.get("expires_in", 86400)

        if not access_token:
            raise RuntimeError(f"불완전한 응답: {payload}")

        return AccessToken(
            access_token=str(access_token),
            token_type=str(token_type),
            expires_in=int(expires_in),
            issued_at=datetime.now(timezone.UTC),
        )
