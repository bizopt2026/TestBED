# ARCHITECTURE — PMS (TestBED)

기준 날짜: 2026-12-13 · 기준 판: 3.0.0 (`VERSION`, main `a3f94ab`)

PMS 는 FastAPI 서버 하나가 API 와 화면(`static/`)을 함께 내려주는 Python 앱이에요. 데이터는 SQLite 파일 하나(`data/app.db`)이고, 빌드 단계가 없어요. 같은 코드를 `PMS_EDITION` 으로 PMS 현장(현장 PC)과 PMS 대시보드(회사 서버)로 나눠 띄우고, 현장이 대시보드에 프로젝트를 게시해요. 설치본은 GitHub `main` 에서 `git pull` 로 스스로 업데이트해요.

- 무엇을 하는 앱인지는 [`PRODUCT-REQUIREMENTS.md`](PRODUCT-REQUIREMENTS.md), 화면 값은 [`DESIGN-SYSTEM.md`](DESIGN-SYSTEM.md), 작업 규칙은 [`AI-AGENTS.md`](AI-AGENTS.md)에 있어요.
- 두 판의 설계 이유와 동기화 규칙은 [`docs/PMS-설계.md`](docs/PMS-설계.md), 설치·업데이트·백업·설정 값은 [`docs/배포-운영-가이드.md`](docs/배포-운영-가이드.md), 화면 파일 순서는 [`static/README.md`](static/README.md)에 자세히 있어요. 여기에는 요약만 둬요.

## 1. 한눈에 보기

```mermaid
flowchart LR
  subgraph repo["GitHub bizopt2026/TestBED"]
    main["main 브랜치"]
    ci["GitHub Actions ci.yml<br/>pytest · e2e(화면·axe·기준 캡처)"]
  end
  subgraph pc["현장 PC (각자) · PMS 현장"]
    b1["브라우저<br/>static/ 화면"]
    s1["uvicorn + FastAPI<br/>app/main.py"]
    d1[("data/app.db")]
    j1["Java + MPXJ<br/>(.mpp 읽기, 선택)"]
  end
  subgraph co["회사 망 · 회사 서버 한 대 · PMS 대시보드"]
    s2["uvicorn + FastAPI<br/>PMS_EDITION=server"]
    d2[("data/app.db<br/>게시본·이슈·계정")]
    cli["Claude CLI<br/>+ app/mcp_server.py (읽기 전용)"]
  end
  claude["Claude (Anthropic)"]

  b1 <--> s1
  s1 <--> d1
  s1 --> j1
  s1 -- "게시·구독·동기화·AI 요청<br/>/hub/v1 · 기기 토큰" --> s2
  s2 <--> d2
  s2 --> cli --> claude
  main -- "시작할 때 git fetch / pull --ff-only" --> s1
  main -- "시작할 때 git fetch / pull --ff-only" --> s2
  main --> ci
```

- 대시보드에 연결하지 않은 PMS 현장은 그 PC 의 Claude CLI 를 써요(`PMS_AI_MODE`). Docker 로 띄운 대시보드는 AI 가 기본으로 꺼져 있어요.

## 2. 기술

| 부분 | 쓰는 것 |
| --- | --- |
| 서버 | Python 3.10 이상(CI·Docker 3.12), FastAPI, uvicorn, gzip 응답 |
| 화면 | HTML·CSS·바닐라 JavaScript. 프레임워크·빌드 없음. 글꼴 Pretendard 를 프로그램에 넣음 |
| 저장 | SQLite 파일 하나 (`DB_PATH`, 기본 `data/app.db`) |
| 공정 계산 | 자체 CPM 엔진, numpy(통계·몬테카를로·지연 예측) |
| 가져오기 | XER 파서, MS Project XML(defusedxml·lxml), `.mpp` 등은 MPXJ + JPype1(Java 필요) |
| 문서 출력 | python-docx(Word), 엑셀 XML 직접 편집(openpyxl 는 기본 양식 만들기·미리보기), pypdf(문서에서 리스크·공정 추출) |
| AI | 서버의 Claude CLI(`claude -p`) + 앱의 읽기 전용 MCP 도구(stdio). API 키 없음 |
| 업데이트 | git (`app/updater.py`), 시작 스크립트(`*.bat`, `*.sh`) |
| 컨테이너 | `Dockerfile`(python:3.12-slim + Java), `docker-compose.yml`(기본 대시보드 판, 포트 8000) |
| 시험 | pytest(+httpx), Playwright 1.63 + axe-core + pixelmatch(Node 20) |
| CI | GitHub Actions `ci.yml` — 모든 push·PR 에서 `pytest`, `e2e` 두 작업. 배포는 안 함 |

## 3. 파일과 구성요소

| 경로 | 하는 일 |
| --- | --- |
| `app/main.py` | FastAPI 앱. API 190여 개, `/static` 내려주기, 판별 기능 켜기, `/api/docs/{key}` 로 매뉴얼·운영 가이드·CHANGELOG 읽기 |
| `app/xer_parser.py`, `app/calendar.py`, `app/schedule.py` | XER 읽기, P6 캘린더, 공정 모델과 CPM(전진·후진 계산, 여유, 최장 경로) |
| `app/analysis.py`, `app/metrics.py`, `app/insights.py` | DCMA 14·요약·S-Curve·P6 비교, 건전성 지표 34개, 규칙·통계 분석(AI 없이 도는 계층) |
| `app/forensic.py`, `app/evm.py`, `app/risk.py`, `app/predict.py`, `app/recovery.py`, `app/korea.py` | 업데이트 포렌식, 베이스라인·EVM·자원, 리스크 몬테카를로·민감도, 지연 예측(릿지 회귀), 자동 만회안, 국내 공휴일·기상 |
| `app/changes.py` | What-if·관계 추천·진도 입력이 함께 쓰는 변경안 적용(사본에서) |
| `app/importers.py`, `app/mpp_convert.py` | MS Project XML 가져오기·문서로 공정표 만들기, `.mpp` 등 → MSPDI 변환(별도 프로세스) |
| `app/xlsx_report.py`, `app/report_context.py`, `app/report_samples.py` | 엑셀 양식 채우기 엔진, 자리표시자 필드, 기본 양식 |
| `app/services.py` | 기능 서비스 계층(① 자연어 질의 ~ ⑪ 작업일보 진도), 엔진·규칙·AI 묶기 |
| `app/ai.py`, `app/mcp_server.py` | Claude CLI 호출(안전 설정, 동시 실행 수, 시간 제한), AI 용 읽기 전용 공정 조회 도구 |
| `app/storage.py` | SQLite 표 만들기와 읽기·쓰기 |
| `app/auth.py`, `app/access.py` | 계정·세션·비밀번호·감사 로그, 프로젝트 소유자·멤버 권한 |
| `app/notify.py`, `app/workflow.py` | 알림·편집 권한 요청·휴지통, 상황판·데이터 준비도·월간 점검 |
| `app/edition.py` | 판(`PMS_EDITION`)과 AI 실행 위치(`PMS_AI_MODE`) |
| `app/package.py` | `.pms` 패키지(zip): 파일·붙여넣기·공유 코드·게시가 함께 쓰는 그릇 |
| `app/hub.py`, `app/issues.py` | 대시보드 쪽: 게시 판 보관·카탈로그·구독·공유 코드·편집 소유권·기기 토큰, 이슈 탐지 |
| `app/hubclient.py`, `app/recsync.py` | 현장 쪽: 대시보드 연결·게시·구독·AI 게이트웨이, 리스크·제약 양방향 동기화 |
| `app/updater.py`, `app/clock.py` | git 기반 업데이트·되돌리기·DB 백업, 오늘 날짜(`APP_TODAY` 로 고정) |
| `static/index.html` | 화면 틀. CSS 3개와 스크립트 22개를 `defer` 로 순서대로 읽어요 |
| `static/app.js`, `ui.js`, `ui2.js` | 기본 화면·라우팅(`#/…`)·탭 그룹, 공통 UI(대화창·서랍·테마), 상단 바·Ctrl+K·표 기능·SVG 차트 |
| `static/field.js`, `learn.js`, `reports.js` | 현장 모드·오프라인 저장, 학습 센터·따라하기, 보고서 센터 |
| `static/app2.js` ~ `app6.js` | 4~8차 화면(상황판, 월간 점검, 홈, 코멘트, 타임라인, 디자인 가이드 `#/design`, 내 설정 등) |
| `static/app7.js` ~ `app14.js` | 9차 색 테마, PMS P0~P5(판 구분, `.pms`, 대시보드 연결, 이슈 보드, 운영), 2.7 UI 정리, 클로즈드 테스트 수정 |
| `static/style.css` → `theme.css` → `palette.css` | 처음 스타일 → 7차 디자인 기준값 → 9차 색 테마(지금 보이는 색) |
| `tests/test_*.py`, `tests/fake_ai.py`, `tests/fake_claude_cli.py` | 단위 시험 80개, 가짜 AI·가짜 CLI |
| `tests/e2e/run.js`, `tests/e2e/baseline/*.png` | 화면 흐름 시험 + axe 접근성 + 기준 캡처 8장 비교 |
| `samples/` | 예제 XER·MS Project 파일과 만드는 스크립트 |
| `install_*.{bat,sh}`, `start_*.{bat,sh}`, `start_dashboard_windows.bat` | 가상 환경 만들기, 업데이트 확인 후 실행(현장 127.0.0.1:8000, 대시보드 0.0.0.0:8100) |
| `docs/` | 설계·운영·매뉴얼·릴리스 노트, `superpowers/specs/` 설계 기록 |
| `prototypes/bim-viewer/` | BIM(IFC) 뷰어 시험판. 본 코드와 연결 안 함 |
| `meeting-minutes/` | PMS 와 별개인 회의록 단축어 안내 |
| `.playwright-mcp/` | 2026-11-27 Playwright MCP 기록. 앱·시험에 쓰이지 않음 |

- README '구조'와 `static/README.md` 표는 `app6.js` 까지만 적혀 있어요. `app7.js`~`app14.js` 는 위 표와 각 파일 첫 줄 주석을 봐요.

## 4. 구성요소 연결

1. **올리기:** 화면 → `POST /api/upload` → 형식에 따라 `xer_parser` 또는 `importers`/`mpp_convert` → `schedule` 이 CPM 계산 → 분석 결과와 원본을 `uploads` 표에 저장. 같은 프로젝트의 업로드가 업데이트 이력이 돼요.
2. **보기:** 화면이 `#/p/<id>/<탭>` 마다 `/api/uploads/{uid}/…` 를 불러요. 큰 공정표는 요약(`?lite=1`)을 먼저 받고 액티비티는 필요한 화면에서만 받아요. 분석 결과는 ETag 로 캐시해요.
3. **변경:** What-if·관계 추천·진도 입력은 `changes` 가 사본에 적용해 다시 계산하고, 저장은 `scenarios` 표, 원본 반영은 수정 XER 내려받기로만 해요.
4. **AI:** `services` 가 엔진 결과를 근거로 `ai` 를 불러요 → `claude -p --tools "" --strict-mcp-config --setting-sources ""` 를 빈 임시 폴더에서 실행 → CLI 는 `mcp_server` 의 읽기 전용 도구로만 공정을 조회해요. 호출 기록은 `ai_log` 표에 남아요. 대시보드에 연결한 현장은 `hubclient` 가 `/hub/v1/ai/run` 으로 대시보드에서 돌려요.
5. **게시:** 현장 `hubclient` → 대시보드 `/hub/v1/projects/{pid}/snapshots` → `hub` 가 판 번호를 매겨 `hub_snapshots` 에 보관 → `issues` 가 규칙으로 이슈를 찾아요. 다른 현장은 구독·공유 코드로 받아 읽기 전용 참조 프로젝트로 둬요.
6. **동기화:** `recsync` 가 10분마다와 게시 직전에 리스크·제약을 양쪽과 맞춰요. 나중에 고친 쪽(`updated_at`)이 이기고, 지운 것은 지운 시각(tomb)으로 비교해요. 밀린 내용은 `sync_log` 기록으로 남아요.
7. **업데이트:** 시작 스크립트 → `app.updater check`(git fetch, 뒤처진 커밋 수) → 적용하면 DB 백업 → `git pull --ff-only` → `requirements.txt` 가 바뀌었으면 설치 → 다시 시작. 문서만 바뀐 커밋도 '업데이트'로 세요.
8. **화면 시험:** `tests/e2e/run.js` 가 임시 DB 로 서버를 띄우고(일반·대시보드·날짜 고정 서버), Playwright 로 흐름을 돌리며 axe 검사와 기준 캡처 비교를 해요.

## 5. 저장 데이터

| 위치 | 이름 | 내용 |
| --- | --- | --- |
| 서버 (`data/app.db`) | `uploads` | 업로드 하나: 파일 이름, 프로젝트, 업로더, 메모, Data Date, 준공, 원본(`raw`), 분석 결과(`result`) |
| 서버 | `extras` | 업로드별 덧붙는 값(종류별 JSON) |
| 서버 | `scenarios` | What-if·만회안 시나리오 |
| 서버 | `records` | 종류(`kind`)·범위(`scope`)로 나눈 기록: 리스크, 제약, 약속, 코멘트, 베이스라인, 보기, 확정본, 월간 점검, 보고 양식·이력, 권한 요청, 학습, 사용자 설정, 동기화 기록, 지운 표시(tomb) 등 |
| 서버 | `files` | 사진, 로고, 엑셀 양식, 확정본 파일 |
| 서버 | `users`, `sessions`, `project_members` | 계정(scrypt 해시)·세션·프로젝트 멤버 |
| 서버 | `audit`, `ai_log`, `usage` | 감사 로그, AI 호출 기록, 화면별 사용(사람별 행은 관리 화면에 보이지 않음) |
| 서버 | `notifications`, `trash` | 알림, 휴지통(7일) |
| 대시보드만 | `hub_projects`, `hub_snapshots`, `hub_subs`, `hub_codes`, `hub_devices`, `issues` | 게시 프로젝트·판, 구독, 공유 코드, 기기 토큰, 이슈 |
| 서버 폴더 | `data/backups/`, `data/update_log.json` | 업데이트 전 DB 백업(최근 10개), 업데이트 기록 |
| 브라우저 (`localStorage`) | `theme`, `palette`, `density`, `sideMini`, `onboarded`, `seenVersion`, `favs`, `recentProj`, `homeLayout`, `token` 등 | 화면 설정, 첫 안내·새 기능 안내 본 판, 관심·최근 프로젝트, 공개 모드 접근 토큰 |
| 브라우저 (`localStorage`) | 현장 모드 대기열·작업 목록 사본 | 오프라인 때 보내지 못한 입력, 마지막 룩어헤드 사본 |

- 표는 `CREATE TABLE IF NOT EXISTS` 로 시작할 때 만들어요. 예전 판(1.6.0·2.0.0·2.5.0) 데이터 업그레이드는 3.0.0 릴리스 때 확인했어요(릴리스 노트).

## 6. 바깥과 닿는 곳

| 상대 | 언제 | 회사 망·회사 PC 필요 |
| --- | --- | --- |
| GitHub (`bizopt2026/TestBED`) | 설치(`git clone`), 시작할 때 업데이트 확인·받기, CI | 아니요. 저장소가 비공개면 PC 의 git 에 읽기 권한이 필요하다고 배포 가이드에 적혀 있어요 |
| PyPI | 설치·업데이트 때 `pip install` | 아니요 |
| PMS 대시보드 (회사 서버) | 현장의 게시·구독·동기화·AI 요청, 관리자의 운영 | **예.** 대시보드는 회사 망 안에서만 열어요. 설치·업데이트·백업·연결 확인은 회사 망에서만 해요. 회사 프록시를 거치면 `PMS_HUB_USE_PROXY=1` |
| Claude (Anthropic) | AI 기능을 쓸 때 Claude CLI 가 공정 데이터(액티비티명·날짜 등)를 보냄 | 아니요. 외부 전송이 막힌 프로젝트는 관리자가 AI 금지, 전체는 `AI_PROVIDER=off` |
| Java 런타임 | `.mpp` 등 읽기 | 아니요(로컬) |
| 브라우저 바탕화면 알림 | 사용자가 켰을 때 | 아니요(그 브라우저 안) |

- 글꼴·차트·아이콘을 모두 프로그램에 넣어서 외부 CDN 을 부르지 않아요.
- 개발·단위 시험·화면 시험은 회사 망·회사 PC 없이 돼요(로컬 또는 GitHub Actions).

## 7. 바뀐 기록

| 날짜 | 바뀐 것 | PR |
| --- | --- | --- |
| 2026-12-13 | 처음 작성 (3.0.0, main `a3f94ab` 기준, `README.md` '구조'·`static/README.md`·`docs/PMS-설계.md`·`docs/배포-운영-가이드.md` 이어받음) | 이 문서를 만든 PR |
