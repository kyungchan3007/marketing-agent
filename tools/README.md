# tools: 작업용 스크립트 (건드리지 마세요)

팀원이 작업할 때 **실행만** 하는 스크립트예요.

- 스크립트 내용은 고치지 마세요. AI에게도 고치라고 하지 마세요.
- 브랜드 색·글꼴·주소는 `context/brand.json`에서, API 키는 `.env`에서 바꿔요.
- 게시 스크립트의 실제 게시 단계(`--publish`)는 사용자가 자기 터미널에서만 실행해요. AI가 실행하면 거부돼요.

| 스크립트 | 하는 일 | 필요한 것 |
|---|---|---|
| `make_reel.py` | 장면 구성표(`reel.json`)로 릴스 영상 만들기 | Python, Pillow, ffmpeg |
| `capture_site.mjs` | 내 사이트를 휴대폰 화면으로 캡처 | Node.js 22, Chrome |
| `md_to_blog_html.py` | 원고(`draft.md`)를 티스토리·네이버 붙여넣기용 HTML로 | Python |
| `ig_publish_reel.py` | 인스타 릴스 게시 준비 (게시는 사람이 직접) | Python, `.env`의 IG 키 (`GUIDE.md` 참고) |
| `ig_insights.py` | 내 인스타 게시물 성과(조회, 도달, 저장, 공유 등) 가져오기. 읽기만 해요 | 게시 도구와 같은 IG 키 + `instagram_manage_insights` 권한 |
| `naver/naver_keyword_volume.py` | 네이버 월간 검색량 조회 | `.env`의 네이버 검색광고 키 |
| `naver/naver_datalab_trend.py` | 네이버 검색어 트렌드(상대 추이) 조회 | `.env`의 네이버 개발자 키 |

## 릴스 만들기 (`make_reel.py`)

```
python3 tools/make_reel.py content/reels/<날짜-주제> --preview   # 장면별 미리보기 한 장 (contact-sheet.png)
python3 tools/make_reel.py content/reels/<날짜-주제>             # 영상 (reel.mp4)
python3 tools/make_reel.py --sample 견본.png                       # 지금 색으로 장면 견본 한 장 (색 정할 때)
```

색은 `context/brand.json`의 `colors`에서 읽어요. 기본색은 없어서 `primary`가 비어 있으면 멈추고 "릴스 색 정해줘"라고 안내해요. `primary` 하나만 있어도 나머지(배경 아래쪽, 강조색, 글자색, 카드색)는 배경과의 대비를 맞춰 자동으로 채우고, 정한 칸은 그대로 써요. 글자가 잘 안 보이는 조합이면 "주의"를 출력해요. 칸 설명은 `GUIDE.md` 12-2번.

작업 폴더에 `reel.json`을 만들어요. 파일 경로는 작업 폴더 기준이에요.

```json
{
  "note": "2026.12.09 기준",
  "header": {"lines": ["겨울 신간 *3권*", "뭐부터 읽지?"]},
  "music": "music/track.mp3",
  "music_start": 12,
  "voice": "voice.m4a",
  "scenes": [
    {"type": "title", "lines": ["이번 주", "*추천* 3권"],
     "rows": [["소설", "눈의 시간"], ["에세이", "온기"]]},
    {"type": "clip", "video": "clips/snow.mp4", "start": 2, "seconds": 3,
     "lines": ["추운 밤엔 *짧은 소설*"], "card": {"title": "눈의 시간", "sub": "한 시간이면 다 읽어요"}},
    {"type": "phone", "image": "site/home.png", "lines": ["사이트에서 바로", "예약하고 찾아가기"], "scroll": 370},
    {"type": "end", "lines": ["책 좋아하는 친구에게", "*보내 주세요*"], "tagline": "동네 책방 · 매주 신간 추천"}
  ]
}
```

| 장면 `type` | 화면 |
|---|---|
| `title` | 브랜드 색 배경에 큰 글자. `rows`를 넣으면 흰 카드가 한 줄씩 올라와요 |
| `clip` | Pexels 같은 영상 위에 자막. `card`를 넣으면 아래에 정보 카드 |
| `phone` | `capture_site.mjs`로 찍은 화면을 휴대폰 틀 안에서 천천히 스크롤 |
| `end` | 마지막 장면. 문구 + 사이트 주소(`brand.json`의 domain) + 한 줄 소개 |

- `header`: 영상 내내 위에 떠 있는 제목 띠(두 줄까지). 넣으면 장면 글자가 그만큼 아래로 내려가요. 장면이 넘어갈 때도 띠는 그대로 있어요. `"style": "tag"`를 넣으면 검은 띠 대신 강조색 작은 꼬리표(한두 줄)로 나와요.

장면에 더할 수 있는 것:

| 칸 | 쓰는 장면 | 하는 일 |
|---|---|---|
| `"text_at": "top"` | `clip` | 자막을 화면 위쪽에 둬요. 가운데를 영상이나 스티커에 비워 줘요 |
| `"sticker": {"lines": ["100개", "*30% 할인*"], "at": 0.5}` | 모든 장면 | 가운데에 흰 숫자 카드가 톡 튀어나와요. 첫 줄은 작게, 둘째 줄은 크게. `at`은 나오는 시각(초) |
| `"bg": {"video": "clips/a.mp4", "start": 2, "dim": 0.3}` | `title`, `phone` | 브랜드 색 대신 어둡게 깐 영상을 배경으로 써요 |
| `"focus": {"zoom": 1.6, "x": 0.6, "y": 0.2}` | `clip`, `bg` | 영상을 확대해 한 곳을 크게 보여 줘요. `x`, `y`는 0(왼쪽·위)~1(오른쪽·아래) |
| `"screen": {"image": "site/home.png", "scroll": 600}` | `clip` | 초록 화면 휴대폰 영상(무료 영상에서 "phone green screen")의 초록 부분에 사이트 화면을 넣어요. 손으로 들고 보는 장면이 돼요 |

- 글자에서 `*강조*`로 감싼 부분은 강조색(accent)으로 나와요. 길면 글자 크기가 알아서 줄어요.
- 글자는 단어 단위로 차례로 떠요. 한 줄 전체를 한 번에 띄우려면 `"text_motion": "line"`. 단어 사이 간격은 `"word_seconds"`(기본 0.14초).
- 영상 위 자막: 기본은 흰 글자 + 검은 테두리. `"caption": "box"`면 글자 뒤에 반투명 검은 상자가 단어를 따라 펼쳐져요. 장면마다 따로 정할 수도 있어요.
- 확대 효과: 첫 장면이 `title`이면 크게 시작해 제자리로 오는 효과가 기본으로 들어가요. 장면에 `"zoom": true/false`로 켜고 꺼요.
- 커버: 영상을 만들 때(그리고 `--preview` 때) `cover.png`(1080x1920)와 프로필 격자에서 보이는 모습 `cover-grid.png`(가운데 3:4)가 같이 생겨요. 글자는 격자에서 잘리지 않게 가운데에 놓여요.
  ```json
  "cover": {"lines": ["겨울 신간,", "*3권*만 고르면 돼요"], "tag": "이번 주 추천", "image": "site/home.png"}
  ```
  `image` 대신 `"video": "clips/a.mp4", "at": 2`로 영상의 한 장면을 배경으로 쓸 수 있어요. `cover`가 없으면 첫 장면 글자로 만들어요.
- `seconds`: 장면 길이(기본 3초). 목소리를 넣으면 말 길이에 맞춰 자동으로 정해져요.
- `voice`: 해설 녹음. 말 사이 쉬는 구간으로 문장을 나눠 장면마다 하나씩 맞춰요. 문장 수와 장면 수가 다르면 `"voice_segments": [[시작초, 끝초], ...]`로 직접 적어요.
- 소리 크기: 목소리 -21 LUFS(`voice_lufs`로 바꿀 수 있음), 배경음은 목소리보다 10 낮게 깔고 말할 때 더 줄여요. 목소리가 없으면 배경음 -16 LUFS.
- `sfx`: 효과음. `"at"`에 `"transitions"`(장면 넘길 때마다), `"end"`(마지막 장면), 초 숫자, 또는 `[초, 초]` 목록. `"volume"` 기본 0.12.
  ```json
  "sfx": [{"file": "sfx/whoosh.mp3", "at": "transitions", "volume": 0.1},
          {"file": "sfx/ding.mp3", "at": "end", "volume": 0.25}]
  ```
- 영상·음악·효과음 받는 곳은 `playbooks/reels.md`에 있어요.
- 글자는 인스타 화면 가림 영역(위 200px, 아래 400px)을 피해 배치돼요.

## 사이트 캡처 (`capture_site.mjs`)

```
node tools/capture_site.mjs content/reels/<날짜-주제>/site home=https://내사이트.com price=https://내사이트.com/price
```

## 인스타 게시 (`ig_publish_reel.py`)

키 받는 법과 사람·AI 역할은 `GUIDE.md`의 "인스타그램에 올리기"에 있어요.

```
python3 tools/ig_publish_reel.py --whoami        # 토큰 확인, IG_USER_ID 찾기
python3 tools/ig_publish_reel.py --video-file reel.mp4 --caption-file caption.txt --state ig-state.json   # 준비만
python3 tools/ig_publish_reel.py --state ig-state.json --publish   # 게시: 사람이 직접 터미널에서
```

- `--video-file`은 내 PC의 영상을 인스타 서버로 바로 올려요. 영상을 다른 곳에 올려 둘 필요가 없어요. 이미 인터넷 주소가 있으면 `--video-url`.
- 자동 게시는 권하지 않아요. 사람이 `.env`에 `IG_ALLOW_AGENT_PUBLISH=yes`를 적었을 때만 `--publish --confirm 게시`가 터미널 확인 없이 동작해요.

## 네이버 검색어 도구

- 검색량: `research/keywords/keywords.txt`에 한 줄에 하나씩 검색어를 적고 `python3 tools/naver/naver_keyword_volume.py`
- 트렌드: `research/keywords/trend-groups.json`에 비교할 묶음을 적고 `python3 tools/naver/naver_datalab_trend.py`
