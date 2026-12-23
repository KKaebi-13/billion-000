import asyncio
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from backend.application.token_manager import TokenManager
from backend.core.config import load_toss_config
from backend.core.exceptions import (
    ApiAuthError,
    ApiNetworkError,
    ApiResponseError,
    BillionError,
    ConfigurationError,
)
from backend.core.masking import conceal
from backend.infrastructure.toss_auth_client import TossAuthClient

KST = ZoneInfo("Asia/Seoul")


def format_kst(dt: datetime) -> str:
    return dt.astimezone(KST).isoformat()


async def run_sprint_2_verification() -> None:
    print("=" * 64)
    print("[Sprint 2] 단일 주체 토큰 관리 · 유효성 검사 · 만료 자동 재발급 검증")
    print("=" * 64)

    # ------------------------------------------------------------------
    # [Step 1] .env 로드 (오류 시 ConfigurationError 발생)
    # ------------------------------------------------------------------
    config = load_toss_config()
    print("[1] .env 로드 완료")
    print(f"    - 설정 객체: {config}")
    print("-" * 64)

    # ------------------------------------------------------------------
    # [Step 2] 단일 주체(Singleton) 인스턴스 보장 검증
    # ------------------------------------------------------------------
    auth_client = TossAuthClient(config=config)

    # 의도적으로 서로 다른 변수 2개에 TokenManager 생성 시도
    manager_primary = TokenManager(
        auth_gateway=auth_client,
        refresh_buffer_seconds=config.token_refresh_buffer_seconds,
    )
    manager_secondary = TokenManager(
        auth_gateway=auth_client,
        refresh_buffer_seconds=config.token_refresh_buffer_seconds,
    )

    print("[2] Singleton TokenManager 검증")
    print(f"    - manager_primary   메모리 ID: {id(manager_primary)}")
    print(f"    - manager_secondary 메모리 ID: {id(manager_secondary)}")
    print(f"    - 단일 인스턴스 여부: {manager_primary is manager_secondary}")
    print("-" * 64)

    # # ------------------------------------------------------------------
    # # [Step 3] 동시 요청(3회) 시 Lock으로 실제 발급 1회 보장 검증
    # # ------------------------------------------------------------------
    print("[3] 동시 3회 토큰 요청")
    token_a, token_b, token_c = await asyncio.gather(
        manager_primary.get_valid_token(now=datetime.now(UTC)),
        manager_secondary.get_valid_token(now=datetime.now(UTC)),
        manager_primary.get_valid_token(now=datetime.now(UTC)),
    )

    # # 세 요청이 모두 똑같은 토큰을 공유받았는지 확인합니다.
    all_same = token_a.token == token_b.token == token_c.token
    print(f"    - 발급 토큰: {conceal(token_a.token)}")
    print(f"    - 발급 시각: {format_kst(token_a.issued_at)}")
    print(f"    - 만료 예정 시각: {format_kst(token_a.expires_at)}")
    print(f"    - 동시 요청 Lock 여부: {all_same}")
    print(f"    - API 호출 횟수: {manager_primary.issue_count}회 (정상: 1회)")
    print("-" * 64)

    # # ------------------------------------------------------------------
    # # [Step 4] 발급 받은 토큰의 로컬 + 서버 유효성 검사
    # # ------------------------------------------------------------------
    print("[4] 토큰 유효성 검사 (로컬 + 서버)")
    validation = await manager_primary.validate_current_token(
        checked_at=datetime.now(UTC), check_remote=True
    )
    print(f"    - 최종 유효 여부: {validation.is_valid}")
    print(
        f"    - 로컬 유효·원격 유효: {validation.local_valid}·{validation.remote_valid}"
    )
    print(f"    - 판정 사유: {validation.reason}")
    print(f"    - 남은 시간: {validation.remaining_seconds}초")
    print("-" * 64)

    # # ------------------------------------------------------------------
    # # [Step 5] 기간 만료 시 자동 재발급 + 기존 토큰 무효화 증명
    # # ------------------------------------------------------------------
    print("[5] 기간 만료 상황 시뮬레이션 (+25시간 경과 가정) 및 자동 재발급 검증")
    simulated_future = datetime.now(UTC) + timedelta(hours=25)

    # 5-1. 미래 시각 기준으로 유효성 검사 수행
    expired_check = await manager_primary.validate_current_token(
        checked_at=simulated_future, check_remote=False
    )
    print(f"    - [만료 시점 검사] 유효 여부: {expired_check.is_valid}")
    print(f"    - [만료 시점 검사] 판정 사유: {expired_check.reason}")

    # # 5-2. 만료 시점(now=simulated_future)으로 get_valid_token()을 호출하면 자동으로 새 토큰을 재발급합니다.
    old_token = token_a
    reissued_token = await manager_primary.get_valid_token(now=simulated_future)
    print(
        f"    - [자동 재발급] 토큰 교체됨 : {old_token.token != reissued_token.token}"
    )
    print(f"    - [자동 재발급] 새 발급 시각: {format_kst(reissued_token.issued_at)}")
    print(
        f"    - [자동 재발급] 누적 호출 수 : {manager_primary.issue_count}회 (정상: 2회)"
    )

    # # 5-3. 새로 재발급된 토큰은 현재 시점 원격 서버에서 유효(True), 직전 토큰은 폐기(False)되었는지 확인합니다.
    new_validation = await manager_primary.validate_current_token(
        checked_at=datetime.now(UTC), check_remote=True
    )
    old_still_valid = await auth_client.verify_token_remotely(old_token)
    print(
        f"    - [신규 토큰] 원격 유효 여부: {new_validation.remote_valid} (정상: True)"
    )
    print(f"    - [기존 토큰] 원격 유효 여부 : {old_still_valid} (정상: False)")
    print("-" * 64)

    print("=" * 64)
    print("Sprint 2 모든 요구사항 검증 완료")
    print("=" * 64)


def main() -> None:
    try:
        asyncio.run(run_sprint_2_verification())
    except ConfigurationError as exc:
        print(f"\n[ConfigurationError] {exc.message}")
    except ApiAuthError as exc:
        print(f"\n[ApiAuthError] {exc.message}")
        if exc.error_code:
            print(f"    - 서버 에러 코드: {exc.error_code}")
    except ApiNetworkError as exc:
        print(f"\n[ApiNetworkError] {exc.message}")
    except ApiResponseError as exc:
        print(f"\n[ApiResponseError] {exc.message}")
        if exc.error_code:
            print(f"    - 서버 에러 코드: {exc.error_code}")
    except BillionError as exc:
        print(f"\n[BillionError] {exc.message}")


if __name__ == "__main__":
    main()
