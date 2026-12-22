import asyncio
from zoneinfo import ZoneInfo

from backend.core.config import load_toss_config
from backend.infrastructure.auth_client import AuthClient


async def issue_token() -> None:
    print("=" * 60)
    print("[Sprint 1-1] 토스증권 Open API Access Token 발급")
    print("=" * 60)

    config = load_toss_config()
    print("  [1] .env 로드 완료")
    print(f"    - TossApiConfig={config}")
    print("-" * 60)

    auth_client = AuthClient(config=config)
    print("  [2] AuthClient 초기화 완료")
    print("-" * 60)

    print("  [3-1] 토큰 요청")
    token = await auth_client.issue_token()

    KST = ZoneInfo("Asia/Seoul")
    print("  [3-2] 토큰 발급 성공")
    print(f"    - 토큰 길이={config.conceal(token.token)}")
    print(f"    - 발급 시각={token.issued_at.astimezone(KST).isoformat()}")
    print("-" * 60)


def main() -> None:
    try:
        asyncio.run(issue_token())
    except ValueError as exc:
        print(f"[ValueError] 내용: {exc}")
    except RuntimeError as exc:
        print(f"[RuntimeError] 내용: {exc}")


if __name__ == "__main__":
    main()
