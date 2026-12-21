import asyncio

from backend.core.config import load_api_config
from backend.infrastructure.auth_client import AuthClient


async def issue_and_print_token() -> None:
    print("=" * 60)
    print("[Sprint 1] 토스증권 Access Token 발급 테스트")
    print("=" * 60)

    # 1단계: .env 파일에서 API 자격 증명을 읽어 설정 객체 생성
    config = load_api_config()
    print(f"[1] .env 설정 로드 완료 : {config}")

    # 2단계: 설정 객체를 주입해 토스증권 인증 클라이언트 생성
    auth_client = AuthClient(config=config)

    # 3단계: 토스증권 서버에 HTTPS POST 요청을 보내 신규 액세스 토큰 발급
    print("[2] 토스증권 서버(/oauth2/token)로 토큰 발급 요청 중...")
    token = await auth_client.issue_token()

    # 4단계: 발급 성공 결과 콘솔에 출력
    print("[3] Access Token 발급 성공!")
    print(f"- 토큰 유형 (token_type): {token.token_type}")
    print(f"- 유효 기간 (expires_in): {token.expires_in}초")
    print(f"- 발급 시각 (UTC)       : {token.issued_at.isoformat()}")
    print(f"- 토큰 길이             : {len(token.access_token)}자")
    print("=" * 60)


def main() -> None:
    try:
        # asyncio.run(...)은 비동기 함수를 시작하고 완료될 때까지 이벤트 루프를 관리해 주는 표준 함수
        asyncio.run(issue_and_print_token())
    except ValueError as exc:
        print(f"설정 오류: {exc}")
    except RuntimeError as exc:
        print(f"네트워크 오류: {exc}")


# 다른 곳에서 import될 때는 실행되지 않고, 사용자가 터미널에서 직접 실행했을 때만 main()을 호출하도록 보장
if __name__ == "__main__":
    main()
