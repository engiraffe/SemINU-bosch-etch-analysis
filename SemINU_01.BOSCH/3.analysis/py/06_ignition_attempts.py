"""점화 시도를 하나씩 뽑아 성공과 실패를 비교하고, 공정 이해 문서(ch.1.5.0)에 들어가는 실제 값을 다시 채운다. 원본은 읽기만 한다. 약 10초.

실행: python SemINU_01.BOSCH/3.analysis/py/06_ignition_attempts.py

시각은 첫 C4F8 가스가 흐른 때를 0초로 잰다. 실패한 시도는 RF가 켜지기 전에 Source 반사전력이 200을 넘은 구간이다(04_root_cause.py와 같은 기준).
"""
import json
import re
import sys
from importlib import import_module
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "SemINU_DOCS/1.가이드_BOSCH/ch.1.5.0_CASE01_BOSCH_Process_Physics_Guide.html"
sys.dont_write_bytecode = True
rc = import_module("04_root_cause")
m = rc.v3.load().merge(rc.ignition(), on="experiment_key", validate="one_to_one")
dec, att, pre, lanes, wave, first, clock = rc.load_decoder(), [], [], {}, {}, [], []


def runs(x):
    d = np.diff(np.r_[0, np.asarray(x).astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


with h5py.File(rc.DATA / "Process_data.nc", "r") as h:
    for r in m.itertuples():
        k, f = r.experiment_key, int(r.tries_before_on)
        df, t, _ = rc.read_wafer(h, f"Day_{k[:10].replace('-', '_')}_Wafer_{k[-2:]}", dec)
        c4, sf = df.Gas4Flow.to_numpy() > 100, df.Gas5Flow.to_numpy() > 100
        rf, back = df.SourceRFLoadPower.to_numpy(), df.SourceRFReflectedPower.to_numpy()
        t = t - t[c4.argmax()]
        on = np.flatnonzero((rf > 1000) & (t >= 0))[0]
        tries = [a for a, b in runs((back > 200) & (t >= 0) & (np.arange(len(t)) < on - 1))] + [on]
        assert len(tries) == f + 1, k
        steps = [(b - a) * rc.TICK_S for a, b in runs(rc.phase_masks(df)[1])]  # RF가 켜진 SF6 단계
        first.append((f, len(steps), steps[0], float(np.mean(steps[1:])), sum(steps)))
        ends = [b for a, b in runs((back > 200) & (t >= 0) & (np.arange(len(t)) < on - 1))]
        off = rf <= 1000
        clock.append((f, sf.sum() * rc.TICK_S, c4.sum() * rc.TICK_S, (sf & off).sum() * rc.TICK_S, len(runs(c4)), [round(float(t[n] - t[e]), 1) for e, n in zip(ends, tries[1:])]))
        for j, a in enumerate(tries):
            ok = int(a == on)
            att.append((j + 1, "C4F8" if c4[a:a + 4].any() else "SF6", ok, rf[a:a + 8].max(), back[a:a + 8].max()))
            if j < 2:  # 시도 직전 약 2초의 평균
                pre.append(df.iloc[a - 10:a - 1].mean(numeric_only=True).to_dict() | {"att": j + 1, "ok": ok, "wafer": r.no})
        if r.lot == 3 and f not in lanes:
            z = np.flatnonzero((t >= 0) & (t <= 64))
            seg = lambda x: [[round(float(t[a]), 1), round(float(t[a] + (b - a) * rc.TICK_S), 1)] for a, b in runs(x) if 0 <= t[a] < 63.5]
            lanes[f] = {"no": int(r.no), "c4": seg(c4), "sf": seg(sf & (rf > 1000)), "miss": seg(sf & (rf <= 1000)), "rf": [round(float(v) / 2800, 2) for v in rf[z]],
                        "fail": [[round(float(t[a]), 1), round(float(t[b]), 1)] for a, b in runs((back > 200) & (np.arange(len(t)) < on - 1)) if t[a] >= 0]}
            if f in (1, 2):
                z = (t >= 22.55) & (t <= 27.85)
                wave[f] = {"t": np.round(t[z], 1).tolist(), "gas": np.round(df.Gas5Flow[z]).astype(int).tolist(), "load": np.round(rf[z]).astype(int).tolist(), "back": np.round(back[z]).astype(int).tolist()}

a = pd.DataFrame(att, columns=["att", "gas", "ok", "load", "back"])
print(a.groupby(["att", "gas"]).ok.agg(["sum", "size"]).to_string(), "\n", a.groupby("ok")[["load", "back"]].agg(["min", "max"]).round(0).to_string())
q = pd.DataFrame(first, columns=["f", "횟수", "첫 단계", "나머지 평균", "합계"])
print("RF가 켜진 첫 SF6 단계와 보통 단계의 식각 시간(초)\n", q.groupby("f").mean().round(2).to_string())
z = pd.DataFrame(clock, columns=["f", "SF6가 흐른 시간", "C4F8이 흐른 시간", "RF 없이 흐른 SF6", "C4F8 횟수", "멈춘 시간"])
print("가스가 흐른 시간은 모두 같고 RF 없이 흐른 시간만 다른가(초)\n", z.drop(columns="멈춘 시간").groupby("f").agg(["min", "median", "max"]).round(2).T.unstack().to_string())
print("실패한 시도가 끝나고 다음 시도까지 멈춘 시간(초):", pd.Series([v for q in z["멈춘 시간"] for v in q]).value_counts().to_dict())
p, out = pd.DataFrame(pre), []
p = p[p["att"] == 2]
for c in p.columns.difference(["att", "ok"]):
    if p[c].notna().all() and p[c].nunique() > 1:
        o, x = p[p.ok == 1][c], p[p.ok == 0][c]
        out.append((mannwhitneyu(o, x).pvalue, c, o.median(), x.median()))
out.sort()
print(f"둘째 시도 직전 기록 {len(out)}항목, 성공 {int(p.ok.sum())}장 대 실패 {int((1 - p.ok).sum())}장. p값이 작은 순서:")
for v in out:
    print("  %.3f %-26s %.4f %.4f" % v)
new = "/*DATA*/" + json.dumps({"lanes": [lanes[i] for i in range(4)], "wave": [wave[1], wave[2]]}, separators=(",", ":")) + "/*END*/"
if DOC.exists():
    s = DOC.read_text(encoding="utf-8")
    v = json.loads((ROOT / "SemINU_Presentation/최종본/source/data.json").read_text(encoding="utf-8"))  # 88장의 값은 발표와 같은 파일을 쓴다
    for tag, text in ((r"/\*DATA\*/.*?/\*END\*/", new), (r"/\*W\*/.*?/\*W\*/", f"/*W*/{json.dumps(v['w'], separators=(',', ':'))}/*W*/"), (r"/\*TR\*/.*?/\*TR\*/", f"/*TR*/{v['trend']}/*TR*/")):
        s, n = re.subn(tag, lambda _: text, s, flags=re.S)
        assert n == 1, tag
    DOC.write_text(s, encoding="utf-8", newline="\n")
    print("문서에 실제 값을 채웠다:", DOC.name, len(new), "자")
