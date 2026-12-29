"""BOSCH 공정변수 추출과 선별.

cycle을 세 단계로 나눠 웨이퍼별 공정변수를 만든다. 단계 이름은 가스와 하부 전극 전력에 근거한 해석이다.
  DEP : C4F8 (보호막)            SF6H : SF6 + Platen 약 80 (바닥 보호막 제거로 추정)
  SF6L: SF6 + Platen 약 30 (Si 식각으로 추정)

실행: python SemINU_01.BOSCH/3.analysis/py/02_process_variables.py  (numpy, pandas, scipy, h5py, matplotlib)

선별 규칙 (S2, S3은 실행 전에 고정. S1은 첫 실행 결과를 본 뒤 수정)
  S1 신호: 홀수 cycle 평균과 짝수 cycle 평균의 Lot 내 재현성(Spearman-Brown) >= 0.9
     처음 기준은 '웨이퍼 간 SD >= 표준오차의 3배'였다. 표준오차에 웨이퍼 안의 느린 추세가 섞여
     재현성이 높은 변수까지 탈락해 바꿨다. 처음 판정은 결과 표의 S1_처음 열에 남긴다.
  S2 관련성: 아래 중 하나 이상
     - 깊이 부분상관의 max-T 순열 p < 0.05 (통제: Lot, 번호 1·2차, SF6 구간 수)
     - NU 부분상관의 max-T 순열 p < 0.05 (같은 통제, Lot 6 Wafer 7 제외)
     - Lot 내 번호와의 Spearman 부호가 10개 Lot 중 9개 이상 일치 (드리프트)
  S3 중복: Lot 내 |r| >= 0.9인 변수는 한 묶음으로 보고, 관련성이 가장 큰 1개만 대표로 남긴다
"""
from pathlib import Path
import sys

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

HERE = Path(__file__).resolve().parent
CSV, PNG = HERE.parent / "csv", HERE.parent / "png"
sys.path.insert(0, str(HERE.parents[1] / "2.EDA"))
from bosch_preprocess import DATA, OUT, TICK_S, load_decoder, phase_masks, read_wafer  # noqa: E402

SEED, N_PERM, TRIM = 20261224, 5000, 2       # TRIM: 단계 전환 직후 0.4초 제외
PLATEN_HIGH = 55                              # 관측된 두 수준(약 30, 80)의 중간
PHASES = ["DEP", "SF6H", "SF6L"]
# 채널: (역할, 의미, 사용할 단계). 단위는 원본에 없어 기록값 그대로 둔다.
CH = {
    "Gas5Flow": ("입력", "SF6 유량", ["SF6H", "SF6L"]), "Gas4Flow": ("입력", "C4F8 유량", ["DEP"]),
    "Pressure": ("입력", "챔버 압력", PHASES), "SourceRFLoadPower": ("입력", "Source RF 전력", PHASES),
    "PlatenRFLoadPower": ("입력", "Platen RF 전력", PHASES), "moriInnerCurrent": ("입력", "코일 전류", PHASES),
    "HeliumBPPressure": ("입력", "He 후면 압력", ["SF6L"]), "Heater2Temp": ("입력", "히터 2 온도", ["SF6L"]),
    "Heater3Temp": ("입력", "히터 3 온도", ["SF6L"]), "Heater4Temp": ("입력", "히터 4 온도", ["SF6L"]),
    "PlatenRFTuningCapacitor": ("응답", "Platen 튜닝 커패시터", PHASES), "PlatenRFLoadCapacitor": ("응답", "Platen 로드 커패시터", PHASES),
    "PlatenRFPeakToPeak": ("응답", "Platen RF 전압(P2P)", PHASES), "PlatenRFReflectedPower": ("응답", "Platen 반사전력", PHASES),
    "SourceRFPeakToPeak": ("응답", "Source RF 전압(P2P)", PHASES), "SourceRFReflectedPower": ("응답", "Source 반사전력", PHASES),
    "ForeLinePressure": ("응답", "배기 라인 압력", PHASES), "HeliumBPFlow": ("응답", "He 후면 유량", ["SF6L"]),
}
EXCLUDED = {
    "PlatenDcBias": "기록값 부호가 0.2초마다 바뀌고 0이 많아 평균이 바이어스 크기를 나타내지 않음. P2P로 대신함",
    "EpdIntensity": "식각 중 0.123으로 고정", "SourceRF2*": "출력 0, 사용되지 않은 전원",
    "Gas1Flow": "식각 중 0.2~0.3 수준, 식각 외 구간에서만 사용", "Gas2Flow / Gas7Flow": "약 4와 2로 일정. 공급 가스인지 영점 오프셋인지 확인 불가",
    "Gas3Flow / Gas8Flow": "0", "SourceRFTuningCapacitor": "1~4의 정수 단계값", "Heater1Temp": "1371로 고정, 미연결 센서로 추정",
}


def extract():
    dec, rows, cyc = load_decoder(), [], []
    with h5py.File(DATA / "Process_data.nc", "r") as f:
        for w in sorted(f):
            df, t, _ = read_wafer(f, w, dec)
            on, sf6, dep = (np.asarray(x) for x in phase_masks(df))
            hi = df["PlatenRFLoadPower"].to_numpy() > PLATEN_HIGH
            label = np.select([dep, sf6 & hi, sf6 & ~hi], [0, 1, 2], -1)
            start = np.r_[True, label[1:] != label[:-1]]
            seg = np.cumsum(start)
            since = np.arange(len(label)) - np.maximum.accumulate(np.where(start, np.arange(len(label)), 0))
            sf6_start = np.diff(np.r_[0, sf6.astype(int)]) == 1
            cycle = np.cumsum(sf6_start)
            key = w[4:14].replace("_", "-") + w[-3:]
            row = {"experiment_key": key, "n_sf6": int(sf6_start.sum()), "rf_start_s": t[on.argmax()]}
            for k, p in enumerate(PHASES):
                row[f"time_{p}_s"] = (label == k).sum() * TICK_S
                m = (label == k) & (since >= TRIM)
                cols = [c for c in CH if p in CH[c][2]]
                g = df.loc[m, cols].groupby(cycle[m]).mean()
                g = g[g.index >= 1]
                for c in cols:
                    row[f"{c}__{p}"] = g[c].mean()
                    row[f"se::{c}__{p}"] = g[c].std() / np.sqrt(len(g))
                cyc.append(g.add_suffix(f"__{p}").assign(experiment_key=key).rename_axis("cycle").set_index("experiment_key", append=True))
            rows.append(row)
    c = pd.concat([pd.concat([x for x in cyc if x.columns[0].endswith(p)]) for p in PHASES], axis=1)
    return pd.DataFrame(rows), c.reorder_levels([1, 0]).sort_index()


def residual_maker(lot, *ctrl):
    Z = np.column_stack([pd.get_dummies(lot).to_numpy(float), *ctrl])
    return np.eye(len(Z)) - Z @ np.linalg.pinv(Z)


def partial_maxT(X, y, lot, ctrl, rng):
    """통제 변수를 뺀 부분상관과, 여러 변수를 함께 본 max-T 순열 p값 (y 잔차를 Lot 안에서 섞음)."""
    H = residual_maker(lot, *ctrl)
    unit = lambda a: a / np.linalg.norm(a, axis=0)
    Xr, yr = unit(H @ X), H @ y
    r = Xr.T @ unit(yr)
    idx = [np.flatnonzero(lot == L) for L in np.unique(lot)]
    Y = np.empty((len(y), N_PERM))
    for i in idx:
        Y[i] = yr[i][rng.random((len(i), N_PERM)).argsort(0)]
    null = np.abs(Xr.T @ unit(H @ Y)).max(0)
    return r, (1 + (null[None] >= np.abs(r)[:, None]).sum(1)) / (N_PERM + 1)


def main():
    rng = np.random.default_rng(SEED)
    wafer, cycles = extract()
    d = pd.read_csv(DATA / "Si_Oxide_etch_89_points.csv")
    q = d.groupby(["experiment_key", "lot_number", "wafer_number"])["si_etch"].agg(["mean", "max", "min"]).reset_index()
    q["NU"] = 100 * (q["max"] - q["min"]) / (2 * q["mean"])
    m = q.merge(wafer, on="experiment_key", validate="one_to_one")
    names = [f"{c}__{p}" for c in CH for p in CH[c][2]] + ["rf_start_s"]
    lot, no = m["lot_number"].to_numpy(), m["wafer_number"].to_numpy(float)
    ctrl = [no, no ** 2, m["n_sf6"].to_numpy(float)]
    X = m[names].to_numpy(float)

    r_d, p_d = partial_maxT(X, m["mean"].to_numpy(), lot, ctrl, rng)
    k = (m["experiment_key"] != "2024-08-01_07").to_numpy()
    r_n, p_n = partial_maxT(X[k], m["NU"].to_numpy()[k], lot[k], [c[k] for c in ctrl], rng)
    rho = pd.DataFrame({L: g[names].corrwith(g["wafer_number"], method="spearman") for L, g in m.groupby("lot_number")})
    up, down = (rho > 0).sum(axis=1), (rho < 0).sum(axis=1)

    t = pd.DataFrame({"변수": names})
    t["역할"] = [CH[n.split("__")[0]][0] if "__" in n else "시간" for n in names]
    t["의미"] = [CH[n.split("__")[0]][1] if "__" in n else "RF 시작 시각" for n in names]
    t["단계"] = [n.split("__")[1] if "__" in n else "-" for n in names]
    t["평균"], t["웨이퍼간_SD"] = X.mean(0), X.std(0, ddof=1)
    t["신호비"] = [m[n].std() / m[f"se::{n}"].mean() if f"se::{n}" in m else np.inf for n in names]
    t["Lot내_증가"], t["Lot내_감소"] = up.to_numpy(), down.to_numpy()
    t["깊이_부분r"], t["깊이_p"], t["NU_부분r"], t["NU_p"] = r_d, p_d, r_n, p_n
    t["S1_처음"] = t["신호비"] >= 3
    L = m.set_index("experiment_key")["lot_number"]
    odd = cycles.index.get_level_values("cycle") % 2 == 1
    half = [cycles[k_].groupby(level="experiment_key").mean().loc[L.index] for k_ in (odd, ~odd)]
    half = [h - h.groupby(L).transform("mean") for h in half]
    r_half = half[0].corrwith(half[1])
    t["재현성"] = (2 * r_half / (1 + r_half)).reindex(names).to_numpy()
    t["S1"] = t["재현성"] >= 0.9                 # rf_start_s는 cycle 반복이 없어 후보에서 빠진다
    drift = t[["Lot내_증가", "Lot내_감소"]].max(axis=1) >= 9
    t["S2"] = (p_d < 0.05) | (p_n < 0.05) | drift
    t["근거"] = [", ".join(s for s, f in [("깊이", a), ("NU", b), ("드리프트", c)] if f) for a, b, c in zip(p_d < 0.05, p_n < 0.05, drift)]

    cand = t[t["S1"] & t["S2"]].copy()
    W = m[cand["변수"]] - m.groupby("lot_number")[cand["변수"].tolist()].transform("mean")
    R = W.corr().abs().to_numpy()
    D = 1 - (R + R.T) / 2; np.fill_diagonal(D, 0)
    cand["묶음"] = fcluster(linkage(squareform(D, checks=False), "complete"), 0.1, "distance")
    cand["점수"] = cand[["깊이_부분r", "NU_부분r"]].abs().max(axis=1)
    rep = cand.sort_values("점수", ascending=False).groupby("묶음").head(1).index
    t["묶음"], t["선정"] = cand["묶음"], t.index.isin(rep)
    sel = t[t["선정"]].sort_values("역할")

    OUT.mkdir(exist_ok=True)
    save = ["experiment_key", "n_sf6", "rf_start_s"] + [f"time_{p}_s" for p in PHASES] + [n for n in names if n != "rf_start_s"]
    wafer[save].to_csv(OUT / "process_variables_wafer.csv", index=False, encoding="utf-8", float_format="%.6g")
    cycles[[n for n in sel["변수"] if n in cycles]].to_csv(OUT / "process_variables_cycle.csv", encoding="utf-8", float_format="%.5g")
    t.round(4).to_csv(CSV / "02_process_variable_screening.csv", index=False, encoding="utf-8-sig")

    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 100)
    print(f"추출 {len(names)}개 / S1 {t.S1.sum()} / S1+S2 {len(cand)} / 선정 {len(sel)} | cycle 표 {cycles.shape}")
    print(wafer[["n_sf6"] + [f"time_{p}_s" for p in PHASES]].groupby("n_sf6").mean().round(2).to_string())
    show = ["변수", "역할", "평균", "웨이퍼간_SD", "재현성", "Lot내_증가", "Lot내_감소", "깊이_부분r", "깊이_p", "NU_부분r", "NU_p", "S1_처음", "S1", "근거", "묶음", "선정"]
    print(t[show].round(3).to_string())

    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})
    s = sel.assign(o=sel[["깊이_부분r", "NU_부분r"]].abs().max(axis=1)).sort_values(["역할", "o"])
    y = np.arange(len(s))
    fig, ax = plt.subplots(1, 3, figsize=(14, 0.42 * len(s) + 1.8), sharey=True, gridspec_kw={"width_ratios": [1, 1, 0.8]})
    for a, col, pc, ttl in [(ax[0], "깊이_부분r", "깊이_p", "평균 깊이와의 부분상관"), (ax[1], "NU_부분r", "NU_p", "NU와의 부분상관 (L6W7 제외)")]:
        a.barh(y, s[col], 0.6, color=np.where(s[pc] < 0.05, "#1428A0", "#cbd5e1")); a.axvline(0, color="black", lw=0.8)
        a.set(xlim=(-0.9, 0.9), title=ttl, xlabel="부분 r (진한 색: 다중비교 p < 0.05)"); a.grid(axis="x", alpha=0.3); a.set_axisbelow(True)
    ax[2].barh(y, s["Lot내_증가"], 0.6, color="#0f766e", label="증가"); ax[2].barh(y, -s["Lot내_감소"], 0.6, color="#d97706", label="감소")
    ax[2].axvline(0, color="black", lw=0.8); ax[2].set(xlim=(-10.5, 10.5), title="번호에 따른 방향 (Lot 수)", xlabel="감소 Lot 수 | 증가 Lot 수")
    ax[2].set_xticks([-10, -5, 0, 5, 10], [10, 5, 0, 5, 10]); ax[2].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False); ax[2].grid(axis="x", alpha=0.3); ax[2].set_axisbelow(True)
    ax[0].set_yticks(y, [f"[{a}] {b} · {c}" for a, b, c in zip(s["역할"], s["의미"], s["단계"])])
    fig.tight_layout(); fig.savefig(PNG / "02_process_variables.png", dpi=200)


if __name__ == "__main__":
    main()
