from datetime import UTC, datetime
from typing import NoReturn

import httpx

from backend.core.config import TossApiConfig
from backend.core.exceptions import ApiAuthError, ApiNetworkError, ApiResponseError
from backend.domain.entities.token import Token
from backend.domain.gateways.auth_gateway import AuthGateway


class TossAuthClient(AuthGateway):
    # 토스증권 OAuth 2.0 토큰 요청 엔드포인트
    TOKEN_ENDPOINT = "/oauth2/token"
    # 발급 받은 토큰이 서버에서 정상 통과되는지 확인하기 위한 Market Data 조회 엔드포인트
    VERIFY_ENDPOINT = "/api/v1/orderbook?symbol=005930"

    def __init__(self, config: TossApiConfig, timeout_seconds: float = 10.0) -> None:
        self._config = config
        self._timeout_seconds = timeout_seconds

    async def issue_token(self) -> Token:
        url = f"{self._config.base_url}{self.TOKEN_ENDPOINT}"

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
            raise ApiNetworkError(
                message=f"[Timeout] {self._timeout_seconds}초를 초과했습니다."
            ) from exc
        except httpx.RequestError as exc:
            raise ApiNetworkError(message=f"[Network Failed] {exc}") from exc

        # Status code handling
        if response.status_code != 200:
            self._raise_http_error(response=response, action=self.TOKEN_ENDPOINT)

        # Payload handling
        try:
            payload = response.json()
        except ValueError as exc:
            raise ApiResponseError(
                message=f"[Parsing Failed] JSON으로 해석할 수 없습니다: {exc}",
                action=self.TOKEN_ENDPOINT,
                status_code=response.status_code,
            ) from exc

        if not isinstance(payload, dict):
            raise ApiResponseError(
                message=f"[Parsing Failed] JSON 객체가 아닙니다: {type(payload).__name__}",
                action=self.TOKEN_ENDPOINT,
                status_code=response.status_code,
            )

        token = payload.get("access_token")
        token_type = payload.get("token_type", "Bearer")
        expires_in = payload.get("expires_in", 86400)

        # Validation
        if not token:
            raise ApiResponseError(
                message="[Response Error] 잘못된 토큰입니다.",
                action=self.TOKEN_ENDPOINT,
                status_code=response.status_code,
            )

        try:
            expires_in = int(expires_in)
        except (ValueError, TypeError) as exc:
            raise ApiResponseError(
                message="[Response Error] 잘못된 유효기간입니다.",
                action=self.TOKEN_ENDPOINT,
                status_code=response.status_code,
            ) from exc

        return Token(
            token=str(token),
            token_type=str(token_type),
            expires_in=expires_in,
            issued_at=datetime.now(UTC),
        )

    async def verify_token_remotely(self, token: Token) -> bool:
        """
        GET /api/v1/accounts 호출을 통해 토큰의 서버-side 유효성 검증
        - 200 OK: True 반환
        - 401 Unauthorized: False 반환
        - 403 또는 5xx 등: 커스텀 예외 발생
        """
        url = f"{self._config.base_url}{self.VERIFY_ENDPOINT}"

        headers = {
            "Authorization": token.authorization_header(),
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                response = await client.get(url=url, headers=headers)
        except httpx.TimeoutException as exc:
            raise ApiNetworkError(
                message=f"[Timeout] {self._timeout_seconds}초를 초과했습니다."
            ) from exc
        except httpx.RequestError as exc:
            raise ApiNetworkError(message=f"[Network Failed] {exc}") from exc

        if response.status_code == 200:
            return True
        elif response.status_code == 401:
            return False
        else:
            self._raise_http_error(response=response, action=self.VERIFY_ENDPOINT)

    def _raise_http_error(self, response: httpx.Response, action: str) -> NoReturn:
        detail_message = f"header: {response.headers}, body: {response.text}"
        error_code: str | None = None

        # 에러 본문이 JSON인 경우
        try:
            error_body = response.json()

            if isinstance(error_body, dict):
                error_field = error_body.get("error")

                # Case 1: {"error": {"code": , ...}}
                if isinstance(error_field, dict):
                    raw_code = error_field.get("code")
                    error_code = str(raw_code) if raw_code else None
                # Case 2: {"error": , ...}
                elif isinstance(error_field, str):
                    error_code = error_field
        # 에러 본문이 JSON이 아닌 경우
        except ValueError:
            pass

        # Client Issue
        if response.status_code in (400, 401, 403):
            raise ApiAuthError(
                message=f"[Auth Failed ({response.status_code}, '{action}')] {detail_message}",
                action=action,
                status_code=response.status_code,
                error_code=error_code,
            )
        # Server Issue
        else:
            raise ApiResponseError(
                message=f"[Response Failed ({response.status_code}, '{action}')] {detail_message}",
                action=action,
                status_code=response.status_code,
                error_code=error_code,
            )
