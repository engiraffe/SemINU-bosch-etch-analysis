"""PPTX 파일을 직접 쓰는 도구. ppt.py가 쓴다. 좌표는 HTML과 같은 1280×720 픽셀이고, 표준 라이브러리만 쓴다(글꼴 풀기는 fonttools)."""
import io
import re
import uuid
import zipfile
from xml.sax.saxutils import escape

INK = None  # 글자를 도형으로 넣을 때 ppt.py가 Glyphs를 넣어 둔다. None이면 고칠 수 있는 글자 상자로 만든다
PX = 9525  # 1픽셀의 EMU 값. 1280×720 픽셀이 13.33×7.5인치가 된다
W, H = 1280, 720
TITLE = [64, 125, 1152, 67]  # 제목 자리. ppt.py가 본문 배율에 맞춰 바꾼다
NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CT = "application/vnd.openxmlformats-officedocument."
# 테마 색: 이 색은 PowerPoint의 '디자인 > 색'에서 한 번에 바꿀 수 있다
THEME = {"dk1": "000000", "lt1": "FFFFFF", "dk2": "3B3F4A", "lt2": "F3F4F7", "accent1": "1428A0", "accent2": "C83C08", "accent3": "7A3FD0", "accent4": "A9B3DE", "accent5": "5B6070", "accent6": "8C9AD8", "hlink": "1428A0", "folHlink": "5B6070"}
SCHEME = {v: {"dk1": "tx1", "lt1": "bg1", "dk2": "tx2", "lt2": "bg2"}.get(k, k) for k, v in reversed(THEME.items())}
e = lambda v: round(v * PX)
q = lambda s: escape(str(s), {'"': "&quot;"})


def color(c, theme=True):
    """[r,g,b,a] → 색 XML"""
    h = "%02X%02X%02X" % tuple(round(v) for v in c[:3])
    a = f'<a:alpha val="{round(c[3] * 100000)}"/>' if len(c) > 3 and c[3] < .995 else ""
    return f'<a:schemeClr val="{SCHEME[h]}">{a}</a:schemeClr>' if theme and h in SCHEME else f'<a:srgbClr val="{h}">{a}</a:srgbClr>'


class Deck:
    def __init__(self, title):
        self.title, self.parts, self.over, self.layouts, self.slides, self.media = title, {}, [], {}, [], {}

    def add(self, name, data, ctype=None):
        self.parts[name] = data.encode("utf-8") if isinstance(data, str) else data
        if ctype:
            self.over.append((name, ctype))

    def rels(self, part, items):
        d, f = part.rsplit("/", 1)
        self.add(f"{d}/_rels/{f}.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(f'<Relationship Id="{i}" Type="{t if ":" in t else REL + t}" Target="{g}"/>' for i, t, g in items) + "</Relationships>")

    def image(self, data):
        """같은 그림은 한 번만 넣는다"""
        if data not in self.media:
            self.media[data] = f"media{len(self.media) + 1}." + ("png" if data[:4] == b"\x89PNG" else "mp4" if data[4:8] == b"ftyp" else "jpeg")
            self.add("ppt/media/" + self.media[data], data)
        return self.media[data]


class Page:
    """슬라이드나 레이아웃 하나. 도형 XML과 그림, 움직임을 모은다"""

    def __init__(self, deck, base=1):
        self.deck, self.xml, self.rel, self.id, self.fx, self.bld, self.vid, self.go = deck, [], {}, base, [], {}, [], {}
        self.ink, self.grp = set(), set()  # 글자 도형과 묶음의 id

    def nid(self):
        self.id += 1
        return self.id

    def img(self, data):
        n = self.deck.image(data)
        return self.rel.setdefault(n, f"rIdImg{len(self.rel) + 1}")


# ───────── 도형 ─────────
def xfrm(b, tag="a", extra=""):
    x, y, w, h = b
    return f'<{tag}:xfrm{extra}><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{max(0, e(w))}" cy="{max(0, e(h))}"/></{tag}:xfrm>'


def fill(f):
    if not f:
        return "<a:noFill/>"
    if isinstance(f, dict):  # 가로 그러데이션
        return '<a:gradFill rotWithShape="1"><a:gsLst>' + "".join(f'<a:gs pos="{round(p * 100000)}">{color(c)}</a:gs>' for p, c in f["stops"]) + '</a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>'
    return f"<a:solidFill>{color(f)}</a:solidFill>"


def line(s):
    if not s:
        return "<a:ln><a:noFill/></a:ln>"
    return f'<a:ln w="{e(s["w"])}"{" cap=" + chr(34) + "rnd" + chr(34) if s.get("cap", s.get("round")) else ""}>{fill(s["c"])}' + ('<a:prstDash val="dash"/>' if s.get("dash") else "") + ("<a:round/>" if s.get("round") else "") + "</a:ln>"


def geom(g, b):
    kind = g[0]
    if kind == "round":
        r = min(.5, g[1] / max(.01, min(b[2], b[3])))
        return f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {round(r * 100000)}"/></a:avLst></a:prstGeom>' if r > .001 else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
    if kind == "oval":
        return '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
    pt = lambda x, y: f'<a:pt x="{e(x - b[0])}" y="{e(y - b[1])}"/>'
    o = ""
    for c, *v in g[1]:  # 절대 좌표의 M, L, C, Z
        o += "<a:close/>" if c == "Z" else {"M": "<a:moveTo>", "L": "<a:lnTo>", "C": "<a:cubicBezTo>"}[c] + "".join(pt(v[i], v[i + 1]) for i in range(0, len(v), 2)) + {"M": "</a:moveTo>", "L": "</a:lnTo>", "C": "</a:cubicBezTo>"}[c]
    return f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{max(1, e(b[2]))}" h="{max(1, e(b[3]))}">{o}</a:path></a:pathLst></a:custGeom>'


# Microsoft 365의 클라우드 글꼴. 글꼴이 없는 PC에서도 인터넷에 연결된 PowerPoint가 스스로 내려받는다. 뒤의 값은 못 받았을 때 비슷한 고딕을 고르게 하는 정보다
FONT = "Microsoft GothicNeo"
FACE = f'typeface="{FONT}" panose="020B0500000101010101" pitchFamily="34" charset="-127"'
ASC = .8  # 줄 높이를 고정했을 때 줄 위에서 글자 밑선까지의 비율 (PowerPoint에서 잰 값)


def paras(lines, al):
    """lines: [{b: 밑선 y, runs: [{t, fs, w, c, sp}]}]. 줄마다 HTML의 밑선 높이에 맞춘다. (XML, 첫 줄 위쪽 y)를 준다"""
    out, prev = "", None
    pt = lambda v: round(v * .75) / .75
    size = [max(r["fs"] for r in l["runs"]) for l in lines]
    for k, l in enumerate(lines):
        L = int(size[k] * .9 + .001) / .75  # 글자 크기의 1.2배를 넘으면 PowerPoint가 밑선을 위로 올린다. 1포인트 단위로 내려 맞춘다
        if prev is None:
            top, bef = l["b"] - ASC * L, 0
            base = l["b"]
        else:
            gap = l["b"] - base  # base: 실제로 놓인 앞줄 밑선. 반올림 오차가 쌓이지 않는다
            bef = pt(gap - (1 - ASC) * prev - ASC * L)
            if bef < 0:
                L = pt(max(size[k] * .8, L + bef / ASC))
                bef = max(0, pt(gap - (1 - ASC) * prev - ASC * L))
            base += (1 - ASC) * prev + bef + ASC * L
        prev = L
        rs = ""
        for r in l["runs"]:
            bold = ' b="1"' if r["w"] >= 600 else ' b="0"'
            sp = f' spc="{round(r["sp"] * 75)}"' if abs(r.get("sp", 0)) > .05 else ""
            rs += f'<a:r><a:rPr lang="ko-KR" altLang="en-US" sz="{round(r["fs"] * 75)}"{bold}{sp} dirty="0"><a:solidFill>{color(r["c"])}</a:solidFill><a:latin {FACE}/><a:ea {FACE}/><a:cs {FACE}/></a:rPr><a:t>{escape(r["t"])}</a:t></a:r>'
        out += f'<a:p><a:pPr marL="0" indent="0" algn="{al}"><a:lnSpc><a:spcPts val="{round(L * 75)}"/></a:lnSpc><a:spcBef><a:spcPts val="{round(bef * 75)}"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft><a:buNone/></a:pPr>{rs}</a:p>'
    return out, top


def body(lines, al, b, x, r=0):
    """도형 b 안에 글자를 넣는 txBody. x: 왼쪽 맞춤이면 글자 시작 x, r: 둥근 모서리 반지름"""
    if not lines:
        return ""
    if INK:
        return INK.lay(lines, al, b, x)
    p, top = paras(lines, al)
    k = min(r, b[2] / 2, b[3] / 2) * (1 - 2 ** -.5)  # 둥근 사각형은 모서리만큼 안쪽에서 글자 자리가 시작된다
    ins = {"l": (max(0, x - b[0] - k), 0), "r": (0, max(0, b[0] + b[2] - x - k)), "ctr": (0, 0)}[al]
    return f'<p:txBody><a:bodyPr wrap="none" lIns="{e(ins[0])}" tIns="{e(max(0, top - b[1] - k) if r else top - b[1])}" rIns="{e(ins[1])}" bIns="0" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/>{p}</p:txBody>'


def shape(pg, name, b, g=("round", 0), f=None, s=None, tx="", ph="", desc="", go=0):
    """go: 누르면 옮겨 갈 슬라이드 번호"""
    if isinstance(tx, dict):
        return inked(pg, name, b, g, f, s, tx, ph)
    i = pg.nid()
    link = f'<a:hlinkClick r:id="{pg.go.setdefault(go, f"rIdGo{go}")}" action="ppaction://hlinksldjump"/>' if go else ""
    box = ' txBox="1"' if tx and not f and not s and not ph else ""
    pg.xml.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{q(name)}"{" descr=" + chr(34) + q(desc) + chr(34) if desc else ""}>{link}</p:cNvPr><p:cNvSpPr{box}/><p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:spPr>{xfrm(b)}{geom(g, b)}{fill(f)}{line(s)}</p:spPr>{tx}</p:sp>')
    return i


# ───────── 글자를 도형으로 ─────────
class Glyphs:
    """Pretendard의 글자 윤곽. 글꼴이 없는 PC에서도 HTML과 같은 모양으로 보이게 글자를 도형으로 바꾼다. fonttools, brotli, skia-pathops가 필요하다"""
    U = 20  # 1픽셀을 나누는 수. 좌표를 0.05픽셀 단위의 정수로 적는다

    def __init__(self, files):
        """files: {굵기: woff2 경로}"""
        from fontTools.ttLib import TTFont
        self.f = {w: TTFont(p) for w, p in files.items()}
        self.gs = {w: f.getGlyphSet() for w, f in self.f.items()}
        self.map = {w: f.getBestCmap() for w, f in self.f.items()}
        self.em = {w: f["head"].unitsPerEm for w, f in self.f.items()}
        self.memo = {}

    def weight(self, w):
        return min(self.f, key=lambda v: abs(v - w))

    def glyph(self, ch, w):
        """(명령 목록, 폭). 겹친 윤곽은 하나로 합쳐, 겹친 자리가 비어 보이지 않게 한다"""
        if (ch, w) not in self.memo:
            import pathops
            assert ord(ch) in self.map[w], f"Pretendard에 없는 글자: {ch!r}"
            n, p = self.map[w][ord(ch)], pathops.Path()
            self.gs[w][n].draw(p.getPen(glyphSet=self.gs[w]))
            p.simplify(fix_winding=True)
            self.memo[ch, w] = [(int(v), q) for v, q in p], self.gs[w][n].width
        return self.memo[ch, w]

    def lay(self, lines, al, b, x):
        """글자마다 (색, 글자, 윤곽을 그릴 자리)를 정한다. g가 있으면 HTML에서 잰 x를 그대로 쓰고, 없으면 글꼴의 폭으로 늘어놓는다"""
        out = []
        for l in lines:
            if l.get("g"):
                out += [(tuple(f["c"]), ch, self.weight(f["w"]), f["fs"], cx, l["b"] + f["db"]) for f in l["g"] for cx, ch in f["ch"]]
                continue
            row, at = [], 0
            for r in l["runs"]:
                w = self.weight(r["w"])
                for ch in r["t"]:
                    row.append((tuple(r["c"]), ch, w, r["fs"], at))
                    at += self.glyph(ch, w)[1] / self.em[w] * r["fs"] + r.get("sp", 0)
            x0 = {"l": x, "r": x - at, "ctr": b[0] + (b[2] - at) / 2}[al]
            out += [(c, ch, w, fs, x0 + v, l["b"]) for c, ch, w, fs, v in row if ch.strip()]
        return {"ink": out, "t": " ".join("".join(r["t"] for r in l["runs"]).strip() for l in lines)}

    def path(self, chars, b):
        """상자 b 안의 좌표로 적은 윤곽. 글자마다 path를 나눠, 붙은 글자끼리 겹쳐도 비지 않는다"""
        W0, H0, o = max(1, round(b[2] * self.U)), max(1, round(b[3] * self.U)), ""
        tag = {0: ("moveTo", 0), 1: ("lnTo", 1), 2: ("quadBezTo", 1), 4: ("cubicBezTo", 1)}
        for _, ch, w, fs, x, y in chars:
            z, x0, y0, s = fs / self.em[w] * self.U, (x - b[0]) * self.U, (y - b[1]) * self.U, ""
            for v, q in self.glyph(ch, w)[0]:
                if v not in tag:
                    s += "<a:close/>"
                    continue
                t = tag[v][0]
                s += f"<a:{t}>" + "".join(f'<a:pt x="{round(x0 + p * z)}" y="{round(y0 - r * z)}"/>' for p, r in q) + f"</a:{t}>"
            o += f'<a:path w="{W0}" h="{H0}">{s}</a:path>'
        return f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst>{o}</a:pathLst></a:custGeom>'

    def box(self, chars):
        """글자가 실제로 그려지는 범위"""
        X, Y = [], []
        for _, ch, w, fs, x, y in chars:
            z = fs / self.em[w]
            for _, q in self.glyph(ch, w)[0]:
                X += [x + p * z for p, _ in q]
                Y += [y - r * z for _, r in q]
        return [min(X), min(Y), max(X) - min(X), max(Y) - min(Y)]


def ink_shape(pg, name, chars, b, desc=""):
    i = pg.nid()
    pg.xml.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{q(name)}" descr="{q(desc)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm(b)}{INK.path(chars, b)}{fill(chars[0][0])}<a:ln><a:noFill/></a:ln></p:spPr></p:sp>')
    pg.ink.add(i)
    return i


def slide_title(pg, text):
    """화면 밖(위쪽)에 두는 제목. 슬라이드 목록과 화면 읽기 프로그램에만 쓰이고 발표 화면에는 보이지 않는다"""
    i = pg.nid()
    pg.xml.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="제목(목록용)"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr>{xfrm([0, -44, 1280, 24])}</p:spPr><p:txBody><a:bodyPr wrap="none" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:r><a:rPr lang="ko-KR" altLang="en-US" sz="1000" b="0" dirty="0"/><a:t>{escape(text)}</a:t></a:r></a:p></p:txBody></p:sp>')


def inked(pg, name, b, g, f, s, tx, ph):
    """글자를 윤곽 도형으로 그린다. 칸이나 색이 여럿이면 한 묶음으로 만든다"""
    if ph:
        slide_title(pg, tx["t"])
    start, by = len(pg.xml), {}
    for c in tx["ink"]:
        by.setdefault(c[0], []).append(c)
    ids = [shape(pg, "칸", b, g, f, s)] if f or s else []
    for k, chars in enumerate(by.values()):
        t = INK.box(chars)
        inside = t[0] >= b[0] and t[1] >= b[1] and t[0] + t[2] <= b[0] + b[2] and t[1] + t[3] <= b[1] + b[3]
        ids.append(ink_shape(pg, name if len(by) == 1 and not ids else "글자", chars, b if inside and not f and not s else t, tx["t"] if k == 0 else ""))
    if len(ids) == 1:
        return ids[0]
    return group(pg, name, b, start)


def picture(pg, name, b, data, g=("round", 0), alpha=1, desc="", s=None):
    i, r = pg.nid(), pg.img(data)
    fix = f'<a:alphaModFix amt="{round(alpha * 100000)}"/>' if alpha < 1 else ""
    pg.xml.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{q(name)}" descr="{q(desc)}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{r}">{fix}</a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(b)}{geom(g, b)}{line(s) if s else ""}</p:spPr></p:pic>')
    return i


def video(pg, name, b, data, poster, g=("round", 0), desc=""):
    """소리 없는 영상. 누르지 않아도 ppt.py가 정한 시각에 스스로 재생된다. poster는 멈춘 화면과 PDF에 보이는 그림"""
    i, r, f = pg.nid(), pg.img(poster), pg.deck.image(data)
    pg.rel[f] = f"rIdVid{i}"
    media = f'<p:extLst><p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}"><p14:media xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" r:embed="rIdMed{i}"/></p:ext></p:extLst>'
    pg.xml.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{q(name)}" descr="{q(desc)}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr><a:videoFile r:link="rIdVid{i}"/>{media}</p:nvPr></p:nvPicPr><p:blipFill><a:blip r:embed="{r}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(b)}{geom(g, b)}</p:spPr></p:pic>')
    pg.vid.append((i, f))
    return i


def group(pg, name, b, start):
    """start 뒤에 넣은 도형을 한 묶음으로 만든다"""
    i = pg.nid()
    pg.grp.add(i)
    inner = "".join(pg.xml[start:])
    del pg.xml[start:]
    x, y, w, h = b
    pg.xml.append(f'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="{i}" name="{q(name)}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/><a:chOff x="{e(x)}" y="{e(y)}"/><a:chExt cx="{e(w)}" cy="{e(h)}"/></a:xfrm></p:grpSpPr>{inner}</p:grpSp>')
    return i


# ───────── 움직임 ─────────
class T:
    """번호가 나중에 매겨지는 시간 노드. @ 자리에 번호가 들어간다"""
    tgt = staticmethod(lambda s: f'<p:tgtEl><p:spTgt spid="{s}"/></p:tgtEl>')

    @staticmethod
    def beh(s, attr, dur, x="", d=0, more=""):
        a = "".join(f"<p:attrName>{n}</p:attrName>" for n in ([attr] if attr else []))
        return f'<p:cBhvr{more}><p:cTn id="@" dur="{dur}"{x}><p:stCondLst><p:cond delay="{round(d)}"/></p:stCondLst></p:cTn>{T.tgt(s)}{f"<p:attrNameLst>{a}</p:attrNameLst>" if a else ""}</p:cBhvr>'

    show = staticmethod(lambda s, d=0: f'<p:set>{T.beh(s, "style.visibility", 1, " fill=" + chr(34) + "hold" + chr(34), d)}<p:to><p:strVal val="visible"/></p:to></p:set>')
    hide = staticmethod(lambda s, d=0: f'<p:set>{T.beh(s, "style.visibility", 1, " fill=" + chr(34) + "hold" + chr(34), d)}<p:to><p:strVal val="hidden"/></p:to></p:set>')
    filt = staticmethod(lambda s, f, dur, d=0, io="in": f'<p:animEffect transition="{io}" filter="{f}">{T.beh(s, "", round(dur), "", d)}</p:animEffect>')

    @staticmethod
    def keys(s, attr, ks, dur, d=0, x=""):
        """ks: [(0~1 시각, 값)]. 값은 숫자(절대값)나 '#ppt_x+0.1' 같은 식"""
        v = lambda n: f'<p:strVal val="{q(n)}"/>' if isinstance(n, str) else f'<p:fltVal val="{n:.6f}"/>'
        return f'<p:anim calcmode="lin" valueType="num">{T.beh(s, attr, round(dur), " fill=" + chr(34) + "hold" + chr(34) + x, d, " additive=" + chr(34) + "base" + chr(34))}<p:tavLst>' + "".join(f'<p:tav tm="{round(t * 100000)}"><p:val>{v(n)}</p:val></p:tav>' for t, n in ks) + "</p:tavLst></p:anim>"

    @staticmethod
    def paint(s, c, attr="fillcolor", more=""):
        """색을 바로 바꾼다. 나타내기(show)보다 앞에 두면 처음부터 그 색으로 보인다"""
        h = "%02X%02X%02X" % tuple(round(v) for v in c[:3])
        return f'<p:set>{T.beh(s, attr, 1, " fill=" + chr(34) + "hold" + chr(34), 0, more)}<p:to><p:clrVal><a:srgbClr val="{h}"/></p:clrVal></p:to></p:set>'

    @staticmethod
    def tint(s, c, dur, d=0, attr="fillcolor", x="", more=""):
        h = "%02X%02X%02X" % tuple(round(v) for v in c[:3])
        return f'<p:animClr clrSpc="rgb" dir="cw">{T.beh(s, attr, round(dur), " fill=" + chr(34) + "hold" + chr(34) + x, d, more)}<p:to><a:srgbClr val="{h}"/></p:to></p:animClr>'


def timing(pg):
    """pg.fx: [(단계, 시작 ms, 분류, (프리셋 번호, 방향), 도형 id, 자식 XML, 추가 속성, 글자별 ms)]"""
    if not pg.fx:
        return ""
    pg.bld = {s: bg or s in pg.ink for s, bg in pg.bld.items() if s not in pg.grp} | {s: True for s in pg.ink}
    out, nth = "", {}  # 같은 도형의 두 번째 효과부터는 묶음 번호(grpId)를 올려야 처음에 숨는 상태가 유지된다
    for st in sorted({f[0] for f in pg.fx}):
        fx, inner = [f for f in pg.fx if f[0] == st], ""
        for n, (_, d, cls, pre, s, ch, attr, it) in enumerate(fx):
            node = "withEffect" if st == 0 or n else "clickEffect"
            nth[s] = nth.get(s, -1) + 1
            grp = f' grpId="{nth[s]}"' if s in pg.bld else ""
            itx = f'<p:iterate type="lt"><p:tmAbs val="{it}"/></p:iterate>' if it else ""
            inner += f'<p:par><p:cTn id="@" presetID="{pre[0]}" presetClass="{cls}" presetSubtype="{pre[1]}"{attr} fill="hold"{grp} nodeType="{node}"><p:stCondLst><p:cond delay="{round(d)}"/></p:stCondLst>{itx}<p:childTnLst>{ch}</p:childTnLst></p:cTn></p:par>'
        auto = '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if st == 0 else ""
        out += f'<p:par><p:cTn id="@" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>{auto}</p:stCondLst><p:childTnLst><p:par><p:cTn id="@" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
    ev = lambda k, t: f'<p:{k}CondLst><p:cond evt="{t}" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:{k}CondLst>'
    media = "".join(f'<p:video><p:cMediaNode vol="0" mute="1"><p:cTn id="@" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{i}"/></p:tgtEl></p:cMediaNode></p:video>' for i, _ in pg.vid)
    x = f'<p:timing><p:tnLst><p:par><p:cTn id="@" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="@" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{out}</p:childTnLst></p:cTn>{ev("prev", "onPrev")}{ev("next", "onNext")}</p:seq>{media}</p:childTnLst></p:cTn></p:par></p:tnLst>'
    n = iter(range(1, 10 ** 7))
    x = re.sub(r'id="@"', lambda _: f'id="{next(n)}"', x)
    b = "".join(f'<p:bldP spid="{s}" grpId="{g}"{" animBg=" + chr(34) + "1" + chr(34) if bg else ""}/>' for s, bg in pg.bld.items() for g in range(nth.get(s, -1) + 1))
    return x + (f"<p:bldLst>{b}</p:bldLst>" if b else "") + "</p:timing>"


# ───────── 묶어 쓰기 ─────────
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
TREE = '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'


def theme(name):
    # 발표용의 화면 글자는 모두 Pretendard 모양의 도형이라, 이 글꼴은 발표자 노트에만 쓰인다
    f = f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface=""/><a:font script="Hang" typeface="{FONT}"/>'
    fl = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    return HEAD + f'<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="{name}"><a:themeElements><a:clrScheme name="{name}">' + "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in THEME.items()) + f'</a:clrScheme><a:fontScheme name="{name}"><a:majorFont>{f}</a:majorFont><a:minorFont>{f}</a:minorFont></a:fontScheme><a:fmtScheme name="Office"><a:fillStyleLst>{fl * 3}</a:fillStyleLst><a:lnStyleLst>' + f'<a:ln w="9525">{fl}</a:ln>' * 3 + "</a:lnStyleLst><a:effectStyleLst>" + "<a:effectStyle><a:effectLst/></a:effectStyle>" * 3 + f"</a:effectStyleLst><a:bgFillStyleLst>{fl * 3}</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>"


def save(deck, path, layouts, slides, sections):
    """layouts: [(이름, 바탕 scheme 색, Page)], slides: [(Page, 레이아웃 번호, 전환 XML, 노트, 숨김)], sections: [(이름, [슬라이드 번호])]"""
    A, D = deck.add, deck
    clr = '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
    bg = lambda c: f'<p:bg><p:bgPr><a:solidFill><a:schemeClr val="{c}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
    ph = lambda i, t, n, b: f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{n}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="{t}"/></p:nvPr></p:nvSpPr><p:spPr>{xfrm(b)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:r><a:rPr lang="ko-KR"/><a:t>제목</a:t></a:r></a:p></p:txBody></p:sp>'
    lv = lambda n, sz, b: f'<a:lvl{n}pPr marL="0" algn="l"><a:buNone/><a:defRPr sz="{sz}" b="{b}"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/></a:defRPr></a:lvl{n}pPr>'
    n = len(layouts)
    A("ppt/slideMasters/slideMaster1.xml", HEAD + f'<p:sldMaster {NS}><p:cSld>{bg("bg1")}<p:spTree>{TREE}{ph(2, "title", "제목", TITLE)}</p:spTree></p:cSld>{clr}<p:sldLayoutIdLst>' + "".join(f'<p:sldLayoutId id="{2147483649 + k}" r:id="rId{k + 1}"/>' for k in range(n)) + f'</p:sldLayoutIdLst><p:txStyles><p:titleStyle>{lv(1, 3450, 1)}</p:titleStyle><p:bodyStyle>{lv(1, 1500, 0)}</p:bodyStyle><p:otherStyle>{lv(1, 1500, 0)}</p:otherStyle></p:txStyles></p:sldMaster>', CT + "presentationml.slideMaster+xml")
    D.rels("ppt/slideMasters/slideMaster1.xml", [(f"rId{k + 1}", "slideLayout", f"../slideLayouts/slideLayout{k + 1}.xml") for k in range(n)] + [(f"rId{n + 1}", "theme", "../theme/theme1.xml")])
    A("ppt/theme/theme1.xml", theme("SemINU 보완본"), CT + "theme+xml")
    imgs = lambda pg: [(r, "video" if f.endswith("mp4") else "image", f"../media/{f}") for f, r in pg.rel.items()] + [(f"rIdMed{i}", "http://schemas.microsoft.com/office/2007/relationships/media", f"../media/{f}") for i, f in pg.vid]
    for k, (name, c, pg) in enumerate(layouts):
        f = f"ppt/slideLayouts/slideLayout{k + 1}.xml"
        A(f, HEAD + f'<p:sldLayout {NS} type="titleOnly" preserve="1"><p:cSld name="{q(name)}">{bg(c)}<p:spTree>{TREE}{"".join(pg.xml)}{ph(900, "title", "제목", TITLE)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>', CT + "presentationml.slideLayout+xml")
        D.rels(f, [("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")] + imgs(pg))
    A("ppt/theme/theme2.xml", theme("노트"), CT + "theme+xml")
    nph = lambda i, t, b, x="", tb="": f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{t}"/><p:cNvSpPr><a:spLocks noGrp="1"{" noChangeAspect=" + chr(34) + "1" + chr(34) if t == "sldImg" else ""}/></p:cNvSpPr><p:nvPr><p:ph type="{t}"{x}/></p:nvPr></p:nvSpPr><p:spPr>{b}</p:spPr>{tb}</p:sp>'
    im = '<a:xfrm><a:off x="685800" y="1143000"/><a:ext cx="5486400" cy="3086100"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
    nb = '<a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
    A("ppt/notesMasters/notesMaster1.xml", HEAD + f'<p:notesMaster {NS}><p:cSld>{bg("bg1")}<p:spTree>{TREE}{nph(2, "sldImg", im, " idx=" + chr(34) + "2" + chr(34))}{nph(3, "body", nb, " idx=" + chr(34) + "3" + chr(34), "<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang=" + chr(34) + "ko-KR" + chr(34) + "/><a:t>대본</a:t></a:r></a:p></p:txBody>")}</p:spTree></p:cSld>{clr}<p:notesStyle><a:lvl1pPr marL="0" algn="l"><a:defRPr sz="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/></a:defRPr></a:lvl1pPr></p:notesStyle></p:notesMaster>', CT + "presentationml.notesMaster+xml")
    D.rels("ppt/notesMasters/notesMaster1.xml", [("rId1", "theme", "../theme/theme2.xml")])
    for k, (pg, lay, tr, note, hid) in enumerate(slides, 1):
        f = f"ppt/slides/slide{k}.xml"
        A(f, HEAD + f'<p:sld {NS} xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"{' show="0"' if hid else ""}><p:cSld><p:spTree>{TREE}{"".join(pg.xml)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>{tr}{timing(pg)}</p:sld>', CT + "presentationml.slide+xml")
        D.rels(f, [("rId1", "slideLayout", f"../slideLayouts/slideLayout{lay + 1}.xml"), ("rId2", "notesSlide", f"../notesSlides/notesSlide{k}.xml")] + [(r, "slide", f"slide{t}.xml") for t, r in pg.go.items()] + imgs(pg))
        t = "".join(f'<a:p><a:r><a:rPr lang="ko-KR" altLang="en-US"/><a:t>{escape(x)}</a:t></a:r></a:p>' for x in note.split("\n"))
        A(f"ppt/notesSlides/notesSlide{k}.xml", HEAD + f'<p:notes {NS}><p:cSld><p:spTree>{TREE}{nph(2, "sldImg", "")}{nph(3, "body", "", " idx=" + chr(34) + "1" + chr(34), f"<p:txBody><a:bodyPr/><a:lstStyle/>{t}</p:txBody>")}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>', CT + "presentationml.notesSlide+xml")
        D.rels(f"ppt/notesSlides/notesSlide{k}.xml", [("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"), ("rId2", "slide", f"../slides/slide{k}.xml")])
    rel = [("rId1", "slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", "notesMaster", "notesMasters/notesMaster1.xml"), ("rId3", "theme", "theme/theme1.xml"), ("rId4", "presProps", "presProps.xml"), ("rId5", "viewProps", "viewProps.xml"), ("rId6", "tableStyles", "tableStyles.xml")]
    rel += [(f"rIdS{k}", "slide", f"slides/slide{k}.xml") for k in range(1, len(slides) + 1)]
    gid = lambda s: "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, s)).upper() + "}"
    sec = "".join(f'<p14:section name="{q(t)}" id="{gid(t)}"><p14:sldIdLst>' + "".join(f'<p14:sldId id="{255 + k}"/>' for k in ks) + "</p14:sldIdLst></p14:section>" for t, ks in sections)
    A("ppt/presentation.xml", HEAD + f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>' + "".join(f'<p:sldId id="{255 + k}" r:id="rIdS{k}"/>' for k in range(1, len(slides) + 1)) + f'</p:sldIdLst><p:sldSz cx="{e(W)}" cy="{e(H)}"/><p:notesSz cx="6858000" cy="9144000"/>' + (f'<p:extLst><p:ext uri="{{521415D9-36F7-43E2-AB2F-B90AF26B5E84}}"><p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">{sec}</p14:sectionLst></p:ext></p:extLst>' if sec else "") + "</p:presentation>", CT + "presentationml.presentation.main+xml")
    D.rels("ppt/presentation.xml", rel)
    A("ppt/presProps.xml", HEAD + f'<p:presentationPr {NS}><p:showPr showNarration="1"><p:present/><p:sldAll/><p:penClr><a:srgbClr val="C83C08"/></p:penClr><p:extLst><p:ext uri="{{2FDB2607-1784-4EEB-B798-7EB5836EED8A}}"><p14:showMediaCtrls xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" val="0"/></p:ext></p:extLst></p:showPr></p:presentationPr>', CT + "presentationml.presProps+xml")
    A("ppt/viewProps.xml", HEAD + f"<p:viewPr {NS}/>", CT + "presentationml.viewProps+xml")
    A("ppt/tableStyles.xml", HEAD + '<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>', CT + "presentationml.tableStyles+xml")
    A("docProps/core.xml", HEAD + f'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(deck.title)}</dc:title><dc:creator>SemINU</dc:creator></cp:coreProperties>', "application/vnd.openxmlformats-package.core-properties+xml")
    A("docProps/app.xml", HEAD + '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application></Properties>', CT + "extended-properties+xml")
    A("_rels/.rels", HEAD + f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{REL}officeDocument" Target="ppt/presentation.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="{REL}extended-properties" Target="docProps/app.xml"/></Relationships>')
    types = HEAD + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + "".join(f'<Default Extension="{x}" ContentType="{t}"/>' for x, t in (("rels", "application/vnd.openxmlformats-package.relationships+xml"), ("xml", "application/xml"), ("png", "image/png"), ("jpeg", "image/jpeg"), ("mp4", "video/mp4"))) + "".join(f'<Override PartName="/{n}" ContentType="{t}"/>' for n, t in deck.over) + "</Types>"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        for name, data in deck.parts.items():
            z.writestr(name, data, zipfile.ZIP_STORED if name.endswith((".png", ".jpeg", ".mp4")) else zipfile.ZIP_DEFLATED)
    path.write_bytes(buf.getvalue())
