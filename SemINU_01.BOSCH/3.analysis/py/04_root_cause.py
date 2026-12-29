"""평균 식각 깊이 변화와 Lot 6 Wafer 7 국부 이상의 원인 후보를 데이터로 구분한다 (탐색 분석).

입력: 원본 센서·89점 CSV(읽기 전용), 1.dataset/02_preprocessed/process_variables_wafer.csv
실행: python SemINU_01.BOSCH/3.analysis/py/04_root_cause.py  (numpy, pandas, h5py, matplotlib)

레시피를 바꾼 실험이 없으므로 인과를 확정하지 않는다. 각 후보가 데이터와 맞는지, 크기가 충분한지만 본다.
"""
from importlib import import_module
from itertools import combinations
from math import factorial
from pathlib import Path
import sys

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "2.EDA")]
from bosch_preprocess import DATA, TICK_S, load_decoder, phase_masks, read_wafer  # noqa: E402
v1, v3 = import_module("01_depth_drift_validation"), import_module("03_load_capacitor_validation")
within, fe_coef, lolo = v1.within, v1.fe_coef, v1.lolo

SEED, N = 20261224, 5000
REFL_HI = 200            # RF가 켜지기 전 Source 반사전력이 이 값을 넘는 구간을 점화 시도로 센다
OUTLIER = "2024-08-01_07"


def ignition():
    """RF가 켜지기 전 점화 시도와, 첫 C4F8 이전에 RF가 켜진 SF6 시간을 잰다."""
    dec, rows = load_decoder(), []
    with h5py.File(DATA / "Process_data.nc", "r") as f:
        for w in sorted(f):
            df, t, _ = read_wafer(f, w, dec)
            on, sf6, dep = (np.asarray(x) for x in phase_masks(df))
            a, d0 = on.argmax(), dep.argmax()
            hi = df["SourceRFReflectedPower"].to_numpy()[:a] > REFL_HI
            gas = df["Gas5Flow"].to_numpy()[:d0] > 100
            rows.append({"experiment_key": w[4:14].replace("_", "-") + w[-3:],
                         "tries_before_on": int((np.diff(np.r_[0, hi.astype(int)]) == 1).sum()), "refl_before_on_s": hi.sum() * TICK_S,
                         "sf6_gas_rf_off_s": (gas & ~on[:d0]).sum() * TICK_S, "first_sf6_s": sf6[:d0].sum() * TICK_S,
                         "sf6_total_s": sf6.sum() * TICK_S, "bias_max": df["PlatenDcBias"].max()})
    return pd.DataFrame(rows)


def r2_within(m, cols):
    if not cols:
        return 0.0
    X, y = within(m[cols], m["lot"]), within(m[["depth"]], m["lot"])[:, 0]
    return 1 - ((y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) ** 2).sum() / (y ** 2).sum()


def shapley(m, blocks):
    """설명 순서에 좌우되지 않도록 모든 투입 순서를 평균한 R² 기여."""
    k, out = len(blocks), {}
    for b in blocks:
        rest = [x for x in blocks if x != b]
        out[b] = sum(factorial(len(s)) * factorial(k - len(s) - 1) / factorial(k)
                     * (r2_within(m, sum((blocks[x] for x in s), []) + blocks[b]) - r2_within(m, sum((blocks[x] for x in s), [])))
                     for n in range(k) for s in combinations(rest, n))
    return out


def boot_coef(m, cols, rng):
    lot = m["lot"].to_numpy(); L = np.unique(lot)
    W, y = within(m[cols], lot), within(m[["depth"]], lot)[:, 0]
    XX = np.array([W[lot == k].T @ W[lot == k] for k in L]); Xy = np.array([W[lot == k].T @ y[lot == k] for k in L])
    p = rng.integers(0, len(L), (N, len(L)))
    b = np.linalg.solve(XX[p].sum(1), Xy[p].sum(1)[..., None])[:, -1, 0]
    return fe_coef(m, cols)[0], *np.percentile(b, [2.5, 97.5])


def main():
    rng = np.random.default_rng(SEED)
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
    m = v3.load().merge(ignition(), on="experiment_key", validate="one_to_one")
    m["retry"] = (m["tries_before_on"] >= 2).astype(float)      # 점화를 두 번 이상 시도한 웨이퍼
    d = pd.read_csv(DATA / "Si_Oxide_etch_89_points.csv")
    d["x"], d["y"] = (d["X"] / 1000).round(), (d["Y"] / 1000).round(); d["r"] = np.hypot(d["x"], d["y"])

    print("[1] 시작 상태"); print(m.groupby("n_sf6")[["tries_before_on", "refl_before_on_s", "sf6_gas_rf_off_s", "first_sf6_s", "sf6_total_s", "rf_start_s"]].agg(["min", "median", "max"]).T.unstack().round(2).to_string())
    print(pd.crosstab(m["n_sf6"], m["tries_before_on"]).to_string())
    print("재점화 Lot별 장수", m.groupby("lot")["retry"].sum().astype(int).to_dict(), "| 번호별", m.groupby("wafer_number")["retry"].sum().astype(int).to_dict())
    e0 = {}
    for name, c in {"번호만": [], "SF6 횟수": ["n_sf6"], "점화 시도 횟수": ["tries_before_on"], "SF6 총시간": ["sf6_total_s"]}.items():
        e0[name] = np.abs(m["depth"] - lolo(m, ["no", "no2"] + c)).mean()
    print("LOLO MAE:", {k: round(v, 4) for k, v in e0.items()})
    miss = boot_coef(m, ["no", "no2", "retry"], rng); sec = boot_coef(m, ["no", "no2", "sf6_total_s"], rng)
    gap = m.groupby("retry")["sf6_total_s"].mean().diff().iloc[1]
    print("SF6 시간 차이(s)", round(gap, 2), "-> 평균 속도로 계산한 깊이(µm)", round(gap * (m["depth"] / m["sf6_total_s"]).mean(), 3))
    print("재점화 효과(µm)", np.round(miss, 3), "| 1초당", np.round(sec, 3), "| 평균 식각 속도(µm/SF6초)", round((m["depth"] / m["sf6_total_s"]).mean(), 4))

    # 2. 분산 분해
    tot, wi = ((m["depth"] - m["depth"].mean()) ** 2).sum(), (within(m[["depth"]], m["lot"]) ** 2).sum()
    print(f"\n[2] 총변동 중 Lot 평균 차이 {1 - wi / tot:.3f}, Lot 내부 {wi / tot:.3f}")
    blocks = {"웨이퍼 번호": ["no", "no2"], "재점화": ["retry"], "로드 커패시터": [v3.X]}
    s2, s3 = shapley(m, {k: blocks[k] for k in list(blocks)[:2]}), shapley(m, blocks)
    print("Lot 내부 R² 기여(2요인)", {k: round(v, 3) for k, v in s2.items()}, "합", round(sum(s2.values()), 3))
    print("Lot 내부 R² 기여(3요인)", {k: round(v, 3) for k, v in s3.items()}, "합", round(sum(s3.values()), 3))

    # 3. 순번 드리프트: 입력이 변했는가, 어디가 얕아졌는가, Lot 사이에서 되돌아오는가
    full = m.groupby("lot").filter(lambda g: {1, 10} <= set(g["wafer_number"]))
    a, z = (full[full["wafer_number"] == k].set_index("lot") for k in (1, 10))
    cols = {"평균 깊이": "depth", "SF6 유량": "Gas5Flow__SF6L", "압력 SF6L": "Pressure__SF6L", "Source 전력": "SourceRFLoadPower__SF6L", "Platen 전력": "PlatenRFLoadPower__SF6L",
            "히터 2": "Heater2Temp__SF6L", "히터 4": "Heater4Temp__SF6L", "튜닝 커패시터": "PlatenRFTuningCapacitor__SF6L", "로드 커패시터": v3.X,
            "배기 압력": "ForeLinePressure__SF6L", "Source 반사전력": "SourceRFReflectedPower__SF6L", "Source 전압": "SourceRFPeakToPeak__SF6L"}
    f, l = m.groupby("lot").first(), m.groupby("lot").last()
    rows = []
    for k, c in cols.items():
        ch = 100 * (z[c] / a[c] - 1); inn = (l[c] - f[c]).to_numpy(); back = f[c].to_numpy()[1:] - l[c].to_numpy()[:-1]
        rows.append((k, ch.mean(), ch.min(), ch.max(), int((np.sign(inn[:-1]) == -np.sign(back)).sum())))
    chg = pd.DataFrame(rows, columns=["항목", "1→10번 평균 변화(%)", "최소", "최대", "다음 Lot에서 되돌아온 횟수(/9)"]).set_index("항목")
    print(f"\n[3] 1번과 10번이 모두 있는 Lot {len(a)}개"); print(chg.round(3).to_string())
    P = d[d["experiment_key"] != OUTLIER].merge(m[["experiment_key", "lot", "no", "retry"]], on="experiment_key")
    rad = []
    for nm, lo, hi in [("0-40", 0, 40), ("40-60", 40, 60), ("60-80", 60, 80), ("80-90", 80, 90), ("90-100", 90, 101)]:
        g = P[(P["r"] >= lo) & (P["r"] < hi)].groupby(["experiment_key", "lot", "no", "retry"])["si_etch"].mean().rename("depth").reset_index()
        g["no_"] = g["no"]
        b = boot_coef(g, ["retry", "no"], rng); h = boot_coef(g, ["no", "retry"], rng); mu = g["depth"].mean()
        rad.append((nm, mu, *b, 100 * b[0] / mu, h[0], 100 * h[0] / mu))
    rad = pd.DataFrame(rad, columns=["반경 mm", "평균", "번호당 µm", "하한", "상한", "번호당 %", "재점화 µm", "재점화 %"]).set_index("반경 mm")
    print(rad.round(4).to_string())
    zone = lambda lo, hi: P[(P["r"] >= lo) & (P["r"] < hi)].groupby(["experiment_key", "lot", "no", "retry"])["si_etch"].mean()
    ec = (100 * np.log(zone(90, 101) / zone(0, 40))).rename("depth").reset_index()
    print("가장자리/중심 깊이 비의 번호당 변화(%)", np.round(boot_coef(ec, ["retry", "no"], rng), 4),
          "| 감소한 Lot 수", int(sum(np.polyfit(g["no"], g["depth"], 1)[0] < 0 for _, g in ec.groupby("lot"))))

    # 4. Lot 평균 차이와 컨디셔닝 (기술 통계만)
    cond = dict(zip(range(1, 11), ["3C", "1C", "9C", "3C-Si", "1C-Si", "9C-Si", "3C-SiO2", "3C-SiO2", "3C", "3C-SiO2"]))
    b = np.linalg.lstsq(within(m[["no", "no2", "retry"]], m["lot"]), within(m[["depth"]], m["lot"])[:, 0], rcond=None)[0]
    C = m[["no", "no2", "retry"]].to_numpy(float); m["adj"] = m["depth"] - (C - np.array([5.5, 38.5, 0])) @ b
    adj = m.groupby("lot")["adj"].mean().rename("보정 깊이").to_frame(); adj["조건"] = adj.index.map(cond)
    print("\n[4]"); print(adj.round(3).T.to_string()); print("같은 조건 반복: 3C", np.ptp(adj.loc[[1, 9], "보정 깊이"]).round(3), "3C-SiO2", np.ptp(adj.loc[[7, 8, 10], "보정 깊이"]).round(3), "| 전체 범위", np.ptp(adj["보정 깊이"]).round(3))

    # 5. Lot 6 Wafer 7
    q = d[(d["x"] == -76) & (d["y"] == -38)].set_index("experiment_key")
    o = q.loc[OUTLIER]; med = q.drop(OUTLIER)[["stepheight", "postox_thickness", "si_etch"]].median(); sd = q.drop(OUTLIER)[["stepheight", "postox_thickness", "si_etch"]].std()
    print("\n[5] 이상 지점"); print(pd.DataFrame({"L6W7": o[med.index].astype(float), "다른 87장 중앙값": med, "SD": sd}).round(3).to_string())
    ref = d[d["experiment_key"] != OUTLIER].groupby(["x", "y"])["si_etch"].mean()
    e = d[d["experiment_key"] == OUTLIER].set_index(["x", "y"])["si_etch"] - ref; e -= e.median()
    dist = np.hypot(e.index.get_level_values(0) + 76, e.index.get_level_values(1) + 38)
    print("평균맵 대비 편차: 이상점", round(e[dist == 0].iloc[0], 2), "| 이웃(27 mm 이내)", e[(dist > 0) & (dist < 27)].round(2).to_dict(), "| 나머지 SD", round(e[dist > 0].std(), 3))
    lost = med["si_etch"] - o["si_etch"]; per = m["depth"].mean() / 100
    print(f"부족 깊이 {lost:.2f} µm = 약 {lost / per:.0f} cycle 분량 | 0.2초 식각량 약 {(m['depth'] / m['sf6_total_s']).mean() * 0.2:.3f} µm")
    print("Bias 최대 상위", m.nlargest(5, "bias_max")[["experiment_key", "bias_max", "depth"]].round(2).values.tolist())

    # 그림
    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    res = m["depth"] - m.groupby("lot")["depth"].transform("mean")
    for k, c, s, t in [(0, "#1428A0", "o", "점화 1회 이하, SF6 100회"), (1, "#d97706", "^", "점화 2회 이상, SF6 99회")]:
        i = m["retry"] == k; ax[0].scatter(m["no"][i], res[i], color=c, marker=s, s=36, alpha=0.8, label=f"{t} ({i.sum()}장)")
    ax[0].axhline(0, color="gray", lw=0.8); ax[0].set(xlabel="웨이퍼 번호 (처리 순번으로 추정)", ylabel="Lot 평균 대비 깊이 (µm)", title="번호와 재점화", xticks=range(1, 11)); ax[0].legend(fontsize=8)
    ax[1].bar(rad.index, rad["번호당 %"], 0.6, color="#1428A0", yerr=[(rad["번호당 µm"] - rad["하한"]) / rad["평균"] * 100, (rad["상한"] - rad["번호당 µm"]) / rad["평균"] * 100], ecolor="#475569", capsize=4)
    ax[1].axhline(0, color="gray", lw=0.8); ax[1].set(xlabel="반경 (mm)", ylabel="웨이퍼 1장당 깊이 변화 (%)", title="위치별 깊이 감소율 (95% CI)")
    u = chg.drop(index=["SF6 유량"])["1→10번 평균 변화(%)"][::-1]
    bb = ax[2].barh(u.index, u, 0.6, color=np.where(u.index == "평균 깊이", "#d97706", "#94a3b8")); ax[2].bar_label(bb, fmt="%.2f", padding=3, fontsize=8)
    ax[2].axvline(0, color="gray", lw=0.8); ax[2].margins(x=0.18); ax[2].set(xlabel="1번 → 10번 변화 (%)", title=f"Lot 안에서 무엇이 변했나 ({len(a)}개 Lot 평균)")
    for x in ax: x.grid(alpha=0.3); x.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(v1.PNG / "04_root_cause.png", dpi=200)


if __name__ == "__main__":
    main()
