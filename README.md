### 가칭: Billion


### 목표

1. 주식 포트폴리오 관리 자동화
2. 경제·산업·시장 지표 등을 즉시성 있게 확인할 수 있는 수단 제공


### 기술

1. 토스증권 Open API
    1. 인증 및 인가
        1. OAuth 2.0: `client_id`, `client_secret`을 매 요청마다 전송하지 않고, 최초 인증을 통해 유효기간이 제한된 `access_token`을 발급 받아 API 접근 권한을 검증받는 표준 인가 프로토콜
        2. Data Flow
            1. 사전 자격 증명 및 허용 IP 등록 (최초 1회 수행)
            2. `access_token`(이하 토큰) 발급 요청
            3. 토스증권 인증 서버 검증 및 토큰 반환
            4. 토큰 메모리 캐싱
                1. 동시 다발적인 API 요청 시 토큰이 중복 발급되어 서로 무효화하는 충돌을 방지하기 위해 비동기 락으로 단일 발급 보장
                2. 토큰 만료·무효화 응답 수신 시, 토큰을 재발급 받고 실패한 본래의 요청 자동 재시도


### 관리

1. Git: 소스코드의 변경 이력을 Commit 단위로 관리하는 DVCS
    1. Working Directory: 파일을 작성·수정하는 영역
    2. Staging Area: 작성·수정사항 중 Commit에 포함할 것들을 선별하는 영역
    3. Local Repository: Commit 이력을 저장하는 영역
    4. Remote Repository: Local Commit 이력을 업로드하고 최신 Commit 이력을 내려받기 위한 영역
2. Git 기본 명령어
    | 구분 | 명령어 | 설명 |
    | --- | --- | --- |
    | 연동·초기화 | `git init`  | Local Directory를 Git으로 초기화 |
    |  | `git remote add origin <URL>`  | Remote 주소를 `origin`이란 별칭으로 할당 |
    |  | `git clone <URL>`  | Remote의 이력을 Local로 복제 |
    | 버전 관리 | `git status`  | 상태 확인 |
    |  | `git add <FILE>` 
    `git add .`  | 변경사항을 Staging Area로 이동 |
    |  | `git commit -m "MESSAGE"`  | Commit 생성 및 Local에 기록 |
    |  | `git tag -a v1.0.0 -m "DESCRIPTION"`  | Commit에 태그 할당 |
    |  | `git push -u origin <BRANCH>` | Remote에 업로드 |
    |  | `git pull origin <BRANCH>`  | Local에 내려받기 |
    | 브랜치 관리 | `git switch -c <BRANCH>` | 브랜치 생성 및 해당 브랜치로 이동 |
    |  | `git switch <BRANCH>` | 해당 브랜치로 이동 |
    |  | `git merge <BRANCH>` | 해당 브랜치의 Commit 이력을 현재 브랜치에 병합 |
    | 기타 | `git diff` | 마지막 Commit 대비 변경사항 확인 |
    |  | `git restore <FILE>` | 마지막 Commit 상태로 복원 |
    |  | `git log --oneline --graph`  | Commit과 브랜치 이력을 한 줄의 그래프로 조회 |
3. GitHub Flow 전략
    1. 메인 브랜치는 안정적으로 실행 가능한 버전만 유지
    2. 작업 브랜치는 메인 브랜치에서 생성하며, 작업을 완료하면 Remote로 Push
    3. PR(작업 브랜치 → 메인 브랜치)을 생성하고 셀프 리뷰 진행
    4. `Squash and merge` 병합 후 작업 브랜치 삭제
        1. 스프린트를 완료하면, 태그 할당
4. Convention
    1. Commit Message: `<TYPE>: “MESSAGE”`
        | Type | 용도 |
        | --- | --- |
        | **`feat`** | 새로운 기능 추가 |
        | **`fix`** | 버그·오류 수정 및 예외 상황 커버 |
        | **`refactor`** | 리펙토링 |
        | **`style`**  | CSS 스타일 수정 |
        | **`test`**  | 테스트 코드 추가 및 수정 |
        | **`docs`** | 문서 작업 |
        | **`chore`**  | 환경 설정·관리, 빌드 등 잡무 (코드 포맷팅 포함) |
    2. Branch: `<PREFIX>/<kebab-case-branch-name>`
        | Prefix | 용도 |
        | --- | --- |
        | **`main`**  | 배포 가능한 안정 버전 브랜치 |
        | **`feat`**  | 새로운 기능 개발 브랜치 |
        | **`fix`** | 수정 브랜치 |
        | **`refactor`** | 리펙토링 브랜치 |
        | `test` | 테스트 브랜치 |
        | **`docs`** | 문서 작업 브랜치 |
        | **`chore`**  | 잡무 브랜치 |



*EOD*