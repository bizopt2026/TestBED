@AI-AGENTS.md

# Claude Code 전용 (PMS · TestBED)

작업 규칙의 원본은 `AI-AGENTS.md`이고, 겹치면 그쪽이 먼저예요. 여기에는 Claude Code 전용만 둬요. 클라우드 세션은 회사 망에 닿지 않으니 회사 서버 단계는 사용자에게 넘기고(6번 7), 브라우저 없는 세션의 화면 시험·기준 캡처는 GitHub Actions `e2e`·`e2e-screenshots`로 확인해요(3번, 6번 6).

- **Playwright MCP 기록:** `.playwright-mcp/`는 2026-11-27 Playwright MCP 로 화면을 볼 때 남은 기록이에요. 앱과 시험은 이 폴더를 쓰지 않고, 지우지 않아요.
- **설계 기록 스킬:** superpowers 스킬로 쓴 설계 기록은 `docs/superpowers/specs/`에 날짜 이름으로 둬요.
- **앱의 Claude CLI:** 앱이 부르는 `claude -p`는 이 세션과 별개이고 세션 설정·훅을 읽지 않아요(`--setting-sources ""`, 4번). 시험은 가짜 CLI 로 돌려요(3번).
