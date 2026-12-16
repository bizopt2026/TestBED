# AI-AGENTS — PMS (TestBED)

AI 코딩 에이전트(Claude Code 등)가 이 저장소에서 일할 때 따르는 원본 규칙이에요. 저장소 하나에 앱 하나라서 이 파일이 저장소의 원본 규칙이에요. 규칙이 겹치면 `AI-AGENTS.md`가 `CLAUDE.md`보다 먼저예요.

## 1. 프로젝트 개요

- Primavera P6 XER·MS Project 공정표를 올리면 공정표를 다시 계산(CPM)하고 분석하는 공정관리 시스템 PMS 예요. 지금 판은 `VERSION` 3.0.0 이에요.
- 같은 코드로 두 판을 써요: PMS 현장(`PMS_EDITION=client`, 기본, 현장 PC)과 PMS 대시보드(`PMS_EDITION=server`, 회사 서버 한 대).
- Python(FastAPI) 서버 + 빌드 없는 바닐라 JS 화면 + SQLite 파일 하나(`data/app.db`)예요. AI 는 서버에 설치한 Claude CLI 를 불러요(API 키 없음).
- `git clone` 으로 설치하고 시작 스크립트로 띄운 PC·서버는 시작할 때 GitHub `main` 의 새 커밋을 받아 업데이트해요. 그래서 `main` 병합은 곧 릴리스예요.

## 2. 관련 문서

| 문서 | 내용 |
| --- | --- |
| [`PRODUCT-REQUIREMENTS.md`](PRODUCT-REQUIREMENTS.md) | 목적, 사용자와 필요, 기능 요구사항(FR 번호), 품질 조건, 하지 않는 것 |
| [`DESIGN-SYSTEM.md`](DESIGN-SYSTEM.md) | 색 변수, 글꼴, 간격, UI 부품, 화면 규칙, 화면 시험(기준 캡처) |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | 파일 구조, 기술, 구성요소 연결, 저장 데이터, 바깥과 닿는 곳 |
| [`README.md`](README.md) | 기능 소개(차수별), 실행 방법, 환경 변수 |
| [`CHANGELOG.md`](CHANGELOG.md) | 버전별 변경 기록 |
| [`docs/배포-운영-가이드.md`](docs/배포-운영-가이드.md) | 회사 서버·현장 PC 설치, 업데이트, 백업·복구, 설정 값, 보안 점검표 |
| [`docs/사용자-매뉴얼.md`](docs/사용자-매뉴얼.md) | 사용자 매뉴얼. 프로그램 안 `#/manual` 이 이 파일을 읽어요 |
| [`docs/PMS-설계.md`](docs/PMS-설계.md) | 두 판(현장·대시보드) 설계와 진행 기록 |
| [`docs/웹앱-전환-설계.md`](docs/웹앱-전환-설계.md), [`docs/superpowers/specs/2026-12-04-pms-redesign-design.md`](docs/superpowers/specs/2026-12-04-pms-redesign-design.md) | 다음 방향(웹앱 전환 0.1, 그걸 대체한다고 적은 재설계 1.0 초안). 아직 코드에 없어요 |
| [`static/README.md`](static/README.md) | 화면 코드(`static/`) 파일 순서와 규칙 |

요구사항·디자인·구조 내용은 이 파일에 옮겨 적지 않고 위 문서를 봐요.

## 3. 명령

모두 저장소 맨 위에서 실행해요.

| 할 일 | 명령 |
| --- | --- |
| 빌드 | 없음 (`static/` 을 그대로 내려줘요) |
| 개발용 설치 | `pip install -r requirements-dev.txt` (Python 3.10 이상. `.mpp` 읽기는 Java 필요) |
| 실행해 보기 | `uvicorn app.main:app --reload --port 8000` → http://localhost:8000, `samples/sample_project.xer` 올리기 |
| 대시보드 판으로 실행 | `PMS_EDITION=server uvicorn app.main:app --port 8100` |
| 단위 시험 | `python -m pytest -q` (AI 는 `tests/fake_claude_cli.py`·`tests/fake_ai.py` 가짜로 시험) |
| 화면 시험 | `cd tests/e2e && npm install && npx playwright install chromium && node run.js` (Node 20) |
| 기준 캡처 다시 찍기 | `E2E_UPDATE_BASELINE=1 node run.js` — **사용자 확인 뒤에만** (6번 6) |
| 관리자 만들기 | `python -m app.auth create-admin <아이디>` |
| 업데이트 도구 | `python -m app.updater version \| check \| apply \| rollback` |

- GitHub Actions `.github/workflows/ci.yml` 이 모든 push 와 PR 에서 `pytest` 와 `e2e`(화면 흐름 + axe 접근성 + 기준 캡처 비교) 두 작업을 돌려요. 화면 시험 결과물은 `e2e-screenshots` 로 받아요.
- 화면 시험은 접근성 심각·치명 위반이 하나라도 있거나, 기준 캡처와 1% 넘게 다르면 실패해요.

## 4. 코딩 기준

- **화면 문구:** 한국어예요. 사용자 매뉴얼·README 는 합니다체, 새 규칙 문서는 해요체예요.
- **계산은 엔진이:** 날짜와 일수는 항상 CPM 엔진(`app/schedule.py`) 값이에요. AI 는 엔진 결과를 도구로 읽어 해석·정리만 해요(`app/insights.py`, `app/services.py`).
- **원본 공정표는 승인한 것만:** 원본을 바꾸는 작업은 사용자가 승인한 변경만 반영해요. What-if 는 사본으로 계산만 해요.
- **AI 호출 안전 설정 유지:** `app/ai.py` 의 `--tools ""`, `--strict-mcp-config`, `--setting-sources ""`, `--no-session-persistence` 를 빼지 않아요. AI 용 도구(`app/mcp_server.py`)는 읽기 전용이에요.
- **AI 없이도 동작:** AI 가 꺼져 있어도(`AI_PROVIDER=off`) 자연어 질의 말고는 규칙·통계로 돌아가야 해요.
- **권한은 서버에서:** 모든 변경 요청은 서버가 프로젝트 기준으로 검사해요(`app/access.py`). 화면에서 단추를 숨기는 것만으로 막지 않아요.
- **입력 안전:** XML 은 `defusedxml` 로 읽어요. 엑셀 매크로 파일은 거부하고, 압축 해제 크기 상한을 둬요.
- **의존 패키지:** `requirements.txt` 는 다음 주 버전(major)을 막아 둬요. 현장 PC 자동 업데이트로 검증 안 된 큰 변경이 들어오지 않게 하려는 거예요.
- **화면 코드(`static/`):** `index.html` 순서대로 `defer` 로 읽히고 뒤 파일이 앞 파일의 함수를 감싸요. 색·간격은 CSS 변수만 쓰고, `style="…"` 를 새로 넣지 않고 유틸리티 클래스를 써요. 새 화면은 `#/design`(디자인 가이드)의 부품을 써요. 새 스타일은 `theme.css` 에 넣는다고 `static/README.md` 에 적혀 있지만, 9차부터 색 값은 `palette.css` 가 정해요. 값은 `DESIGN-SYSTEM.md` 를 따라요.
- **오늘 날짜 고정:** 시험·화면 비교에서 날짜를 고정할 때는 `APP_TODAY=YYYY-MM-DD` 를 써요(`app/clock.py`).
- **판 번호와 기록:** 기능을 내보낼 때 `VERSION` 을 올리고 `CHANGELOG.md` 에 '버전 — 날짜' 형식으로 적어요. 문서만 바꿀 때는 올리지 않아요.
- **시험용 주소:** 보안 시험에는 실제 외부 도메인 대신 `localhost`·`example.test`·`*.invalid`만 써요(실제 접속 금지).

## 5. 폴더 구조

```
app/                 FastAPI 서버, CPM 엔진, 분석, AI 연결, 대시보드 저장소, 업데이트 도구
static/              화면 (index.html, app*.js, ui*.js, style.css → theme.css → palette.css, fonts/)
tests/               pytest 단위 시험, 가짜 AI
tests/e2e/           Playwright 화면 시험(run.js), 기준 캡처(baseline/*.png 8장)
docs/                설계·운영·매뉴얼 문서, superpowers/specs/ 설계 기록
samples/             예제 공정표와 만드는 스크립트
prototypes/          본 코드와 연결 안 한 시험판 (bim-viewer)
meeting-minutes/     PMS 와 별개인 회의록 단축어 안내
*.bat, *.sh          현장 PC·대시보드 설치·실행 스크립트
Dockerfile, docker-compose.yml   컨테이너 실행 (기본 대시보드 판)
*.md                 문서 4종, CLAUDE.md, README.md, CHANGELOG.md
```

## 6. 작업 원칙

1. **PR 로만 반영:** `claude/*` 작업 브랜치에서 고치고 PR 을 만들어요. `main` 에 바로 커밋하지 않아요.
2. **main 병합은 사용자 확인 뒤:** PR 은 사용자가 확인한 뒤 병합해요(2026-12-13 사용자 결정). `main` 에 들어간 커밋은 문서만 바꾼 것이라도 `git clone` 설치본이 다음 시작 때 '업데이트'로 받아요(`app/updater.py` 는 커밋 수로 판단해요). `main` 병합은 릴리스로 다뤄요.
3. **화면이 바뀌면 같은 PR 에서 `DESIGN-SYSTEM.md`도:** 색·글꼴·부품·화면 순서가 바뀌는 PR 은 같은 PR 에서 `DESIGN-SYSTEM.md` 를 고치고 '바뀐 기록'에 한 줄 남겨요. 기능이 바뀌면 `PRODUCT-REQUIREMENTS.md`, 구조가 바뀌면 `ARCHITECTURE.md` 도 같이 고쳐요.
4. **지우지 않기:** 파일·데이터(`data/`, DB 표와 열)·기존 문서를 지우지 않아요. 기존 문서는 새 문서와 연결만 해요.
5. **CI 는 지금 빨간색이에요:** `ci.yml` 은 모든 push·PR 에서 돌고, 지금 `e2e` 작업이 실패해요. 기준 캡처 4장이 1% 허용 오차를 넘어요. 기준 캡처를 다시 찍을지는 아직 정하지 않았어요. 그래서 PR 의 CI 가 빨갛게 나와도 그 PR 때문인지 먼저 가려요. 실패 목록이 그 4장뿐이면 PR 설명에 '기존 실패'라고 적고, 다른 실패가 늘었으면 그 PR 에서 고쳐요. `pytest` 작업 결과는 기준 캡처와 따로 봐요.
6. **화면을 바꾸면 기준 캡처도 확인:** 화면 시험이 8장(`tests/e2e/baseline/`)을 1% 허용 오차로 비교해요. 화면을 바꾼 PR 은 CI 의 `e2e-screenshots` 에서 `*-diff.png`·`*-now.png` 를 보고 바뀐 것이 의도한 것인지 PR 설명에 적어요. 기준 캡처를 새로 찍어 바꾸는 것(`E2E_UPDATE_BASELINE=1`)은 사용자 확인 뒤에 하고, 2026-12-11(#5)처럼 GitHub Actions 서버에서 찍어요.
7. **회사 서버 배포는 회사 망에서만:** PMS 대시보드 설치·업데이트·백업 확인과 현장 PC 연결 확인은 회사 망 안에서만 해요. 클라우드 작업 환경에서는 회사 서버에 닿지 않으니, 그 단계는 사용자에게 넘기고 PR 설명에 '회사 망에서 확인할 것'으로 적어요.
8. **공개 저장소:** 저장소가 공개예요. 회사 이름, 실제 고객·현장 이름, 내부 주소(IP, 회사 서버 주소), 비밀값(`APP_TOKEN`, `ADMIN_PASSWORD`, 토큰)을 코드·문서·커밋·PR 에 쓰지 않아요. 예시 주소는 `localhost` 만 써요.
9. **보류 기능은 만들지 않기:** 외부 협업툴(RFI·제출물) 연동, 정기 메일 발송, SSO 는 별도 승인 전까지 만들지 않아요.

## 7. 배포 흐름

- 현장 PC: `start_windows.bat`·`start_mac_linux.sh` 가 시작할 때 `app.updater` 로 `main` 을 확인하고 `git pull --ff-only` 로 받아요(받기 전에 `data/app.db` 를 `data/backups/` 에 백업, 최근 10개).
- PMS 대시보드: `start_dashboard_windows.bat`(포트 8100) 또는 Linux 서비스·Docker 로 회사 서버에서 돌아요. 업데이트는 대시보드를 먼저, 현장 PC 를 나중에 해요. 순서와 되돌리기는 [`docs/배포-운영-가이드.md`](docs/배포-운영-가이드.md) 4장을 따라요.
- GitHub Actions 는 시험만 돌리고 배포는 하지 않아요.
