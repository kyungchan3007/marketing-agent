# marketing-agent

어느 서비스에서나 쓸 수 있는 마케팅 에이전트 팀 템플릿이에요. AI 팀원들이 블로그 원고, 인스타 릴스, 유튜브 쇼츠 자료를 만들고, 게시는 사람이 직접 해요.

- PC에 설치한 AI 도구(Claude Code, Codex 등)에서 동작해요. 웹 채팅에서는 쓸 수 없어요.
- 팀 운영은 [OpenRig](https://github.com/mvschwarz/openrig), 팀원 화면은 herdr를 써요.

## 먼저 둘러보기

내려받은 폴더의 **`onboarding.html`을 더블클릭**하면 브라우저에서 열려요. 이 팀이 어떻게 생겼는지, 혼자 쓰기·팀으로 쓰기를 어떻게 시작하는지 그림으로 보여 줘요. 인터넷 연결 없이도 열려요(연결돼 있으면 글꼴이 더 예쁘게 나와요).

## 시작하기

1. 이 저장소를 내려받아요. **git 정보 없이** 파일만 받으면 돼요.
   - 브라우저: [ZIP 내려받기](https://github.com/kyungchan3007/marketing-agent/archive/refs/heads/main.zip) → 압축을 풀면 `marketing-agent-main` 폴더가 생겨요. 이름은 바꿔도 돼요.
   - 터미널: `curl -L https://github.com/kyungchan3007/marketing-agent/archive/refs/heads/main.tar.gz | tar xz`
   - `git clone`은 쓰지 않아도 돼요. 이 템플릿의 원본 저장소와 연결되지 않아서, 실수로 올라갈 일이 없어요.
2. AI 도구로 이 폴더를 작업 폴더로 열어요. (터미널이라면 이 폴더에서 `claude` 또는 `codex`)
3. 처음 한 번 "내 서비스 설정해줘"라고 말해요. AI가 서비스 이름, 타깃, 말투 같은 것을 물어보고 저장해요.
4. 둘 중 하나를 말해요.
   - 바로 써 보기: "혼자 써볼래. 겨울 할인 블로그 글 써줘" (설치 없이 AI 하나가 모든 역할을 맡아요)
   - 팀으로 쓰기: "GUIDE.md 보고 처음 설정해줘" (AI 여러 명이 동시에 일해요)

명령어를 몰라도 돼요. 자세한 내용은 [GUIDE.md](GUIDE.md)에 있어요.

## 폴더

| 폴더 | 내용 |
|---|---|
| `onboarding.html` | 처음 보는 사람을 위한 안내 페이지. 브라우저로 열어요 |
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

`onboarding.html`의 3D 아이콘은 [3dicons](https://3dicons.co)(CC0), 글꼴은 Google Fonts의 Jua(OFL)예요. `.agents/skills/`의 마케팅 스킬 8개는 Anthropic [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)의 marketing 플러그인에서 가져왔어요. Apache-2.0 라이선스이고, 원문은 `.agents/skills/LICENSE-marketing-skills`에 있어요.
