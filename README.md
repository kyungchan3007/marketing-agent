# marketing-agent

어느 서비스에서나 쓸 수 있는 마케팅 에이전트 팀 템플릿이에요. AI 팀원들이 블로그 원고, 인스타 릴스, 유튜브 쇼츠 자료를 만들고, 게시는 사람이 직접 해요.

- PC에 설치한 AI 도구(Claude Code, Codex 등)에서 동작해요. 웹 채팅에서는 쓸 수 없어요.
- 팀 운영은 [OpenRig](https://github.com/mvschwarz/openrig), 팀원 화면은 herdr를 써요.

## 시작하기

1. 이 저장소를 내려받아요.
2. AI 도구로 이 폴더를 작업 폴더로 열어요.
3. 둘 중 하나를 말해요.
   - 바로 써 보기: "혼자 써볼래. 겨울 할인 블로그 글 써줘" (설치 없이 AI 하나가 모든 역할을 맡아요)
   - 팀으로 쓰기: "GUIDE.md 보고 처음 설정해줘" (AI 여러 명이 동시에 일해요)

명령어를 몰라도 돼요. 자세한 내용은 [GUIDE.md](GUIDE.md)에 있어요.

## 폴더

| 폴더 | 내용 |
|---|---|
| `AGENTS.md` | 팀 설계. 모든 AI 도구가 읽어요 |
| `GUIDE.md` | 사용 설명서. 사람용 안내와 AI용 절차 |
| `context/` | 서비스, 채널, 규칙, 교정 기록 |
| `playbooks/` | 채널별 작업 순서 |
| `content/` | 만든 결과물과 발행 기록 |
| `references/` · `research/` | 참고 자료, 검색어·출처 조사 |
| `datasets/` | 조사용 원본 (팀이 쓰는 스킬 아님) |
| `templates/` | 인계서 양식 |
| `rigs/marketing/` | 팀 설정 (OpenRig) |
| `tools/` | 릴스 영상·블로그 HTML·게시 준비 스크립트 (고치지 않아요) |
| `.agents/skills/` | 마케팅 스킬 8개 |

## 포함된 외부 자료

`.agents/skills/`의 마케팅 스킬 8개는 Anthropic [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)의 marketing 플러그인에서 가져왔어요. Apache-2.0 라이선스이고, 원문은 `.agents/skills/LICENSE-marketing-skills`에 있어요.
