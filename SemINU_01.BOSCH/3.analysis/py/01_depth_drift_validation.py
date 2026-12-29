"""TuningCap 드리프트가 SF6 구간 수와 웨이퍼 번호를 넘어 평균 식각 깊이를 설명하는지 검증한다.

입력: 1.dataset/02_preprocessed/sensor_wafer_phase_summary.csv, 원본 89점 CSV (읽기 전용)
실행: python SemINU_01.BOSCH/3.analysis/py/01_depth_drift_validation.py  (numpy, pandas, matplotlib)

판정 기준 (실행 전에 고정). 네 가지를 모두 만족해야 "추가 설명력 있음"으로 본다.
  C1. Lot 고정효과 + 번호(1차, 2차) + SF6 구간 수를 통제한 계수의 Lot 부트스트랩 95% CI가 0을 포함하지 않는다.
  C2. Lot 내 순열검정 p < 0.05.
  C3. Lot 제외 검증(LOLO)에서 MAE가 줄고, 10개 Lot 중 7개 이상에서 개선된다.
  C4. Lot 1-6 학습 -> Lot 7-10 평가에서도 MAE가 준다.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CASE = HERE.parents[1]
DATA, CSV, PNG = CASE / "1.dataset", HERE.parent / "csv", HERE.parent / "png"
SEED, N_BOOT, N_PERM = 20261224, 5000, 5000
CAP = "PlatenRFTuningCapacitor_sf6_mean"


def load():
    d89 = pd.read_csv(DATA / "01_BOSCH Plasma-Etching Dataset/Si_Oxide_etch_89_points.csv")
    y = d89.groupby(["experiment_key", "lot_number", "wafer_number"])["si_etch"].mean().rename("depth").reset_index()
    s = pd.read_csv(DATA / "02_preprocessed/sensor_wafer_phase_summary.csv")
    m = y.merge(s, on="experiment_key", validate="one_to_one").copy()
    m["no"], m["no2"] = m["wafer_number"].astype(float), m["wafer_number"].astype(float) ** 2
    return m.rename(columns={"lot_number": "lot", CAP: "cap"})


def within(a, lot):
    a = pd.DataFrame(np.asarray(a, float))
    return (a - a.groupby(np.asarray(lot)).transform("mean")).to_numpy()


def fe_coef(m, cols):
    """Lot 고정효과 회귀. 마지막 변수의 계수와 잔차 표준편차."""
    X, y = within(m[cols], m["lot"]), within(m[["depth"]], m["lot"])[:, 0]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    dof = len(m) - m["lot"].nunique() - len(cols)
    return b[-1], np.sqrt(((y - X @ b) ** 2).sum() / dof)


def predict(m, cols, tr, te):
    A = np.column_stack([np.ones(len(m)), m[cols].astype(float)]) if cols else np.ones((len(m), 1))
    mu, sd = A[tr].mean(0), A[tr].std(0); mu[0], sd[0] = 0, 1; sd[sd == 0] = 1
    A = (A - mu) / sd
    return A[te] @ np.linalg.lstsq(A[tr], m["depth"].to_numpy()[tr], rcond=None)[0]


def lolo(m, cols):
    p, lot = np.zeros(len(m)), m["lot"].to_numpy()
    for L in np.unique(lot):
        p[lot == L] = predict(m, cols, lot != L, lot == L)
    return p


def main():
    rng, m = np.random.default_rng(SEED), load()
    lot, y = m["lot"].to_numpy(), m["depth"].to_numpy()
    base = ["no", "no2", "n_sf6"]

    # 1. 고정효과 계수, Lot 부트스트랩, Lot 내 순열검정
    print(f"n={len(m)}, Lot {m.lot.nunique()}개 | Lot 내 상관(번호, TuningCap) = "
          f"{np.corrcoef(within(m[['no', 'cap']], lot).T)[0, 1]:.3f}")
    rows = []
    for name, ctrl in {"SF6 구간 수만": ["n_sf6"], "번호 + SF6": ["no", "n_sf6"], "번호 1·2차 + SF6": base}.items():
        b, s = fe_coef(m, ctrl + ["cap"])
        # Lot 단위 재표집: Lot 내 중심화 후 X'X, X'y는 Lot별 합이므로 합만 다시 구하면 된다
        X, yc = within(m[ctrl + ["cap"]], lot), within(m[["depth"]], lot)[:, 0]
        XX = np.array([X[lot == L].T @ X[lot == L] for L in np.unique(lot)])
        Xy = np.array([X[lot == L].T @ yc[lot == L] for L in np.unique(lot)])
        pick = rng.integers(0, len(XX), (N_BOOT, len(XX)))
        boots = np.linalg.solve(XX[pick].sum(1), Xy[pick].sum(1)[..., None])[:, -1, 0]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        rows.append({"통제 변수": name, "TuningCap 계수 (µm/단위)": b, "CI 하한": lo, "CI 상한": hi, "잔차 SD (µm)": s})
    coef = pd.DataFrame(rows)

    # 순열: 통제 변수로 설명되지 않는 TuningCap 잔차를 Lot 안에서 섞는다 (Freedman-Lane 방식의 X 잔차 순열)
    Z, yw, cw = within(m[base], lot), within(m[["depth"]], lot)[:, 0], within(m[["cap"]], lot)[:, 0]
    H = np.eye(len(Z)) - Z @ np.linalg.pinv(Z)
    proj = lambda v: H @ v
    ry, rc = proj(yw), proj(cw)
    r_obs = np.corrcoef(ry, rc)[0, 1]
    idx = [np.flatnonzero(lot == L) for L in np.unique(lot)]
    null = np.empty(N_PERM)
    for k in range(N_PERM):
        v = rc.copy()
        for i in idx:
            v[i] = rc[rng.permutation(i)]
        null[k] = np.corrcoef(ry, proj(v))[0, 1]
    p_perm = (1 + (np.abs(null) >= abs(r_obs)).sum()) / (N_PERM + 1)

    # 2. 처음 보는 Lot에 대한 예측
    m["cap_d1"] = m["cap"] - m.groupby("lot")["cap"].transform("first")   # Lot 첫 웨이퍼 대비 변화
    models = {"평균": [], "번호": ["no"], "번호 + SF6": ["no", "n_sf6"], "번호 1·2차 + SF6": base,
              "TuningCap + SF6": ["cap", "n_sf6"], "번호 1·2차 + SF6 + TuningCap": base + ["cap"],
              "번호 1·2차 + SF6 + TuningCap 변화량": base + ["cap_d1"]}
    tr, te = lot <= 6, lot > 6
    err, perf = {}, []
    for name, cols in models.items():
        e = np.abs(y - lolo(m, cols)); err[name] = pd.Series(e).groupby(lot).mean()
        ef = np.abs(y[te] - predict(m, cols, tr, te))
        perf.append({"모델": name, "LOLO MAE": e.mean(), "LOLO R2": 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum(),
                     "Lot 7-10 MAE": ef.mean()})
    perf = pd.DataFrame(perf).set_index("모델")
    B, F = "번호 1·2차 + SF6", "번호 1·2차 + SF6 + TuningCap"
    better = int((err[F] < err[B]).sum())

    # 3. TuningCap이 특별한가: 다른 센서 특징을 같은 자리에 넣었을 때의 LOLO MAE
    feats = [c for c in m if c.endswith(("_sf6_mean", "_sf6_std", "_c4f8_mean", "_c4f8_std"))
             and m[c].notna().all() and m[c].std() > 1e-9] + ["cap"]
    scan = pd.Series({c: np.abs(y - lolo(m, base + [c])).mean() for c in feats}).sort_values()

    ci = coef.iloc[-1]
    crit = pd.DataFrame([
        ("C1 계수 CI가 0 제외", ci["CI 하한"] * ci["CI 상한"] > 0, f"[{ci['CI 하한']:.3f}, {ci['CI 상한']:.3f}]"),
        ("C2 순열검정 p<0.05", p_perm < 0.05, f"부분 r={r_obs:.3f}, p={p_perm:.4f}"),
        ("C3 LOLO 개선, 7개 Lot 이상", perf.loc[F, "LOLO MAE"] < perf.loc[B, "LOLO MAE"] and better >= 7,
         f"MAE {perf.loc[B, 'LOLO MAE']:.4f} -> {perf.loc[F, 'LOLO MAE']:.4f}, {better}/10 Lot"),
        ("C4 Lot 7-10 개선", perf.loc[F, "Lot 7-10 MAE"] < perf.loc[B, "Lot 7-10 MAE"],
         f"MAE {perf.loc[B, 'Lot 7-10 MAE']:.4f} -> {perf.loc[F, 'Lot 7-10 MAE']:.4f}"),
    ], columns=["기준", "충족", "값"])

    # 4. 사후 점검 (판정에는 쓰지 않음)
    dummies = pd.get_dummies(m["wafer_number"], prefix="w", drop_first=True, dtype=float)
    md = pd.concat([m, dummies], axis=1)
    post = {"번호를 범주로 통제한 계수": fe_coef(md, list(dummies) + ["n_sf6", "cap"])[0]}
    drop = [fe_coef(m[m["lot"] != L], base + ["cap"])[0] for L in np.unique(lot)]
    post["Lot 1개씩 제외한 계수 범위"] = f"{min(drop):.2f} ~ {max(drop):.2f}"
    post["SF6 1회당 깊이 (번호 1·2차 통제, µm)"] = fe_coef(m, base)[0]
    keep = np.argsort(np.abs(rc))[:-5]
    post["TuningCap 잔차가 큰 5장 제외한 부분 r"] = np.corrcoef(ry[keep], rc[keep])[0, 1]
    post["부분 상관 (Spearman)"] = pd.Series(ry).corr(pd.Series(rc), method="spearman")
    # 센서 선택까지 학습 Lot 안에서만 수행하는 중첩 검증: 96개 중 최솟값을 고른 낙관을 제거한다
    nested, chosen = np.zeros(len(m)), []
    for L in np.unique(lot):
        tr_m = m[lot != L].reset_index(drop=True)
        inner = {c: np.abs(tr_m["depth"].to_numpy() - lolo(tr_m, base + [c])).mean() for c in feats}
        chosen.append(min(inner, key=inner.get))
        nested[lot == L] = predict(m, base + [chosen[-1]], lot != L, lot == L)
    post["중첩 선택 LOLO MAE"] = np.abs(y - nested).mean()
    en = pd.Series(np.abs(y - nested)).groupby(lot).mean()
    post["중첩 선택이 기준보다 나은 Lot 수"] = int((en < err[B]).sum())
    post["선택된 특징"] = pd.Series(chosen).value_counts().to_dict()

    pd.set_option("display.width", 200)
    for t, d in [("계수", coef), ("예측", perf), ("판정", crit)]:
        print(f"\n[{t}]"); print(d.round(4).to_string())
    print(f"\n[센서 대조] 기준 {perf.loc[B, 'LOLO MAE']:.4f}, TuningCap 순위 {list(scan.index).index('cap') + 1}/{len(scan)}")
    print(scan.head(8).round(4).to_string())
    print("\n[사후 점검]"); [print(f"  {k}: {v if isinstance(v, (str, dict, int)) else round(float(v), 4)}") for k, v in post.items()]
    print("\n[Lot별 MAE]"); print(pd.DataFrame({B: err[B], F: err[F]}).round(3).T.to_string())
    print("\n[Lot 평균 TuningCap / 깊이]"); print(m.groupby("lot")[["cap", "depth"]].mean().round(3).T.to_string())
    perf.round(4).to_csv(CSV / "01_depth_model_comparison.csv", encoding="utf-8")

    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})
    p_txt = "p<0.001" if p_perm < 0.001 else f"p={p_perm:.3f}"
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.8))
    names = list(perf.index)[::-1]
    pos = np.arange(len(names))
    for k, (c, col) in enumerate([("Lot 7-10 MAE", "#cbd5e1"), ("LOLO MAE", "#1428A0")]):
        b_ = ax[0].barh(pos + (k - 0.5) * 0.38, perf.loc[names, c], 0.38, color=col, label=c)
        ax[0].bar_label(b_, fmt="%.3f", padding=3, fontsize=8)
    ax[0].set_yticks(pos, names); ax[0].set(xlabel="평균 깊이 예측 MAE (µm)", title="처음 보는 Lot에 대한 예측 오차", xlim=(0, perf[["LOLO MAE", "Lot 7-10 MAE"]].max().max() * 1.15))
    ax[0].legend(loc="lower right"); ax[0].grid(axis="x", alpha=0.3); ax[0].set_axisbelow(True)
    ax[1].scatter(rc, ry, color="#0f766e", alpha=0.7)
    ax[1].axhline(0, color="gray", lw=0.8); ax[1].axvline(0, color="gray", lw=0.8); ax[1].grid(alpha=0.3)
    ax[1].set(xlabel="TuningCap 잔차 (기록 단위)", ylabel="평균 깊이 잔차 (µm)",
              title=f"Lot·번호·SF6 구간 수를 뺀 뒤의 관계 (r={r_obs:.2f}, 순열 {p_txt})")
    fig.tight_layout(); fig.savefig(PNG / "01_depth_drift_validation.png", dpi=200)


if __name__ == "__main__":
    main()
