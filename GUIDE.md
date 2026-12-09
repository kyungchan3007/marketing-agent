# 사용 설명서

명령어를 몰라도 괜찮아요. 이 폴더를 AI 도구(Claude Code, Codex 등)의 작업 폴더로 열고, 아래 표의 말을 그대로 하면 AI가 이 설명서를 읽고 대신 해 줘요.

> 이 템플릿은 PC에 설치한 AI 도구에서만 동작해요. 웹 채팅(claude.ai, chatgpt.com)에서는 쓸 수 없어요.

## AI에게 이렇게 말하세요

| 하고 싶은 일 | AI에게 할 말 |
|---|---|
| 처음 설정 | "GUIDE.md 보고 처음 설정해줘" |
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

## 알아 두면 좋은 것

- **게시와 발행은 사람이 직접 해요.** 팀은 결과물을 준비해서 보여 주고 멈춰요.
- **기억 관리는 자동이에요.** 팀원의 기억(컨텍스트)이 70%를 넘으면 하던 일을 마치고 인계서를 쓴 뒤, 같은 AI로 새로 시작해요. 새 팀원은 진행 중인 일만 읽어요. 토큰 사용량을 줄이기 위해서예요.
- **결과물은 `content/`에 쌓여요.** 작업 하나가 `<날짜-주제>` 폴더 하나예요. 폴더별 설명은 각 폴더의 `README.md`에 있어요.
- **`tools/`의 스크립트는 고치지 않아요.** AI에게도 고치라고 하지 마세요.
- **Windows라면** WSL2가 먼저 필요해요. 아래 "Windows 준비"를 보세요. 이 단계는 AI가 대신할 수 없어요.

### Windows 준비 (사람이 직접)

WSL2는 Windows 안에서 Linux를 돌려 주는 Microsoft의 무료 기능이에요.

1. 시작 메뉴에서 PowerShell을 찾아 마우스 오른쪽 버튼 → **관리자 권한으로 실행**
2. `wsl --install` 입력 → 끝나면 PC 다시 시작
3. 다시 켜면 열리는 **Ubuntu** 창에서 사용자 이름과 비밀번호를 정해요 (비밀번호는 입력해도 화면에 안 보이는 게 정상)
4. 이후로는 AI 도구도 Ubuntu 창 안에 설치하고, 거기서 이 폴더를 열어요

---

# AI용 절차

아래는 AI 도구가 읽고 실행하는 부분이에요. 사람은 읽지 않아도 돼요.

## 공통 원칙

- 사용자는 개발자가 아니라고 가정한다. 명령은 직접 실행하고, 무엇을 했는지 쉬운 한국어로 한두 문장만 알린다. 명령어를 사용자에게 치라고 넘기지 않는다. 단, 아래에 "사람이 직접"이라고 적힌 단계는 예외다.
- 프로그램을 설치하거나 PC 설정을 바꾸기 전에는 무엇을 왜 설치하는지 한 문장으로 말하고 동의를 받는다.
- 팀을 끄거나(`rig down`) 팀원을 멈추기 전에는 진행 중인 일이 있는지 확인하고 사용자에게 묻는다.
- 게시·발행·업로드 명령은 실행하지 않는다. `tools/`의 스크립트는 고치지 않는다.
- 비밀번호, API 키, 로그인 코드는 사용자가 직접 입력하게 한다.
- 명령이 실패하면 오류 원문을 그대로 붙이지 말고, 무엇이 안 됐고 다음에 무엇을 할지 쉬운 말로 설명한다.
- 이 문서의 명령은 OpenRig 0.7.10 기준이다. `rig --version`이 다르면 `rig <명령> --help`로 옵션을 확인한 뒤 실행한다.

## 이름 규칙

- 팀 이름: `marketing` (설정 파일 `rigs/marketing/rig.yaml`)
- 팀원 주소: `mkt-<역할>@marketing`. 역할은 `lead`(팀장), `blogger`, `reels`, `shorts`
- 예: 팀장은 `mkt-lead@marketing`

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

## 12. 상태 확인

```
rig status
rig ps --nodes --rig marketing
```
- 결과를 "팀장은 일하는 중, 블로그 담당은 대기 중"처럼 쉬운 말로 요약한다.
