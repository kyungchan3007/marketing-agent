#!/usr/bin/env python3
"""릴스(세로 1080x1920) 영상을 장면 구성표(reel.json)로 만든다. Pillow와 ffmpeg가 필요하다.

    python3 tools/make_reel.py <작업 폴더>             # <작업 폴더>/reel.mp4
    python3 tools/make_reel.py <작업 폴더> --preview   # 장면별 한 장씩 모은 contact-sheet.png만

색·글꼴·주소는 context/brand.json 에서 읽는다. 배경음(music), 목소리(voice), 효과음(sfx)은 넣고 싶을 때만. 장면 구성표 형식은 tools/README.md 를 본다.
목소리(voice)를 넣으면 말소리 구간을 찾아 장면마다 하나씩 맞추고, 장면 길이를 말 길이에 맞춘다.
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CX = W // 2
SWIPE = 0.4          # 장면을 옆으로 넘기는 시간(초)
SAFE_TOP, SAFE_BOTTOM = 200, H - 400   # 인스타 화면 가림 영역을 피한 범위


# ---------- 설정 ----------
def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load_brand():
    p = os.path.join(ROOT, "context", "brand.json")
    b = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    c = {"primary": "#2F5BFF", "primary_deep": "#1A2EAA", "accent": "#C6FF3D", "text": "#FFFFFF", "ink": "#0C1028"}
    c.update(b.get("colors", {}))
    return {"domain": b.get("domain", ""), "colors": {k: hex_rgb(v) for k, v in c.items()}, "fonts": b.get("fonts", {})}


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
PRIMARY, DEEP, ACCENT, TEXT, INK = C["primary"], C["primary_deep"], C["accent"], C["text"], C["ink"]
FONT_FILES = {k: find_font(k, BRAND["fonts"].get(k)) for k in ("heavy", "bold")}
_fonts = {}


def font(kind, size):
    if (kind, size) not in _fonts: _fonts[(kind, size)] = ImageFont.truetype(FONT_FILES[kind], size)
    return _fonts[(kind, size)]


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


# ---------- 글자 ----------
def parts(s):
    """'만 원이면 *257바트*' -> [('만 원이면 ', False), ('257바트', True)]"""
    return [(t, i % 2 == 1) for i, t in enumerate(re.split(r"\*", s)) if t]


def line(d, y, s, size, kind="heavy", color=TEXT, accent=ACCENT, outline=False, maxw=940):
    ps = parts(s)
    while size > 24:
        f = font(kind, size)
        total = sum(d.textlength(t, font=f) for t, _ in ps)
        if total <= maxw: break
        size -= 4
    x = CX - total / 2
    for t, hi in ps:
        kw = {"stroke_width": max(4, size // 12), "stroke_fill": (0, 0, 0)} if outline else {}
        d.text((x, y), t, font=f, fill=accent if hi else color, anchor="lm", **kw)
        x += d.textlength(t, font=f)


def gradient():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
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
        self.clip_frames, self.shots = {}, {}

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
            if s.get("type") != "clip": continue
            d = os.path.join(self.tmp, f"clip{i}"); os.makedirs(d, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(s.get("start", 0)),
                            "-t", str(self.dur[i] + 0.1), "-i", self.path(s["video"]),
                            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=-0.05:saturation=1.1",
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

    def title(self, s, t):
        im = BG.copy(); d = ImageDraw.Draw(im)
        lines = s.get("lines", [])
        y = 380
        for k, ln in enumerate(lines):
            line(d, y, ln, 120 if k == 0 else 84); y += 130 if k == 0 else 110
        for r, (label, value) in enumerate(s.get("rows", [])):
            a = ease((t - 0.1 - 0.15 * r) / 0.25)
            if a <= 0: continue
            ry = max(y + 40, 620) + 210 * r + int((1 - a) * 50)
            if ry + 180 > SAFE_BOTTOM - 80: break
            row = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            rd.rounded_rectangle([90, 5, 990, 185], 40, fill=TEXT)
            rd.text((140, 95), label, font=font("bold", 54), fill=INK, anchor="lm")
            rd.text((940, 95), value, font=font("heavy", 92), fill=PRIMARY, anchor="rm")
            row.putalpha(Image.eval(row.getchannel("A"), lambda v: int(v * a)))
            im.alpha_composite(row, (0, ry))
        footnote(d, s.get("note", self.note))
        return im

    def clip(self, i, s, t):
        im = self.clip_bg(i, t); d = ImageDraw.Draw(im)
        a = ease((t - 0.1) / 0.2)
        if a > 0:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            for k, ln in enumerate(s.get("lines", [])):
                line(ld, 860 + k * 130, ln, 104, outline=True)
            card = s.get("card")
            if card:
                y = 1150
                ld.rounded_rectangle([78, y + 10, W - 62, y + 240], 34, fill=(0, 0, 0, 90))
                ld.rounded_rectangle([70, y, W - 70, y + 230], 34, fill=TEXT + (255,))
                ld.text((120, y + 82), card.get("title", ""), font=font("heavy", 54), fill=INK, anchor="lm")
                ld.text((120, y + 152), card.get("sub", ""), font=font("bold", 38), fill=(80, 88, 110), anchor="lm")
                if BRAND["domain"]:
                    ld.text((W - 110, y + 200), BRAND["domain"], font=font("bold", 30), fill=PRIMARY, anchor="rs")
            layer.putalpha(Image.eval(layer.getchannel("A"), lambda v: int(v * a)))
            im.alpha_composite(layer)
        return im

    def phone(self, s, t):
        im = BG.copy(); d = ImageDraw.Draw(im)
        for k, ln in enumerate(s.get("lines", [])[:3]):
            line(d, 300 + k * 110, ln, 96 if k == 0 else 64, "heavy" if k == 0 else "bold")
        PW, BEZ, top = 700, 22, 640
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
        for ln in s.get("lines", []):
            line(d, y, ln, 110); y += 140
        dom = s.get("domain", BRAND["domain"])
        if dom:
            d.rounded_rectangle([140, y + 60, W - 140, y + 250], 40, fill=TEXT)
            line(d, y + 155, dom, 88, color=PRIMARY, maxw=760)
            y += 250
        if s.get("tagline"):
            f = font("bold", 40); tw = d.textlength(s["tagline"], font=f)
            d.rounded_rectangle([CX - tw / 2 - 40, y + 60, CX + tw / 2 + 40, y + 150], 45, fill=ACCENT)
            d.text((CX, y + 105), s["tagline"], font=f, fill=INK, anchor="mm")
        footnote(d, s.get("note", self.note))
        return im

    def dur_of(self, s):
        return self.dur[self.scenes.index(s)]

    def scene(self, i, t):
        s = self.scenes[i]; kind = s.get("type", "title")
        if kind == "clip": return self.clip(i, s, t)
        if kind == "phone": return self.phone(s, t)
        if kind == "end": return self.end(s, t)
        return self.title(s, t)

    def frame(self, sec):
        st = self.starts()
        i = max(k for k in range(len(st)) if st[k] <= sec + 1e-9); t = sec - st[i]
        if i > 0 and t < SWIPE:
            dx = int(ease(t / SWIPE) * W)
            im = Image.new("RGBA", (W, H))
            im.alpha_composite(self.scene(i - 1, self.dur[i - 1] - 0.001), (-dx, 0))
            if dx > 0: im.alpha_composite(self.scene(i, t), (W - dx, 0))
            return im
        return self.scene(i, t)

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

    # ---------- 만들기 ----------
    def preview(self):
        self.prepare_clips()
        n = len(self.scenes); sheet = Image.new("RGB", (360 * n, 640))
        st = self.starts()
        for i in range(n):
            sheet.paste(self.frame(st[i] + self.dur[i] * 0.85).convert("RGB").resize((360, 640)), (360 * i, 0))
        out = os.path.join(self.work, "contact-sheet.png"); sheet.save(out); print("저장:", out)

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


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg 가 필요해요. macOS: brew install ffmpeg / Ubuntu: sudo apt install -y ffmpeg")
    r = Reel(os.path.abspath(sys.argv[1]))
    try:
        r.preview() if "--preview" in sys.argv else r.render()
    finally:
        shutil.rmtree(r.tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
