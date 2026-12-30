"""심사위원이 되물을 만한 숫자를 원본에서 다시 확인한다. 원본은 읽기만 한다. 약 30초
실행: uv run --no-project --with numpy --with pandas --with matplotlib --with h5py python SemINU_Presentation/보완본/source/check_numbers.py

1 웨이퍼 88장이 정해진 과정   2 식각 시간을 잰 방법과 4.3초·430.7초   3 계산한 손실과 실측을 같은 조건으로 비교
4 한 지점만 튄 이상값의 영향   5 순열검정(섞을 때마다 추세를 다시 맞춤)   6 표시를 쓰지 않고 깊이만으로 고를 때
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[2] / "SemINU_01.BOSCH/3.analysis/py"))
rc = import_module("04_root_cause")
v = json.loads((HERE / "data.json").read_text(encoding="utf-8"))["v"]
points = pd.read_csv(rc.DATA / "Si_Oxide_etch_89_points.csv")
depth = points.groupby(["experiment_key", "lot_number", "wafer_number"]).si_etch.mean().rename("depth").reset_index().rename(columns={"lot_number": "lot", "wafer_number": "no"})
sensor = rc.ignition()[["experiment_key", "tries_before_on", "sf6_total_s"]].rename(columns={"tries_before_on": "f", "sf6_total_s": "sec"})

# 1
a = sensor.merge(depth, on="experiment_key", how="left")
miss = a[a.depth.isna()]
print(f"[1] 장비 기록 {len(a)}장, 89곳 깊이 {a.depth.notna().sum()}장. 깊이가 없는 {len(miss)}장: " + ", ".join(f"{r.experiment_key}(실패 {r.f}번)" for r in miss.itertuples()))
print(f"    점화 실패 2번 이상: 88장 중 {(a[a.depth.notna()].f >= 2).sum()}장, 깊이가 없는 {len(miss)}장 중 {(miss.f >= 2).sum()}장")
m = a.dropna(subset="depth").sort_values(["lot", "no"]).reset_index(drop=True)
m["bad"] = (m.f >= 2).astype(float)
bad, lots = m.bad.to_numpy(), m.lot.unique()

# 2
dec, rows = rc.load_decoder(), []
with h5py.File(rc.DATA / "Process_data.nc", "r") as h:
    for k in m.experiment_key:
        df, t, _ = rc.read_wafer(h, f"Day_{k[:10].replace('-', '_')}_Wafer_{k[-2:]}", dec)
        rf, gas = df.SourceRFLoadPower.to_numpy(), df.Gas5Flow.to_numpy()
        on = (rf > 1000) & (gas > 300)  # 플라즈마가 켜진 채 SF6가 흐르는 때. bosch_preprocess.py와 같은 기준
        d = np.diff(np.r_[0, on.astype(int), 0])
        n = (np.flatnonzero(d == -1) - np.flatnonzero(d == 1)) * rc.TICK_S  # 식각 한 번의 길이(초)
        rows.append([len(n), n[0], n[1:].mean()] + [((rf > r) & (gas > g)).sum() * rc.TICK_S for r in (500, 2000) for g in (100, 500)])
q = pd.DataFrame(rows, columns=["횟수", "첫 식각", "나머지 평균", "RF500 유량100", "RF500 유량500", "RF2000 유량100", "RF2000 유량500"])
print("[2] 실패 횟수별 식각 횟수와 길이(초)\n", q.assign(f=m.f, 합계=m.sec).groupby("f")[["횟수", "첫 식각", "나머지 평균", "합계"]].mean().round(3).to_string())
gap = lambda s: s[bad == 0].mean() - s[bad == 1].mean()
print("    켜짐을 판정하는 값을 바꿨을 때 정상과 21장의 시간 차이(초):", {c: round(float(gap(q[c])), 2) for c in q.columns[3:]}, "| 화면의 값", round(float(gap(m.sec)), 3))

# 3
base = np.column_stack([m.lot == x for x in lots] + [m.no - 1, (m.no - 1) ** 2]).astype(float)
H = np.eye(len(m)) - base @ np.linalg.pinv(base)  # Lot과 순번의 영향을 빼는 행렬
adj = lambda y: float((H @ np.asarray(y, float)) @ (H @ bad) / ((H @ bad) ** 2).sum())
print(f"[3] 시간 차이: 그대로 {gap(m.sec):.3f}초, Lot·순번 보정 {-adj(m.sec):.3f}초 → 계산한 손실 {gap(m.sec) * v['rate0']:.3f}, {-adj(m.sec) * v['rate0']:.3f} μm")
print(f"    깊이 차이: 그대로 {gap(m.depth):.3f}, Lot·순번 보정 {-adj(m.depth):.3f} μm")

# 4
spike = ((points.lot_number == 6) & (points.wafer_number == 7) & (points.X.div(1000).round() == -76) & (points.Y.div(1000).round() == -38)) | ((points.lot_number == 3) & (points.wafer_number == 2) & (points.X.div(1000).round() == 95) & (points.Y.div(1000).round() == -19))
assert spike.sum() == 2
clean = m[["experiment_key"]].merge(points[~spike].groupby("experiment_key").si_etch.mean().rename("d").reset_index(), on="experiment_key").d
print(f"[4] 한 지점만 튄 두 값을 빼면 {-adj(clean):.3f} μm (두 웨이퍼 모두 21장에 든다)")

# 5
rng, y = np.random.default_rng(20261227), H @ m.depth.to_numpy()
P = np.zeros((len(m), 20000))
for x in lots:
    i = np.flatnonzero(m.lot == x)
    P[i] = bad[i][rng.random((len(i), 20000)).argsort(0)]
P = H @ P
null = (y @ P) / (P ** 2).sum(0)
print(f"[5] 실제 차이 {adj(m.depth):.3f}, 2만 번 섞었을 때 가장 큰 차이 {null.min():.3f} μm, p = {(1 + (abs(null) >= abs(adj(m.depth))).sum()) / 20001:.5f}")

# 6
print(f"[6] 점화 기록을 보지 않고 Lot·순번만 뺀 깊이에서 가장 얕은 21장을 고르면 {int(bad[np.argsort(y)[:21]].sum())}장이 겹친다")
