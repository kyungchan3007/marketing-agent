<div align="center">

<img src=".github/assets/computer.png" width="96" alt="">

# marketing-agent

<img src="https://img.shields.io/badge/Claude_Code-지원-1d2580?style=flat-square" alt="Claude Code"> <img src="https://img.shields.io/badge/Codex-지원-1d2580?style=flat-square" alt="Codex"> <img src="https://img.shields.io/badge/혼자_쓰기-설치_없음-c44d07?style=flat-square" alt="혼자 쓰기 설치 없음">

[**ZIP 내려받기**](https://github.com/kyungchan3007/marketing-agent/archive/refs/heads/main.zip) · [사용 설명서](GUIDE.md)

</div>

<br>

<table align="center">
  <tr>
    <td align="center" width="150"><img src=".github/assets/notebook.png" width="56" alt=""><br><b>블로그</b><br><sub>주제 → 원고 → 검수</sub></td>
    <td align="center" width="150"><img src=".github/assets/video-camera.png" width="56" alt=""><br><b>인스타 릴스</b><br><sub>구성안 → 재료 → 영상</sub></td>
    <td align="center" width="150"><img src=".github/assets/megaphone.png" width="56" alt=""><br><b>유튜브 쇼츠</b><br><sub>대본 → 제목 → 영상</sub></td>
    <td align="center" width="150"><img src=".github/assets/bulb.png" width="56" alt=""><br><b>성과 분석</b><br><sub>지표 → 보고서</sub></td>
  </tr>
</table>

<br>

> [!IMPORTANT]
> **모든 프롬프트는 예시예요.** 임의로 작성한 거라 내 프로젝트에 맞게 바꿔 써야 해요.
> md 파일을 직접 고치지 말고, AI에게 찾아 달라고 한 뒤 고쳐 달라고 하세요.
> 예: "릴스 구성안 프롬프트 찾아줘" → "15초 말고 30초 기준으로 바꿔줘"

## 🚀 시작하기

1. **내려받기** · [ZIP 내려받기](https://github.com/kyungchan3007/marketing-agent/archive/refs/heads/main.zip) → 압축 풀기. `git clone`은 필요 없어요.
2. **둘러보기** · 폴더 안의 `onboarding.html`을 더블클릭하면 그림 안내가 열려요.
3. **열기** · AI 도구로 폴더를 열어요. 터미널이라면 폴더에서 `claude` 또는 `codex`.
4. **서비스 알려 주기** · 처음 말을 걸면 AI가 서비스 이름, 타깃, 말투를 먼저 물어봐요.
5. **일 시키기** · 아래처럼 말해요.

<details>
<summary>터미널로 내려받기</summary>

```bash
curl -L https://github.com/kyungchan3007/marketing-agent/archive/refs/heads/main.tar.gz | tar xz
cd marketing-agent-main
claude
```
</details>

> [!NOTE]
> PC에 설치한 AI 도구(Claude Code, Codex 등)에서 동작해요. 웹 채팅(claude.ai, chatgpt.com)에서는 쓸 수 없어요.

## 💬 이렇게 부탁해요

| 하고 싶은 일 | AI에게 할 말 |
|---|---|
| 혼자 써 보기 | "혼자 써볼래. 겨울 할인 블로그 글 써줘" |
| 릴스 만들기 | "겨울 할인 릴스 만들어줘" · "이 릴스처럼 만들어줘: (주소)" |
| 성과 분석 | "지난달 성과 분석해줘" · "경쟁사 분석해줘" |
| 규칙 남기기 | "이 규칙 추가해줘: 할인 문구는 내가 확인한 뒤에만 써" |
| 프롬프트 바꾸기 | "릴스 구성안 프롬프트 찾아줘" → "30초 기준으로 바꿔줘" |
| 팀으로 쓰기 | "GUIDE.md 보고 처음 설정해줘" |

<details>
<summary>🔎 트렌드 조사 프롬프트 (릴스·쇼츠 대본과 디자인)</summary>

```
요즘 반응 좋은 릴스와 쇼츠를 조사해서 대본과 디자인 트렌드를 정리해 줘.

1. 대본: 첫 1~3초 후킹 문장 틀, 장면 구성, 끝까지 보게 하는 장치, 저장·보내기를 부르는 마무리
2. 영상 안 디자인: 자막 스타일, 글자 크기·위치, 움직임과 장면 전환
3. 영상 밖 디자인: 릴스 커버, 프로필 격자에서 보이는 모습, 캐러셀, 게시글 첫 줄과 해시태그
4. 항목마다 지금 우리 방식(playbooks/reels.md, playbooks/shorts.md, tools/make_reel.py)과 비교해서 차이를 표로 보여 줘
5. 출처 주소와 확인한 날짜를 붙이고, 검증되지 않은 숫자는 기준으로 쓰지 마
6. 결과는 research/analysis/<날짜>-shortform-trends/report.md에 남기고, 바꿀 것을 작은 것부터 순서대로 제안해 줘

바꾸는 건 내가 고른 다음에 해.
```
</details>

구성안 확인, 재료 고르기, 미리보기처럼 사람이 정할 곳에서는 AI가 멈추고 물어요. 전체 목록은 [GUIDE.md](GUIDE.md)에 있어요.

## 👥 혼자 쓰기 · 팀으로 쓰기

| | 혼자 쓰기 | 팀으로 쓰기 |
|---|---|---|
| 준비 | AI 도구 하나 | [OpenRig](https://github.com/mvschwarz/openrig), tmux, herdr |
| 방식 | AI 하나가 팀장 → 담당 → 팀장 역할을 차례로 | 팀장과 블로그·릴스·쇼츠 담당이 동시에 |
| 추천 | 처음 써 보는 분 | 채널 여러 개를 함께 돌리는 분 |

결과물, 규칙, 폴더는 같아서 언제든 바꿔도 이어져요.

## 🏷️ 사용 중인 프로젝트

<p><img src="https://img.shields.io/badge/Flapfx-사용_중-2b9bb0?style=for-the-badge" alt="Flapfx"> <img src="https://img.shields.io/badge/dayro-사용_중-2b9bb0?style=for-the-badge" alt="dayro"> <img src="https://img.shields.io/badge/옷장딜러-사용_중-2b9bb0?style=for-the-badge" alt="옷장딜러"></p>

## 📁 폴더

| 폴더 | 내용 |
|---|---|
| `AGENTS.md` | 팀 설계. 모든 AI 도구가 읽어요 |
| `GUIDE.md` | 사용 설명서 |
| `onboarding.html` | 그림 안내 페이지 |
| `context/` | 서비스, 채널, 규칙, 교정 기록 |
| `playbooks/` | 블로그, 릴스, 쇼츠 작업 순서 |
| `.agents/skills/` | 마케팅 스킬 8개 (분석, 캠페인 계획, 브랜드 점검 등) |
| `content/` | 만든 결과물과 발행 기록 |
| `research/` · `references/` | 분석 결과, 검색어 조사, 참고 자료 |
| `rigs/marketing/` | 팀 설정 (OpenRig) |
| `templates/` · `tools/` | 인계서 양식, 영상·HTML·게시 준비 스크립트 |

## 📎 포함된 외부 자료

- 3D 아이콘: [3dicons](https://3dicons.co) (CC0) · 글꼴: Google Fonts Jua (OFL)
