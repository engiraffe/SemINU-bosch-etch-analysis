"""발표에 쓰는 값(data.json)을 BOSCH 원본에서 만들고, 화면에 적은 숫자와 대조한다. 원본은 읽기만 한다. 약 20초.

실행: python SemINU_Presentation/최종본/source/data.py   (필요: requirements.txt의 라이브러리)

시각은 모두 첫 C4F8 가스가 흐른 때를 0초로 잰다. 기록 시작을 0초로 두면 Lot 8의 8번처럼 기록만 일찍 시작한 웨이퍼가 점화가 늦은 것처럼 보인다.
w      웨이퍼 88장 [Lot, 순번, 평균 깊이, 점화 실패 2회 이상=1, Lot 차이를 뺀 깊이, 순번 추세까지 뺀 깊이, RF가 켜진 시각(초), SF6 식각 시간(초), 점화 실패 횟수, Lot 차이를 뺀 속도 변화(%)]
trend  깊이의 순번 추세 [1차, 2차], rtrend 속도의 순번 추세(%) [1차, 2차]. 순번 1이 0
slope  SF6 식각 시간 1초당 깊이(μm)와 Lot 재표집 95% 구간
set    1번 → 10번 웨이퍼 변화율(%), 둘 다 있는 Lot의 평균
gap    점화에 2회 이상 실패한 21장과 나머지 67장의 차이(%)와 95% 구간. Lot과 순번의 영향을 뺐다
expl   순번 추세까지 뺀 깊이 변동을 설명하는 비율 [점화 시점만, 식각 시간만, 둘 다]
lanes  Lot 3의 웨이퍼 4장(실패 0~3회), 0~64초. rf는 RF 전력/2800 (0.2초 간격), gas는 SF6 구간 [시작, 끝, RF 켜짐=1]
set88  웨이퍼 88장의 식각 구간 평균이 전체 평균과 다른 정도(%). sf6 유량, pressure 압력, source·platen RF 전력
base   Lot별 1번 웨이퍼 수준의 평균 깊이(μm). w의 5번째 값에 더하면 실제 깊이 눈금이 된다
v      화면에 적는 수치. 깊이·손실 μm, 시간 초, 속도 μm/초, 변화율 %. span은 가장 깊은 deep과 가장 얕은 shal의 차이, c_platen은 Platen 전력과 깊이의 상관계수
w3     웨이퍼 88장의 [식각 시간(초), 식각 속도(μm/초)]. w와 같은 순서다
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(H.parents[2] / "SemINU_01.BOSCH/3.analysis/py"))
rc = import_module("04_root_cause")

# ── 1. 웨이퍼별 값, 추세, 센서 기록
m = rc.v3.load().merge(rc.ignition(), on="experiment_key", validate="one_to_one").reset_index(drop=True)
m["f"], m["bad"], m["rate"] = m.tries_before_on, (m.tries_before_on >= 2).astype(float), m.depth / m.sf6_total_s
dec, delay, sig, count = rc.load_decoder(), [], {}, []


def runs(x):
    d = np.diff(np.r_[0, np.asarray(x).astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


with h5py.File(rc.DATA / "Process_data.nc", "r") as f:
    for a in m.itertuples():
        k = a.experiment_key
        df, t, _ = rc.read_wafer(f, f"Day_{k[:10].replace('-', '_')}_Wafer_{k[-2:]}", dec)
        rf, c4 = df.SourceRFLoadPower.to_numpy(), df.Gas4Flow.to_numpy() > 100
        t = t - t[c4.argmax()]
        delay.append(t[(rf > 1000) & (t >= 0)][0])
        gas = [[round(float(t[i]), 1), round(float(t[i] + (j - i) * rc.TICK_S), 1), int((rf[i:j] > 1000).mean() > .5)] for i, j in runs(df.Gas5Flow > 100)]
        count.append(sum(g[2] for g in gas))
        if a.lot == 3 and a.f not in sig:
            z = np.flatnonzero((t >= 0) & (t <= 64))
            sig[a.f] = {"no": int(a.no), "rf": [round(float(v) / 2800, 2) for v in rf[z]], "gas": [g for g in gas if g[0] < 64]}
m["delay"], m["count"] = delay, count
assert (m.groupby("bad")["count"].nunique() == 1).all() and m[m.bad == 0]["count"].iloc[0] == 100 and m[m.bad == 1]["count"].iloc[0] == 99
assert sorted(sig) == [0, 1, 2, 3], sorted(sig)


def fit(d, y, *cols, group="lot"):
    lots, n = pd.get_dummies(d[group]).to_numpy(float), d.no.to_numpy(float) - 1
    A = np.c_[(lots, n, n**2, *[d[c] for c in cols])].astype(float)
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    return lots @ b[:lots.shape[1]], b[lots.shape[1]:], ((y - A @ b) ** 2).sum()


n = m.no - 1
base, k, _ = fit(m, m.depth, "bad")
m["adj"] = m.depth - base
m["res"] = m.adj - n * k[0] - n**2 * k[1]
rbase, rk, _ = fit(m, 100 * np.log(m.rate), "bad")
m["radj"] = 100 * np.log(m.rate) - rbase
Y = {"depth": 100 * np.log(m.depth), "rate": 100 * np.log(m.rate), "time": 100 * np.log(m.sf6_total_s)}
m = m.assign(**{"y_" + c: v for c, v in Y.items()})
rng, ids, B, S = np.random.default_rng(0), m.lot.unique(), {c: [] for c in Y}, []
for _ in range(1000):
    q = pd.concat([m[m.lot == v].assign(g=i) for i, v in enumerate(rng.choice(ids, len(ids)))])
    for c in Y:
        B[c].append(fit(q, q["y_" + c], "bad", group="g")[1][-1])
    S.append(fit(q, q.depth, "sf6_total_s", group="g")[1][-1])
r0 = fit(m, m.depth)[2]
both = m.groupby("lot").filter(lambda g: {1, 10} <= set(g.no))
a, z = (both[both.no == v].set_index("lot") for v in (1, 10))
R = lambda v, d=3: round(float(v), d)
out = {
    "w": [[int(x.lot), int(x.no), R(x.depth), int(x.bad), R(x.adj), R(x.res), R(x.delay, 1), R(x.sf6_total_s, 1), int(x.f), R(x.radj, 2)] for x in m.itertuples()],
    "trend": [R(v, 5) for v in k[:2]], "rtrend": [R(v, 4) for v in rk[:2]],
    "slope": [R(fit(m, m.depth, "sf6_total_s")[1][-1], 4), *[R(v, 4) for v in np.percentile(S, [2.5, 97.5])]],
    "set": {c: R((100 * (z[v] / a[v] - 1)).mean()) for c, v in {"depth": "depth", "sf6": "Gas5Flow__SF6L", "pressure": "Pressure__SF6L", "source": "SourceRFLoadPower__SF6L", "platen": "PlatenRFLoadPower__SF6L"}.items()},
    "gap": {c: [R(fit(m, m["y_" + c], "bad")[1][-1], 2), *[R(v, 2) for v in np.percentile(B[c], [2.5, 97.5])]] for c in Y},
    "expl": [R(1 - fit(m, m.depth, *c)[2] / r0) for c in (["delay"], ["sf6_total_s"], ["delay", "sf6_total_s"])],
    "lanes": [sig[i] for i in range(4)]}

# ── 2. 88장의 가스·압력·전력이 얼마나 흔들렸나
col = {"sf6": "Gas5Flow__SF6L", "pressure": "Pressure__SF6L", "source": "SourceRFLoadPower__SF6L", "platen": "PlatenRFLoadPower__SF6L"}
out["set88"] = {k: [round(float(v), 3) for v in 100 * (m[c] / m[c].mean() - 1)] for k, c in col.items()}
out["base"] = round(sum(r[2] - r[4] for r in out["w"]) / len(out["w"]), 3)

# ── 3. 화면에 적는 수치와 대조
m["bad"] = m.tries_before_on >= 2  # 21장은 깊이가 아니라 점화 실패 횟수로 나눈다
m["sec"] = m.sf6_total_s
# Lot마다 다른 평균과 순번에 따른 감소를 뺀 뒤, 21장이 더 얕은 정도(μm). Lot 안에서 평균을 빼면 Lot 차이가 사라진다
n = m.no.to_numpy(float) - 1
Z = np.c_[n, n**2, m.bad, m.depth].astype(float)
Z -= pd.DataFrame(Z).groupby(m.lot.to_numpy()).transform("mean").to_numpy()
part = np.array([Z[m.lot == k].T @ Z[m.lot == k] for k in m.lot.unique()])  # Lot별 곱의 합. 다시 뽑을 때 더하기만 하면 된다
solve = lambda S: np.linalg.solve(S[:3, :3], S[:3, 3])
b = solve(part.sum(0))
L, res = -b[2], pd.Series(Z[:, 3] - Z[:, :2] @ b[:2] - b[2] * (Z[:, 2] - m.bad))  # res: 정상 기준선에서 벗어난 정도
rng = np.random.default_rng(rc.SEED)
B = [-solve(part[rng.integers(0, len(part), len(part))].sum(0))[2] for _ in range(5000)]  # Lot 단위로 다시 뽑은 95% 신뢰구간
ok, bad = m[~m.bad], m[m.bad]
over = lambda s: int((s[m.bad] >= s[~m.bad].min()).sum())
rf = [m[m.f == k] for k in range(4)]
delay, resf = [np.mean([r[6] for r in out["w"] if r[8] == k]) for k in range(4)], [float(res[m.f == k].mean()) for k in range(4)]
v = {"depth": m.depth.mean(), "depth0": ok.depth.mean(), "depth1": bad.depth.mean(), "sec": m.sec.mean(), "sec0": ok.sec.mean(), "sec1": bad.sec.mean(), "dsec": ok.sec.mean() - bad.sec.mean(),
     "rate": m.rate.mean(), "rate0": ok.rate.mean(), "rate1": bad.rate.mean(), "calc": (ok.sec.mean() - bad.sec.mean()) * ok.rate.mean(), "loss": L, "lo": np.percentile(B, 2.5), "hi": np.percentile(B, 97.5),
     "raw": ok.depth.mean() - bad.depth.mean(), "once": ok.depth.mean() / 100, "range": 100 * np.ptp(m.depth) / m.depth.mean(), "span": np.ptp(m.depth), "deep": m.depth.max(), "shal": m.depth.min()}
col = {"sf6": "Gas5Flow__SF6L", "pressure": "Pressure__SF6L", "source": "SourceRFLoadPower__SF6L", "platen": "PlatenRFLoadPower__SF6L"}
v |= {"r_" + k: 100 * np.ptp(m[c]) / m[c].mean() for k, c in col.items()} | {"c_platen": m.depth.corr(m[col["platen"]])}
# 앞 장이 정상일 때 이번 장이 얼마나 얕아졌나(μm). step0 정상, step1 21장. back 21장 바로 다음이 정상일 때 다시 깊어진 횟수
at = {(a.lot, a.no): a for a in m.itertuples()}
near = [(at[a.lot, a.no - 1], a) for a in m.itertuples() if (a.lot, a.no - 1) in at]
step = [[p.depth - a.depth for p, a in near if not p.bad and a.bad == k] for k in (False, True)]
back = [a.depth - p.depth for p, a in near if p.bad and not a.bad]
v |= {"step0": np.mean(step[0]), "step1": np.mean(step[1])}
lots = [g.sort_values("no") for _, g in m.groupby("lot")]
print("앞 장보다 얕아짐: 정상", len(step[0]), "번 평균", round(v["step0"], 3), "| 21장", len(step[1]), "번 평균", round(v["step1"], 3), "| 다음 정상에서 다시 깊어짐", sum(b > 0 for b in back), "/", len(back))
print("정상만 봐도 얕아지는 Lot", sum(np.polyfit(g[~g.bad].no, g[~g.bad].depth, 1)[0] < 0 for g in lots), "/", len(lots), "| 새 Lot 첫 장이 앞 Lot 끝 장보다 깊음", sum(b.depth.iloc[0] > a.depth.iloc[-1] for a, b in zip(lots, lots[1:])), "/", len(lots) - 1)
out["v"] = {k: round(float(x), 6 if k.startswith("rate") else 3) for k, x in v.items()}
out["w3"] = [[round(float(a.sec), 3), round(float(a.rate), 6)] for a in m.itertuples()]
# 발표에 적은 값과 대조
ask = dict(depth=43.668, depth0=43.735, depth1=43.456, sec=428.752, sec0=429.522, sec1=426.295, dsec=3.227, rate=.101849, rate0=.101822, rate1=.101938, calc=.329, loss=.355, lo=.286, hi=.406, raw=.279, once=.437)
diff = {k: (a, out["v"][k]) for k, a in ask.items() if a != out["v"][k]}
print("대조", len(ask), "개, 다른 값:", diff or "없음")
print("장수", len(ok), len(bad), "실패별", [len(x) for x in rf], "| 정상 범위와 겹치는 21장: 깊이 그대로", over(m.depth), "/ Lot 차이와 순번 감소를 뺀 뒤", over(res))
print("실패할 때마다 늦어진 시간", [round(float(b - a), 1) for a, b in zip(delay, delay[1:])], "더 얕아진 깊이", [round(a - b, 2) for a, b in zip(resf, resf[1:])])
print("한 번 깊이: 정상 기준", round(v["once"], 4), "| 88장 각자의 횟수로 나눈 평균", round(float((m.depth / np.where(m.bad, 99, 100)).mean()), 4))
print({k: x for k, x in out["v"].items() if k not in ask})
(H / "data.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8", newline="\n")
