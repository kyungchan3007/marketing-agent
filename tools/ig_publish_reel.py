#!/usr/bin/env python3
"""인스타그램 릴스 게시 (Instagram Graph API, 표준 라이브러리만).

기본은 '준비만': 영상을 인스타 서버에 올리고 처리 완료(FINISHED)까지 기다린 뒤 멈춘다. 게시는 하지 않는다.
실제 게시(--publish)는 사용자가 자기 터미널에서 직접 실행하고 "게시"를 입력해야만 된다. 에이전트가 실행하면 거부된다.

    # 준비: 내 PC의 영상 파일을 바로 올리기 (영상을 인터넷에 따로 올려 둘 필요 없음)
    python3 tools/ig_publish_reel.py --video-file reel.mp4 --caption-file caption.txt --state ig-state.json
    # 준비: 이미 인터넷 주소가 있는 영상
    python3 tools/ig_publish_reel.py --video-url https://... --caption-file caption.txt --state ig-state.json
    # 키 확인: 토큰으로 연결된 인스타 계정과 IG_USER_ID 찾기
    python3 tools/ig_publish_reel.py --whoami
    # 게시: 사람이 직접 터미널에서
    python3 tools/ig_publish_reel.py --state ig-state.json --publish

필요한 .env: IG_USER_ID, IG_ACCESS_TOKEN, (선택) IG_APP_SECRET
자동 게시(권하지 않음): 사용자가 .env 에 IG_ALLOW_AGENT_PUBLISH=yes 를 직접 적었을 때만 터미널 확인 없이 --publish --confirm 게시 로 게시된다.
"""
import argparse, hashlib, hmac, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://graph.facebook.com/v21.0"


def env():
    e = {}
    if not os.path.exists(os.path.join(ROOT, ".env")):
        sys.exit(".env 파일이 없습니다. .env.example 을 복사해 IG_USER_ID, IG_ACCESS_TOKEN 을 채워 주세요.")
    for line in open(os.path.join(ROOT, ".env"), encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); e[k.strip()] = v.strip()
    for k in ("IG_ACCESS_TOKEN",) if "--whoami" in sys.argv else ("IG_USER_ID", "IG_ACCESS_TOKEN"):
        if not e.get(k): sys.exit(f".env 값이 비어 있습니다: {k}")
    return e


E = env()
TOK, UID = E["IG_ACCESS_TOKEN"], E.get("IG_USER_ID", "")
PROOF = hmac.new(E["IG_APP_SECRET"].encode(), TOK.encode(), hashlib.sha256).hexdigest() if E.get("IG_APP_SECRET") else None


def call(method, path, params=None):
    params = dict(params or {})
    if PROOF: params["appsecret_proof"] = PROOF
    data = None; url = f"{BASE}/{path}"
    if method == "GET": url += "?" + urllib.parse.urlencode(params)
    else: data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": "Bearer " + TOK})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:
        sys.exit(f"API 오류 {e.code}: {json.loads(e.read()).get('error', {}).get('message', '?')}")


def upload_file(uri, path):
    """준비 단계에서 받은 업로드 주소(rupload.facebook.com)로 영상 파일을 보낸다."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        body = f.read()
    req = urllib.request.Request(uri, data=body, method="POST", headers={
        "Authorization": "OAuth " + TOK, "offset": "0", "file_size": str(size)})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=600).read())
    except urllib.error.HTTPError as e:
        sys.exit(f"영상 올리기 실패 {e.code}: {e.read().decode(errors='ignore')[:300]}")
    if not r.get("success"): sys.exit(f"영상 올리기 실패: {r}")
    print(f"영상 올림: {size / 1e6:.1f}MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-url"); ap.add_argument("--video-file"); ap.add_argument("--caption-file")
    ap.add_argument("--confirm", default=""); ap.add_argument("--whoami", action="store_true"); ap.add_argument("--state")
    ap.add_argument("--thumb-offset", type=int, default=0); ap.add_argument("--publish", action="store_true")
    a = ap.parse_args()
    if a.whoami:
        pages = call("GET", "me/accounts", {"fields": "name,instagram_business_account{id,username}"}).get("data", [])
        found = [(p["name"], p["instagram_business_account"]) for p in pages if p.get("instagram_business_account")]
        if not found: sys.exit("이 토큰으로 연결된 인스타 프로페셔널 계정을 찾지 못했어요. 페이스북 페이지와 인스타 계정이 연결됐는지, 권한을 모두 골랐는지 확인해 주세요.")
        for name, ig in found: print(f"페이지 '{name}' → 인스타 @{ig.get('username')}  IG_USER_ID={ig['id']}")
        if UID and UID not in [ig["id"] for _, ig in found]: print("주의: .env 의 IG_USER_ID 가 위 목록에 없어요.")
        return
    if not a.state: sys.exit("--state 가 필요합니다.")
    st = json.load(open(a.state)) if os.path.exists(a.state) else {}

    if a.publish:
        # 게시는 사용자가 자기 터미널에서 직접 실행할 때만 허용한다(에이전트 실행은 터미널 입력이 없어 거부됨).
        # 예외: 사용자가 .env 에 IG_ALLOW_AGENT_PUBLISH=yes 를 직접 적었다면 --confirm 게시 로도 된다(자동 게시, 권하지 않음).
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
        auto = E.get("IG_ALLOW_AGENT_PUBLISH", "").lower() == "yes" and a.confirm == "게시"
        if not (interactive or auto):
            sys.exit("게시는 사용자가 직접 터미널에서 실행해야 합니다. 에이전트는 --publish 를 실행할 수 없습니다.")
        if st.get("published"): sys.exit(f"이미 게시됨: {st.get('permalink')}")
        print("게시할 캡션:\n" + (st.get("caption") or "(state에 캡션 기록 없음)"))
        if interactive and not auto:
            if input("인스타에 게시하려면 '게시'라고 입력하세요: ").strip() != "게시": sys.exit("취소했습니다.")
        else:
            print("자동 게시 설정(IG_ALLOW_AGENT_PUBLISH=yes)으로 게시합니다.")
        cid = st.get("container_id") or sys.exit("컨테이너가 없습니다. 먼저 준비 단계를 실행하세요.")
        s = call("GET", cid, {"fields": "status_code"})
        if s.get("status_code") != "FINISHED": sys.exit(f"컨테이너 상태가 FINISHED가 아닙니다: {s}")
        pub = call("POST", f"{UID}/media_publish", {"creation_id": cid})
        info = call("GET", pub["id"], {"fields": "permalink,timestamp"})
        st.update(published=True, media_id=pub["id"], permalink=info.get("permalink"), published_at=info.get("timestamp"))
        json.dump(st, open(a.state, "w"), ensure_ascii=False, indent=2)
        print("게시 완료:", info.get("permalink")); return

    if bool(a.video_url) == bool(a.video_file): sys.exit("--video-file 또는 --video-url 중 하나만 주세요.")
    if not a.caption_file: sys.exit("--caption-file 이 필요합니다.")
    if a.video_file and not os.path.exists(a.video_file): sys.exit(f"영상 파일이 없습니다: {a.video_file}")
    caption = open(a.caption_file, encoding="utf-8").read().strip()
    first = caption.split("\n")[0]
    recent = call("GET", f"{UID}/media", {"fields": "caption,timestamp,permalink", "limit": "20"}).get("data", [])
    dup = [m for m in recent if (m.get("caption") or "").startswith(first)]
    if dup: sys.exit(f"같은 첫 줄의 게시물이 이미 있어 중단: {dup[0].get('permalink')}")
    today = time.strftime("%Y-%m-%d", time.gmtime())
    same_day = [m for m in recent if (m.get("timestamp") or "").startswith(today)]
    print(f"오늘(UTC {today}) 이미 올라간 게시물: {len(same_day)}개", *[m.get("permalink") for m in same_day])
    if st.get("container_id"):
        s = call("GET", st["container_id"], {"fields": "status_code"})
        if s.get("status_code") == "FINISHED": print("기존 컨테이너 사용:", st["container_id"]); return
    if a.video_file:
        params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption}
        if a.thumb_offset: params["thumb_offset"] = str(a.thumb_offset)
        r = call("POST", f"{UID}/media", params)
        cid = r["id"]
        upload_file(r.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{BASE.rsplit('/', 1)[1]}/{cid}", a.video_file)
    else:
        params = {"media_type": "REELS", "video_url": a.video_url, "caption": caption, "share_to_feed": "true"}
        if a.thumb_offset: params["thumb_offset"] = str(a.thumb_offset)
        cid = call("POST", f"{UID}/media", params)["id"]
    for _ in range(60):
        s = call("GET", cid, {"fields": "status_code,status"})
        if s.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"): break
        time.sleep(5)
    st.update(container_id=cid, container_status=s.get("status_code"), video=a.video_file or a.video_url, caption=caption, created_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    json.dump(st, open(a.state, "w"), ensure_ascii=False, indent=2)
    print("준비 완료(게시 안 함):", s, "\n캡션:\n" + caption)


if __name__ == "__main__":
    main()
