class BillionError(Exception):
    """billion-000 프로젝트에서 발생하는 최상위 예외 클래스"""

    def __init__(
        self,
        message: str,
        details: str = "",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class ConfigurationError(BillionError):
    """.env가 누락되었거나 잘못된 경우"""


# TODO: 구조 다시 잡아보기
class ExternalApiError(BillionError):
    """외부 API 연동 과정에서 발생하는 공통 예외 클래스"""

    def __init__(
        self,
        message: str,
        path: str,
        status_code: int,
        details: str = "",
        server_message: str = "",
    ) -> None:
        super().__init__(message, details)
        self.path = path
        self.status_code = status_code
        # server에서 받아 온 에러 메시지 (cf. message: client에서 작성한 커스텀 에러 메시지)
        self.server_message = server_message


class ApiNetworkError(ExternalApiError):
    """통신 자체를 실패한 경우"""


class ApiAuthError(ExternalApiError):
    """통신 인증을 실패한 경우"""


class ApiResponseError(ExternalApiError):
    """통신 응답 처리를 실패한 경우"""
