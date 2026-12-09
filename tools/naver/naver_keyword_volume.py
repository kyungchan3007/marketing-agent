#!/usr/bin/env python3
"""네이버 검색광고 API 키워드 도구로 월간 검색량을 조회한다 (표준 라이브러리만 사용).

입력: 검색어 목록 파일. 기본은 research/keywords/keywords.txt
      - .txt: 한 줄에 검색어 하나 (# 으로 시작하는 줄은 무시)
      - .csv: keyword 열(있으면 cluster 열도)
출력: research/keywords/volume-naver-<날짜>.csv

사용법:
    python3 tools/naver/naver_keyword_volume.py [검색어 파일] [--limit 10]
필요한 .env: NAVER_SEARCHAD_CUSTOMER_ID, NAVER_SEARCHAD_ACCESS_LICENSE, NAVER_SEARCHAD_SECRET_KEY

API 문서: https://naver.github.io/searchad-apidoc/  (GET /keywordstool, 호출당 hintKeywords 최대 5개, 공백 불가)
"""
import base64, csv, datetime, hashlib, hmac, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_SRC = os.path.join(ROOT, "research/keywords/keywords.txt")
BASE = "https://api.searchad.naver.com"
URI = "/keywordstool"


def load_env():
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        sys.exit(".env 파일이 없습니다. .env.example 을 복사해 값을 채워 주세요.")
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())
    need = ["NAVER_SEARCHAD_CUSTOMER_ID", "NAVER_SEARCHAD_ACCESS_LICENSE", "NAVER_SEARCHAD_SECRET_KEY"]
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        sys.exit("값이 비어 있습니다: " + ", ".join(missing))


def call(hints):
    ts = str(int(time.time() * 1000))
    sig = base64.b64encode(hmac.new(os.environ["NAVER_SEARCHAD_SECRET_KEY"].encode(),
                                    f"{ts}.GET.{URI}".encode(), hashlib.sha256).digest()).decode()
    q = urllib.parse.urlencode({"hintKeywords": ",".join(hints), "showDetail": "1"})
    req = urllib.request.Request(f"{BASE}{URI}?{q}", headers={
        "X-Timestamp": ts, "X-API-KEY": os.environ["NAVER_SEARCHAD_ACCESS_LICENSE"],
        "X-Customer": os.environ["NAVER_SEARCHAD_CUSTOMER_ID"], "X-Signature": sig})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode())["keywordList"]


def num(v):
    # "< 10" 처럼 오는 값은 5로 근사하지 않고 그대로 표시용 문자열 + 정렬용 숫자(0)로 둔다
    return v if isinstance(v, (int, float)) else 0


def main():
    load_env()
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--limit"]
    src = args[0] if args else DEFAULT_SRC
    if not os.path.exists(src):
        sys.exit(f"검색어 파일이 없습니다: {src}")
    terms = {}
    if src.endswith(".csv"):
        for r in csv.DictReader(open(src, encoding="utf-8")):
            t = (r.get("keyword") or "").strip()
            if t: terms.setdefault(t.replace(" ", ""), (t, r.get("cluster", "")))
    else:
        for line in open(src, encoding="utf-8"):
            t = line.strip()
            if t and not t.startswith("#"): terms.setdefault(t.replace(" ", ""), (t, ""))
    keys = list(terms)[:limit] if limit else list(terms)
    found = {}
    for i in range(0, len(keys), 5):
        batch = keys[i:i + 5]
        for attempt in range(3):
            try:
                for item in call(batch):
                    found[item["relKeyword"]] = item
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="ignore")[:200]
                if e.code == 429 or attempt < 2:
                    time.sleep(2 * (attempt + 1)); continue
                print(f"실패 {batch}: {e.code} {body}", file=sys.stderr)
        time.sleep(0.3)
        print(f"\r{min(i + 5, len(keys))}/{len(keys)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    today = datetime.date.today().isoformat()
    out = os.path.join(ROOT, f"research/keywords/volume-naver-{today}.csv")
    with open(out, "w", newline="", encoding="utf-8") as w:
        wr = csv.writer(w)
        wr.writerow(["keyword", "keyword_nospace", "cluster", "is_input", "monthly_pc", "monthly_mobile",
                     "monthly_total_sortable", "avg_click_pc", "avg_click_mobile", "comp_idx", "collected_at"])
        for k, it in sorted(found.items(), key=lambda x: -(num(x[1]["monthlyPcQcCnt"]) + num(x[1]["monthlyMobileQcCnt"]))):
            orig, cluster = terms.get(k, (k, ""))
            wr.writerow([orig, k, cluster, k in terms, it["monthlyPcQcCnt"], it["monthlyMobileQcCnt"],
                         num(it["monthlyPcQcCnt"]) + num(it["monthlyMobileQcCnt"]),
                         it.get("monthlyAvePcClkCnt"), it.get("monthlyAveMobileClkCnt"), it.get("compIdx"), today])
    print(f"저장: {out} (입력 {len(keys)}개, 결과 {len(found)}개 — 연관 키워드 포함)")


if __name__ == "__main__":
    main()
