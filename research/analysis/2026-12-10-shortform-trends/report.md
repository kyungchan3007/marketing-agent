# 숏폼(릴스·쇼츠) 대본·디자인 트렌드 조사

- 조사일: 2026-12-10
- 목적: 우리 릴스·쇼츠 스킬의 대본과 디자인(영상 안 글자, 커버, 캐러셀, 게시글)을 요즘 방식으로 바꾸기
- 자료 수준: 인스타 공식 자료는 일부(체험 릴스, 모세리 발언)뿐이고 나머지는 마케팅 블로그예요. **"몇 배 오른다" 같은 숫자는 검증되지 않아서 이 문서에 기준으로 쓰지 않았어요.** 여러 곳이 같은 말을 한 것만 "트렌드"로 적었어요.

## 1. 한 줄 요약

1. **첫 1초가 전부:** 첫 화면에 움직임과 글자 후킹이 같이 있어야 해요. 설명은 그 뒤에 해요.
2. **소리 없이 봐도 이해되게:** 자막이 곧 대본이에요. 말하는 단어에 맞춰 글자가 뜨고, 핵심 단어 하나만 색이 바뀌는 방식이 기본이 됐어요.
3. **"보내기"를 노리는 대본:** 인스타가 직접 꼽은 신호는 시청 시간, 도달 대비 좋아요, **도달 대비 보내기(DM 공유)**예요. 친구에게 보내고 싶은 내용과 마무리가 중요해요.
4. **영상 밖 디자인도 성과에 들어가요:** 프로필 격자가 3:4로 바뀌어서 커버를 따로 만들어야 해요. 저장을 노리는 캐러셀이 다시 늘고 있어요.
5. **검색되게 쓰기:** 인스타가 검색창 역할을 해서 게시글 첫 줄과 화면 글자에 검색어를 넣어요.

## 2. 대본 트렌드

| 항목 | 요즘 방식 | 지금 우리 방식 | 차이 |
|---|---|---|---|
| 후킹 | 첫 1~3초에 결과·혜택을 먼저 보여 주고 설명은 뒤로. 후킹 문장을 여러 개 써서 비교 | 첫 장면 `title`에 큰 글자 한 장 | 후킹 후보를 만들고 고르는 단계가 없어요 |
| 구조 | 후킹 → 본론(장면 하나에 생각 하나) → 마무리 행동 유도. 몇 초마다 "계속 볼 이유"를 새로 심기 | 장면·시간·자막만 정해요 | 장면마다 "계속 볼 이유"를 적는 칸이 없어요 |
| 마무리 | 저장·보내기를 부르는 한마디("○○한 친구에게 보내 주세요") | 사이트 주소와 한 줄 소개 | 보내기를 노리는 마무리가 없어요 |
| 말투 | AI 대본을 그대로 쓰지 말고 브랜드 말투로 다시 쓰기. 운영자 목소리가 팬을 만듦 | `brand.md` 말투를 따름 | 이미 같아요 |

**후킹 문장 틀 (여러 자료에 공통)**

| 틀 | 예시 (동네 책방이라면) |
|---|---|
| 결과 먼저 | "겨울 신간, 3권만 고르면 돼요" |
| 흔한 실수 | "책 고를 때 다들 이거 놓쳐요" |
| 아무도 안 알려 주는 것 | "책방 사장님만 아는 신간 고르는 법" |
| 하지 마세요 | "베스트셀러부터 사지 마세요" |
| 숫자 약속 | "10초면 이번 주 읽을 책 정해요" |
| 비교 | "같은 만 원, 소설 vs 에세이" |

## 3. 영상 디자인 트렌드

| 항목 | 요즘 방식 | 지금 우리 도구(`make_reel.py`) | 차이 |
|---|---|---|---|
| 자막 등장 | 단어·구절 단위로 차례로 뜨기, 핵심 단어만 색 바꾸기 | 장면마다 줄 전체가 한 번에 뜨고 `*강조*`만 색 바꿈 | 단어 단위로 뜨는 효과가 없어요 |
| 자막 속도 | 너무 빠르면 싸 보여서 2026년엔 차분한 속도 | 장면당 기본 3초 | 괜찮아요 |
| 글자 모양 | 가운데에 크고 굵게, 한 줄 12자 안쪽, 밝은 배경엔 테두리나 배경 상자 | 굵은 글꼴, 가운데, 길면 자동 축소 | 배경 상자 옵션이 없어요 |
| 위치 | 위·아래 가림 영역 피해서 가운데~조금 아래 | 위 200px, 아래 400px 피함 | 이미 같아요 |
| 손그림 강조 | 형광펜 긋기, 동그라미, 화살표를 자막 위에 덧그림 | 없음 | 새로 넣을 만해요 |
| 첫 화면 움직임 | 정지 화면보다 움직이는 화면에서 스크롤이 멈춤 | 첫 장면이 단색 배경 | 첫 장면을 확대(펀치 인)하거나 영상으로 시작하는 옵션이 필요해요 |
| 장면 종류 | 비교(전/후), 순위·목록, 댓글에 답하기, 화면 녹화 | `title`, `clip`, `phone`, `end` 4가지 | 비교·목록·댓글 장면이 없어요 |

## 4. 영상 밖 디자인

| 항목 | 요즘 방식 | 지금 우리 | 차이 |
|---|---|---|---|
| 릴스 커버 | 1080×1920으로 만들되 프로필 격자는 가운데 3:4(1080×1440)만 보여요. 글자와 얼굴은 위·아래 240px 밖에 두지 않기 (480px까지 비우라는 자료도 있음) | 커버를 만들지 않아 영상 중 한 장면이 무작위로 보임 | `cover.png`를 따로 만들어야 해요 |
| 쇼츠 첫 화면 | 쇼츠 피드에선 첫 화면이 썸네일, 첫 문장이 제목 역할. 검색·채널 화면용 커버는 따로 | 첫 장면 규칙 없음 | 첫 화면 규칙이 필요해요 |
| 캐러셀 | 저장을 노리는 정보형 게시물로 다시 늘어남. 릴스 1~2개에 캐러셀 1개. 표지(탭 유도) → 핵심 → 마무리(행동 유도), 여백 넉넉히 | 없음 | 캐러셀 만들기가 없어요 |
| 게시글 | 첫 줄에 검색어와 후킹, 마지막에 저장·보내기 유도 | `caption.txt` 본문 + 해시태그 | 쓰는 틀이 없어요 |

## 5. 올리고 나서

- **체험 릴스:** 팔로워가 아닌 사람에게 먼저 보여 주고, 반응이 좋으면 팔로워에게도 공개하는 인스타 공식 기능이에요. 후킹 문장 두 개를 체험 릴스로 비교할 수 있어요. 결과가 나오는 시간은 24시간, 72시간으로 자료마다 달라요.
- **쇼츠 "본 비율 / 넘긴 비율":** 유튜브 공식 기준값은 없어요. 내 다른 쇼츠와 비교해서 봐요. 넘긴 비율이 낮은데 끝까지 안 보면 첫 화면이 내용과 다르다는 뜻이에요.
- **봐야 할 숫자:** 평균 시청 시간, 도달 대비 좋아요, 도달 대비 보내기 (모세리가 2025년 1월에 꼽은 세 가지).

## 6. 우리 스킬에 넣을 것 (제안, 아직 안 바꿈)

| 순서 | 바꿀 것 | 고칠 파일 | 크기 |
|---|---|---|---|
| 1 | 후킹 후보 3개를 만들어 고르게 하기, 장면마다 "계속 볼 이유", 보내기 유도 마무리 | `playbooks/reels.md`, `shorts.md` | 작음 |
| 2 | 게시글 틀: 첫 줄 검색어 + 후킹, 끝에 저장·보내기 유도 | `playbooks/reels.md` | 작음 |
| 3 | 릴스 커버 `cover.png` (3:4 안전 영역 표시) | `tools/make_reel.py` | 중간 |
| 4 | 자막 단어 단위 등장, 배경 상자, 첫 장면 확대 움직임 | `tools/make_reel.py` | 중간 |
| 5 | 새 장면: 비교(전/후), 목록(1·2·3), 댓글 답하기, 형광펜 강조 | `tools/make_reel.py` | 큼 |
| 6 | 캐러셀 만들기 (1080×1350, 표지 → 핵심 → 마무리) | 새 도구 + `playbooks/` | 큼 |

## 출처

대본·후킹
- [Video Hook Retention Statistics (2026)](https://blog.mean.ceo/video-hook-retention-statistics/)
- [10 Short-Form Video Hook Frameworks That Actually Work in 2026](https://highstyle.ai/insights/viral-hook-frameworks)
- [How to Script Short-Form Videos That Keep Viewers Watching Until the End](https://gpt.social/blog/how-to-script-short-form-videos-2026)
- [Short Form Video Retention Hooks 2026 (Terra Market Group)](https://www.terramarketgroup.com/blog/short-form-video-retention-hooks-2026-30-tested-opening-patterns-for-reels-tiktok-and-shorts)
- [How to Write Viral Hooks for Short-Form Video (2026)](https://kineclip.com/blog/how-to-write-viral-hooks-short-form-2026/)
- [2026 인스타그램 릴스 마케팅 성공 전략 (폴라애드)](https://www.polarad.co.kr/marketing-news/2026-instagram-reels-marketing-strategy-update)
- [2026년 퍼포먼스 마케팅, 매체에서 일어난 3가지 변화 (믹스맥스)](https://mixmax.co.kr/insights/2026-performance-marketing-channel-changes-meta-reels)

알고리즘
- [How the Instagram Algorithm Works in 2026, in Instagram's Own Words](https://keywordseverywhere.com/news/instagram-algorithm-updates/how-the-instagram-algorithm-works/)
- [Instagram Algorithm 2026: 5 Ranking Signals Mosseri Confirmed](https://www.dataslayer.ai/blog/instagram-algorithm-2025-complete-guide-for-marketers)
- [The Instagram Algorithm in 2026 (Creator Lane)](https://creatorlanehq.com/blog/instagram-algorithm-2026-what-changed)
- [Trial reels (Instagram 공식)](https://creators.instagram.com/blog/instagram-trial-reels)
- [Test Content With Non-Followers Using Trial Reels (Meta)](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfo/)

디자인
- [Typography Trends Shaping Short Form AI Video Content (FontMirror)](https://www.fontmirror.com/en/typography-trends-shaping-short-form-ai-video-content/)
- [Social Media Animation Trends 2026](https://olafmotion.com/trends-inspiration/social-media-animation-trends-2026/)
- [Kinetic Typography: Essential 2026 Video Retention Guide](https://kreateflo.com/blog/why-kinetic-typography-keeps-viewers-engaged-on-short-form-video-1)
- [인스타 릴스 트렌드 2026 (SNS프리미엄)](https://snspremium.com/blog/instagram-reels-trends)
- [인스타그램 릴스 트렌드: 2026년 Z세대 (폴라애드)](https://polarad.co.kr/marketing-news/instagram-reels-trends-2026-z-content)

커버·캐러셀·쇼츠
- [Instagram grid size guide for 2026 (Oktopost)](https://www.oktopost.com/blog/instagram-grid-size-guide/)
- [Instagram Reel Size in 2026 (Hopper HQ)](https://www.hopperhq.com/blog/instagram-reel-size/)
- [Why Instagram Crops Your 4:5 Posts on the Profile Grid](https://cropix.app/blog/why-instagram-crops-4-5-posts-profile-grid-2026)
- [Instagram Reels Cover Size and Safe Area](https://lainagency.com/resources/instagram-reels-covers-templates)
- [2026 인스타 캐러셀 트렌드 (Repasta)](https://repasta.karnellabs.com/blog/instagram-carousel-trends-2026)
- [2026 인스타그램 트렌드 총정리 (링크팜)](https://linkfarm.ai/blog/instagram-trends-2026-creators-marketers)
- [Viewed vs Swiped Away on YouTube Shorts](https://falconvid.ai/blog/youtube-shorts-viewed-vs-swiped-away)
- [YouTube Shorts Thumbnail Best Practices 2026](https://conthunt.app/blog/youtube-shorts-thumbnail-best-practices-2026)
- [YouTube Shorts Analytics: The Metrics That Matter (2026)](https://1of10.com/blog/youtube-shorts-analytics/)
