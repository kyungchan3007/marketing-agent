# 템플릿 설계 계획

만들기 전에 정해 둔 내용입니다. 실제 파일은 이 계획에 따라 만듭니다.

## 1. 기본 구조

- 설계 내용은 `AGENTS.md`에 한 번만 쓴다. `CLAUDE.md`는 `@AGENTS.md` 한 줄로 불러온다.
- 사람이 읽는 설명서는 `GUIDE.md`.
- 도메인 정보는 `context/`(brand · channels · rules · learnings), 참고 자료는 `references/`.
- 대상은 PC에 설치한 AI 도구(Claude Code, Codex, 그 외 `AGENTS.md`를 읽는 도구). 웹 채팅에서는 쓸 수 없다고 안내한다.

## 2. 팀 (OpenRig + herdr)

- 팀장(lead)은 기본, 나머지는 채널에 맞춰 고른다: 리서처, 블로그 작가, 릴스 PD, 쇼츠 PD, 검수자.
- `rigs/<팀>/rig.yaml`은 절대경로 없이 만든다. 역할 프롬프트에는 도메인 내용을 넣지 않고 `AGENTS.md`와 `context/`를 읽게 한다.
- 컨텍스트 관리: 팀원마다 `rig watchdog register --policy context-usage-threshold --threshold-percent 70`. 70%를 넘으면 하던 작업 단위를 마치고 인계서를 쓴다.
- 인계서(`templates/handover.md`): 진행 중 / 다음 할 일 / 정한 것과 이유 / 완료된 작업(한 줄씩, 읽지 않아도 됨). 교대한 팀원은 진행 중인 일만 읽고 시작한다.

## 3. 채널별 절차 (Flapfx에서 검증한 흐름을 일반화)

### 블로그 (`playbooks/blog.md`)
brief.md → facts.md(모든 주장에 1차 출처와 기준일) → draft.md → qa.md → 플랫폼별 HTML(`tools/md_to_blog_html.py`). 발행은 사용자가 직접 한다.

### 릴스 (`playbooks/reels.md`)
1. storyboard.md: 장면, 시간, 자막, 카드. 9:16, 화면 가림 영역(위 200px · 아래 400px · 오른쪽) 피하기
2. 영상: [Pexels](https://www.pexels.com/videos/) 무료 영상. 영상마다 페이지의 무료 표기와 [Pexels 라이선스](https://www.pexels.com/license/)를 확인한다. 검색과 다운로드는 [Pexels API](https://www.pexels.com/api/) 키로 자동화할 수 있다(선택)
3. 음악: [Mixkit 무료 음원](https://mixkit.co/free-stock-music/). [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree)를 확인한다
4. 또는 내 서비스 화면을 직접 캡처하거나 녹화해서 쓴다(`capture_site.mjs`를 URL만 바꿔 쓰게 일반화)
5. 합성: `make_reel.py`(브랜드 색·글꼴·도메인은 `context/brand`에서 읽게 일반화), 해설 녹음 합성 `make_reel_voice.py`(목소리 음량 기본 -21 LUFS)
6. caption.txt, sources.md(영상 · 음원 · 숫자의 출처와 라이선스 확인일)
7. 게시: `tools/ig_publish_reel.py`. 실제 게시(`--publish`)는 사용자가 자기 터미널에서만 실행한다. 게시 후 임시 업로드 파일과 로컬 렌더 영상은 지운다

### 쇼츠 (`playbooks/shorts.md`)
릴스와 같은 원본과 대본을 쓴다. 직접 쓴 대본과 운영자 목소리를 기본으로, 스톡 영상만 이어 붙이는 반복 템플릿은 피한다. 업로드는 사용자가 직접 한다.

## 4. 스킬

| 스킬 | 넣는 방법 |
|---|---|
| 마케팅 스킬 8개(brand-review, campaign-plan, competitive-brief, content-creation, draft-content, email-sequence, performance-report, seo-audit) | Anthropic [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)의 marketing 플러그인(Apache-2.0). 복사하지 않고 `GUIDE.md`에 설치 명령으로 안내: `claude plugin marketplace add anthropics/knowledge-work-plugins` → `claude plugin install marketing@knowledge-work-plugins` |
| OpenRig 스킬(rigs, openrig-skills), refocusing | 팀 기능을 쓸 때 필요. `GUIDE.md`에 설치 방법 안내 |
| 템플릿 자체 스킬(onboard, add-rule, add-reference) | 이 저장소에 직접 만든다 |

## 5. 공개 저장소에 올리지 않는 것

- `.env`(API 키). 빈 `.env.example`만 올린다
- Flapfx 서비스 분석, 키워드 데이터, 내부 운영 메모, 실제 원고와 녹음 파일, 게시 상태 파일(ig-state.json)
- 스크립트 안의 Flapfx 고정값(도메인, 색, 문구)은 설정값으로 바꾼 뒤 올린다
- 네이버 키워드 도구처럼 특정 나라·서비스용 도구는 `adapters/`에 선택 기능으로 둔다
