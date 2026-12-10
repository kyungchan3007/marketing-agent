# 블로그 절차

작업 폴더: `content/blog/<날짜-주제>/`

1. `brief.md`: 주제, 독자, 검색어, 이 글로 알려 줄 것
2. `facts.md`: 글에 쓸 사실. 모든 주장에 1차 출처와 기준일
3. `draft.md`: 원고
4. `qa.md`: 검수. 규칙(`context/rules.md`) 위반, 출처 없는 수치, 과장 표현 확인
5. 플랫폼에 붙여 넣을 HTML: `python3 tools/md_to_blog_html.py content/blog/<날짜-주제>/draft.md` → `tistory.html`, `naver.html`

릴스·쇼츠에서 이어 만들 때(`playbooks/reels.md` 9번)는 원본의 `brief.md`, `storyboard.md`, `sources.md`를 바탕으로 해요. 영상에서 짧게 말한 내용을 글에서는 이유와 방법까지 풀어 쓰고, 영상의 `cover.png`를 대표 그림으로 써요. 글 끝에 영상 링크를 넣을 자리를 남겨 둬요.

발행은 사용자가 직접 하고, 발행 뒤 `content/published-log.md`에 기록해요.
