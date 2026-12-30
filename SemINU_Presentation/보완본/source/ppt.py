"""보완본 V1.0.0 HTML을 원본으로 PPT를 만든다. build.py, ppt_video.py 다음에 실행한다. Microsoft Edge가 필요하다.
실행: uv run --no-project --with websocket-client --with fonttools --with brotli --with skia-pathops python SemINU_Presentation/보완본/source/ppt.py

출력: ../SEMINU_보완본_V1.0.0_공개본.pptx         발표용. 글자가 모두 도형이라 글꼴이 없는 PC에서도 HTML과 똑같이 보인다. 글자는 고칠 수 없다
      ../SEMINU_보완본_V1.0.0_공개본_수정용.pptx  글자를 고칠 수 있다. Microsoft GothicNeo가 없는 PC에서는 글자 모양과 줄이 달라질 수 있다
- ppt_read.js가 HTML 화면에서 글자·도형·그림의 위치와 움직임을 읽고, 이 파일이 PowerPoint의 글자 상자·도형·애니메이션으로 옮긴다.
- 매 순간 새로 그리는 그림은 ppt_video.py가 만든 영상을 넣는다. 스스로 재생되고 소리는 없다.
- 문구나 디자인은 PPT에서 고치지 말고 part1~5의 js, css를 고친 뒤 다시 만든다.
- 앞 내용이 사라지는 단계에서는 쪽을 나눈다. 누르는 횟수는 HTML과 같다.
- 질의응답 서른다섯 쪽은 숨긴 슬라이드다. 마지막 쪽의 로고나 '슬라이드 번호 + Enter'로 연다. 26~29번 질문에는 분석 순서를 따라가는 단추가 있다.
"""
import base64
import copy
import json
import re
import subprocess
import tempfile
import time
import urllib.request
from itertools import groupby
from pathlib import Path

import websocket

import pptx_file
from pptx_file import Deck, Glyphs, H as SH, Page, T, W as SW, body, group, ink_shape, picture, save, shape, slide_title, video
from ppt_video import CLIPS, HEAD

HERE = Path(__file__).resolve().parent
HTML = HERE.parent / "SEMINU_보완본_V1.0.0_공개본.html"
OUT = HTML.with_suffix(".pptx")  # 발표용
EDIT = HTML.with_name(HTML.stem + "_수정용.pptx")
FONTS = {w: HERE / "asset" / "글꼴" / f"Pretendard-{w}.woff2" for w in (400, 600, 700)}
CLIP = lambda f: HERE / "asset" / "영상" / f
KEY, WHITE, BLACK, WARN = [20, 40, 160, 1], [255, 255, 255, 1], [0, 0, 0, 1], [200, 60, 8, 1]
FADE = .35  # 쪽이 바뀌는 시간(초). 그만큼 첫 움직임을 당겨 HTML과 속도를 맞춘다
GOTHIC = Path.home() / "AppData/Local/Microsoft/FontCache/4/CloudFonts/Microsoft GothicNeo"  # PowerPoint가 내려받아 둔 글꼴. 줄의 폭을 재는 데만 쓴다
LINK = [255, 255, 255, .01]  # 보이지 않지만 누를 수 있는 칸
LOOP = ' repeatCount="indefinite"'
EASE = ' decel="100000"'
Z = [1, 0, 0]  # 본문 배율과 이동. HTML에서 읽는다
zb = lambda b: [b[0] * Z[0] + Z[1], b[1] * Z[0] + Z[2], b[2] * Z[0], b[3] * Z[0]]


# ───────── HTML 읽기 ─────────
def read():
    edge = next(p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if Path(p).exists())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        proc = subprocess.Popen([edge, "--headless=new", "--no-first-run", "--remote-debugging-port=0", "--remote-allow-origins=*", f"--user-data-dir={tmp}", HTML.as_uri() + "#1.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port = Path(tmp) / "DevToolsActivePort"
            for _ in range(100):
                if port.exists() and port.read_text().strip():
                    break
                time.sleep(.1)
            for _ in range(100):  # Edge가 다른 창을 먼저 띄우는 때가 있어 우리 화면을 찾을 때까지 기다린다
                tabs = [t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port.read_text().split()[0]}/json")) if t["type"] == "page" and t["url"].startswith("file:")]
                if tabs:
                    break
                time.sleep(.1)
            ws = websocket.create_connection(tabs[0]["webSocketDebuggerUrl"], timeout=90)
            n = 0

            def call(method, **params):
                nonlocal n
                n += 1
                ws.send(json.dumps({"id": n, "method": method, "params": params}))
                while True:
                    m = json.loads(ws.recv())
                    if m.get("id") == n:
                        assert "error" not in m, m
                        return m["result"]

            def js(code):
                r = call("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True)
                assert "exceptionDetails" not in r, str(r)[:900]
                return r["result"].get("value")

            call("Emulation.setDeviceMetricsOverride", width=1280, height=772, deviceScaleFactor=1, mobile=False)
            for _ in range(100):
                if js("typeof S==='object'&&document.body.classList.contains('rdy')&&innerWidth===1280"):
                    break
                time.sleep(.1)
            else:
                raise RuntimeError("HTML 화면이 열리지 않았습니다: " + str(js("location.href+' '+document.readyState")))
            time.sleep(.3)
            for w, f in ((400, "28511428043.ttf"), (700, "31625880300.ttf")):
                assert (GOTHIC / f).exists(), "Microsoft GothicNeo가 없습니다. PowerPoint의 글꼴 목록에서 한 번 고르면 내려받아집니다"
                js(f"new FontFace('PPTFONT','url(data:font/ttf;base64,{base64.b64encode((GOTHIC / f).read_bytes()).decode()})',{{weight:'{w}'}}).load().then(f=>{{document.fonts.add(f);return 1}})")
            js((HERE / "ppt_read.js").read_text(encoding="utf-8") + ";0")
            d = json.loads(js("PPT.read()"))
            # 직무소개 요약 문서는 그림 파일이 없어 화면에서 크게 찍는다
            js("jumpTo(6,0);document.querySelectorAll('section [data-s]').forEach(e=>{e.style.visibility='hidden'});S[6].hook(k=>k?-1:9,0);S[6].hook=()=>{};document.querySelectorAll('#ring .doc').forEach(e=>{e.style.transition='none';if(!e.classList.contains('jd'))e.style.display='none';else{e.style.transform='none';e.style.opacity=1;e.querySelector('u').style.display=e.querySelector('span').style.display='none'}});0")
            time.sleep(.3)
            jd = js("(()=>{const r=document.querySelector('#ring .jd').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
            d["jd"] = base64.b64decode(call("Page.captureScreenshot", format="png", clip={"x": jd[0], "y": jd[1], "width": jd[2], "height": jd[3], "scale": 3})["data"])
            ws.close()
            d["pics"] = [base64.b64decode(p.split(",", 1)[1]) for p in d["pics"]]
            Z[:] = d["zk"], d["zx"], d["zy"]
            return d
        finally:
            proc.terminate()
            proc.wait()


# ───────── 도형 그리기 ─────────
def draw(pg, it, name, pics, ph=""):
    b, tx = it["b"], ""
    if it.get("txt"):
        t = it["txt"]
        if ph:
            x0, _, w, _ = zb([64, 0, 1152, 0])
            b = [x0, b[1] - 4, w, b[3] + 8]
        tx = body(t["lines"], t["al"], b, t["x"], it.get("r", 0) if it["k"] == "box" else 0)
    k = it["k"]
    if k == "pic":
        return picture(pg, name if name != "도형" else it["alt"] or "그림", b, pics[it["src"]], ("round", it["r"]), desc=it["alt"])
    g = {"box": ("round", it.get("r", 0)), "text": ("round", 0), "oval": ("oval",)}.get(k) or ("path", it["p"])
    if it.get("rr"):  # 한쪽 끝만 둥근 막대
        g = ("path", rounded(b, [min(r, b[3] / 2, b[2] / 2) for r in it["rr"]]))
    i = shape(pg, name, b, g, it.get("f"), it.get("s"), tx, ph)
    pg.bld[i] = bool(it.get("f") or it.get("s"))
    return i


def letters(pg, it, st, d, a, ph):
    """발표용의 제목. 글자마다 도형을 하나씩 만들어 HTML처럼 왼쪽 글자부터 차례로 떠오르게 한다"""
    t = it["txt"]
    tx = body(t["lines"], t["al"], it["b"], t["x"])
    if ph:
        slide_title(pg, tx["t"])
    for k, c in enumerate(tx["ink"]):
        s = ink_shape(pg, "제목 글자 " + c[1], [c], pptx_file.INK.box([c]), tx["t"] if k == 0 else "")
        if st is not None:
            add(pg, st, d + k * .02, s, T.show(s), T.filt(s, "fade", a["t"] * 1000), T.keys(s, "ppt_y", [(0, "#ppt_y+0.025"), (1, "#ppt_y")], 700, x=EASE), pre=(42, 0))


def lower(it, dy):
    it["b"][1] += dy
    for l in (it.get("txt") or {}).get("lines", []):
        l["b"] += dy  # 글자별 자리(g)는 이 밑선을 기준으로 적혀 있어 함께 내려간다
    if it.get("p"):
        it["p"] = [[c, *(q + dy * (i % 2) for i, q in enumerate(v))] for c, *v in it["p"]]


def rounded(b, rr):
    (x, y, w, h), (p, q, r, s), k = b, rr, .4477
    return [["M", x + p, y], ["L", x + w - q, y], ["C", x + w - q * k, y, x + w, y + q * k, x + w, y + q], ["L", x + w, y + h - r], ["C", x + w, y + h - r * k, x + w - r * k, y + h, x + w - r, y + h],
            ["L", x + s, y + h], ["C", x + s * k, y + h, x, y + h - s * k, x, y + h - s], ["L", x, y + p], ["C", x, y + p * k, x + p * k, y, x + p, y], ["Z"]]


def union(items):
    x, y = min(i["b"][0] for i in items), min(i["b"][1] for i in items)
    return [x, y, max(i["b"][0] + i["b"][2] for i in items) - x, max(i["b"][1] + i["b"][3] for i in items) - y]


def add(pg, st, d, s, *kids, cls="entr", pre=(10, 0), attr="", it=0):
    pg.fx.append((st, max(0, d * 1000), cls, pre, s, "".join(kids), attr, it))


def enter(pg, st, d, s, a):
    """CSS 전환 한 가지를 PowerPoint 나타내기 효과로 옮긴다"""
    k, t = a["k"], a["t"] * 1000
    if k.startswith("wipe"):
        return add(pg, st, d, s, T.show(s), T.filt(s, k, t), pre=(22, {"wipe(left)": 8, "wipe(up)": 1, "wipe(right)": 2, "wipe(down)": 4}[k]))
    if k == "letters" and (s in pg.ink or s in pg.grp):  # 글자가 도형이면 글자별로 나눌 수 없어 왼쪽부터 드러낸다
        return add(pg, st, d, s, T.show(s), T.filt(s, "wipe(left)", t + 250), pre=(22, 8))
    if k == "letters":
        return add(pg, st, d, s, T.show(s), T.filt(s, "fade", t), T.keys(s, "ppt_y", [(0, "#ppt_y+0.025"), (1, "#ppt_y")], 700, x=EASE), pre=(42, 0), it=20)
    move = {"rise": [("ppt_y", "#ppt_y+0.0222", "#ppt_y")], "left": [("ppt_x", "#ppt_x-0.01875", "#ppt_x")], "right": [("ppt_x", "#ppt_x+0.01875", "#ppt_x")],
            "zoom": [("ppt_w", "#ppt_w*0.94", "#ppt_w"), ("ppt_h", "#ppt_h*0.94", "#ppt_h")], "fade": []}[k]
    add(pg, st, d, s, T.show(s), T.filt(s, "fade", t), *(T.keys(s, n, [(0, u), (1, v)], 700, x=EASE) for n, u, v in move), pre={"zoom": (53, 0), "fade": (10, 0)}.get(k, (42, 0)))


def phased(L):
    """시작 위상만큼 돌려 놓은 키프레임. 나타나는 순간부터 HTML과 같은 자리에서 이어진다"""
    ks, p = L["ks"], (L["ph"] / L["T"]) % 1
    if p > 1e-4:
        j = next(i for i in range(1, len(ks)) if ks[i][0] >= p)
        a, b = ks[j - 1], ks[j]
        now = [a[i] + (b[i] - a[i]) * (p - a[0]) / (b[0] - a[0]) for i in range(1, 4)]
        ks = [[0, *now]] + [[u - p, *v] for u, *v in ks if u > p] + [[min(1, u + 1 - p + (.0004 if u == 0 else 0)), *v] for u, *v in ks if u < p] + [[1, *now]]
    return ks


def looped(pg, st, d, s, L, off=0):
    """되풀이되는 움직임. off: 처음에 보이지 않아 화면 아래에 둔 도형이 제자리까지 올라올 거리. in이면 이미 나타난 도형을 움직이기만 한다"""
    kids, ks = "", phased(L)
    for i, f in ((1, lambda v: f"#ppt_x{v / SW:+.5f}"), (2, lambda v: f"#ppt_y{(v - off) / SH:+.5f}"), (3, lambda v: v)):
        v = [k[i] for k in ks]
        if max(v) - min(v) > 1e-6 or i == 2 and off:
            attr = ("ppt_x", "ppt_y", "style.opacity")[i - 1]
            kids += T.keys(s, attr, [(k[0], f(k[i])) for k in ks], L["T"] * 1000, x=LOOP)
    add(pg, st, d, s, "" if L.get("in") else T.show(s), kids, cls="path" if L.get("in") else "entr", pre=(0, 0))


# ───────── 위치를 시각별로 직접 정하는 움직임 ─────────
OFF = 740  # 움직일 때만 쓰는 도형은 화면 아래에 둔다. 멈춘 화면과 PDF에는 보이지 않는다
ez = lambda t: 0 if t <= 0 else 1 if t >= 1 else 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
mix = lambda a, b, t: a + (b - a) * t
clamp = lambda v: min(1, max(0, v))


def track(s, ts, boxes, dur, d=0, x="", op=None, home=None):
    """상자 [x,y,w,h]의 목록을 위치·크기 키프레임으로 바꾼다. 값이 변하지 않는 항목도 처음 값은 고정한다.
    글자가 든 도형은 PowerPoint가 글자 영역까지 넣어 높이를 재므로, home(원래 상자)을 주어 원래 크기의 몇 배인지로 적는다"""
    out = ""
    if home:
        X, Y, W0, H0 = home
        for attr, f in (("ppt_x", lambda b: f"#ppt_x{(b[0] + b[2] / 2 - X - W0 / 2) / SW:+.5f}"), ("ppt_y", lambda b: f"#ppt_y{(b[1] + b[3] / 2 - Y - H0 / 2) / SH:+.5f}"), ("ppt_w", lambda b: f"#ppt_w*{b[2] / W0:.4f}"), ("ppt_h", lambda b: f"#ppt_h*{b[3] / H0:.4f}")):
            out += T.keys(s, attr, list(zip(ts, map(f, boxes))), dur, d, x)
        return out + (T.keys(s, "style.opacity", list(zip(ts, op)), dur, d, x) if op else "")
    for attr, f in (("ppt_x", lambda b: (b[0] + b[2] / 2) / SW), ("ppt_y", lambda b: (b[1] + b[3] / 2) / SH), ("ppt_w", lambda b: b[2] / SW), ("ppt_h", lambda b: b[3] / SH)):
        v = [f(b) for b in boxes]
        ks = list(zip(ts, v)) if max(v) - min(v) > 1e-5 else [(0, v[0]), (1, v[0])]
        out += T.keys(s, attr, ks, dur, d, x)
    return out + (T.keys(s, "style.opacity", list(zip(ts, op)), dur, d, x) if op else "")


def bezier(u, x1=.6, y1=0, x2=.15, y2=1):
    lo, hi = 0, 1
    for _ in range(30):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3 < u else (lo, t)
    return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3


US = [0, .15, .3, .4, .5, .6, .75, 1]
UE = [bezier(u) if 0 < u < 1 else u for u in US]


def fly(pg, recs):
    """앞 장면의 자리에서 날아와 사라지는 도형. engine.js의 fly()와 같은 속도다"""
    for r in recs:
        a, b, D = r["a"], r["b"], r["dur"] * 1250
        c0, c1 = r.get("bg") or [KEY, KEY]
        s = shape(pg, "움직임용 칸", [b[0], OFF, b[2], b[3]], ("round", b[4] if len(b) > 4 else 0), c1)
        pg.bld[s] = True
        first, tint = (T.paint(s, c0), T.tint(s, c1, D * .56, D * .12)) if c0 != c1 else ("", "")
        add(pg, 0, r["d"], s, first, T.show(s), track(s, [u * .8 for u in US] + [1], [[mix(a[j], b[j], k) for j in range(4)] for k in UE + [1]], D, op=[1] * 8 + [0]), tint, pre=(0, 0))


def same(p, n):
    return abs(p[0] - n[0]) + abs(p[1] - n[1]) + abs(p[3] - n[3]) < .5


def dots(pg, page, before):
    """웨이퍼 88장의 점. 앞 쪽의 마지막 자리에서 출발한다"""
    states = [before] + page["dots"]
    last = states[-1]
    if max(d[2] for d in last["at"]) < .01:
        return
    us = [0, .15, .3, .4, .5, .6, .7, .85, 1]
    for k in sorted(range(88), key=lambda k: last["at"][k][4]):
        x, y, a, r, red = last["at"][k]
        col = lambda s: WARN if red and s["hot"] else KEY
        s = shape(pg, f"웨이퍼 {k + 1}" + (" (얕은 21장)" if red else ""), [x - r, y - r if a > .01 else OFF, 2 * r, 2 * r], ("oval",), col(last)[:3] + [a if a > .01 else 1])
        pg.bld[s] = True
        first = not (before["at"][k][2] > .01 and same(before["at"][k], states[1]["at"][k]))  # 앞 쪽과 같은 자리의 점은 처음부터 보인다
        for q, (f, t) in enumerate(zip(states, states[1:])):
            p, n = f["at"][k], t["at"][k]
            if n[2] < .01 and p[2] < .01 or same(p, n) and (p[2] > .01) == (n[2] > .01):
                continue
            stg, u = ((k * 37) % 88) / 88 * t.get("stg", 0), t.get("dur", 1)
            D, pre = stg + u, [0] if stg > .001 else []
            ts = pre + [(stg + v * u) / D for v in us]
            box = lambda e: (lambda X, Y, R: [X - R, Y - R, 2 * R, 2 * R])(mix(p[0], n[0], e), mix(p[1], n[1], e), mix(p[3], n[3], e))
            op = [clamp(v * 2) if n[2] > .01 else 1 - clamp(v * 2.5 - 1.5) for v in pre + us] if (p[2] > .01) != (n[2] > .01) else None
            add(pg, q, 0, s, T.show(s) if first else "", track(s, ts, [box(v) for v in pre + [ez(v) for v in us]], D * 1000, op=op), T.tint(s, col(t), 800) if col(f) != col(t) and p[2] > .01 else "", cls="entr" if first else "path", pre=(0, 0))
            first = False


def ring(pg, d, late):
    """7번 문서 고리. 돌아가는 자리를 시각별로 찍고, 앞뒤 순서는 거리별로 네 겹을 겹쳐 맞춘다. 누르면 사라지고 공고 6쪽이 왼쪽으로 커지며 자리를 잡는다"""
    R, edge = d["ring"], {"c": [217, 220, 229, 1], "w": 1}
    data = [d["jd"] if i < 0 else d["pics"][i] for i in R["imgs"]]
    I, L, G, m = R["intro"], R["loop"], R["gather"], len(R["imgs"])
    band = lambda z: min(3, int(z / 25))
    out = []
    for q in range(4):
        for k in range(m):
            b = L[0][k]["b"]
            home = [b[0], OFF, b[2], b[3]]
            for back in (True, False):
                if back:
                    s = shape(pg, "움직임용 문서 바탕", home, f=WHITE, s=edge)
                    pg.bld[s] = True
                else:
                    s = picture(pg, "움직임용 " + R["labels"][k], home, data[k], desc=R["labels"][k])
                op = lambda f: f[k]["p"] if back else f[k]["o"]
                kids = T.show(s)
                for F, dur, dl, x in ((I, 1600, 0, ""), (L, R["period"] * 1000, 1600, LOOP)):
                    n = len(F) - 1
                    on = [band(f[k]["z"]) == q for f in F]
                    near = [j for j in range(n + 1) if j in (0, n) or any(on[max(0, j - 1):j + 2])]
                    ts, ops = [], []
                    for j in range(n + 1):  # 겹이 바뀌는 순간에는 바로 켜고 끈다
                        if j and on[j - 1] != on[j]:
                            t = (j - .5) / n
                            ts += [t - .0005, t + .0005]
                            ops += [op(F[j - 1]) if on[j - 1] else 0, op(F[j]) if on[j] else 0]
                        if j in near:
                            ts.append(j / n)
                            ops.append(op(F[j]) if on[j] else 0)
                    kids += track(s, [j / n for j in near], [F[j][k]["b"] for j in near], dur, dl, x) + T.keys(s, "style.opacity", list(zip(ts, ops)), dur, dl, x)
                add(pg, 0, 0, s, kids, pre=(0, 0))
                out.append(s)
    for k in range(m):  # 문서 이름표
        w0, h0, f0 = R["tag"][k]
        lab = lambda f: (lambda x, y, w, h: [x, y + h / 2 - w * h0 / w0 / 2, w, w * h0 / w0])(*f[k]["l"])  # 기울기는 빼고 크기만 맞춘다
        b = lab(L[0])
        z, home, t = b[2] / w0, [b[0], OFF, b[2], b[3]], R["text"][k]["runs"][0]
        s = shape(pg, "움직임용 이름표", home, ("round", 99), BLACK, tx=body([{"b": home[1] + b[3] / 2 + f0 * z * .355, "runs": [{**t, "fs": t["fs"] * z, "sp": t["sp"] * z}]}], "ctr", home, 0, 99))
        pg.bld[s] = True
        add(pg, 0, 0, s, T.show(s), *(track(s, [j / (len(F) - 1) for j in range(len(F))], [lab(f) for f in F], dur, dl, x, [f[k]["lo"] for f in F], home) for F, dur, dl, x in ((I, 1600, 0, ""), (L, R["period"] * 1000, 1600, LOOP))), pre=(0, 0))
        out.append(s)
    for s in out:
        add(pg, 1, 0, s, T.filt(s, "fade", 450, io="out"), T.hide(s, 449), cls="exit")
    n = len(G) - 1
    b1 = G[-1][0]["b"]
    s = picture(pg, "움직임용 공고 6쪽", [b1[0], OFF, b1[2], b1[3]], data[0], desc=R["labels"][0], s=edge)
    late.append(lambda: add(pg, 1, 0, s, T.show(s), track(s, [j / n for j in range(n + 1)], [G[max(j, n // 3)][0]["b"] for j in range(n + 1)], 2400, op=[clamp((j / n - .1) * 5) if j < n else 0 for j in range(n + 1)]), pre=(0, 0)))


def head(pg, page, d, logo, rest):
    """머리말과 워터마크. 인물 사진이 있는 쪽은 사진에 가리지 않도록 사진 위에 따로 그린다"""
    h = d["hd"][page["tone"]]
    for t in h["text"]:
        ln = t["txt"]["lines"][0]
        if t["cls"] == "part" and rest:
            b = [t["x1"] - 400, ln["b"] - 20, 400, 26]
            shape(pg, "파트", b, tx=body([{"b": ln["b"], "runs": [{**ln["runs"][0], "t": page["part"]}]}], "r", b, t["x1"]))
        elif t["cls"] != "part" and logo:
            b = [t["x"], ln["b"] - 24, t["x1"] - t["x"], 32]
            shape(pg, "팀 이름", b, tx=body(t["txt"]["lines"], "l", b, t["x"]))


def clips(pg, page, comp):
    """영상. 칸이 나타날 때 함께 서서히 나타나며 스스로 재생된다"""
    n, a0 = page["n"], page["from"]
    if (n, a0) not in CLIPS:
        return
    for i, (b, _, r, d) in enumerate(CLIPS[n, a0][2], 1):
        f = CLIP(f"{n + 1:02}-{a0 + 1}-{i}.mp4")
        s = video(pg, f"움직이는 그림 {i}", zb(b), f.read_bytes(), f.with_suffix(".jpg").read_bytes(), ("round", r * Z[0]), page["name"] + " 그림")
        at = max(.05, d - comp)
        seek = max(0, at + comp - HEAD)  # 영상의 첫 장면은 HTML에서 HEAD초가 지난 때다
        add(pg, 0, at, s, T.show(s), T.filt(s, "fade", 500))  # 나타나기가 첫 효과여야 그 전에 마지막 장면이 비치지 않는다
        play = f'<p:cmd type="call" cmd="playFrom({seek:.2f})">{T.beh(s, "", (CLIPS[n, a0][0] - seek) * 1000, " fill=" + chr(34) + "hold" + chr(34))}</p:cmd>'
        add(pg, 0, at, s, play, cls="mediacall", pre=(1, 0))


def key1(pg, u, page, prev, comp):
    """15번의 큰 파란 칸 '실제 식각 시간'"""
    def parts(v):
        o = []
        for q in v["t"]:
            t, ln = q["x"], q["x"]["lines"][0]
            fs = ln["runs"][0]["fs"]
            w = sum(len(r["t"]) for r in ln["runs"]) * fs * .87
            x = q["b"][0] + (q["b"][2] - w) / 2 if t["al"] == "ctr" else t["x"]
            o.append(([x, ln["b"] - fs, w, fs * 1.3], fs, t))
        return o
    a0 = page["from"]
    s = shape(pg, "핵심 공정변수 칸", u["b"], ("round", 24 * Z[0]), KEY)
    pg.bld[s] = True
    ids = [(s, u["b"], 1)]
    for b, fs, t in parts(u):
        i = shape(pg, t["lines"][0]["runs"][0]["t"], b, tx=body(t["lines"], t["al"], b, t["x"]))
        pg.bld[i] = False
        ids.append((i, b, fs))
    if a0 == 0:
        for i, _, _ in ids:
            enter(pg, 0, u["anim"]["d"] - comp, i, u["anim"])
    else:
        old = next(v for v in prev["units"] if v.get("special") == "key1")
        was = [(old["b"], 1)] + [(b, fs) for b, fs, _ in parts(old)]
        for (i, b, fs), (b0, f0) in zip(ids, was):
            k = f0 / fs
            start = b0 if i == s else [b0[0] + b0[2] / 2 - b[2] * k / 2, b0[1] + b0[3] / 2 - b[3] * k / 2, b[2] * k, b[3] * k]
            add(pg, 0, 0, i, T.show(i), track(i, US, [[mix(p, q, e) for p, q in zip(start, b)] for e in UE], 800, home=None if i == s else b), pre=(0, 0))
    x, y, w, h = u["b"]
    g = shape(pg, "움직임용 빛", [x - 300, OFF, 240 * Z[0], h], f={"stops": [(0, [255, 255, 255, 0]), (.5, [255, 255, 255, .18]), (1, [255, 255, 255, 0])]})
    pg.bld[g] = True
    at = lambda v: [x + v * Z[0], y, 240 * Z[0], h]
    add(pg, 0, (u["anim"]["d"] + .9 if a0 == 0 else 1.6) - comp, g, T.show(g), track(g, [0, .45, 1], [at(-300), at(1250), at(1250)], 4200, x=LOOP), pre=(0, 0))


def special(pg, u, page, prev, d, comp, late):
    k, n = u["special"], page["n"]
    if k == "photo":  # 32초 동안 천천히 커졌다 작아진다
        b = d["photo"]["b"]
        s = picture(pg, "인물 사진", b, d["pics"][d["photo"]["src"]], desc="방진복과 보안경을 쓴 엔지니어 (생성 이미지)")
        x, y = zb([1126.4, 273.6, 0, 0])[:2]
        z = [x + (b[0] - x) * 1.07, y + (b[1] - y) * 1.07, b[2] * 1.07, b[3] * 1.07]
        add(pg, 0, 0, s, track(s, [0, 1], [b, z], 32000, x=LOOP + ' autoRev="1" accel="50000" decel="50000"'), cls="emph", pre=(0, 0))
        head(pg, page, d, False, True)
    elif k == "glint":
        s = picture(pg, "보안경의 빛", d["photo"]["g"], d["pics"][d["photo"]["glint"]], alpha=.7)
        add(pg, 0, 0, s, T.keys(s, "style.opacity", [(0, .21), (1, 1)], 3600, x=LOOP + ' autoRev="1" accel="50000" decel="50000"'), cls="emph", pre=(0, 0))
    elif k == "band8":  # 지금 설명하는 줄의 옅은 바탕. 마지막 단계에서 사라진다
        row = lambda r: zb([64, 353 + r * 76, 1152, 70])
        at = lambda r: (row(r)[1] + row(r)[3] / 2) / SH
        s = shape(pg, "움직임용 지금 줄", [*row(0)[:1], OFF, *row(0)[2:]], ("round", 14 * Z[0]), [233, 236, 248, 1])
        pg.bld[s] = True
        add(pg, 0, 1.5 - comp, s, T.show(s), T.filt(s, "fade", 300), T.keys(s, "ppt_y", [(0, at(0)), (1, at(0))], 300))
        for q in (1, 2):
            add(pg, q, 0, s, T.keys(s, "ppt_y", [(0, at(q - 1)), (1, at(q))], 600, x=EASE), cls="path", pre=(0, 0))
        add(pg, 3, 0, s, T.filt(s, "fade", 400, io="out"), T.hide(s, 399), cls="exit")
    elif k == "ring":
        ring(pg, d, late)
    elif k == "key1":
        key1(pg, u, page, prev, comp)


def clip_at(page):
    """영상을 끼울 자리: 영상이 놓일 칸 바로 다음. 칸이 없으면 캔버스가 있던 자리. 노란 띠는 이름표를 가리지 않게 칸 바로 위로 내린다"""
    n, a0, us = page["n"], page["from"], page["units"]
    if (n, a0) not in CLIPS:
        return -1
    band = [u for u in us if u.get("name") == "같은 순간 표시"]
    us[:] = [u for u in us if u not in band]
    at = next(i for i, u in enumerate(page["units"]) if u.get("special") == "canvas") if n != 19 else -1
    holds = lambda o, b: o[0] < b[0] + 3 and o[1] < b[1] + 3 and o[0] + o[2] > b[0] + b[2] - 3 and o[1] + o[3] > b[1] + b[3] - 3
    hit = [i for i, u in enumerate(page["units"]) for it in u.get("items", []) if it["k"] == "box" and it.get("f") and any(holds(it["b"], zb(b)) for b, *_ in CLIPS[n, a0][2])]
    at = max(hit) + 1 if hit else at
    us[at:at] = band
    return at + len(band)


def plain(v):
    """수정용 글꼴에 맞춘 크기와 자간을 HTML의 원래 값으로 되돌린다"""
    if isinstance(v, dict):
        if "o" in v and "fs" in v:
            v["fs"], v["sp"] = v["o"]
        for q in v.values():
            plain(q)
    elif isinstance(v, list):
        for q in v:
            plain(q)
    return v


# 최종본 V1.1.9와 보완본에서 바뀐 직무와 데이터 쪽의 대본. (장면, 첫 단계)는 0부터 세고, PPT 노트에 들어간다
TALK = {
    (5, 0): "공정기술은 어떤 웨이퍼가 다른지 확인하고, 원인을 찾고, 조건을 고칩니다. 빵 굽기로 치면 덜 익은 빵을 찾고, 이유를 찾아, 굽는 조건을 고치는 일입니다. 목표는 수율을 높이는 것입니다.",
    (6, 0): "채용공고도 같은 말을 합니다. 데이터를 모니터링하고, 불량의 원인을 규명하고, 공정 조건을 표준화합니다.",
    (7, 0): "이름이 비슷한 직무와 비교하면, 회로설계와 공정설계는 만들기 전에 틀을 정하고, 평가및분석은 만든 뒤에 품질을 봅니다. 공정기술은 만드는 동안 원인을 찾아 공정을 고칩니다. 그래서 이 직무를 선정했습니다.",
    (14, 0): "여러 전공이 함께할 수 있는 직무이고, 공정 지식과 데이터 분석이 모두 필요합니다. 저희는 이 중 빅데이터 분석 역량을 골라 직접 데이터를 분석했습니다.",
    (15, 0): "현직자에게 세 가지를 배웠습니다. 범위를 좁힌다, 추론은 엔지니어가 한다, 바뀐 점은 검증한다. 이 방법을 식각 데이터에 그대로 적용했습니다.",
    (16, 0): "실제 HBM 데이터는 기업 내부 자료라 쓸 수 없었습니다. 그래서 구멍을 뚫을 때와 같은 보쉬 공정의 공개 실험, 웨이퍼 88장을 골랐습니다. 보호막을 입히고 바닥을 깎는 일을 번갈아 되풀이하는 방식입니다.",
    (17, 0): "같은 레시피로 깎았으니 깊이도 같아야 합니다. 그런데 실제로는 달랐습니다. 어디까지가 정상이고 어디부터가 문제일까요?",
    (17, 1): "정상 웨이퍼도 뒤로 갈수록 서서히 얕아집니다. 이 변화를 기준선으로 잡았습니다.",
    (17, 2): "21장은 이 기준선보다 평균 0.355마이크로미터 더 얕았습니다. 이제 그 이유를 찾아야 합니다.",
    (18, 0): "식각에는 가스와 전력이 모두 필요합니다. 가스레인지처럼 가스만 나와서는 안 되고, 불이 붙어야 합니다. 이렇게 플라즈마를 켜는 일을 점화라고 합니다.",
    (18, 1): "깎인 깊이는 속도 곱하기 시간입니다. 속도는 거의 같았고, 21장은 식각 시간이 평균 3.227초 짧았습니다. 유량과 압력, 전력도 거의 그대로였습니다.",
    (19, 0): "노란 구간만 봐 주세요. 같은 순간에 위는 켜졌고, 아래는 꺼져 있습니다. 21장은 플라즈마를 켜는 데 두 번 이상 실패했습니다.",
    (19, 1): "한 칸은 6초짜리 한 사이클이고, 그중 약 4.3초 동안 깎습니다. 정상은 100번, 21장은 첫 번째를 놓쳐 99번 깎였습니다.",
    (20, 0): "그래서 21장의 차이를 설명하는 핵심 공정변수는 실제 식각 시간입니다. 부족한 시간으로 계산한 손실은 0.329, 실제로 잰 손실은 0.355마이크로미터로 비슷했습니다.",
    (20, 1): "점화에 두 번 이상 실패하면 알리고, 웨이퍼마다 부족한 시간만 채우자고 제안합니다. 실제 장비로 검증하기 전의 제안입니다.",
    (24, 0): "저희는 전공을 살려 역할을 나눴고, 각자 맡은 일에서 역량을 썼습니다. 직무를 분석하고, 공정 원리를 해석하고, 데이터를 분석해, 발표 자료로 만들었습니다. 직접 해보니 부족한 점도 보였습니다.",
    (25, 0): "점화가 실패한 이유는 학부 연구생으로 더 공부하고, 분석 결과를 검증하는 힘은 ADsP와 통계 공부로, 장비를 다뤄 본 경험은 외부 공정실습으로 채우겠습니다. 화면의 이름은 각 계획을 맡은 팀원입니다.",
    (26, 0): "저희는 산업을 조사해 문제를 정하고, 공정기술 직무를 분석하고, 직접 수행해 봤습니다. 88장의 웨이퍼에서 식각 시간이 평균 3.227초 부족했던 21장을 찾아 개선 방안을 제안했고, 부족한 역량을 채울 계획도 세웠습니다.",
    (26, 1): "반도체 공정기술은 원인을 찾고, 공정을 개선하는 직무입니다. (1초 쉬고) 저희도 그런 엔지니어가 되겠습니다. 이상 SemINU였습니다. 감사합니다.",
    (8, 0): "공정기술이 어느 회사에 있는지 찾아봤습니다. 메모리, 파운드리, 후공정, 웨이퍼, 장비 회사까지 8개 기업 13개 직무를 확인했습니다. 삼성전자는 반도체공정기술, SK하이닉스는 양산기술, SK키파운드리는 제조기술이라고 부릅니다.",
    (9, 0): "웨이퍼에 회로를 만드는 네 회사를 나란히 놓았습니다. 이름은 달라도 모두 공정을 관리하고 개선합니다. 차이도 있습니다. SK하이닉스는 장비 개조까지, DB하이텍은 고객 지원과 원가까지, SK키파운드리는 신규 Set-up까지 업무로 적었습니다.",
    (10, 0): "업무 설명을 원문으로 확인한 열한 개 직무에서 되풀이되는 업무를 셌습니다. 공정 최적화는 열한 곳 모두, 공정 관리는 열 곳, 불량 해결은 아홉 곳입니다. 다섯 곳 이상에 나온 업무를 핵심 과업으로 정했습니다.",
    (11, 0): "역량도 같은 방법으로 셌습니다. 공정 지식과 데이터 분석이 똑같이 여덟 곳입니다. 전공은 전기전자와 재료, 물리, 화학, 기계까지 열려 있습니다. 저희 팀의 전자와 기계 전공도 여기에 들어갑니다.",
    (12, 0): "NCS로 지식, 기술, 태도를 채웠습니다. 반도체제조 능력단위 52개 가운데 이 직무와 맞는 네 개를 골랐습니다. 네 단위에 없는 새 공정과 소재 개발은 채용공고로 채웠습니다.",
    (13, 0): "이렇게 공고와 NCS를 합친 직무명세서입니다. 핵심 과업은 여섯 개입니다. 관리하고, 원인을 찾고, 개선하는 일이 앞의 세 개이고, 여기에 데이터 분석, 장비, 새 공정 개발이 더해집니다.",
    (22, 0): "데이터 분석만 한 것은 아닙니다. 산업 조사로 식각이라는 문제를 정했고, 직무 조사로 해야 할 일을 정리했습니다. 현직자에게는 일하는 방법을 배웠고, 공정 원리를 이해했기 때문에 데이터에서 원인을 찾을 수 있었습니다. 과정마다 쓴 지식과 기술, 태도를 정리한 표입니다.",
    (23, 0): "그중 직무가 가장 많이 요구하는 역량은 공정 이해와 데이터 분석이었습니다. 저희는 깊이가 정해지는 원리를 정리하고, 데이터에서 원인을 좁히고, 계산이 맞는지 실측으로 다시 확인했습니다.",
    (21, 0): "저희 데이터 분석을 직무명세서에 다시 맞춰 봤습니다. 여섯 개 과업 중 공정 관리와 원인 분석은 직접 해봤습니다. 개선은 제안까지, 데이터는 자동화 전의 분석까지 했습니다. 장비와 새 공정 개발은 해보지 못해 앞으로의 계획으로 채우겠습니다.",
}


# 기업 비교 쪽의 노트에 붙일 근거 문장과 출처 주소
J = json.loads((HERE / "jobs.json").read_text(encoding="utf-8"))
NAME = {c: t.replace("|", " ") for c, t in J["cols"]}
SRC = "출처\n" + "\n".join(f"- {n} ({w}): {u}" for n, u, w in J["src"])
QUOTE = lambda rows: "표의 근거 (원문에서 옮김)\n" + "\n".join(f"[{n}] " + " / ".join(f"{NAME[c]}: {q}" for c, q in g.items()) for n, g in rows)
PROOF = {8: SRC, 9: SRC, 10: QUOTE(J["task"]), 11: QUOTE(J["comp"])}


def main():
    d = read()
    make(plain(copy.deepcopy(d)), OUT, Glyphs(FONTS))
    make(d, EDIT, None)


def make(d, out, ink):
    pptx_file.INK = ink
    pptx_file.TITLE[:] = zb([64, 125, 1152, 67])
    deck = Deck("SemINU 반도체공정기술 직무분석 보완본 V1.0.0")

    # 레이아웃: 바탕색과 파트별 머리말, 워터마크
    layouts, lay = [], {}
    for p in d["pages"]:
        key = (p["tone"], p["part"])
        if key in lay:
            continue
        pg = Page(deck)
        if p["tone"] != "blue":  # 표지는 왼쪽 흰 칸이 가리지 않게 그 위에 따로 그린다
            head(pg, p, d, True, p["tone"] != "black")
        lay[key] = len(layouts)
        layouts.append(({"": "흰 바탕", "blue": "파란 바탕", "black": "검정 바탕"}[p["tone"]] + ", " + re.sub(r"\s+", " ", p["part"]), {"": "bg1", "blue": "accent1", "black": "tx1"}[p["tone"]], pg))

    slides, prev = [], None
    nos = {}  # 장면 번호 → 첫 슬라이드 번호
    for k, p in enumerate(d["pages"], 1):
        nos.setdefault(p["n"], k)
    main_end = sum(not p["hid"] for p in d["pages"])
    logo = next(t for t in d["hd"][""]["text"] if t["cls"] != "part")
    logo = [logo["x"] - 6, logo["txt"]["lines"][0]["b"] - 26, logo["x1"] - logo["x"] + 12, 36]
    for page in d["pages"]:
        n, a0 = page["n"], page["from"]
        pg, late = Page(deck), []
        link = d["links"].get(f"{n}>{n + 1}") if a0 == 0 else None
        before = prev["dots"][-1] if prev else None
        moving = before and any(p[2] > .01 and q[2] > .01 and not same(p, q) for p, q in zip(before["at"], page["dots"][0]["at"]))
        cut = bool(link) or bool(moving)
        comp = 0 if cut else FADE - .1
        titled, at = False, clip_at(page)
        for j, u in enumerate(page["units"] + [None]):
            if j == at:
                clips(pg, page, comp)
            if u is None:
                break
            if "special" in u:
                special(pg, u, page, prev, d, comp, late)
                continue
            a, L = u["anim"], u.get("loop")
            on = a and a["s"] >= a0
            if u["name"] == "같은 순간 표시":
                a["k"] = "fade"
            ph = ""
            if u.get("title") and not titled:
                titled, ph = True, '<p:ph type="title"/>'
            off = 0
            if L and phased(L)[0][3] < .05:  # 번갈아 나타나는 표시는 멈춘 화면에 겹쳐 보이지 않게 한다
                off = OFF - min(i["b"][1] for i in u["items"])
                for it in u["items"]:
                    lower(it, off)
            if ink and a and a["k"] == "letters" and len(u["items"]) == 1:
                letters(pg, u["items"][0], a["s"] - a0 if on else None, a["d"] - (comp if a["s"] == a0 else 0), a, ph)
                continue
            start = len(pg.xml)
            many = len(u["items"]) > 1
            ids = [draw(pg, it, (("제목" if ph else u["name"][:40]) if not many else (it.get("nm") or ("칸" if it["k"] == "box" and not it.get("txt") else u["name"][:30]))), d["pics"], ph) for it in u["items"]]
            if many and on:
                ids = [group(pg, u["name"][:40], union(u["items"]), start)]
            if L:
                st = max(0, a["s"] - a0)
                if L.get("in"):
                    enter(pg, st, a["d"] - (comp if st == 0 else 0), ids[0], a)
                looped(pg, st, (L["at"] if "at" in L else a["d"] if on else 0) - (comp if st == 0 else 0), ids[0], L, off)
                continue
            if not on:
                continue
            st = a["s"] - a0
            for s in ids:
                enter(pg, st, a["d"] - (comp if st == 0 else 0), s, a)
                if n == 15 and u.get("g") is not None and int(u["g"]) < 2:  # 다음 줄을 설명할 때 앞줄을 흐리게
                    q = int(u["g"]) + 1
                    add(pg, q, 0, s, T.keys(s, "style.opacity", [(0, 1), (1, .5)], 500), cls="emph", pre=(9, 0))
                    add(pg, 3, 0, s, T.keys(s, "style.opacity", [(0, .5), (1, 1)], 500), cls="emph", pre=(9, 0))
        for f in late:
            f()
        if page["tone"] == "blue":
            head(pg, page, d, True, True)
        if before:
            dots(pg, page, before)
        if link:
            fly(pg, link)
        c = KEY if page["tone"] == "" else WHITE
        for j, (x0, x1) in enumerate(zip([0] + page["bar"], page["bar"])):  # 아래 진행 막대
            if x1 - x0 > .1:
                s = shape(pg, "진행 막대", [x0, 717, x1 - x0, 3], f=c)
                if j:
                    pg.bld[s] = True
                    enter(pg, j - 1, 0, s, {"k": "wipe(left)", "t": .5})
        for g in page["go"]:  # 질의응답에서 다른 질문으로 가는 칸
            shape(pg, "질문으로 이동", g["b"], f=LINK, go=nos[g["n"]])
        if page["hid"] or len(slides) + 1 == main_end:
            shape(pg, "마지막 쪽으로 돌아가기" if page["hid"] else "질의응답 열기", logo, f=LINK, go=main_end if page["hid"] else main_end + 1)
        num = f"{n + 1}번" + (f", {a0 + 1}~{page['to']}단계" if page["to"] - a0 > 1 else f", {a0 + 1}단계") + f" (전체 {page['steps']}단계)"
        note = f"[{num}] {page['name']}\n이 장면 전체 예상 시간 {page['sec']}초" + (", 앞 쪽에서 이어짐" if a0 else "")
        if (n, a0) in TALK:
            note += "\n\n말할 내용: " + TALK[n, a0]
        if n in PROOF:
            note += "\n\n" + PROOF[n]
        if page["hid"]:
            note = f"[숨긴 질의응답] {page['name']}\n질문 10초, 답변 20초\n\n답변: {page['note']}"
        tr = '<p:transition spd="fast" advClick="0"/>' if page["hid"] else "" if cut else f'<mc:AlternateContent><mc:Choice Requires="p14"><p:transition spd="med" p14:dur="{round(FADE * 1000)}"><p:fade/></p:transition></mc:Choice><mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
        slides.append((pg, lay[(page["tone"], page["part"])], tr, note, page["hid"]))
        prev = page
    sections = [(re.sub(r"^\d+\s+", "", k).replace("질의응답", "질의응답(숨김)"), [i for i, _ in g]) for k, g in groupby(enumerate(d["pages"], 1), key=lambda p: p[1]["part"])]
    save(deck, out, layouts, slides, sections)
    clicks = sum(p["to"] - p["from"] for p in d["pages"] if not p["hid"]) - 1
    print("저장:", out.name, out.stat().st_size // 1024, "KB,", len(slides), "쪽, 누르는 횟수", clicks, "번, 움직임", sum(len(s[0].fx) for s in slides), "개, 영상", sum(len(s[0].vid) for s in slides), "개")


if __name__ == "__main__":
    main()
