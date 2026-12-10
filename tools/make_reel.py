#!/usr/bin/env python3
"""릴스(세로 1080x1920) 영상을 장면 구성표(reel.json)로 만든다. Pillow와 ffmpeg가 필요하다.

    python3 tools/make_reel.py <작업 폴더>             # <작업 폴더>/reel.mp4
    python3 tools/make_reel.py <작업 폴더> --preview   # 장면별 한 장씩 모은 contact-sheet.png만
    python3 tools/make_reel.py --sample [파일.png]      # 지금 색으로 장면 견본 한 장 (색 정할 때)

색·글꼴·주소는 context/brand.json 에서 읽는다. 색은 primary 하나만 있어도 나머지를 맞춰 채운다(정한 색은 그대로). 배경음(music), 목소리(voice), 효과음(sfx)은 넣고 싶을 때만. 장면 구성표 형식은 tools/README.md 를 본다.
목소리(voice)를 넣으면 말소리 구간을 찾아 장면마다 하나씩 맞추고, 장면 길이를 말 길이에 맞춘다.
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CX = W // 2
SWIPE = 0.4          # 장면을 옆으로 넘기는 시간(초)
SAFE_TOP, SAFE_BOTTOM = 200, H - 400   # 인스타 화면 가림 영역을 피한 범위
HEADER_H = 250                          # 위 고정 제목 띠 높이(SAFE_TOP 부터)


# ---------- 설정 ----------
def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------- 색 ----------
import colorsys


def rgb_hex(c): return "#%02X%02X%02X" % c


def lum(c):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in c); return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)


def hls(c): return colorsys.rgb_to_hls(*(x / 255 for x in c))


def from_hls(h, l, s): return tuple(round(x * 255) for x in colorsys.hls_to_rgb(h % 1, max(0, min(1, l)), max(0, min(1, s))))


def fit_contrast(c, bg, need):
    """c 의 색상은 두고 밝기만 바꿔 bg 와의 대비를 need 이상으로 맞춘다."""
    if contrast(c, bg) >= need: return c
    h, l, s = hls(c)
    up = lum(bg) < 0.4
    for i in range(1, 21):
        cand = from_hls(h, l + (i * 0.04 if up else -i * 0.04), s)
        if contrast(cand, bg) >= need: return cand
    return (255, 255, 255) if up else (12, 16, 40)


def pick_accent(h, bg, text):
    """배경과 대비가 크고, 보통 글자색과도 확실히 다른 강조색을 고른다."""
    best, score = None, -1
    for dh in (0.5, 0.42, 0.58, 0.15, 0.85):
        for l in (0.2, 0.3, 0.4, 0.55, 0.65, 0.72, 0.8):
            c = from_hls(h + dh, l, 0.9)
            if contrast(c, text) < 1.7: continue           # 보통 글자와 구별이 안 되면 제외
            sc = min(contrast(c, bg), 6) + min(contrast(c, text), 3) * 0.3
            if sc > score: best, score = c, sc
    return best or text


def palette(given):
    """사용자가 정한 색(최소 primary)으로 나머지를 채운다. 정한 색은 그대로 둔다."""
    g = {k: hex_rgb(v) for k, v in given.items() if v}
    if "primary" not in g:
        sys.exit("릴스 색이 아직 정해지지 않았어요. AI에게 \"릴스 색 정해줘\"라고 말하면 분위기를 물어보고 정해 줘요.\n"
                 "(context/brand.json 의 colors.primary 가 비어 있어요)")
    P = g["primary"]; h, l, s = hls(P)
    out = {"primary": P}
    out["primary_deep"] = g.get("primary_deep") or from_hls(h, max(l - (0.18 if l < 0.6 else 0.1), l * 0.6), s)   # 같은 계열로 조금 진하게
    if "text" in g:
        out["text"] = g["text"]
    else:   # 흰 글자와 어두운 글자 중 배경(위·아래 모두)에서 더 잘 보이는 쪽
        dark = from_hls(h, 0.12, min(s, 0.5)); white = (255, 255, 255)
        ws = min(contrast(white, P), contrast(white, out["primary_deep"]))
        ds = min(contrast(dark, P), contrast(dark, out["primary_deep"]))
        out["text"] = white if ws >= ds else dark
    out["accent"] = g.get("accent") or pick_accent(h, P, out["text"])
    out["surface"] = g.get("surface") or (255, 255, 255)
    out["ink"] = g.get("ink") or from_hls(h, 0.1, min(s, 0.45))
    warn = []
    for a, b, need, what in (("text", "primary", 3, "배경 위 글자"), ("text", "primary_deep", 3, "배경 아래쪽 글자"),
                             ("accent", "primary", 3, "강조 글자"), ("ink", "surface", 4.5, "카드 글자")):
        r = contrast(out[a], out[b])
        if r < need: warn.append(f"{what} 대비 {r:.1f} (권장 {need} 이상)")
    return out, warn


def load_brand():
    p = os.path.join(ROOT, "context", "brand.json")
    b = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    colors, warn = palette(b.get("colors", {}))
    for w in warn: print("주의: 글자가 잘 안 보일 수 있어요 -", w)
    return {"domain": b.get("domain", ""), "colors": colors, "fonts": b.get("fonts", {}),
            "background": b.get("background", "gradient")}


FONT_CANDIDATES = {
    "heavy": ["~/Library/Fonts/Pretendard-Black.otf", "/Library/Fonts/Pretendard-Black.otf",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Black.ttc",
              "/System/Library/Fonts/AppleSDGothicNeo.ttc"],
    "bold": ["~/Library/Fonts/Pretendard-Bold.otf", "/Library/Fonts/Pretendard-Bold.otf",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
             "/System/Library/Fonts/AppleSDGothicNeo.ttc"],
}


def find_font(kind, given):
    for p in ([given] if given else []) + FONT_CANDIDATES[kind]:
        p = os.path.expanduser(p)
        if os.path.exists(p): return p
    sys.exit(f"한글 글꼴을 찾지 못했어요. context/brand.json 의 fonts.{kind} 에 글꼴 파일 경로를 적어 주세요.")


BRAND = load_brand()
C = BRAND["colors"]
PRIMARY, DEEP, ACCENT, TEXT, INK, SURFACE = C["primary"], C["primary_deep"], C["accent"], C["text"], C["ink"], C["surface"]
ACCENT_ON_VIDEO = fit_contrast(ACCENT, (20, 20, 20), 6)   # 영상 위 강조 글자는 어두운 화면에서도 보이게
ON_SURFACE = PRIMARY if contrast(PRIMARY, SURFACE) >= 3 else INK      # 카드 위 숫자·주소 색
SUB = tuple(round(INK[i] * 0.55 + SURFACE[i] * 0.45) for i in range(3))   # 카드 작은 글자
FONT_FILES = {k: find_font(k, BRAND["fonts"].get(k)) for k in ("heavy", "bold")}
_fonts = {}


def font(kind, size):
    if (kind, size) not in _fonts: _fonts[(kind, size)] = ImageFont.truetype(FONT_FILES[kind], size)
    return _fonts[(kind, size)]


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


# ---------- 글자 ----------
def parts(s):
    """'지금 *30% 할인*' -> [('지금 ', False), ('30% 할인', True)]"""
    return [(t, i % 2 == 1) for i, t in enumerate(re.split(r"\*", s)) if t]


def tokens(s):
    """'지금 *30% 할인*' -> [('지금 ', False), ('30% ', True), ('할인', True)] (단어 단위)"""
    return [(w, hi) for t, hi in parts(s) for w in re.findall(r"\s*\S+\s*", t)]


def ntok(s): return len(tokens(s))


def line(d, y, s, size, kind="heavy", color=TEXT, accent=ACCENT, outline=False, maxw=940, shown=None, box=False):
    """한 줄을 가운데 맞춰 쓴다. shown: 보일 단어 수(소수 부분은 다음 단어가 톡 튀어나오는 정도). None 이면 다 보인다.
    box: 글자 뒤에 반투명 검은 상자(영상 위 자막용, 투명 레이어에 그릴 때만)."""
    ts = tokens(s)
    while size > 24:
        f = font(kind, size)
        total = sum(d.textlength(t, font=f) for t, _ in ts)
        if total <= maxw: break
        size -= 4
    if shown is None: shown = len(ts)
    if shown <= 0: return
    x = CX - total / 2
    if box:   # 상자는 나타난 단어까지만 펼쳐진다
        pad = size * 0.28
        m = min(len(ts), math.ceil(shown))
        upto = sum(d.textlength(t, font=f) for t, _ in ts[:m - 1]) + d.textlength(ts[m - 1][0].rstrip(), font=f)
        d.rounded_rectangle([x - pad, y - size * 0.68, x + upto + pad, y + size * 0.62], int(size * 0.3), fill=(0, 0, 0, 165))
    for k, (t, hi) in enumerate(ts):
        tw = d.textlength(t, font=f)
        if k >= shown: break
        a = min(1.0, shown - k)                         # 0~1: 이 단어가 나타난 정도
        sz = size if a >= 1 else max(12, int(size * (1 + 0.1 * (1 - ease(a)))))   # 살짝 크게 떴다가 제자리로
        ff = f if sz == size else font(kind, sz)
        kw = {"stroke_width": max(4, sz // 12), "stroke_fill": (0, 0, 0)} if outline else {}
        core = t.strip()
        cx = x + d.textlength(t[:len(t) - len(t.lstrip())], font=f) + d.textlength(core, font=f) / 2
        d.text((cx, y), core, font=ff, fill=accent if hi else color, anchor="mm", **kw)
        x += tw


def gradient():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        if BRAND["background"] == "solid": k = 0
        d.line([(0, y), (W, y)], fill=tuple(int(PRIMARY[i] * (1 - k) + DEEP[i] * k) for i in range(3)))
    return im.convert("RGBA")


BG = gradient()


def footnote(d, text):
    if text: line(d, SAFE_BOTTOM - 40, text, 36, "bold")


# ---------- 장면 ----------
class Reel:
    def __init__(self, work):
        self.work = work
        spec_path = os.path.join(work, "reel.json")
        if not os.path.exists(spec_path): sys.exit(f"장면 구성표가 없어요: {spec_path}")
        self.spec = json.load(open(spec_path, encoding="utf-8"))
        self.scenes = self.spec.get("scenes") or sys.exit("reel.json 에 scenes 가 비어 있어요.")
        self.note = self.spec.get("note", "")
        self.dur = [float(s.get("seconds", 3)) for s in self.scenes]
        self.tmp = tempfile.mkdtemp(prefix="reel-")
        self.header = self.spec.get("header")          # 위 고정 제목 띠: {"lines": ["한 줄", "*강조* 한 줄"]}
        self.tag = bool(self.header) and self.header.get("style") == "tag"   # "tag": 검은 띠 대신 작은 꼬리표
        self.shift = (110 + 62 * (len(self.header.get("lines", [])[:2]) - 1) if self.tag else HEADER_H + 40) if self.header else 0   # 띠가 있으면 장면 글자를 그만큼 내린다
        self.clip_frames, self.shots, self.corners = {}, {}, {}

    def path(self, p):
        p = os.path.join(self.work, p)
        if not os.path.exists(p): sys.exit(f"파일이 없어요: {p}")
        return p

    def starts(self):
        out, acc = [], 0.0
        for d in self.dur: out.append(acc); acc += d
        return out

    # 스톡 영상 장면: 필요한 길이만큼 프레임을 미리 뽑아 둔다
    def prepare_clips(self):
        for i, s in enumerate(self.scenes):
            src = s if s.get("type") == "clip" else s.get("bg") if isinstance(s.get("bg"), dict) else None
            if not src or not src.get("video"): continue
            d = os.path.join(self.tmp, f"clip{i}"); os.makedirs(d, exist_ok=True)
            fo = s.get("focus", {})      # "focus": {"zoom": 1.6, "x": 0.4, "y": 0.4} 영상을 확대해 한 곳을 크게
            z, fx, fy = float(fo.get("zoom", 1)), float(fo.get("x", 0.5)), float(fo.get("y", 0.5))
            zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(src.get("start", 0)),
                            "-t", str(self.dur[i] + 0.1), "-i", self.path(src["video"]),
                            "-vf", f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy},fps={FPS},eq=brightness=-0.05:saturation=1.1",
                            "-q:v", "3", os.path.join(d, "f%05d.jpg")], check=True)
            self.clip_frames[i] = sorted(os.listdir(d))

    def clip_bg(self, i, t):
        fr = self.clip_frames[i]
        k = min(len(fr) - 1, int(t * FPS))
        return Image.open(os.path.join(self.tmp, f"clip{i}", fr[k])).convert("RGBA")

    def shot(self, p, sw):
        if p not in self.shots:
            im = Image.open(self.path(p)).convert("RGB")
            self.shots[p] = im.resize((sw, int(im.height * sw / im.width)), Image.LANCZOS)
        return self.shots[p]

    def backdrop(self, s, t):
        """장면 배경. "bg": {"video": ..., "start": 초} 가 있으면 어둡게 깐 영상, 없으면 브랜드 색."""
        i = self.scenes.index(s)
        if i not in self.clip_frames: return BG.copy(), {}
        im = self.clip_bg(i, t)
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * float(s["bg"].get("dim", 0.45))))))
        return im, {"color": (255, 255, 255), "accent": ACCENT_ON_VIDEO, "outline": True}

    def title(self, s, t):
        im, on = self.backdrop(s, t); d = ImageDraw.Draw(im)
        lines = s.get("lines", [])
        rv = self.reveal(s, t, lines)
        y = 380 + self.shift
        if not s.get("rows") and lines:   # 카드가 없으면 글자를 화면 가운데로
            block = 130 + 110 * (len(lines) - 1)
            y = (SAFE_TOP + self.shift + SAFE_BOTTOM) / 2 - block / 2 + 50
        for k, ln in enumerate(lines):
            line(d, y, ln, 120 if k == 0 else 84, shown=rv[k], **on); y += 130 if k == 0 else 110
        for r, (label, value) in enumerate(s.get("rows", [])):
            a = ease((t - 0.1 - 0.15 * r) / 0.25)
            if a <= 0: continue
            ry = max(y + 40, 620) + 210 * r + int((1 - a) * 50)
            if ry + 180 > SAFE_BOTTOM - 80: break
            row = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            rd.rounded_rectangle([90, 5, 990, 185], 40, fill=SURFACE)
            rd.text((140, 95), label, font=font("bold", 54), fill=INK, anchor="lm")
            rd.text((940, 95), value, font=font("heavy", 92), fill=ON_SURFACE, anchor="rm")
            row.putalpha(Image.eval(row.getchannel("A"), lambda v: int(v * a)))
            im.alpha_composite(row, (0, ry))
        footnote(d, s.get("note", self.note))
        return im

    def clip(self, i, s, t):
        im = self.clip_bg(i, t)
        if s.get("screen"): self.key_screen(im, s, t)
        d = ImageDraw.Draw(im)
        lines = s.get("lines", []); rv = self.reveal(s, t, lines); box = self.caption_box(s)
        tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
        top = s.get("text_at") == "top"   # "text_at": "top" 이면 자막을 화면 위쪽에
        y0, gap, size = (SAFE_TOP + self.shift + 90, 125, 92) if top else (860, 150, 104)
        for k, ln in enumerate(lines):     # 영상 위 자막은 흰 글자 + 검은 테두리, 또는 검은 상자
            line(td, y0 + k * gap, ln, size, color=(255, 255, 255), accent=ACCENT_ON_VIDEO, outline=not box, box=box, shown=rv[k])
        im.alpha_composite(tl)
        a = ease((t - 0.1) / 0.2)
        if a > 0:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            card = s.get("card")
            if card:
                y = 1150
                ld.rounded_rectangle([78, y + 10, W - 62, y + 240], 34, fill=(0, 0, 0, 90))
                ld.rounded_rectangle([70, y, W - 70, y + 230], 34, fill=SURFACE + (255,))
                ld.text((120, y + 82), card.get("title", ""), font=font("heavy", 54), fill=INK, anchor="lm")
                ld.text((120, y + 152), card.get("sub", ""), font=font("bold", 38), fill=SUB, anchor="lm")
                if BRAND["domain"]:
                    ld.text((W - 110, y + 200), BRAND["domain"], font=font("bold", 30), fill=ON_SURFACE, anchor="rs")
            layer.putalpha(Image.eval(layer.getchannel("A"), lambda v: int(v * a)))
            im.alpha_composite(layer)
        return im

    @staticmethod
    def green_mask(rgb):
        """초록 화면 부분(반 크기). 화면 위 작은 표시(x)는 메우고 손가락은 남긴다."""
        import numpy as np
        a = np.asarray(rgb.resize((W // 2, H // 2)), dtype=np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m = Image.fromarray(((g > 80) & (g > r * 1.3) & (g > b * 1.3)).astype(np.uint8) * 255)
        return m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(7))

    def screen_corners(self, i):
        """영상 전체에서 초록 화면의 네 모서리를 찾고, 프레임 사이를 부드럽게 이어 흔들림을 줄인다."""
        import numpy as np
        if i in self.corners: return self.corners[i]
        out = []
        for f in self.clip_frames[i]:
            m = np.asarray(self.green_mask(Image.open(os.path.join(self.tmp, f"clip{i}", f)).convert("RGB"))) > 0
            ys, xs = np.nonzero(m)
            if len(xs) < 500: out.append(out[-1] if out else None); continue
            q = [(xs + ys).argmin(), (xs - ys).argmax(), (xs + ys).argmax(), (ys - xs).argmax()]   # 왼위, 오위, 오아래, 왼아래
            out.append(np.array([[xs[k] * 2, ys[k] * 2] for k in q], dtype=float))
        good = [c for c in out if c is not None]
        out = [c if c is not None else good[0] for c in out] if good else out
        if good:
            arr = np.array(out); sm = arr.copy()
            for k in range(len(arr)):
                lo, hi = max(0, k - 3), min(len(arr), k + 4)
                sm[k] = np.median(arr[lo:hi], axis=0)       # 튀는 값은 버리고
            for k in range(1, len(sm)): sm[k] = sm[k - 1] * 0.5 + sm[k] * 0.5   # 살짝 늦게 따라가며 매끄럽게
            out = list(sm)
        self.corners[i] = out
        return out

    def key_screen(self, im, s, t):
        """초록 화면 휴대폰 영상의 화면에 사이트 화면을 휴대폰 각도대로 붙인다. "screen": {"image": ..., "scroll": 픽셀}"""
        import numpy as np
        i = self.scenes.index(s); sc = s["screen"]
        cs = self.screen_corners(i)
        quad = cs[min(len(cs) - 1, int(t * FPS))] if cs else None
        if quad is None: return
        tl, tr, br, bl = quad
        qw = (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2
        qh = (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2
        SWs = 900; SHs = int(SWs * qh / max(1, qw))          # 화면을 반듯하게 먼저 그리고
        sh = self.shot(sc["image"], SWs)
        end = min(float(sc.get("scroll", 0)) * SWs / 1080, max(0, sh.height - SHs))
        oy = int(ease((t - SWIPE) / max(0.5, self.dur_of(s) - 0.8)) * end)
        scr = Image.new("RGB", (SWs, SHs), (255, 255, 255)); scr.paste(sh.crop((0, oy, SWs, min(sh.height, oy + SHs))), (0, 0))
        # 영상 빛에 맞추기: 조금 어둡게, 영상 평균 색을 살짝 섞고, 위에서 비스듬한 반사광
        frame = np.asarray(im.convert("RGB"), dtype=np.float32)
        tint = frame.reshape(-1, 3).mean(0)
        a = np.asarray(scr, dtype=np.float32) * float(sc.get("light", 0.86)) * 0.9 + tint * 0.1
        gy = np.linspace(1.04, 0.94, SHs)[:, None, None]
        scr = Image.fromarray(np.clip(a * gy, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        # 비스듬히 붙이기: 결과의 네 점 -> 반듯한 화면의 네 점
        src = [(0, 0), (SWs, 0), (SWs, SHs), (0, SHs)]
        A, B = [], []
        for (X, Y), (u, v) in zip(quad, src):
            A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; B += [u, v]
        coef = np.linalg.solve(np.array(A), np.array(B))
        warped = scr.transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
        shape = Image.new("L", (SWs, SHs), 0); ImageDraw.Draw(shape).rounded_rectangle([0, 0, SWs - 1, SHs - 1], int(SWs * 0.1), fill=255)
        shape = shape.transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BILINEAR)
        key = self.green_mask(im.convert("RGB")).resize((W, H), Image.BILINEAR)
        # 손가락은 화면 위로: 모서리 안이면서 초록이던 곳에만 붙인다
        mask = Image.fromarray(np.minimum(np.asarray(shape), np.asarray(key))).filter(ImageFilter.GaussianBlur(1.2))
        # 테두리에 남는 초록 빛 빼기
        x0, y0 = [int(max(0, v - 40)) for v in quad.min(0)]; x1, y1 = [int(min(m, v + 40)) for v, m in zip(quad.max(0), (W, H))]
        reg = frame[y0:y1, x0:x1]
        reg[..., 1] = np.minimum(reg[..., 1], np.maximum(reg[..., 0], reg[..., 2]) * 1.05)
        im.paste(Image.fromarray(frame.astype(np.uint8)).convert("RGBA"))
        im.paste(warped.convert("RGBA"), (0, 0), mask)

    def sticker(self, im, s, t):
        """장면 가운데 톡 튀어나오는 숫자 카드. "sticker": {"lines": ["100엔", "*819원*"], "at": 0.4}"""
        st = s.get("sticker")
        if not st: return
        a = (t - float(st.get("at", 0.4))) / 0.35
        if a <= 0: return
        sc = 0.6 + 0.4 * ease(a) + (0.08 * math.sin(a * math.pi) if a < 1 else 0)
        ls = st.get("lines", [])[:2]
        card = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        hi = ON_SURFACE
        cw = 760
        cd.rounded_rectangle([CX - cw / 2 + 10, 40 + 14, CX + cw / 2 + 10, 480 + 14], 56, fill=(0, 0, 0, 90))
        cd.rounded_rectangle([CX - cw / 2, 40, CX + cw / 2, 480], 56, fill=SURFACE + (255,))
        if len(ls) == 2:
            line(cd, 150, ls[0], 64, "bold", color=SUB, accent=hi, maxw=cw - 100)
            line(cd, 330, ls[1], 170, color=INK, accent=hi, maxw=cw - 80)
        elif ls:
            line(cd, 260, ls[0], 150, color=INK, accent=hi, maxw=cw - 80)
        if sc != 1:
            cw2, ch2 = int(W * sc), int(520 * sc)
            card = card.resize((cw2, ch2), Image.BILINEAR)
        cy = int(st.get("y", H * 0.55))
        im.alpha_composite(card, (CX - card.width // 2, cy - card.height // 2))

    def phone(self, s, t):
        im, on = self.backdrop(s, t); d = ImageDraw.Draw(im)
        lines = s.get("lines", [])[:3]; rv = self.reveal(s, t, lines)
        for k, ln in enumerate(lines):
            line(d, 300 + self.shift + k * 110, ln, 96 if k == 0 else 64, "heavy" if k == 0 else "bold", shown=rv[k], **on)
        PW, BEZ, top = 700, 22, 640 + self.shift
        PH_ = H - top + 200                       # 아래는 화면 밖으로 잘림
        SW, SH = PW - 2 * BEZ, PH_ - 2 * BEZ
        sh = self.shot(s["image"], SW)
        end = min(float(s.get("scroll", 370)), max(0, sh.height - SH))
        y0 = int(ease((t - SWIPE) / max(0.5, self.dur_of(s) - 0.8)) * end)
        scr = Image.new("RGB", (SW, SH), (255, 255, 255)); scr.paste(sh.crop((0, y0, SW, min(sh.height, y0 + SH))), (0, 0))
        mask = Image.new("L", (SW, SH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, SW - 1, SH - 1], 70, fill=255)
        x0 = CX - PW // 2
        d.rounded_rectangle([x0 + 8, top + 18, x0 + PW + 8, top + PH_ + 18], 90, fill=(0, 0, 0, 70))
        d.rounded_rectangle([x0, top, x0 + PW, top + PH_], 90, fill=INK)
        im.paste(scr, (x0 + BEZ, top + BEZ), mask)
        d.rounded_rectangle([CX - 90, top + BEZ + 14, CX + 90, top + BEZ + 50], 18, fill=INK)
        return im

    def end(self, s, t):
        im = Image.new("RGBA", (W, H), PRIMARY + (255,)); d = ImageDraw.Draw(im)
        y = 560
        lines = s.get("lines", []); rv = self.reveal(s, t, lines)
        for k, ln in enumerate(lines):
            line(d, y, ln, 110, shown=rv[k]); y += 140
        dom = s.get("domain", BRAND["domain"])
        if dom:
            d.rounded_rectangle([140, y + 60, W - 140, y + 250], 40, fill=SURFACE)
            line(d, y + 155, dom, 88, color=ON_SURFACE, maxw=760)
            y += 250
        if s.get("tagline"):
            f = font("bold", 40); tw = d.textlength(s["tagline"], font=f)
            d.rounded_rectangle([CX - tw / 2 - 40, y + 60, CX + tw / 2 + 40, y + 150], 45, fill=ACCENT)
            d.text((CX, y + 105), s["tagline"], font=f, fill=INK if contrast(INK, ACCENT) >= contrast(SURFACE, ACCENT) else SURFACE, anchor="mm")
        footnote(d, s.get("note", self.note))
        return im

    def dur_of(self, s):
        return self.dur[self.scenes.index(s)]

    def reveal(self, s, t, lines):
        """장면 시간 t 에 줄마다 보일 단어 수. reel.json 의 "text_motion": "line" 이면 한 번에 다 보인다."""
        if self.spec.get("text_motion", "words") != "words": return [None] * len(lines)
        i = self.scenes.index(s)
        n = sum(ntok(l) for l in lines) or 1
        start = 0.1 if i == 0 else SWIPE * 0.6
        step = min(float(self.spec.get("word_seconds", 0.14)), max(0.05, (self.dur[i] * 0.55 - start) / n))
        p = (t - start) / step
        out, before = [], 0
        for l in lines:
            out.append(max(0.0, p - before)); before += ntok(l)
        return out

    def caption_box(self, s):
        return s.get("caption", self.spec.get("caption", "outline")) == "box"

    def scene(self, i, t):
        s = self.scenes[i]; kind = s.get("type", "title")
        if kind == "clip": im = self.clip(i, s, t)
        elif kind == "phone": im = self.phone(s, t)
        elif kind == "end": im = self.end(s, t)
        else: im = self.title(s, t)
        self.sticker(im, s, t)
        # 첫 장면이 멈춘 화면(title)이면 기본으로 확대 효과. "zoom": true/false 로 바꿀 수 있다
        if s.get("zoom", i == 0 and kind == "title"):
            z = 1 + 0.14 * (1 - ease(t / 0.6)) + 0.03 * min(1.0, t / max(1.0, self.dur[i]))   # 크게 시작해 제자리로, 이어서 아주 천천히 다가감
            zw, zh = int(W * z), int(H * z)
            im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
        return im

    def frame(self, sec):
        st = self.starts()
        i = max(k for k in range(len(st)) if st[k] <= sec + 1e-9); t = sec - st[i]
        if i > 0 and t < SWIPE:
            dx = int(ease(t / SWIPE) * W)
            im = Image.new("RGBA", (W, H))
            im.alpha_composite(self.scene(i - 1, self.dur[i - 1] - 0.001), (-dx, 0))
            if dx > 0: im.alpha_composite(self.scene(i, t), (W - dx, 0))
        else:
            im = self.scene(i, t)
        if self.header: self.draw_header(im)
        return im

    def draw_header(self, im):
        """영상 내내 위에 떠 있는 제목 띠. 중간부터 본 사람도 무슨 영상인지 알 수 있게."""
        if not hasattr(self, "_head") and self.tag:   # 작은 꼬리표: 한 줄로 합쳐 강조색 알약 모양
            hd = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(hd)
            ls = self.header.get("lines", [])[:2]; f = font("heavy", 48)
            tw = max(d.textlength(l.replace("*", ""), font=f) for l in ls)
            ink = INK if contrast(INK, ACCENT) >= contrast((255, 255, 255), ACCENT) else (255, 255, 255)
            h = 82 + 62 * (len(ls) - 1)      # 두 줄이면 꼬리표도 두 줄 높이
            d.rounded_rectangle([CX - tw / 2 - 40, SAFE_TOP + 4, CX + tw / 2 + 40, SAFE_TOP + 4 + h], 36, fill=ACCENT + (245,))
            for k, l in enumerate(ls):
                line(d, SAFE_TOP + 45 + 62 * k, l, 48, color=ink, accent=ink, maxw=960)
            self._head = hd
        if not hasattr(self, "_head"):
            hd = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(hd)
            d.rectangle([0, SAFE_TOP - 30, W, SAFE_TOP + HEADER_H], fill=(12, 12, 16, 235))
            ls = self.header.get("lines", [])[:2]
            ys = [SAFE_TOP + HEADER_H / 2] if len(ls) == 1 else [SAFE_TOP + 70, SAFE_TOP + 175]
            for k, ln in enumerate(ls):
                line(d, ys[k], ln, 88, color=(255, 255, 255), accent=fit_contrast(ACCENT, (12, 12, 16), 7), maxw=960)
            self._head = hd
        im.alpha_composite(self._head)

    # ---------- 목소리 ----------
    def speech_segments(self, voice):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", voice, "-af", "silencedetect=noise=-32dB:d=0.35", "-f", "null", "-"],
                           capture_output=True, text=True)
        h_, m_, s_ = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr).groups()
        total = int(h_) * 3600 + int(m_) * 60 + float(s_)
        starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
        segs, cur = [], 0.0
        for s0, e0 in zip(starts, ends + [total]):
            if s0 - cur > 0.15: segs.append((round(cur, 2), round(s0, 2)))
            cur = e0
        if total - cur > 0.15: segs.append((round(cur, 2), round(total, 2)))
        return segs

    def fit_voice(self):
        voice = self.spec.get("voice")
        if not voice: return None
        voice = self.path(voice)
        segs = self.spec.get("voice_segments") or self.speech_segments(voice)
        n = len(self.scenes)
        if len(segs) != n:
            sys.exit(f"목소리에서 말 구간 {len(segs)}개를 찾았는데 장면은 {n}개예요: {segs}\n"
                     "reel.json 에 \"voice_segments\": [[시작초, 끝초], ...] 를 장면 수만큼 직접 적어 주세요.")
        lead = [0.25] + [0.45] * (n - 1)
        tail = [0.35] * (n - 1) + [1.4]
        self.dur = [max(float(self.scenes[k].get("seconds", 2.6)) if k else 2.6, lead[k] + (b - a) + tail[k])
                    for k, (a, b) in enumerate(segs)]
        self.dur[-1] = max(self.dur[-1], 3.6)
        return voice, segs, lead

    # ---------- 효과음 ----------
    def sfx_events(self, total):
        """reel.json 의 sfx: [{"file": "sfx/whoosh.mp3", "at": "transitions" | "end" | 초, "volume": 0.1}, ...]"""
        out, st = [], self.starts()
        for e in self.spec.get("sfx", []):
            f = self.path(e["file"]); vol = float(e.get("volume", 0.12)); at = e.get("at", 0)
            if at == "transitions": times = [t - 0.2 for t in st[1:]]          # 장면이 넘어가기 직전
            elif at == "end": times = [st[-1] + 0.5]                           # 마지막 장면
            elif isinstance(at, list): times = [float(x) for x in at]
            else: times = [float(at)]
            out += [(f, max(0.0, t), vol) for t in times if t < total]
        return out

    # ---------- 커버 ----------
    def cover(self):
        """cover.png(1080x1920)와, 프로필 격자에서 보이는 모습 cover-grid.png(가운데 3:4)를 만든다.
        reel.json 의 "cover": {"lines": [...], "tag": "작은 꼬리표", "image": "그림", "video": "영상", "at": 초}. 없으면 첫 장면으로."""
        c = self.spec.get("cover", {}); first = self.scenes[0]
        lines = c.get("lines") or first.get("lines", [])
        photo = None
        if c.get("image"):
            photo = Image.open(self.path(c["image"])).convert("RGB")
        elif c.get("video"):
            f = os.path.join(self.tmp, "cover.jpg")
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(c.get("at", 0)), "-i", self.path(c["video"]),
                            "-frames:v", "1", f], check=True)
            photo = Image.open(f).convert("RGB")
        elif first.get("type") == "clip":
            photo = self.clip_bg(0, min(1.0, self.dur[0] / 2)).convert("RGB")
        if photo:
            k = max(W / photo.width, H / photo.height)
            photo = photo.resize((math.ceil(photo.width * k), math.ceil(photo.height * k)), Image.LANCZOS)
            im = photo.crop(((photo.width - W) // 2, (photo.height - H) // 2, (photo.width - W) // 2 + W, (photo.height - H) // 2 + H)).convert("RGBA")
            shade = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(shade)
            for y in range(H):   # 가운데가 조금 더 어둡게: 글자가 잘 보이도록
                sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(70 + 80 * math.exp(-((y - H / 2) / 520) ** 2))))
            im.alpha_composite(shade)
            color, accent, outline = (255, 255, 255), ACCENT_ON_VIDEO, True
        else:
            im = BG.copy(); color, accent, outline = TEXT, ACCENT, False
        d = ImageDraw.Draw(im)
        # 프로필 격자는 가운데 3:4(1080x1440)만 보여요: 글자는 y 520~1400 안에
        sizes = [150 if k == 0 else 120 for k in range(len(lines))]
        gap = [s_ + 34 for s_ in sizes]
        tag = c.get("tag")
        block = sum(gap) + (130 if tag else 0)
        y = H / 2 - block / 2 + (130 if tag else 0) + sizes[0] / 2 if lines else H / 2
        if tag:
            f = font("bold", 46); tw = d.textlength(tag, font=f); ty = y - sizes[0] / 2 - 90
            d.rounded_rectangle([CX - tw / 2 - 36, ty - 40, CX + tw / 2 + 36, ty + 40], 40, fill=ACCENT)
            d.text((CX, ty), tag, font=f, fill=INK if contrast(INK, ACCENT) >= contrast(SURFACE, ACCENT) else SURFACE, anchor="mm")
        for k, ln in enumerate(lines):
            line(d, y, ln, sizes[k], color=color, accent=accent, outline=outline, maxw=900)
            y += gap[k]
        out = os.path.join(self.work, "cover.png"); im.convert("RGB").save(out)
        grid = im.convert("RGB").crop((0, (H - 1440) // 2, W, (H + 1440) // 2)).resize((540, 720), Image.LANCZOS)
        grid.save(os.path.join(self.work, "cover-grid.png"))
        if not getattr(self, "quiet", False): print("저장:", out, "(프로필 격자 모습: cover-grid.png)")

    # ---------- 만들기 ----------
    def preview(self):
        self.prepare_clips()
        if not getattr(self, "quiet", False): self.cover()
        n = len(self.scenes); sheet = Image.new("RGB", (360 * n, 640))
        st = self.starts()
        for i in range(n):
            sheet.paste(self.frame(st[i] + self.dur[i] * 0.85).convert("RGB").resize((360, 640)), (360 * i, 0))
        out = os.path.join(self.work, "contact-sheet.png"); sheet.save(out)
        if not getattr(self, "quiet", False): print("저장:", out)

    def render(self):
        fitted = self.fit_voice()
        self.prepare_clips()
        total = round(sum(self.dur), 3)
        print("장면 길이(초):", [round(d, 2) for d in self.dur], "합계", total)
        ins, fl = [], []
        music = self.spec.get("music")
        if music:
            off, vol = float(self.spec.get("music_start", 0)), float(self.spec.get("music_volume", 0.55))
            ins += ["-i", self.path(music)]
            fl.append(f"[1:a]atrim={off}:{off + total},asetpts=PTS-STARTPTS,volume={vol},afade=t=in:d=0.3,afade=t=out:st={max(0, total - 1.5)}:d=1.5[m]")
        else:
            ins += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo"]
            fl.append("[1:a]anull[m]")
        if fitted: ins += ["-i", fitted[0]]          # 입력 2: 목소리
        sfx = self.sfx_events(total)
        bed = "m"
        if sfx:
            base = 3 if fitted else 2
            labels = []
            for k, (f, at, vol) in enumerate(sfx):
                ins += ["-i", f]
                fl.append(f"[{base + k}:a]volume={vol},adelay={int(at * 1000)}:all=1[e{k}]"); labels.append(f"[e{k}]")
            fl.append("[m]" + "".join(labels) + f"amix=inputs={len(labels) + 1}:normalize=0,atrim=0:{total}[mx]")
            bed = "mx"
        if fitted:
            voice, segs, lead = fitted
            lufs = float(self.spec.get("voice_lufs", -21))
            chain = ("highpass=f=100,equalizer=f=250:t=q:w=1.2:g=-4,equalizer=f=3500:t=q:w=1.0:g=3,afftdn=nf=-50,"
                     "acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=2,deesser=i=0.4")
            fl.append(f"[{bed}]loudnorm=I={lufs - 10}:TP=-4[bed]")
            st = self.starts(); pp = []
            for k, (a, b) in enumerate(segs):
                d = int((st[k] + lead[k]) * 1000)
                fl.append(f"[2:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={max(0, b - a - 0.05):.3f}:d=0.05,adelay={d}:all=1[p{k}]")
                pp.append(f"[p{k}]")
            fl.append("".join(pp) + f"amix=inputs={len(pp)}:normalize=0,{chain},loudnorm=I={lufs}:TP=-2:LRA=7,apad,atrim=0:{total},asplit=2[voice][sc]")
            fl.append("[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]")
            fl.append("[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
        else:
            fl.append(f"[{bed}]atrim=0:{total},loudnorm=I=-16:TP=-1.5[a]")
        out = os.path.join(self.work, "reel.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ins,
                              "-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[a]",
                              "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-b:v", "10M",
                              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(total), "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for n in range(int(total * FPS)):
            p.stdin.write(self.frame(n / FPS).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
        if p.returncode: sys.exit("영상 만들기에 실패했어요 (ffmpeg 오류).")
        print("저장:", out)
        self.cover()


def sample(out):
    """지금 brand.json 색으로 장면 견본 한 장을 만든다(색을 정할 때 보여 주기용)."""
    work = tempfile.mkdtemp(prefix="reel-sample-")
    try:
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                        "gradients=s=1080x1920:c0=0x7a8a99:c1=0x2b3440:d=2", "-t", "2", os.path.join(work, "clip.mp4")], check=True)
        shot = Image.new("RGB", (430, 1400), (246, 247, 250)); sd = ImageDraw.Draw(shot)
        for i in range(7): sd.rounded_rectangle([20, 30 + i * 190, 410, 190 + i * 190], 18, fill=(225, 229, 236))
        shot.save(os.path.join(work, "shot.png"))
        name = (BRAND["domain"] or "내 서비스")
        json.dump({"note": "견본 · 실제 문구는 작업마다 달라요", "scenes": [
            {"type": "title", "lines": ["겨울 할인", "지금 *최대 30%*"], "rows": [["첫 구매", "30%"], ["재구매", "15%"]]},
            {"type": "clip", "video": "clip.mp4", "lines": ["오늘만 *무료 배송*"], "card": {"title": "카드 제목", "sub": "작은 설명 글자"}},
            {"type": "phone", "image": "shot.png", "lines": ["사이트에서 바로", "확인해 보세요"]},
            {"type": "end", "lines": ["지금", "확인해 보세요"], "tagline": "한 줄 소개"}]},
            open(os.path.join(work, "reel.json"), "w", encoding="utf-8"), ensure_ascii=False)
        r = Reel(work); r.quiet = True
        try:
            r.preview()
        finally:
            shutil.rmtree(r.tmp, ignore_errors=True)
        shutil.move(os.path.join(work, "contact-sheet.png"), out)
        c = BRAND["colors"]
        print("저장:", out, "\n색:", ", ".join(f"{k} {rgb_hex(v)}" for k, v in c.items()))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg 가 필요해요. macOS: brew install ffmpeg / Ubuntu: sudo apt install -y ffmpeg")
    if sys.argv[1] == "--sample":
        return sample(os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "color-sample.png"))
    r = Reel(os.path.abspath(sys.argv[1]))
    try:
        r.preview() if "--preview" in sys.argv else r.render()
    finally:
        shutil.rmtree(r.tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
