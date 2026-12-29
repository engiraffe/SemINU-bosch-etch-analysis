"""Platen 로드 커패시터(SF6L 단계)가 처음 보는 Lot의 평균 식각 깊이 예측을 개선하는지 검증한다.

입력: 1.dataset/02_preprocessed/process_variables_wafer.csv (02_process_variables.py 출력), 원본 89점 CSV
실행: python SemINU_01.BOSCH/3.analysis/py/03_load_capacitor_validation.py  (numpy, pandas, matplotlib)

판정 기준 (이 스크립트 실행 전에 고정). C1-C4는 01과 같다. 다섯 가지를 모두 만족해야 "예측 개선 확인"으로 본다.
  C1. 번호(1·2차)와 SF6 구간 수를 통제한 계수의 Lot 부트스트랩 95% CI가 0을 포함하지 않는다.
  C2. Lot 내 순열검정 p < 0.05.
  C3. LOLO MAE가 줄고, 10개 Lot 중 7개 이상에서 개선된다.
  C4. Lot 1-6 학습 -> Lot 7-10 평가에서도 MAE가 준다.
  C5. 변수 선택까지 학습 Lot 안에서 다시 해도(중첩 검증) LOLO MAE가 줄고, 7개 Lot 이상에서 개선된다.
주의: 이 변수는 같은 88장에서 골랐다. C1-C4는 선택에 따른 낙관을 포함하므로 C5가 핵심이다.
"""
from importlib import import_module
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
v1 = import_module("01_depth_drift_validation")
within, fe_coef, predict, lolo = v1.within, v1.fe_coef, v1.predict, v1.lolo

SEED, N = 20261224, 5000
BASE = ["no", "no2", "n_sf6"]
X, X_DEP = "PlatenRFLoadCapacitor__SF6L", "PlatenRFLoadCapacitor__DEP"
LABEL = {"PlatenRFLoadCapacitor": "로드 커패시터", "PlatenRFTuningCapacitor": "튜닝 커패시터"}


def load():
    d = pd.read_csv(v1.DATA / "01_BOSCH Plasma-Etching Dataset/Si_Oxide_etch_89_points.csv")
    y = d.groupby(["experiment_key", "lot_number", "wafer_number"])["si_etch"].mean().rename("depth").reset_index()
    m = y.merge(pd.read_csv(v1.DATA / "02_preprocessed/process_variables_wafer.csv"), on="experiment_key", validate="one_to_one")
    m = m.rename(columns={"lot_number": "lot"}).sort_values(["lot", "wafer_number"]).reset_index(drop=True)
    m["no"] = m["wafer_number"].astype(float); m["no2"] = m["no"] ** 2
    return m


def partial(m, x, ctrl):
    lot = m["lot"]
    Z = within(m[ctrl], lot); H = np.eye(len(m)) - Z @ np.linalg.pinv(Z)
    return H, H @ within(m[["depth"]], lot)[:, 0], H @ within(m[[x]], lot)[:, 0]


def main():
    rng, m = np.random.default_rng(SEED), load()
    lot, y = m["lot"].to_numpy(), m["depth"].to_numpy()
    lots, tr, te = np.unique(lot), lot <= 6, lot > 6
    feats = [c for c in m if "__" in c and m[c].std() > 1e-9]
    by_lot = lambda e: pd.Series(e).groupby(lot).mean()

    # C1 계수와 Lot 부트스트랩
    b, _ = fe_coef(m, BASE + [X])
    W, yc = within(m[BASE + [X]], lot), within(m[["depth"]], lot)[:, 0]
    XX = np.array([W[lot == L].T @ W[lot == L] for L in lots]); Xy = np.array([W[lot == L].T @ yc[lot == L] for L in lots])
    pick = rng.integers(0, len(lots), (N, len(lots)))
    lo, hi = np.percentile(np.linalg.solve(XX[pick].sum(1), Xy[pick].sum(1)[..., None])[:, -1, 0], [2.5, 97.5])

    # C2 Lot 내 순열
    H, ry, rx = partial(m, X, BASE)
    r = np.corrcoef(ry, rx)[0, 1]
    P = np.empty((len(m), N))
    for L in lots:
        i = np.flatnonzero(lot == L); P[i] = rx[i][rng.random((len(i), N)).argsort(0)]
    P = H @ P
    null = (ry @ P) / (np.linalg.norm(ry) * np.linalg.norm(P, axis=0))
    p = (1 + (np.abs(null) >= abs(r)).sum()) / (N + 1)

    # C3, C4 고정 변수
    names = {"번호 1·2차 + SF6 (기준)": BASE, "기준 + 로드 커패시터 SF6L": BASE + [X], "기준 + 로드 커패시터 DEP": BASE + [X_DEP]}
    err = {k: np.abs(y - lolo(m, c)) for k, c in names.items()}
    fwd = {k: np.abs(y[te] - predict(m, c, tr, te)).mean() for k, c in names.items()}

    # C5 중첩: 바깥 Lot을 뺀 자료의 내부 LOLO로 변수를 고른다
    def choose(d):
        yy = d["depth"].to_numpy()
        s = {c: np.abs(yy - lolo(d, BASE + [c])).mean() for c in feats}
        return min(s, key=s.get)
    pn, chosen = np.zeros(len(m)), {}
    for L in lots:
        chosen[L] = choose(m[lot != L].reset_index(drop=True))
        pn[lot == L] = predict(m, BASE + [chosen[L]], lot != L, lot == L)
    N_ = "기준 + 학습 Lot에서 고른 변수"
    err[N_] = np.abs(y - pn)
    c6 = choose(m[tr].reset_index(drop=True))
    fwd[N_] = np.abs(y[te] - predict(m, BASE + [c6], tr, te)).mean()

    B, F = list(names)[:2]
    E = pd.DataFrame({k: by_lot(e) for k, e in err.items()})
    perf = pd.DataFrame({"LOLO MAE": {k: e.mean() for k, e in err.items()}, "LOLO RMSE": {k: np.sqrt((e ** 2).mean()) for k, e in err.items()},
                         "Lot 7-10 MAE": fwd, "기준보다 나은 Lot": {k: int((E[k] < E[B]).sum()) for k in E}})
    # MAE 차이의 Lot 부트스트랩 CI (판정에는 쓰지 않음)
    n_l = pd.Series(lot).value_counts().sort_index().to_numpy()
    for k in E:
        d = (E[k] - E[B]).to_numpy() * n_l
        perf.loc[k, ["차이 CI 하한", "차이 CI 상한"]] = np.percentile(d[pick].sum(1) / n_l[pick].sum(1), [2.5, 97.5])

    g = lambda k: perf.loc[k, "LOLO MAE"]
    crit = pd.DataFrame([
        ("C1 계수 CI가 0 제외", lo * hi > 0, f"{b:.3f} [{lo:.3f}, {hi:.3f}] µm/단위"),
        ("C2 순열검정 p<0.05", p < 0.05, f"부분 r={r:.3f}, p={p:.4f}"),
        ("C3 LOLO 개선, 7개 Lot 이상", g(F) < g(B) and perf.loc[F, "기준보다 나은 Lot"] >= 7, f"{g(B):.4f} -> {g(F):.4f}, {perf.loc[F, '기준보다 나은 Lot']}/10"),
        ("C4 Lot 7-10 개선", fwd[F] < fwd[B], f"{fwd[B]:.4f} -> {fwd[F]:.4f}"),
        ("C5 변수 선택 포함 LOLO 개선", g(N_) < g(B) and perf.loc[N_, "기준보다 나은 Lot"] >= 7, f"{g(B):.4f} -> {g(N_):.4f}, {perf.loc[N_, '기준보다 나은 Lot']}/10"),
    ], columns=["기준", "충족", "값"])

    # 사후 점검
    rr = lambda d, x=X, c=BASE: np.corrcoef(*partial(d.reset_index(drop=True), x, c)[1:])[0, 1]
    dm = pd.get_dummies(m["wafer_number"], prefix="w", drop_first=True, dtype=float)
    keep = np.argsort(np.abs(rx))[:-5]
    lot_r = [rr(m[lot != L]) for L in lots]
    m["x_d1"] = m[X] - m.groupby("lot")[X].transform("first")
    ed = np.abs(y - lolo(m, BASE + ["x_d1"]))
    post = {
        "Lot 하나씩 제외한 부분 r": f"{min(lot_r):.3f} ~ {max(lot_r):.3f}",
        "번호를 범주로 통제한 부분 r": rr(pd.concat([m, dm], axis=1), X, list(dm) + ["n_sf6"]),
        "잔차가 큰 5장 제외한 부분 r": np.corrcoef(ry[keep], rx[keep])[0, 1],
        "1번 웨이퍼 제외한 부분 r": rr(m[m["no"] > 1]),
        "SF6 100회 웨이퍼만의 부분 r": rr(m[m["n_sf6"] == 100], X, ["no", "no2"]),
        "Lot별 잔차 상관이 양수인 Lot 수": int(sum(np.corrcoef(ry[lot == L], rx[lot == L])[0, 1] > 0 for L in lots)),
        "튜닝 커패시터 SF6L까지 통제한 부분 r": rr(m, X, BASE + ["PlatenRFTuningCapacitor__SF6L"]),
        "Lot 평균끼리의 상관 (n=10)": m.groupby("lot")[[X, "depth"]].mean().corr().iloc[0, 1],
        "첫 웨이퍼 대비 변화량 LOLO MAE": f"{ed.mean():.4f}, {int((by_lot(ed) < E[B]).sum())}/10, Lot 7-10 {np.abs(y[te] - predict(m, BASE + ['x_d1'], tr, te)).mean():.4f}",
        "SF6 1회당 깊이: 기준 / 변수 추가": f"{fe_coef(m, BASE)[0]:.3f} / {fe_coef(m, ['no', 'no2', X, 'n_sf6'])[0]:.3f}",
        "중첩에서 고른 변수": {int(k): v for k, v in chosen.items()}, "Lot 1-6에서 고른 변수": c6,
    }
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 20)
    print(f"n={len(m)}, 후보 {len(feats)}개"); print(perf.round(4).to_string()); print(crit.to_string()); print(E.round(3).T.to_string())
    for k, q in post.items(): print(f"  {k}: {q if isinstance(q, (str, dict, int)) else round(float(q), 3)}")
    perf.round(4).rename_axis("모델").to_csv(v1.CSV / "03_load_capacitor_comparison.csv", encoding="utf-8-sig")

    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.8))
    for k, c, s in [(B, "#94a3b8", "o"), (F, "#1428A0", "s"), (N_, "#d97706", "^")]:
        ax[0].plot(E.index, E[k], s, color=c, ms=8, label=f"{k} (평균 {g(k):.3f})")
    ax[0].vlines(E.index, E[[B, F, N_]].min(axis=1), E[[B, F, N_]].max(axis=1), color="#cbd5e1", lw=1, zorder=0)
    ax[0].set(xlabel="검증에 쓴 Lot", ylabel="평균 깊이 MAE (µm)", title="처음 보는 Lot에 대한 예측 오차", xticks=lots, ylim=(0, E[[B, F, N_]].max().max() * 1.35))
    ax[0].legend(loc="upper left", fontsize=8); ax[0].grid(axis="y", alpha=0.3)
    ax[1].scatter(rx, ry, color="#0f766e", alpha=0.7); ax[1].axhline(0, color="gray", lw=0.8); ax[1].axvline(0, color="gray", lw=0.8); ax[1].grid(alpha=0.3)
    ax[1].set(xlabel="로드 커패시터 잔차 (기록 단위)", ylabel="평균 깊이 잔차 (µm)", title=f"Lot·번호·SF6 횟수를 뺀 뒤의 관계 (r={r:.2f})")
    fig.tight_layout(); fig.savefig(v1.PNG / "03_load_capacitor_validation.png", dpi=200)


if __name__ == "__main__":
    main()
