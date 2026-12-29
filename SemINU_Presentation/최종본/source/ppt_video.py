"""매 순간 새로 그리는 그림(플라즈마, 구멍이 깊어지는 모습, 센서 기록)을 PPT용 영상으로 만든다. ppt.py보다 먼저 실행한다. Microsoft Edge가 필요하다.
실행: uv run --no-project --with websocket-client --with av --with pillow python SemINU_Presentation/최종본/source/ppt_video.py

HTML의 그리기 코드(장면의 hook)를 시각만 정해 주고 그대로 불러 한 장씩 뽑는다. 그림의 내용은 HTML과 같다.
출력: asset/영상/쪽-단계-번호.mp4 와 마지막 장면 .jpg. 설명이 끝난 뒤에도 20초쯤 더 움직이고 마지막 모습으로 멈춘다.
part1.js, part2.js, part3.js의 그림을 고치면 build.py 다음에 다시 실행한다.
"""
import base64
import io
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
HTML = HERE.parent / "SEMINU_최종본_V1.1.9_공개본.html"
OUT = HERE / "asset" / "영상"
CARD, WHITE = "#f3f4f7", "#fff"
FPS, HEAD = 30, .25  # HEAD: 쪽이 서서히 바뀌는 동안 흘러간 시간. ppt.py의 다른 움직임과 맞춘다
# (장면, 단계): [길이(초), 띠를 그리는가, [(자리 [x, y, 너비, 높이], 바탕색, 모서리 반지름, 나타나는 시각)]]  장면과 단계는 0부터, 좌표는 1280×720 원래 좌표
CLIPS = {
    (4, 0): [28, 0, [([490, 236, 712, 330], CARD, 0, .2)]],
    (10, 0): [28, 0, [([612, 216, 204, 230], CARD, 14, 1.3)]],
    (11, 0): [24, 0, [([352, 222, 458, 52], CARD, 0, .3), ([92, 342, 486, 200], CARD, 0, 1.9), ([680, 342, 486, 200], CARD, 0, 2)]],
    (12, 0): [30, 0, [([64, 206, 440, 262], WHITE, 20, .05), ([528, 206, 688, 262], WHITE, 20, .05)]],
    (13, 0): [40, 1, [([164, 204, 838, 202], CARD, 0, .3), ([164, 414, 838, 198], CARD, 0, .4)]],
    (13, 1): [30, 0, [([250, 210, 850, 128], CARD, 0, .3), ([250, 358, 850, 144], CARD, 0, .4)]],
    (14, 1): [30, 0, [([80, 290, 544, 166], CARD, 0, .4)]],
}
# 캔버스를 바탕색 위에 얹어 자리별로 잘라 낸다. 띠는 14번의 노란 구간이고 HTML처럼 그림 아래에 깔린다
JS = """(()=>{const [n,s,T,band,B]=ARG;jumpTo(n,s);const h=S[n].hook.bind(S[n]);S[n].hook=()=>{};const out=B.map(([b])=>{const c=document.createElement('canvas'),k=stage.clientWidth*devicePixelRatio*ZOOM/1280;c.width=Math.round(b[2]*k/2)*2;c.height=Math.round(b[3]*k/2)*2;return c});
window.shot=async f=>{const u=HEAD+f/FPS;h(k=>k>s?-1:k===s?u:1e6,40+u);const cv=Array.isArray(S[n].cv)?S[n].cv[s]:S[n].cv;const r=[];B.forEach(([b,bg],i)=>{const c=out[i],g=c.getContext('2d'),k=cv.width/1280;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=bg;g.fillRect(0,0,c.width,c.height);g.setTransform(c.width/b[2],0,0,c.height/b[3],-b[0]*c.width/b[2],-b[1]*c.height/b[3]);
 if(band&&u>3.2){const x=LXBAND[0],w=LXBAND[1];g.globalAlpha=.55*Math.min(1,(u-3.2)/.5);g.fillStyle='#ffd400';g.fillRect(x,205,w,408);g.strokeStyle='#8a6a00';g.lineWidth=2;g.setLineDash([6,5]);g.beginPath();g.moveTo(x+1,205);g.lineTo(x+1,613);g.moveTo(x+w-1,205);g.lineTo(x+w-1,613);g.stroke();g.setLineDash([]);g.globalAlpha=1}
 g.drawImage(cv,0,0,1280,720)});for(const c of out){const v=await new Promise(q=>c.toBlob(q,'image/jpeg',.97)),a=new Uint8Array(await v.arrayBuffer());let t='';for(let i=0;i<a.length;i+=32768)t+=String.fromCharCode(...a.subarray(i,i+32768));r.push(btoa(t))}return r};
return out.map(c=>[c.width,c.height])})()"""


def make(port, key):
    import av
    import websocket
    from PIL import Image
    n, s = key
    T, band, B = CLIPS[key]
    r = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?about:blank", method="PUT")
    ws = websocket.create_connection(json.load(urllib.request.urlopen(r))["webSocketDebuggerUrl"], timeout=120)
    k = 0

    def call(method, **p):
        nonlocal k
        k += 1
        ws.send(json.dumps({"id": k, "method": method, "params": p}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == k:
                assert "error" not in m, m
                return m["result"]

    def js(code):
        r = call("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True)
        assert "exceptionDetails" not in r, str(r)[:600]
        return r["result"].get("value")

    call("Emulation.setDeviceMetricsOverride", width=1280, height=772, deviceScaleFactor=1.5, mobile=False)
    call("Page.navigate", url=HTML.as_uri() + "#1.1")
    while not js("typeof S==='object'&&document.body.classList.contains('rdy')&&innerWidth===1280"):
        time.sleep(.1)
    zoom = js("+getComputedStyle(document.documentElement).getPropertyValue('--zk')")
    band_x = [472 + 22.9 * 8.1, 4.5 * 8.1]
    sizes = js(JS.replace("ARG", json.dumps([n, s, T, band, B])).replace("HEAD", str(HEAD)).replace("FPS", str(FPS)).replace("ZOOM", str(zoom)).replace("LXBAND", json.dumps(band_x)))
    outs = []
    for i, (w, h) in enumerate(sizes):
        c = av.open(str(OUT / f"{n + 1:02}-{s + 1}-{i + 1}.mp4"), "w", options={"movflags": "faststart"})
        st = c.add_stream("libx264", rate=FPS)
        v = st.codec_context
        v.width, v.height, v.pix_fmt = w, h, "yuv420p"
        v.options = {"crf": "17", "preset": "medium", "tune": "animation"}
        v.color_primaries = v.color_trc = v.colorspace = v.color_range = 1
        outs.append((c, st))
    N = T * FPS
    for a in range(0, N, 15):
        for fr in js(f"(async()=>{{const o=[];for(let f={a};f<{min(N, a + 15)};f++)o.push(await shot(f));return o}})()"):
            for i, d in enumerate(fr):
                c, v = outs[i]
                raw = base64.b64decode(d)
                f = av.VideoFrame.from_image(Image.open(io.BytesIO(raw)).convert("RGB")).reformat(format="yuv420p", src_colorspace="ITU709", dst_colorspace="ITU709", src_color_range="JPEG", dst_color_range="MPEG")
                for p in v.encode(f):
                    c.mux(p)
                if a + 15 >= N:
                    (OUT / f"{n + 1:02}-{s + 1}-{i + 1}.jpg").write_bytes(raw)
    for c, v in outs:
        for p in v.encode():
            c.mux(p)
        c.close()
    ws.close()
    return f"{n + 1}번 {s + 1}단계: {T}초, {len(outs)}개"


def browser(key):
    """영상마다 브라우저를 따로 연다. 한 브라우저의 탭으로 나누면 가려진 탭이 멈춘다"""
    edge = next(p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if Path(p).exists())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        proc = subprocess.Popen([edge, "--headless=new", "--no-first-run", "--remote-debugging-port=0", "--remote-allow-origins=*", f"--user-data-dir={tmp}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port = Path(tmp) / "DevToolsActivePort"
            for _ in range(100):
                if port.exists() and port.read_text().strip():
                    break
                time.sleep(.1)
            return make(port.read_text().split()[0], key)
        finally:
            proc.terminate()
            proc.wait()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    want = [tuple(int(v) - 1 for v in a.split("-")) for a in sys.argv[1:]] or list(CLIPS)  # 예: 14-1 만 다시 만들기
    t = time.time()
    with ThreadPoolExecutor(3) as ex:
        for f in as_completed([ex.submit(browser, k) for k in want]):
            print(f.result(), f"({time.time() - t:.0f}초)", flush=True)
    print("영상", len(list(OUT.glob("*.mp4"))), "개,", sum(p.stat().st_size for p in OUT.glob("*.mp4")) // 1024, "KB")


if __name__ == "__main__":
    main()
