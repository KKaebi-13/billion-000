class BillionError(Exception):
    """billion-000 프로젝트에서 발생하는 최상위 예외 클래스"""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ConfigurationError(BillionError):
    """.env가 누락되었거나 잘못된 경우"""


class ExternalApiError(BillionError):
    """외부 API 연동 과정에서 발생하는 공통 예외 클래스"""

    def __init__(
        self,
        message: str,
        action: str,
        status_code: int | None = None,
        error_code: str | None = None,
    ) -> None:
        super().__init__(message)
        self.action = action
        self.status_code = status_code
        self.error_code = error_code


class ApiNetworkError(ExternalApiError):
    """통신 자체를 실패한 경우"""

    def __init__(self, message: str, action: str) -> None:
        super().__init__(message, action)


class ApiAuthError(ExternalApiError):
    """통신 인증을 실패한 경우"""

    def __init__(self, message: str, action: str) -> None:
        super().__init__(message, action)


class ApiResponseError(ExternalApiError):
    """통신 응답이 비정상인 경우"""
