# 인스타 릴스 절차

작업 폴더: `content/reels/<날짜-주제>/`

## 순서

1. **`storyboard.md`**: 장면, 시간, 자막. 9:16 세로, 인스타 화면 가림 영역(위 200px, 아래 400px, 오른쪽 버튼 줄)을 피해요.
   - 참고할 릴스·쇼츠가 있으면 주소를 적어 두고 분위기만 참고해요. 영상·자막을 그대로 따라 하지 않아요.
2. **`candidates.md`**: 재료 후보를 장면마다 2~3개씩 주소와 함께 적어요. 받기 전에 **사용자가 고르게** 해요.
   - 영상은 길이, 크기, 방향(가로·세로)을 같이 적어요.
   - 음악은 AI가 들을 수 없어요. **사람이 직접 미리 듣고** 골라요.
3. **재료 받기**: 고른 것만 받아서 작업 폴더에 넣어요. 받는 시점에 라이선스를 다시 확인해요.
   - `clips/`: 영상, `music/`: 배경음, `sfx/`: 효과음, `site/`: 내 사이트 화면
4. **`voice-script.md`** (선택): 목소리 해설을 넣을 때 대본. 사람이 녹음해서 `voice.m4a`로 넣어요.
5. **색 확인**: `context/brand.json`의 릴스 색이 비어 있으면 `GUIDE.md` 12-2번으로 사용자에게 먼저 물어 정해요. 기본색은 없어요.
6. **합성**: `reel.json`(장면 구성표)을 쓰고 `python3 tools/make_reel.py <작업 폴더> --preview`로 장면 미리보기를 먼저 보여 줘요. 확인받으면 `--preview` 없이 실행해 `reel.mp4`를 만들어요. 형식은 `tools/README.md`.
7. **`caption.txt`**: 게시글 본문과 해시태그.
8. **`sources.md`**: 쓴 영상·음악·효과음·숫자의 출처 주소, 만든 사람, 라이선스, 확인한 날짜.

게시는 `GUIDE.md`의 "인스타그램에 올리기"를 따라요. AI는 준비까지만 하고, 사람이 영상과 캡션을 확인한 뒤 올려요. 영상·음원 파일은 git에 올라가지 않아요.

## 재료 받는 곳

| 재료 | 받는 곳 | 라이선스 | 메모 |
|---|---|---|---|
| 영상 | [Pexels 무료 영상](https://www.pexels.com/videos/) | [Pexels 라이선스](https://www.pexels.com/license/) | 상업적 사용 가능, 출처 표기 의무 없음(그래도 `sources.md`에는 기록). 사람 얼굴이 크게 나온 영상은 제품을 보증하는 것처럼 보이지 않게 피해요 |
| 영상 (검색 자동화, 선택) | [Pexels API](https://www.pexels.com/api/) | 위와 같음 | 키가 있으면 `.env`의 `PEXELS_API_KEY`에 넣어요. 2026-12-09 기준 새 키 발급이 멈춰 있어요. 키가 없어도 AI가 웹 검색과 영상 페이지로 후보를 찾아요 |
| 배경음 | [Mixkit 무료 음악](https://mixkit.co/free-stock-music/) | [Mixkit 음악 라이선스](https://mixkit.co/license/#license-music) | 소셜 영상·온라인 광고에 사용 가능. 태그(예: [travel](https://mixkit.co/free-stock-music/tag/travel/))로 분위기별로 찾아요 |
| 효과음 | [Mixkit 무료 효과음](https://mixkit.co/free-sound-effects/) | [Mixkit 효과음 라이선스](https://mixkit.co/license/#license-sfx) | 장면 넘김 "휙", 카드 뜰 때 "톡", 엔딩 "딩" 정도로만 작게 |
| 내 서비스 화면 | 직접 캡처 | 내 것 | `node tools/capture_site.mjs <작업 폴더>/site 이름=주소` 또는 화면 녹화 |
| 목소리 | 직접 녹음 | 내 것 | 휴대폰 음성 메모로 충분해요. 조용한 방에서, 문장 사이를 0.5초쯤 쉬면 장면에 자동으로 맞춰져요 |

## 지킬 것

- 라이선스는 **받는 시점**에 다시 확인해요. 바뀌었으면 쓰지 않아요.
- 사이트의 `robots.txt`가 막은 주소는 자동으로 조회하지 않아요. 검색 결과와 영상 페이지 열람만 해요.
- 앞선 릴스에서 쓴 음악은 `content/reels/*/sources.md`를 보고 겹치지 않게 골라요.
- 숫자(가격, 환율 등)가 들어가면 기준일을 화면에 같이 넣어요(`reel.json`의 `note`).
