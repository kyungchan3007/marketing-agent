# 스킬

AI 도구가 이 폴더의 스킬을 자동으로 찾아 써요. Claude Code는 `.claude/skills`(이 폴더로 연결됨)를, Codex는 `.agents/skills`를 읽어요.

## 미리 넣어 둔 마케팅 스킬 8개

Anthropic이 공개한 [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)의 marketing 플러그인(버전 1.2.0, 2026-12-08 기준)에서 `skills/` 폴더만 그대로 가져왔어요. 라이선스는 Apache-2.0이고 원문은 `LICENSE-marketing-skills`에 있어요. 내용은 고치지 않았어요.

| 스킬 | 하는 일 |
|---|---|
| brand-review | 원고가 브랜드 말투·규칙에 맞는지 점검 |
| campaign-plan | 캠페인 계획서 작성 |
| competitive-brief | 경쟁사 조사와 비교 |
| content-creation | 채널별 콘텐츠 작성 |
| draft-content | 초안과 제목 후보 |
| email-sequence | 연속 이메일 흐름 |
| performance-report | 성과 보고서 |
| seo-audit | 검색 노출 점검 |

## 다른 스킬을 더 넣고 싶다면

- **폴더째 넣기 (모든 AI 도구):** `SKILL.md`가 들어 있는 스킬 폴더를 이 폴더(`.agents/skills/`) 안에 복사해요.
- **명령으로 받기:** `npx skills add <저장소 주소> --skill <스킬 이름> --agent claude-code` (Codex는 `--agent codex`)
- **Claude Code 플러그인으로 받기:** `claude plugin marketplace add <저장소>` → `claude plugin install <플러그인>@<마켓플레이스>`

받기 전에 스킬의 라이선스를 확인해요. 출처를 모르는 스킬은 넣지 않아요.
