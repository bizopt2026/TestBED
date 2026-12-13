@AI-AGENTS.md

# Claude Code 전용 (PMS · TestBED)

코딩·작업 규칙은 위 `AI-AGENTS.md`가 원본이에요. 여기에는 Claude Code 에만 해당하는 것만 둬요.

- **클라우드 세션의 한계:** 클라우드 세션에서는 회사 망·회사 서버에 닿지 않아요. 대시보드 배포·연결 확인은 사용자에게 넘겨요(`AI-AGENTS.md` 6번 7).
- **브라우저 없는 세션:** 화면 시험과 기준 캡처 비교는 PR 의 GitHub Actions(`ci.yml` 의 `e2e`) 결과와 결과물 `e2e-screenshots` 로 확인해요.
- **Playwright MCP 기록:** `.playwright-mcp/` 는 2026-11-27 Playwright MCP 로 화면을 볼 때 남은 기록이에요. 앱과 시험은 이 폴더를 쓰지 않아요. 지우지 않아요.
- **설계 기록 스킬:** superpowers 스킬로 쓴 설계 기록은 `docs/superpowers/specs/` 에 날짜 이름으로 둬요.
- **앱의 Claude CLI:** 앱이 부르는 `claude -p` 는 이 Claude Code 세션과 별개이고, 세션 설정·훅을 읽지 않게 막혀 있어요(`--setting-sources ""`). 시험은 가짜 CLI 로 돌려요(`AI-AGENTS.md` 3번).
