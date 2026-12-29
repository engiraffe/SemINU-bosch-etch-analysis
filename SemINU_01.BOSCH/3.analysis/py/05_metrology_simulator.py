"""계측 전략 시뮬레이터: 일부 계측점으로 89점 깊이 분포를 복원하는 모델을 Lot 단위로 검증하고 오프라인 HTML을 만든다.

실행: python SemINU_01.BOSCH/3.analysis/py/05_metrology_simulator.py  (numpy, pandas)
입력: 원본 89점 CSV, 1.dataset/02_preprocessed/si_etch_9_points_aligned.csv (bosch_preprocess.py 출력)
출력: 3.analysis/csv/05_layout_comparison.csv, 05_point_count_curve.csv, 4.result/BOSCH_METROLOGY_SIMULATOR.html

복원 모델: 학습 Lot의 위치별 평균과 공분산으로, 측정점 값이 주어졌을 때 나머지 위치의 조건부 평균을 구한다.
모든 성능은 평가할 Lot을 통째로 뺀 나머지 Lot으로 학습한 값(LOLO)이다.
레시피를 바꾸는 공정 시뮬레이터가 아니다.
"""
from importlib import import_module
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
v1 = import_module("01_depth_drift_validation")
TEMPLATE = HERE.parent / "html/05_simulator_template.html"
OUTPUT = v1.CASE / "4.result/BOSCH_METROLOGY_SIMULATOR.html"
SEED, LAM, CLIP, K_MAX, LOCAL_UM = 20261224, 0.05, 4, 20, 3.0   # LAM: 공분산 대각 보강 비율. CLIP: 학습값 제한 폭. LOCAL_UM: 국부 이상 판정(µm)
DIAG = [(38, 38), (38, -38), (-38, 38), (-38, -38)]
AX = lambda r: [(r, 0), (-r, 0), (0, r), (0, -r)]
LAYOUTS = {"기존 9점": [(0, 0), *AX(76), *DIAG], "대안 9점 (95 mm)": [(0, 0), *AX(95), *DIAG], "13점": [(0, 0), *AX(76), *DIAG, *AX(95)]}


def load():
    d = pd.read_csv(v1.DATA / "01_BOSCH Plasma-Etching Dataset/Si_Oxide_etch_89_points.csv")
    d["x"], d["y"] = (d["X"] / 1000).round().astype(int), (d["Y"] / 1000).round().astype(int)
    M = d.pivot(index="experiment_key", columns=["x", "y"], values="si_etch").round(3)
    info = d.groupby("experiment_key")[["lot_number", "wafer_number"]].first().loc[M.index]
    xy = [tuple(map(int, c)) for c in M.columns]
    a = pd.read_csv(v1.DATA / "02_preprocessed/si_etch_9_points_aligned.csv").dropna(subset=["si_etch_89"])
    a["p"] = [xy.index((round(x / 1000), round(y / 1000))) for x, y in zip(a["X_89frame"], a["Y_89frame"])]
    hand = a.pivot(index="experiment_key", columns="p", values="si_etch_offset_corrected").reindex(M.index).round(3)
    return M.to_numpy(), info["lot_number"].to_numpy(int), info["wafer_number"].to_numpy(int), list(M.index), xy, hand


def model(Y, lam=LAM):
    """위치별 중앙값에서 CLIP배 강건 SD(1.4826*MAD)를 넘는 학습값은 그 경계로 제한한 뒤 평균과 공분산을 구한다."""
    med = np.median(Y, 0); sd = 1.4826 * np.median(np.abs(Y - med), 0)
    Y = np.clip(Y, med - CLIP * sd, med + CLIP * sd)
    C = np.cov(Y.T)
    return Y.mean(0), C + lam * np.trace(C) / len(C) * np.eye(len(C))


def reconstruct(mu, C, idx, z, noise=0.0):
    """웨이퍼별 복원. 한 점의 측정값이 나머지 측정점으로 예상한 값과 LOCAL_UM 넘게 다르면 국부 이상으로 보고,
    그 점에는 측정값을 그대로 두되 다른 위치의 복원에는 쓰지 않는다. (복원, 평행이동, 이상 점 목록)을 돌려준다."""
    idx = np.asarray(idx); rec, shift, found = [], [], []
    for row in z:
        on = np.ones(len(idx), bool)
        while on.any():
            i = idx[on]; d = row[on] - mu[i]
            Ki = np.linalg.inv(C[np.ix_(i, i)] + noise ** 2 * np.eye(len(i)))
            a = Ki @ d; r = a / np.diag(Ki)          # r: 그 점을 뺀 나머지로 예측했을 때의 잔차
            j = np.abs(r).argmax()
            if abs(r[j]) <= LOCAL_UM:
                break
            on[np.flatnonzero(on)[j]] = False
        p, s = (mu + a @ C[i], mu + d.mean()) if on.any() else (mu.copy(), mu.copy())
        p[idx[~on]] = row[~on]
        rec.append(p); shift.append(s); found.append(idx[~on].tolist())
    return np.array(rec), np.array(shift), found


def greedy(C, k):
    """남는 불확실성(조건부 분산의 합)을 가장 많이 줄이는 점을 하나씩 고른다."""
    R, out = C.copy(), []
    for _ in range(k):
        g = (R ** 2).sum(0) / np.maximum(np.diag(R), 1e-12); g[out] = -1
        j = int(g.argmax()); out.append(j)
        R = R - np.outer(R[:, j], R[j]) / R[j, j]
    return out


nu = lambda a: 100 * (a.max(1) - a.min(1)) / (2 * a.mean(1))


def lolo(Y, lot, pick, Z=None, noise=0.0, lam=LAM):
    """pick(C) -> 측정점. Z가 있으면 그 값을 측정값으로 쓴다. 세 방법의 예측을 돌려준다."""
    Z = Y if Z is None else Z
    P = {k: np.zeros_like(Y) for k in ("평균맵만", "평균맵+평행이동", "복원 모델")}
    for L in np.unique(lot):
        te = lot == L; mu, C = model(Y[~te], lam); idx = pick(C)
        P["평균맵만"][te] = mu
        P["복원 모델"][te], P["평균맵+평행이동"][te], _ = reconstruct(mu, C, idx, Z[te][:, idx], noise)
    return P


def score(P, Y, lot):
    e = P - Y; w = np.sqrt((e ** 2).mean(1))
    return {"맵 RMSE": np.sqrt((e ** 2).mean()), "평균깊이 MAE": np.abs(e.mean(1)).mean(), "NU 오차 중앙값": np.median(np.abs(nu(P) - nu(Y))),
            "NU 오차 최대": np.abs(nu(P) - nu(Y)).max(), "웨이퍼 RMSE 중앙값": np.median(w), "최악 Lot RMSE": max(np.sqrt((e[lot == L] ** 2).mean()) for L in np.unique(lot))}


def main():
    Y, lot, no, keys, xy, hand = load()
    at = lambda pts: [xy.index(p) for p in pts]
    noise_z = np.round(np.random.default_rng(SEED).standard_normal(Y.shape), 2)
    lay = {k: at(v) for k, v in LAYOUTS.items()}
    rows = []
    for name, idx in lay.items():
        P = lolo(Y, lot, lambda C: idx)
        rows.append((name, "직접 계산", np.nan, np.abs(Y[:, idx].mean(1) - Y.mean(1)).mean(), np.median(np.abs(nu(Y[:, idx]) - nu(Y))), np.abs(nu(Y[:, idx]) - nu(Y)).max(), np.nan, np.nan))
        rows += [(name, k, *score(p, Y, lot).values()) for k, p in P.items()]
    P = lolo(Y, lot, lambda C: greedy(C, 9))
    rows += [("선택 9점 (Lot마다 다시 선택)", k, *score(p, Y, lot).values()) for k, p in P.items()]
    h = hand.notna().all(axis=1).to_numpy(); hi = [int(c) for c in hand.columns]
    Zh = np.full_like(Y, np.nan); Zh[:, hi] = hand.to_numpy()
    assert sorted(hi) == sorted(lay["기존 9점"])
    # 학습은 88장 전체의 다른 Lot으로, 평가는 수동 계측이 있는 73장으로 한다
    Ph = lolo(Y, lot, lambda C: hi, Z=np.where(np.isnan(Zh), Y, Zh)); Pr = lolo(Y, lot, lambda C: hi)
    rows += [("실제 수동 9점 (73장)", k, *score(p[h], Y[h], lot[h]).values()) for k, p in Ph.items()]
    rows += [("같은 73장, 89점에서 추출", "복원 모델", *score(Pr["복원 모델"][h], Y[h], lot[h]).values())]
    cols = ["배치", "방법", "맵 RMSE", "평균깊이 MAE", "NU 오차 중앙값", "NU 오차 최대", "웨이퍼 RMSE 중앙값", "최악 Lot RMSE"]
    T = pd.DataFrame(rows, columns=cols)
    curve = pd.DataFrame([{"점 수": k, **{m: score(p, Y, lot)["웨이퍼 RMSE 중앙값"] for m, p in lolo(Y, lot, lambda C: greedy(C, k)).items()}} for k in range(1, K_MAX + 1)])
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 20)
    print(T.round(3).to_string()); print(curve.round(3).T.to_string())
    print("LAM 민감도 (기존 9점 / 13점 RMSE):", {l: [round(score(lolo(Y, lot, lambda C: lay[k], lam=l)["복원 모델"], Y, lot)["맵 RMSE"], 3) for k in ("기존 9점", "13점")] for l in (0.005, 0.02, 0.05, 0.1, 0.3)})
    med = np.median(Y, 0); far = np.abs(Y - med) > CLIP * 1.4826 * np.median(np.abs(Y - med), 0)
    print("제한된 값(전체 자료 기준):", [(keys[w], xy[p], round(Y[w, p] - med[p], 2)) for w, p in np.argwhere(far)])
    by = {k: [np.sqrt(((lolo(Y, lot, lambda C: i)[m] - Y)[lot == L] ** 2).mean()).round(3) for L in np.unique(lot)] for k, i in lay.items() for m in ["복원 모델"]}
    by["평균맵만"] = [np.sqrt(((lolo(Y, lot, lambda C: lay["기존 9점"])["평균맵만"] - Y)[lot == L] ** 2).mean()).round(3) for L in np.unique(lot)]
    print(pd.DataFrame(by, index=np.unique(lot)).T.to_string())
    ok = ~far.any(1)
    n_flag = {}
    for name, i in {**lay, "89점 전체": list(range(89))}.items():
        n_flag[name] = [(keys[w], xy[p]) for L in np.unique(lot) for w, f in zip(np.flatnonzero(lot == L), reconstruct(*model(Y[lot != L]), i, Y[lot == L][:, i])[2]) for p in f]
    print("국부 이상으로 판정된 점:", n_flag)
    extra = lay["기존 9점"] + at([(-76, -38), (95, -19)])
    print("기존 9점 + 이상 위치 2곳:", {k: round(float(v), 3) for k, v in score(lolo(Y, lot, lambda C: extra)["복원 모델"], Y, lot).items()})
    print("이상 웨이퍼 제외 RMSE:", {k: round(np.sqrt(((lolo(Y, lot, lambda C: i)["복원 모델"] - Y)[ok] ** 2).mean()), 3) for k, i in lay.items()}, "평균맵", round(np.sqrt(((lolo(Y, lot, lambda C: [44])["평균맵만"] - Y)[ok] ** 2).mean()), 3))
    T.round(4).to_csv(v1.CSV / "05_layout_comparison.csv", index=False, encoding="utf-8-sig")
    curve.round(4).to_csv(v1.CSV / "05_point_count_curve.csv", index=False, encoding="utf-8-sig")

    if not TEMPLATE.exists():
        print("템플릿 없음: HTML은 만들지 않음"); return
    # 화면(JavaScript) 계산을 대조할 Python 기준값
    check, KEY = [], ["맵 RMSE", "평균깊이 MAE", "NU 오차 중앙값", "웨이퍼 RMSE 중앙값"]
    for name, idx, s in [*[(k, i, 0.0) for k, i in lay.items()], ("13점", lay["13점"], 0.2), ("기존 9점", lay["기존 9점"], 0.1), ("이상 포함", extra, 0.0), ("이상 포함", extra, 0.1)]:
        p = lolo(Y, lot, lambda C: idx, Z=Y + s * noise_z, noise=s)
        check.append({"idx": idx, "noise": s, "hand": False, "rec": [score(p["복원 모델"], Y, lot)[c] for c in KEY], "shift": [score(p["평균맵+평행이동"], Y, lot)[c] for c in KEY]})
    check.append({"idx": hi, "noise": 0.0, "hand": True, "rec": [score(Ph["복원 모델"][h], Y[h], lot[h])[c] for c in KEY], "shift": [score(Ph["평균맵+평행이동"][h], Y[h], lot[h])[c] for c in KEY]})
    data = {"xy": xy, "keys": keys, "lot": lot.tolist(), "no": no.tolist(), "Y": Y.tolist(), "noise": noise_z.tolist(), "lam": LAM, "clip": CLIP, "local": LOCAL_UM,
            "hand": {"idx": hi, "z": [None if not o else r for o, r in zip(h, hand.to_numpy().tolist())]},
            "layouts": lay, "curve": curve.round(4).to_numpy().tolist(), "check": check}
    SCENE = Path(__file__).resolve().parents[3] / "SemINU_Presentation" / "BOSCH_SCENE"
    core = (TEMPLATE.parent / "05_core.js").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 화면용 시뮬레이터와 발표용 장면이 같은 계산 코드와 자료를 쓴다
    scene_core = "const N=D.xy.length,W=D.Y.length,LOTS=[...new Set(D.lot)].sort((a,b)=>a-b);\n" + core
    for src, out, c in [(TEMPLATE, OUTPUT, core), (TEMPLATE.parent / "05_scene.js", SCENE / "BOSCH_METROLOGY_SCENE.js", scene_core)]:
        text = src.read_text(encoding="utf-8")
        assert text.count("/*DATA*/null") == 1 and text.count("/*CORE*/") == 1
        out.write_text(text.replace("/*CORE*/", c).replace("/*DATA*/null", blob), encoding="utf-8", newline="\n")
        print("저장:", out.name, out.stat().st_size // 1024, "KB")
    demo = SCENE / "BOSCH_METROLOGY_SCENE_DEMO.html"
    demo.write_text((TEMPLATE.parent / "05_scene_demo.html").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")

if __name__ == "__main__":
    main()
