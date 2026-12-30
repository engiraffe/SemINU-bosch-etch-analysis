"""보완본 V1.0.0(1~27번과 숨긴 질의응답 서른다섯 쪽)을 만든다. 실행: python SemINU_Presentation/보완본/source/build.py  (표준 라이브러리만 사용)

출력: ../SEMINU_보완본_V1.0.0_공개본.html   인터넷 없이 파일 하나로 열린다.
입력: 이 폴더의 part1~6.js, part1~6.css, frame.css(화면 틀), common.js(공통 함수), engine.js(화면 엔진), style.css, data.json, jobs.json(기업별 직무 근거), team.json(역할과 전공)
      asset/그림, asset/글꼴
여섯 파트는 같은 이름의 함수와 스타일을 다르게 쓴다. 그래서 코드는 파트마다 { } 로 감싸고, 스타일은 그 파트의 화면에만 적용한다.
"""
import base64
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent
PIC, FONT = H / "asset" / "그림", H / "asset" / "글꼴"
OUT = H.parent / "SEMINU_보완본_V1.0.0_공개본.html"
ZOOM = (1.025, -16, -10)  # 본문 배율, 가로 이동, 세로 이동(픽셀, 1280×720 기준)
PARTS = {1: "MYLINK", 2: "MYLINK", 3: "LINK53", 4: "MYLINK", 6: "MYLINK", 5: "MYLINK"}  # 파트 번호: 장면을 잇는 움직임의 이름
read = lambda p: p.read_text(encoding="utf-8")
uri = lambda p, mime: f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
DATA = json.loads(read(H / "data.json"))


def cut(text, a, b):
    assert text.count(a) == 1 and text.count(b) >= 1, (a, b)
    return text[text.index(a):text.index(b, text.index(a))]


def fill(m):  # {{flags}}는 얕아진 21장의 자리, {{calc}} {{loss}}는 확정 수치, 나머지는 그림(화면용 사진을 먼저 찾는다)
    k = m[1]
    if k == "flags":
        flags = "".join(str(r[3]) for r in DATA["w"])
        assert (len(flags), flags.count("1")) == (88, 21)
        return flags
    if k == "jobs":
        return read(H / "jobs.json").strip()
    if k == "team":
        return read(H / "team.json").strip()
    return f'{DATA["v"][k]:.3f}' if k in ("calc", "loss") else uri(PIC / f"{k}.webp", "image/webp")


def scoped(css, n):  # 선택자 끝에 :where(.prtN *)를 붙인다. 우선순위는 그대로이고 적용 범위만 그 파트로 줄어든다
    css, out, pos = re.sub(r"/\*.*?\*/", "", css, flags=re.S), [], 0
    while (a := css.find("{", pos)) >= 0:
        sel, depth, b = css[pos:a].strip(), 1, a + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[b], 0)
            b += 1
        if not sel.startswith("@"):
            sel = ",".join(re.sub(r"(::?(?:before|after))?$", rf":where(.prt{n} *)\1", s.strip(), count=1) for s in sel.split(","))
        out.append(sel + css[a:b])
        pos = b
    assert not css[pos:].strip()
    return "\n".join(out)


common = read(H / "common.js").replace("/*DATA*/null", read(H / "data.json").strip())
scenes = "const PARTLINK={};\n" + "\n".join(
    "{const from=S.length;\n" + re.sub(r"\{\{(\w+)\}\}", fill, read(H / f"part{n}.js")) + f"\nObject.assign(PARTLINK,{link});S.slice(from).forEach(s=>s.prt={n})}}" for n, link in PARTS.items()) + """
// part6의 장면(at이 있는 것)을 제자리에 끼우고, 떨어진 두 장면을 잇던 움직임은 뺀다
{const add=S.filter(s=>s.at!=null),old=S.filter(s=>s.at==null),L={...PARTLINK};S.splice(0,S.length,...old.flatMap((s,k)=>[...add.filter(a=>a.at===k),s]));
for(const k in L){const [a,b]=k.split(">").map(n=>S.indexOf(old[n-1]));delete PARTLINK[k];L[k].to=b-a===1?`${a+1}>${b+1}`:""}
for(const k in L)if(L[k].to)PARTLINK[L[k].to]=L[k]}""" + "\nconst MAIN=S.filter(s=>!s.hid).length;"
engine = read(H / "engine.js")
a = "${s.tone?' t-'+s.tone:''}"
assert engine.count(a) == 1
engine = engine.replace(a, a + " prt${s.prt}")
a = "Math.round(stage.clientWidth*(devicePixelRatio||1))"  # 본문을 키운 만큼 캔버스도 촘촘하게 그려 흐려지지 않게 한다
assert engine.count(a) == 1
engine = engine.replace(a, f"Math.round(stage.clientWidth*(devicePixelRatio||1)*{ZOOM[0]})")
# 숨긴 쪽(hid)은 발표 순서, 쪽 번호, 진행 막대, 시간에서 뺀다. Q를 누르거나 마지막 화면의 로고를 누르면 열린다
# 질의응답 안에서 숫자를 누르면 그 질문으로 간다. 10~36은 첫 숫자를 누르고 1.5초 안에 다음 숫자를 누른다
for a, b in (
        ('.textContent=n+1})', '.textContent=s.hid?"Q"+(n+1-MAIN):n+1})'),
        ('const all=S.reduce((a,e)=>a+e.steps,0),done=S.slice(0,i).reduce((a,e)=>a+e.steps,0)+st+1;', 'const M=S.slice(0,MAIN),all=M.reduce((a,e)=>a+e.steps,0),done=s.hid?0:M.slice(0,i).reduce((a,e)=>a+e.steps,0)+st+1;'),
        ('const total=S.reduce(', 'const total=S.slice(0,MAIN).reduce('),
        ('`${i+1}. ${S[i].name}', '`${S[i].hid?"":i+1+". "}${S[i].name}'),
        ('return true}return go(i+1,{link:true})}', 'return true}return i!==MAIN-1&&go(i+1,{link:true})}'),
        ('if(i===S.length-1&&st===s.steps-1', 'if(i===MAIN-1&&st===s.steps-1'),
        ('title="${s.name}">${n+1}</button>', 'title="${s.name}">${s.hid?"Q"+(n+1-MAIN):n+1}</button>'),
        ('play(0);next()};stage.oncontextmenu', 'const G=e.target.closest("[data-go]");if(G){play(0);go(MAIN+ +G.dataset.go);return}if(e.target.closest(".logo")&&i>=MAIN-1){play(0);qna();return}play(0);next()};const qna=()=>i<MAIN?go(MAIN):jumpTo(MAIN-1,9);stage.oncontextmenu'),
        ('play(0);jumpTo(S.length-1,9)}else if', 'play(0);jumpTo(MAIN-1,9)}else if(e.code==="KeyQ"){play(0);qna()}else if(i>=MAIN&&/^[0-9]$/.test(k)){const T=performance.now(),two=T-qna.t<1500&&qna.d>0&&MAIN+qna.d*10+ +k<=S.length,q=two?qna.d*10+ +k:+k;qna.d=q;qna.t=T;if(q&&MAIN+q<=S.length){play(0);go(MAIN+q-1)}}else if')):
    assert engine.count(a) == 1, a
    engine = engine.replace(a, b)
assert "</script" not in common + scenes + engine
style = read(H / "style.css") + "\n" + "\n".join(scoped(read(H / f"part{n}.css"), n) for n in PARTS) + f"\n:root{{--zk:{ZOOM[0]};--zx:{ZOOM[1] / 10}rem;--zy:{ZOOM[2] / 10}rem}}\n" + read(H / "frame.css")
assert style.count('"Malgun Gothic",') == 2
style = style.replace('"Malgun Gothic",', "")  # 쓰는 글자는 모두 파일에 넣은 Pretendard에 있다
font = "".join(f'@font-face{{font-family:Pretendard;font-weight:{w};font-display:block;src:url({uri(FONT / f"Pretendard-{w}.woff2", "font/woff2")}) format("woff2")}}' for w in (400, 600, 700))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>SemINU | 반도체공정기술 직무분석 보완본 V1.0.0 공개본</title>
<!-- 자동 생성 파일. 직접 고치지 말고 보완본/source 폴더의 소스를 고친 뒤 build.py를 실행한다. -->
<!-- Pretendard 1.3.9 (KS X 1001 subset, unmodified), Copyright (c) 2021 Kil Hyung-jin, with Reserved Font Name Pretendard. SIL Open Font License 1.1: https://openfontlicense.org -->
<style>{font}
{style}</style></head><body>
<div id="stage"><div id="scenes"></div><canvas id="dots"></canvas><div id="fly"></div><div id="hd"><div class="logo">Sem<b>INU</b></div><div class="part" id="part"></div></div><div id="pg"></div></div><nav id="nav"></nav>
<script>{common}
{scenes}</script>
<script>{engine}
Object.keys(LINK).forEach(k=>delete LINK[k]);Object.assign(LINK,PARTLINK);</script></body></html>
""", encoding="utf-8", newline="\n")
print("저장:", OUT.name, OUT.stat().st_size // 1024, "KB")
