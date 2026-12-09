#!/usr/bin/env python3
"""원고(draft.md)를 블로그 붙여넣기용 HTML로 바꾼다 (표준 라이브러리만, 원고에서 쓰는 마크다운 일부만 지원).

    python3 tools/md_to_blog_html.py <draft.md>
출력(같은 폴더):
    tistory.html — 티스토리 편집기 'HTML 모드'에 본문만 붙여넣기 (제목은 제목 칸에)
    naver.html   — 브라우저로 열어 본문 전체 선택·복사 → 네이버 스마트에디터에 붙여넣기
HTML 주석(<!-- -->)의 작성자 메모는 출력에서 빠진다.
"""
import html, os, re, sys

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return t

def convert(md, style):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.strip().split("\n")
    title = lines[0][2:].strip() if lines[0].startswith("# ") else ""
    body = lines[1:] if title else lines
    S = style
    out, i = [], 0
    while i < len(body):
        l = body[i].rstrip()
        if not l.strip():
            i += 1; continue
        if l.startswith("### "):
            out.append(f'<h3{S.get("h3","")}>{inline(l[4:])}</h3>')
        elif l.startswith("## "):
            out.append(f'<h2{S.get("h2","")}>{inline(l[3:])}</h2>')
        elif l.strip() == "---":
            out.append(f'<hr{S.get("hr","")}>')
        elif l.startswith("> "):
            out.append(f'<blockquote{S.get("bq","")}><p>{inline(l[2:])}</p></blockquote>')
        elif l.startswith("|"):
            rows = []
            while i < len(body) and body[i].startswith("|"):
                cells = [c.strip() for c in body[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            t = [f'<table{S.get("table","")}><thead><tr>' + "".join(f'<th{S.get("th","")}>{inline(c)}</th>' for c in rows[0]) + "</tr></thead><tbody>"]
            for r in rows[1:]:
                t.append("<tr>" + "".join(f'<td{S.get("td","")}>{inline(c)}</td>' for c in r) + "</tr>")
            out.append("".join(t) + "</tbody></table>")
            continue
        elif re.match(r"^(- |\d+\. )", l):
            tag = "ol" if re.match(r"^\d+\. ", l) else "ul"
            items = []
            while i < len(body) and re.match(r"^(- |\d+\. )", body[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", body[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f'<li{S.get("li","")}>{inline(x)}</li>' for x in items) + f"</{tag}>")
            continue
        else:
            para = [l]
            while i + 1 < len(body) and body[i + 1].strip() and not re.match(r"^(#|>|\||- |\d+\. |---)", body[i + 1]):
                i += 1; para.append(body[i].rstrip())
            out.append(f'<p{S.get("p","")}>{inline(" ".join(para))}</p>')
        i += 1
    return title, "\n".join(out)

TISTORY = {"table": ' style="border-collapse:collapse;width:100%"', "th": ' style="border:1px solid #ddd;padding:8px;background:#f5f5f5"',
           "td": ' style="border:1px solid #ddd;padding:8px"'}
NAVER = dict(TISTORY, p=' style="line-height:1.8"', bq=' style="border-left:4px solid #ccc;margin:0;padding:4px 12px;color:#555"')

def main():
    src = sys.argv[1]
    d = os.path.dirname(os.path.abspath(src))
    md = open(src, encoding="utf-8").read()
    title, body = convert(md, TISTORY)
    open(os.path.join(d, "tistory.html"), "w", encoding="utf-8").write(
        f"<!-- 제목(제목 칸에 입력): {title} -->\n<!-- 아래 본문을 티스토리 편집기 HTML 모드에 붙여넣기 -->\n{body}\n")
    title, body = convert(md, NAVER)
    open(os.path.join(d, "naver.html"), "w", encoding="utf-8").write(
        f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{html.escape(title)}</title></head>'
        f'<body style="max-width:720px;margin:24px auto;font-family:sans-serif">'
        f'<p style="background:#fff8e1;padding:8px">제목(네이버 제목 칸에 입력): <b>{html.escape(title)}</b><br>'
        f'아래 회색 선 밑의 본문만 전체 선택(드래그) → 복사 → 스마트에디터 본문에 붙여넣기</p><hr>\n{body}\n</body></html>\n')
    print("저장:", os.path.join(d, "tistory.html"), os.path.join(d, "naver.html"))

if __name__ == "__main__":
    main()
