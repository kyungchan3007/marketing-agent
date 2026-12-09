#!/usr/bin/env python3
"""네이버 데이터랩 검색어 트렌드 API로 주제별 월간 상대 추이(최대값=100)를 조회한다 (표준 라이브러리만 사용).

절대 검색량이 아니라 같은 요청 안에서의 상대 비율이다. 요청이 다르면 값끼리 비교할 수 없다.
입력: research/keywords/trend-groups.json (비교할 검색어 묶음)
출력: research/keywords/trend-naver-<날짜>.json

사용법: python3 tools/naver/naver_datalab_trend.py
필요한 .env: NAVER_CLIENT_ID, NAVER_CLIENT_SECRET
API 문서: https://developers.naver.com/docs/serviceapi/datalab/search/search.md (요청당 그룹 최대 5개, 그룹당 키워드 최대 20개)
"""
import datetime, json, os, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

GROUPS = os.path.join(ROOT, "research/keywords/trend-groups.json")
# trend-groups.json 형식 (같은 요청 안의 그룹끼리만 비교할 수 있어요):
# {"요청 이름": [{"groupName": "그룹", "keywords": ["검색어1", "검색어2"]}, ...], ...}
# 요청당 그룹 최대 5개, 그룹당 검색어 최대 20개


def load_env():
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        sys.exit(".env 파일이 없습니다. .env.example 을 복사해 값을 채워 주세요.")
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())
    for k in ("NAVER_CLIENT_ID", "NAVER_CLIENT_SECRET"):
        if not os.environ.get(k):
            sys.exit(f"값이 비어 있습니다: {k}")


def main():
    load_env()
    if not os.path.exists(GROUPS):
        sys.exit(f"비교할 검색어 묶음 파일이 없습니다: {GROUPS}")
    REQUESTS = json.load(open(GROUPS, encoding="utf-8"))
    end = datetime.date.today().replace(day=1) - datetime.timedelta(days=1)  # 지난달 말
    start = datetime.date(end.year - 3, 1, 1)
    results = {"collected_at": datetime.date.today().isoformat(), "start": start.isoformat(),
               "end": end.isoformat(), "note": "각 요청 안에서 최대값=100인 상대 비율. 요청 간 비교 불가.", "requests": {}}
    for name, groups in REQUESTS.items():
        body = json.dumps({"startDate": start.isoformat(), "endDate": end.isoformat(),
                           "timeUnit": "month", "keywordGroups": groups}).encode()
        req = urllib.request.Request("https://openapi.naver.com/v1/datalab/search", data=body, headers={
            "X-Naver-Client-Id": os.environ["NAVER_CLIENT_ID"],
            "X-Naver-Client-Secret": os.environ["NAVER_CLIENT_SECRET"], "Content-Type": "application/json"})
        try:
            results["requests"][name] = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
            print(f"완료: {name}")
        except urllib.error.HTTPError as e:
            print(f"실패: {name} {e.code} {e.read().decode(errors='ignore')[:200]}", file=sys.stderr)
    out = os.path.join(ROOT, f"research/keywords/trend-naver-{results['collected_at']}.json")
    json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"저장: {out}")


if __name__ == "__main__":
    main()
