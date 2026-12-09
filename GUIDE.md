# 사용 설명서

명령어를 몰라도 괜찮아요. 이 폴더를 AI 도구(Claude Code, Codex 등)의 작업 폴더로 열고, 아래 표의 말을 그대로 하면 AI가 이 설명서를 읽고 대신 해 줘요.

## 두 가지 쓰는 법

| | 혼자 쓰기 (한 세션) | 팀으로 쓰기 (OpenRig) |
|---|---|---|
| 이런 분께 | 처음 써 보는 분, 설치가 부담스러운 분, 작업이 가끔 있는 분 | 채널 여러 개를 동시에 돌리는 분 |
| 준비 | AI 도구 하나면 끝 | OpenRig, tmux, herdr 설치 |
| 일하는 방식 | AI 한 명이 팀장·블로그·릴스·쇼츠 역할을 차례로 맡아요 | 역할마다 AI가 따로 있고 동시에 일해요 |
| 기억 관리 | 작업이 길어지면 AI가 인계서를 쓰고 새 대화로 넘어가자고 알려 줘요 | 70%가 넘으면 자동 교대 |
| 시작하는 말 | "혼자 써볼래. 겨울 할인 릴스 만들어줘" | "GUIDE.md 보고 처음 설정해줘" |

처음이라면 **혼자 쓰기**로 시작해 보세요. 결과물, 규칙, 폴더는 두 방식이 똑같아서 나중에 팀으로 바꿔도 그대로 이어져요.

> 이 템플릿은 PC에 설치한 AI 도구에서만 동작해요. 웹 채팅(claude.ai, chatgpt.com)에서는 쓸 수 없어요.

## AI에게 이렇게 말하세요

| 하고 싶은 일 | AI에게 할 말 |
|---|---|
| 혼자 쓰기 (팀 없이) | "혼자 써볼래. 겨울 할인 블로그 글 써줘" |
| 새 대화에서 이어 하기 | "인계서 보고 이어서 해줘" |
| 처음 설정 (팀으로 쓰기) | "GUIDE.md 보고 처음 설정해줘" |
| 팀 띄우기 | "GUIDE.md 보고 팀 띄워줘" |
| 팀원 화면 보기 | "팀원 화면 열어줘" |
| 일 시키기 | "팀장에게 겨울 할인 릴스 하나 만들어 달라고 전해줘" |
| 팀원 추가 | "편집 담당 팀원 한 명 추가해줘" |
| 사용량 한도가 찼을 때 | "블로그 담당을 Codex로 옮겨줘" |
| 다른 AI 붙이기 | "Cursor를 팀원으로 붙이고 싶어" |
| 규칙 추가 | "이 규칙 추가해줘: 할인 문구는 내가 확인한 뒤에만 써" |
| 참고 자료 추가 | "이 링크 레퍼런스로 추가해줘: (주소)" |
| 스킬 추가 | "이 스킬 받아서 넣어줘: (주소)" |
| 팀 끄기 / 다시 켜기 | "팀 꺼줘" / "팀 다시 켜줘" |
| PC를 다시 켠 뒤 | "PC 재시작했어. 팀 되살려줘" |
| 지금 상태 확인 | "팀 상태 알려줘" |
| 브랜드 색·주소 바꾸기 | "브랜드 색을 #FF6600으로, 주소는 mysite.com으로 바꿔줘" |
| 릴스 만들기 | "겨울 할인 릴스 만들어줘" |
| 릴스 재료 받는 곳 바꾸기 | "릴스 음악은 앞으로 (사이트 주소)에서 찾아줘" |
| 참고할 릴스 알려 주기 | "이 릴스 분위기 참고해서 만들어줘: (주소)" |
| 인스타에 올리기 | "인스타 게시 준비해줘" (처음이면 "인스타 API 연결 도와줘") |
| 네이버 검색어 도구 키 넣기 | "네이버 검색량 보고 싶어. 키 넣는 법 알려줘" |

## 알아 두면 좋은 것

- **게시와 발행은 사람이 직접 해요.** 팀은 결과물을 준비해서 보여 주고 멈춰요.
- **기억 관리는 자동이에요.** 팀원의 기억(컨텍스트)이 70%를 넘으면 하던 일을 마치고 인계서를 쓴 뒤, 같은 AI로 새로 시작해요. 새 팀원은 진행 중인 일만 읽어요. 토큰 사용량을 줄이기 위해서예요.
- **결과물은 `content/`에 쌓여요.** 작업 하나가 `<날짜-주제>` 폴더 하나예요. 폴더별 설명은 각 폴더의 `README.md`에 있어요.
- **`tools/`의 스크립트는 고치지 않아요.** AI에게도 고치라고 하지 마세요. 영상 색·글꼴·주소는 `context/brand.json`, API 키는 `.env`에서 바꿔요.
- **API 키는 직접 넣어요.** `.env.example`을 `.env`로 복사해서 쓰는 기능의 칸만 채우면 돼요. `.env`는 git에 올라가지 않아요.
- **Windows라면** WSL2가 먼저 필요해요. 아래 "Windows 준비"를 보세요. 이 단계는 AI가 대신할 수 없어요.

### Windows 준비 (사람이 직접)

WSL2는 Windows 안에서 Linux를 돌려 주는 Microsoft의 무료 기능이에요.

1. 시작 메뉴에서 PowerShell을 찾아 마우스 오른쪽 버튼 → **관리자 권한으로 실행**
2. `wsl --install` 입력 → 끝나면 PC 다시 시작
3. 다시 켜면 열리는 **Ubuntu** 창에서 사용자 이름과 비밀번호를 정해요 (비밀번호는 입력해도 화면에 안 보이는 게 정상)
4. 이후로는 AI 도구도 Ubuntu 창 안에 설치하고, 거기서 이 폴더를 열어요


## 릴스 만들기

"겨울 할인 릴스 만들어줘"라고 하면 AI가 이 순서로 해요.

| 순서 | AI가 할 일 | 사람이 할 일 |
|---|---|---|
| 1 | 장면, 자막, 시간을 짠 구성안(`storyboard.md`)을 보여 줘요 | 내용 확인 |
| 2 | 장면마다 영상·음악 후보를 2~3개씩 주소와 함께 보여 줘요(`candidates.md`) | **골라요.** 음악은 AI가 들을 수 없어서 직접 들어 보고 골라요 |
| 3 | 고른 재료를 받아서 장면 미리보기 한 장을 보여 줘요 | 확인하거나 고쳐 달라고 해요 |
| 4 | 영상(`reel.mp4`)과 게시글(`caption.txt`)을 만들어요 | 끝까지 보고 확인 |
| 5 | 쓴 재료의 출처와 라이선스를 `sources.md`에 남겨요 | 아래 "인스타그램에 올리기"로 |

목소리 해설을 넣고 싶으면 AI가 써 준 대본을 휴대폰으로 녹음해서 주세요. 장면 길이를 말에 맞춰 줘요.

### 재료는 지금 여기서 가져와요

| 재료 | 받는 곳 |
|---|---|
| 영상 | [Pexels 무료 영상](https://www.pexels.com/videos/) |
| 배경음 | [Mixkit 무료 음악](https://mixkit.co/free-stock-music/) |
| 효과음 | [Mixkit 무료 효과음](https://mixkit.co/free-sound-effects/) |
| 내 서비스 화면 | 내 사이트를 휴대폰 화면 크기로 캡처 |
| 목소리 | 직접 녹음 |

모두 상업적으로 써도 되는 무료 재료예요. 라이선스는 받을 때마다 AI가 다시 확인해요.

**다른 곳을 쓰고 싶다면** AI에게 이렇게 말하세요.
- "릴스 음악은 앞으로 (사이트 주소)에서 찾아줘"
- "영상은 내가 찍은 걸로 쓸게. content/reels/(작업 폴더)/clips 에 넣어 뒀어"
- "이 릴스 분위기 참고해서 만들어줘: (주소)". 분위기만 참고하고 그대로 따라 하지는 않아요.

AI가 그 사이트의 라이선스를 확인해서 알려 주고, 문제가 없으면 `playbooks/reels.md`의 재료 표에 적어 다음부터 그곳에서 찾아요. 상업적 사용이 안 되거나 라이선스를 알 수 없는 곳은 쓰지 않아요.

## 인스타그램에 올리기

릴스를 인스타에 올리는 방법은 세 가지예요.

| 방법 | 어떻게 | 추천 |
|---|---|---|
| A. 앱에서 직접 | AI가 만든 `reel.mp4`와 `caption.txt`를 휴대폰으로 옮겨 인스타 앱에서 올려요 | 처음이거나 가끔 올릴 때 |
| B. 준비는 AI, 게시는 사람 | AI가 영상을 인스타 서버에 올려 두고 멈춰요. 사람이 확인한 뒤 명령 한 줄로 게시해요 | **자주 올릴 때 (권장)** |
| C. 자동 게시 | 사람이 허락하면 AI가 게시까지 해요 | 권하지 않아요 |

**왜 C를 권하지 않나요?** 게시물은 올라가는 순간 팔로워에게 보이고, 지워도 이미 본 사람은 봤어요. AI는 숫자 오타, 오래된 가격, 어색한 자막을 놓칠 수 있어요. 영상과 캡션은 꼭 사람 눈으로 한 번 보고 올리세요.

### B·C를 쓰려면: 인스타 API 연결 (처음 한 번)

복잡해 보이지만 한 번만 하면 돼요. 사람이 할 일과 AI가 할 일이 나뉘어 있어요.

| 순서 | 사람이 할 일 | AI가 할 일 |
|---|---|---|
| 1 | 인스타 앱 → 설정 → 계정 유형에서 **프로페셔널 계정**(비즈니스 또는 크리에이터)으로 바꿔요 | 어디를 누르는지 안내해요 |
| 2 | **페이스북 페이지**를 만들고 인스타 계정과 연결해요 (페이스북 페이지 설정 → 연결된 계정 → Instagram) | 안내해요 |
| 3 | [developers.facebook.com](https://developers.facebook.com)에서 개발자로 가입하고 **앱**을 만들어요 (유형: 비즈니스). 앱에 Instagram 제품을 추가해요 | 화면마다 무엇을 고르는지 안내해요 |
| 4 | [그래프 API 탐색기](https://developers.facebook.com/tools/explorer/)에서 내 앱을 고르고 권한 `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`를 체크한 뒤 **액세스 토큰 생성**을 눌러요 | 권한 이름을 알려 줘요 |
| 5 | [액세스 토큰 디버거](https://developers.facebook.com/tools/debug/accesstoken/)에 토큰을 붙여 넣고 **액세스 토큰 연장**을 눌러 긴 토큰(약 60일)을 받아요 | 안내해요 |
| 6 | `.env` 파일의 `IG_ACCESS_TOKEN=` 뒤에 토큰을 붙여 넣고 저장해요. **토큰은 대화창에 붙여 넣지 마세요** | `.env`가 없으면 만들어 두고, 어느 칸인지 알려 줘요 |
| 7 | | 토큰으로 내 인스타 계정 번호(`IG_USER_ID`)를 찾아 알려 줘요. 사람이 `.env`에 넣어요 |

- 내 계정에만 쓰는 앱이라 Meta의 앱 심사는 필요 없어요.
- 토큰은 약 60일 뒤에 만료돼요. 만료되면 AI가 알려 주고, 4~6번을 다시 해요.

### 올릴 때마다

| 사람이 할 일 | AI가 할 일 |
|---|---|
| "인스타 게시 준비해줘"라고 말해요 | 같은 캡션이 이미 올라갔는지 확인하고, 영상을 인스타 서버에 올려 둔 뒤 멈춰요 |
| 영상과 캡션을 끝까지 봐요 | 확인할 영상 파일과 캡션을 보여 줘요 |
| 괜찮으면 터미널에 명령 한 줄을 넣고 `게시`라고 입력해요 | 넣을 명령을 알려 줘요 (AI는 게시하지 않아요) |
| | 게시 주소를 `content/published-log.md`에 기록해요 |

### 그래도 자동 게시를 원한다면 (C, 권하지 않음)

`.env`에 `IG_ALLOW_AGENT_PUBLISH=yes`를 **사람이 직접** 적어요. 그러면 AI가 터미널 확인 없이 게시할 수 있어요. AI는 이 설정을 스스로 켜지 않아요. 끄려면 그 줄을 지우면 돼요.

---

# AI용 절차

아래는 AI 도구가 읽고 실행하는 부분이에요. 사람은 읽지 않아도 돼요.

## 공통 원칙

- 사용자는 개발자가 아니라고 가정한다. 명령은 직접 실행하고, 무엇을 했는지 쉬운 한국어로 한두 문장만 알린다. 명령어를 사용자에게 치라고 넘기지 않는다. 단, 아래에 "사람이 직접"이라고 적힌 단계는 예외다.
- 프로그램을 설치하거나 PC 설정을 바꾸기 전에는 무엇을 왜 설치하는지 한 문장으로 말하고 동의를 받는다.
- 팀을 끄거나(`rig down`) 팀원을 멈추기 전에는 진행 중인 일이 있는지 확인하고 사용자에게 묻는다.
- 게시·발행 명령은 실행하지 않는다(인스타 자동 게시는 13번의 조건을 모두 갖췄을 때만 예외). `tools/`의 스크립트는 고치지 않는다.
- 비밀번호, API 키, 로그인 코드는 사용자가 직접 입력하게 한다.
- 명령이 실패하면 오류 원문을 그대로 붙이지 말고, 무엇이 안 됐고 다음에 무엇을 할지 쉬운 말로 설명한다.
- 이 문서의 명령은 OpenRig 0.7.10 기준이다. `rig --version`이 다르면 `rig <명령> --help`로 옵션을 확인한 뒤 실행한다.

## 이름 규칙

- 팀 이름: `marketing` (설정 파일 `rigs/marketing/rig.yaml`)
- 팀원 주소: `mkt-<역할>@marketing`. 역할은 `lead`(팀장), `blogger`, `reels`, `shorts`
- 예: 팀장은 `mkt-lead@marketing`

## 0. 혼자 쓰기 (팀 없이 한 세션)

사용자가 "혼자", "팀 없이", "그냥 여기서"처럼 말하거나 OpenRig가 설치되어 있지 않은데 바로 작업을 시키면 이 방식으로 한다. OpenRig 설치를 권하지 않는다.

1. 위의 "작업 전에 읽을 것"(`AGENTS.md`)을 읽는다.
2. 역할을 차례로 맡는다. 지금 어떤 역할인지 한 줄로 알린다(예: "팀장 역할로 계획을 세울게요").
   - 팀장: `rigs/marketing/agents/lead/guidance/role.md`를 읽고 할 일을 나눈다.
   - 담당: 해당 채널의 `rigs/marketing/agents/<역할>/guidance/role.md`와 `playbooks/<채널>.md`를 읽고 만든다.
   - 다시 팀장: 규칙(`context/rules.md`)에 맞는지 검수하고 사용자에게 보여 준다.
3. 한 번에 한 채널씩 끝낸다. 여러 채널을 요청받으면 순서를 정해 알리고 차례로 한다.
4. 기억 관리: 대화가 길어졌거나 작업 단위(원고 하나, 영상 하나)가 끝났는데 다음 작업이 남아 있으면 `content/<채널>/<날짜-주제>/handover.md`에 `templates/handover.md` 형식으로 인계서를 쓰고, "새 대화를 열고 '인계서 보고 이어서 해줘'라고 말해 주세요"라고 안내한다. 토큰을 아끼기 위해서라고 한 문장으로 설명한다.
5. "인계서 보고 이어서 해줘"를 받으면 `content/` 아래에서 가장 최근 `handover.md`를 찾아 "진행 중"과 "다음 할 일"만 읽고 이어 간다.
6. 나중에 팀으로 바꾸고 싶다고 하면 1번(처음 설정)으로 간다. 결과물과 규칙은 그대로 쓴다.

## 1. 처음 설정

1. 운영체제 확인: macOS, Linux, WSL2 안의 Ubuntu면 진행한다. Windows 자체(PowerShell, cmd)라면 멈추고 위의 "Windows 준비"를 안내한다.
2. 준비물 확인
   ```
   node --version   # v22 또는 v24 여야 함
   tmux -V
   ```
   - Node가 없거나 버전이 다르면: 동의를 받고 nvm으로 22를 설치한다.
     `curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.8/install.sh | bash` → 새 셸에서 `nvm install 22`
   - tmux가 없으면: macOS는 `brew install tmux`, Ubuntu는 `sudo apt update && sudo apt install -y tmux`(비밀번호는 사용자가 입력)
3. OpenRig 설치 (이미 있으면 `rig --version`만 확인하고 넘어간다)
   ```
   npm install -g @openrig/cli
   rig setup --dry-run --providers <claude|codex|both>
   rig setup --providers <claude|codex|both>
   ```
   - providers는 사용자가 쓰는 AI로 정한다. 모르면 지금 이 대화를 실행 중인 도구로 정한다.
   - `--dry-run` 결과를 한두 문장으로 요약해 보여 주고 동의를 받은 뒤 실제 `rig setup`을 실행한다. herdr도 이때 같이 설치된다.
4. `rig start`로 OpenRig를 켠다. 끝나면 2번(팀 띄우기)으로 이어갈지 묻는다.

## 2. 팀 띄우기

```
rig up rigs/marketing/rig.yaml
rig ps --nodes --rig marketing
```
- 이미 떠 있다는 응답이면 새로 띄우지 말고 상태만 알려 준다.
- 팀원 네 명이 모두 준비되면 3번(기억 관리)을 한 번 등록하고, 4번(화면 열기)을 할지 묻는다.

## 3. 기억 관리 등록 (팀을 처음 띄운 뒤 한 번)

팀원마다 실행한다(`lead`, `blogger`, `reels`, `shorts`).
```
rig watchdog register --policy context-usage-threshold \
  --target-session mkt-<역할>@marketing \
  --threshold-percent 70 --interval-seconds 300 \
  --message "기억이 70%를 넘었어요. 하던 작업 단위를 마치고 templates/handover.md 형식으로 인계서를 쓴 뒤 팀장에게 알려 주세요."
```
- 등록 전에 `rig watchdog list`로 같은 팀원에게 이미 있는지 확인하고, 있으면 다시 등록하지 않는다.
- 사용자에게는 "70%가 넘으면 자동으로 교대하도록 켜 뒀어요" 정도로만 알린다.

## 4. 팀원 화면 열기 (herdr)

```
rig terminal open marketing --window
```
- 창이 열리지 않으면 `rig tui`로 상태판만 연다. 팀을 다시 띄우지 않는다.

## 5. 일 시키기

```
rig send mkt-lead@marketing "<사용자가 한 말 그대로>"
```
- 사용자 요청은 바꾸지 말고 그대로 전한다. 팀장이 담당에게 나눈다.

## 6. 팀원 추가

1. 역할 이름(영문 소문자, 예: `editor`)과 쓸 AI를 정한다. 바로 되는 AI는 `claude-code`, `codex`, `pi`다.
2. 다른 AI를 추가하려 한다면 이유를 묻는다. 교차 검수, 강점 차이, 비용, 기존 사용 환경 같은 분명한 이유가 없으면 토큰만 더 쓸 수 있다고 알려 준다.
3. 실행
   ```
   rig grow marketing <역할> --runtime <claude-code|codex|pi> --cwd .
   ```
4. 다음에도 같은 팀으로 뜨도록 `rigs/marketing/rig.yaml`의 members에 같은 형식으로 추가하고, `rigs/marketing/agents/<역할>/`에 `agent.yaml`과 `guidance/role.md`를 기존 팀원 것을 본떠 만든다. `rig spec validate rigs/marketing/rig.yaml`로 확인한다.
5. 새 팀원에게도 3번(기억 관리)을 등록한다.

## 7. 사용량 한도가 찼을 때: 다른 AI로 옮기기

70% 자동 교대와는 다른 기능이다. Claude Code와 Codex 사이에서만 된다.
```
rig seat set-runtime mkt-<역할>@marketing --runtime <codex|claude-code> --reason "사용량 한도" --dry-run
rig seat set-runtime mkt-<역할>@marketing --runtime <codex|claude-code> --reason "사용량 한도"
```
- `--dry-run` 결과를 요약해 보여 주고 동의를 받은 뒤 실행한다.

## 8. 그 밖의 AI 붙이기

- **팀원으로 (Cursor, Hermes, OpenClaw 등):** OpenRig의 "커뮤니티 하네스"로 등록한다. `~/.openrig/community-harnesses/<이름>.yaml` 설정 파일을 만든 뒤 `rig grow marketing <역할> --runtime <이름> --cwd .`. 형식은 OpenRig 설치 폴더의 `daemon/docs/reference/community-harness-presets.md`와 같은 폴더의 `community-harness-examples/`를 따른다. 지침 자동 배치와 권한 승인 중계는 되지 않는다고 사용자에게 알린다. 그 AI가 이 PC에 설치·로그인되어 있어야 한다.
- **도구로 (MCP):** 필요할 때만 불러 쓰는 경우다. 연결할 AI가 안내하는 MCP 주소나 명령을 사용자에게 받는다.
  - Claude Code: `claude mcp add <이름> <명령 또는 주소>` (주소면 `--transport http`)
  - Codex: `codex mcp add <이름> -- <명령>`

## 9. 규칙 · 참고 자료 · 스킬 추가

- **규칙:** `context/rules.md` 표에 다음 번호(R-00N)로 한 줄 추가한다. 날짜, 규칙, 이유를 채운다. 이유를 말하지 않았으면 한 번 묻는다. 바꾸거나 지우라는 요청도 같은 파일에서 처리한다.
- **참고 자료:** `references/`에 내용을 요약한 파일을 만들고 출처 주소와 확인한 날짜를 적는다.
- **스킬:** 받기 전에 출처와 라이선스를 확인해 사용자에게 알린다. 출처를 모르면 넣지 않는다.
  - 명령: `npx skills add <저장소 주소> --skill <스킬 이름> --agent <claude-code|codex>`
  - 또는 `SKILL.md`가 든 폴더를 `.agents/skills/`에 복사한다(`.claude/skills`는 이 폴더로 연결되어 있다).

## 10. 팀 끄기 / 다시 켜기

```
rig ps --nodes --rig marketing     # 진행 중인 일 확인
rig down marketing                 # 사용자 동의 후
rig up marketing --existing        # 다시 켜기. 하던 대화에서 이어간다
```

## 11. PC를 다시 켠 뒤

재부팅하면 팀원 창(tmux)이 모두 닫힌다. tmux는 OpenRig가 팀을 띄울 때 다시 만든다.
```
rig start --last                   # OpenRig를 켜고, 지난번 켜 둔 팀을 되살린다
rig ps --nodes --rig marketing     # 팀원이 모두 살아났는지 확인
rig up marketing --existing        # 살아나지 않았다면
rig terminal open marketing --window
```

## 12. 작업용 스크립트 (tools/)

사용법은 `tools/README.md`를 따른다. 스크립트는 고치지 않는다.
- 브랜드 색·글꼴·주소 변경 요청: `context/brand.json`만 고친다. 색은 `#RRGGBB` 형식.
- 키가 필요한 스크립트(인스타 게시 준비, 네이버 검색어 도구)를 처음 쓸 때: `.env`가 없으면 `.env.example`을 `.env`로 복사하고, 어떤 칸을 어디서 받는지 알려 준 뒤 사용자가 직접 채우게 한다. 키 값을 대화로 받지 않는다.
- 준비물이 없을 때: ffmpeg(`brew install ffmpeg` / `sudo apt install -y ffmpeg`), Pillow(`python3 -m pip install --user pillow`), 한글 글꼴. 설치 전에 동의를 받는다.
- 릴스는 `--preview`로 장면 미리보기를 먼저 보여 주고 확인을 받은 뒤 영상을 만든다.
- 인스타 게시는 13번을 따른다.

## 12-1. 릴스 재료 받는 곳 바꾸기

- 사용자가 새 사이트를 말하면 그 사이트의 라이선스 페이지를 직접 열어 확인한다. 상업적 사용(소셜 미디어, 광고) 가능 여부, 출처 표기 의무, 금지 사항을 한두 문장으로 알려 준다.
- 문제가 없고 사용자가 동의하면 `playbooks/reels.md`의 "재료 받는 곳" 표에 행을 추가하거나 바꾼다. 라이선스 링크와 확인한 날짜를 함께 적는다.
- 상업적 사용이 안 되거나 라이선스를 확인할 수 없으면 쓰지 않고 이유를 말한다. 유튜브 영상·음악, 다른 사람의 릴스는 재료로 받지 않는다(분위기 참고만).
- 사용자가 직접 찍은 영상·녹음은 그대로 쓰고 `sources.md`에 "직접 촬영"으로 적는다.

## 13. 인스타그램 게시

사람이 할 일과 AI가 할 일은 위의 "인스타그램에 올리기" 표를 따른다. 스크립트는 `tools/ig_publish_reel.py`.

- **연결 안내 (처음 한 번):** `.env`에 `IG_ACCESS_TOKEN`이 비어 있으면 위 표 1~6번을 한 단계씩 안내한다. 한 번에 다 말하지 말고, 사용자가 "됐어"라고 하면 다음 단계로 간다. 토큰을 대화창에 붙여 넣으려 하면 막고 `.env`에 넣으라고 한다.
- **계정 번호 찾기:** 토큰이 들어가면 `python3 tools/ig_publish_reel.py --whoami`를 실행해 나온 `IG_USER_ID` 값을 알려 주고 사용자가 `.env`에 넣게 한다.
- **준비:** 
  ```
  python3 tools/ig_publish_reel.py --video-file content/reels/<작업>/reel.mp4 --caption-file content/reels/<작업>/caption.txt --state content/reels/<작업>/ig-state.json
  ```
  영상이 이미 인터넷 주소에 있으면 `--video-file` 대신 `--video-url <주소>`. 중복 게시물이 있다고 멈추면 사용자에게 알리고 다시 시도하지 않는다.
- **게시:** 직접 실행하지 않는다. 영상과 캡션을 확인해 달라고 한 뒤 사용자가 터미널에 넣을 한 줄만 알려 준다.
  ```
  python3 tools/ig_publish_reel.py --state content/reels/<작업>/ig-state.json --publish
  ```
- **자동 게시:** 사용자가 `.env`에 `IG_ALLOW_AGENT_PUBLISH=yes`를 직접 적어 둔 경우에만, 그리고 이번 게시물에 대해 사용자가 대화에서 "올려"라고 확인한 뒤에만 `--publish --confirm 게시`로 실행한다. 이 값을 AI가 `.env`에 쓰거나 권하지 않는다. 사용자가 자동 게시를 원하면 권하지 않는 이유를 한 번 설명하고 결정은 사용자에게 맡긴다.
- **게시 뒤:** `ig-state.json`의 `permalink`를 `content/published-log.md`에 한 줄 기록한다.
- **오류:** 토큰 만료(코드 190)면 위 표 4~6번을 다시 안내한다. 권한 오류면 4번 권한 목록을 다시 확인하게 한다.

## 14. 상태 확인

```
rig status
rig ps --nodes --rig marketing
```
- 결과를 "팀장은 일하는 중, 블로그 담당은 대기 중"처럼 쉬운 말로 요약한다.
