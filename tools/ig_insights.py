#!/usr/bin/env python3
"""인스타그램 게시물 성과 가져오기 (Instagram Graph API, 표준 라이브러리만). 읽기만 하고 아무것도 바꾸지 않는다.

    # 최근 게시물 10개의 성과를 표로
    python3 tools/ig_insights.py --recent 10
    # 특정 게시물: ig-state.json(게시 도구가 남긴 파일) 또는 게시물 주소
    python3 tools/ig_insights.py --state content/reels/<폴더>/ig-state.json
    python3 tools/ig_insights.py --url https://www.instagram.com/reel/XXXX/
    # 숫자를 파일로도 남기기 (같은 폴더에 성과를 쌓을 때)
    python3 tools/ig_insights.py --state .../ig-state.json --save .../insights.json

필요한 .env: IG_USER_ID, IG_ACCESS_TOKEN, (선택) IG_APP_SECRET  (게시 도구와 같은 키)
토큰에 instagram_manage_insights 권한이 있어야 해요. 없으면 그 칸은 비워 두고 알려 줘요.
"""
import argparse, hashlib, hmac, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://graph.facebook.com/v21.0"
# 릴스와 일반 게시물에서 볼 숫자. API 판이 바뀌어 없어진 이름은 건너뛴다.
METRICS = {
    "REELS": ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions", "ig_reels_avg_watch_time"],
    "FEED": ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions"],
}
LABEL = {"views": "조회", "reach": "도달", "likes": "좋아요", "comments": "댓글", "shares": "공유", "saved": "저장",
         "total_interactions": "반응 합계", "ig_reels_avg_watch_time": "평균 시청(초)"}


def env():
    p = os.path.join(ROOT, ".env")
    if not os.path.exists(p): sys.exit(".env 파일이 없어요. .env.example 을 복사해 IG_USER_ID, IG_ACCESS_TOKEN 을 채워 주세요.")
    e = {}
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); e[k.strip()] = v.strip()
    for k in ("IG_USER_ID", "IG_ACCESS_TOKEN"):
        if not e.get(k): sys.exit(f".env 값이 비어 있어요: {k}")
    return e


E = env()
TOK, UID = E["IG_ACCESS_TOKEN"], E["IG_USER_ID"]
PROOF = hmac.new(E["IG_APP_SECRET"].encode(), TOK.encode(), hashlib.sha256).hexdigest() if E.get("IG_APP_SECRET") else None


def get(path, params, soft=False):
    params = dict(params)
    if PROOF: params["appsecret_proof"] = PROOF
    req = urllib.request.Request(f"{BASE}/{path}?" + urllib.parse.urlencode(params), headers={"Authorization": "Bearer " + TOK})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:
        msg = json.loads(e.read() or b"{}").get("error", {}).get("message", "?")
        if soft: return {"_error": msg}
        sys.exit(f"API 오류 {e.code}: {msg}")


def insights(media):
    kind = "REELS" if media.get("media_product_type") == "REELS" else "FEED"
    names = METRICS[kind]
    r = get(f"{media['id']}/insights", {"metric": ",".join(names)}, soft=True)
    got, skipped = {}, []
    if "_error" in r:   # 한꺼번에 안 되면 하나씩 물어서 되는 것만 모은다
        for n in names:
            one = get(f"{media['id']}/insights", {"metric": n}, soft=True)
            if "_error" in one: skipped.append(n); continue
            for d in one.get("data", []): got[d["name"]] = d["values"][0]["value"] if d.get("values") else d.get("total_value", {}).get("value")
        if not got: print(f"주의: 성과를 못 가져왔어요 ({r['_error']}). 토큰 권한(instagram_manage_insights)을 확인해 주세요.", file=sys.stderr)
    else:
        for d in r.get("data", []): got[d["name"]] = d["values"][0]["value"] if d.get("values") else d.get("total_value", {}).get("value")
    if "ig_reels_avg_watch_time" in got and got["ig_reels_avg_watch_time"] is not None:
        got["ig_reels_avg_watch_time"] = round(got["ig_reels_avg_watch_time"] / 1000, 1)   # 밀리초 -> 초
    return got, skipped


def find_by_url(url):
    code = url.rstrip("/").split("/")[-1]
    after = None
    for _ in range(10):   # 최근 게시물 250개 안에서 찾는다
        p = {"fields": "id,permalink", "limit": "25"}
        if after: p["after"] = after
        r = get(f"{UID}/media", p)
        for m in r.get("data", []):
            if code in (m.get("permalink") or ""): return m["id"]
        after = r.get("paging", {}).get("cursors", {}).get("after")
        if not after or not r.get("paging", {}).get("next"): break
    sys.exit(f"내 계정 최근 게시물에서 이 주소를 찾지 못했어요: {url}")


FIELDS = "id,caption,media_type,media_product_type,permalink,timestamp"


def main():
    ap = argparse.ArgumentParser(description="인스타 게시물 성과 가져오기 (읽기만)")
    ap.add_argument("--recent", type=int); ap.add_argument("--state"); ap.add_argument("--url"); ap.add_argument("--media-id")
    ap.add_argument("--save")
    a = ap.parse_args()
    if a.recent:
        items = get(f"{UID}/media", {"fields": FIELDS, "limit": str(min(a.recent, 50))}).get("data", [])
    else:
        mid = a.media_id
        if a.state:
            st = json.load(open(a.state, encoding="utf-8"))
            mid = st.get("media_id") or sys.exit("ig-state.json 에 media_id 가 없어요. 아직 게시 전이거나 다른 방법으로 올렸다면 --url 을 써 주세요.")
        if a.url: mid = find_by_url(a.url)
        if not mid: sys.exit("--recent, --state, --url, --media-id 중 하나를 주세요.")
        items = [get(mid, {"fields": FIELDS})]
    now = time.strftime("%Y-%m-%d %H:%M")
    rows, skipped_all = [], set()
    cols = [c for c in METRICS["REELS"]]
    print(f"인스타 성과 (가져온 때: {now}, 출처: Instagram Graph API)\n")
    print("| 올린 날 | 첫 줄 | 주소 | " + " | ".join(LABEL[c] for c in cols) + " |")
    print("|" + "---|" * (3 + len(cols)))
    for m in items:
        got, skipped = insights(m); skipped_all.update(skipped)
        first = (m.get("caption") or "").split("\n")[0][:24].replace("|", "/")
        print(f"| {(m.get('timestamp') or '')[:10]} | {first} | {m.get('permalink', '')} | " + " | ".join("" if got.get(c) is None else str(got[c]) for c in cols) + " |")
        rows.append({"media_id": m["id"], "permalink": m.get("permalink"), "posted": m.get("timestamp"), "caption_first_line": first, "fetched_at": now, "metrics": got})
    if skipped_all: print(f"\n가져오지 못한 칸: {', '.join(LABEL.get(s, s) for s in sorted(skipped_all))} (API 판이나 권한 차이)")
    if a.save:
        old = json.load(open(a.save, encoding="utf-8")) if os.path.exists(a.save) else []
        json.dump(old + rows, open(a.save, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"\n저장: {a.save}")


if __name__ == "__main__":
    main()
