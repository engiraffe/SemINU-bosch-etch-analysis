"""BOSCH 전처리: 9점 좌표 정합, 공정 센서 복호화, SF6/C4F8 구간 요약 (EDA1 6절, EDA2의 센서 요약 코드를 기반으로 수정).

원본(1.dataset/01_...)은 읽기만 하고 결과를 1.dataset/02_preprocessed/에 저장한다.
실행: python SemINU_01.BOSCH/2.EDA/bosch_preprocess.py   (필요: numpy, pandas, h5py)
"""
from pathlib import Path
import re

import h5py
import numpy as np
import pandas as pd

CASE = Path(__file__).resolve().parents[1]
DATA = CASE / "1.dataset/01_BOSCH Plasma-Etching Dataset"
OUT = CASE / "1.dataset/02_preprocessed"
PREFIX = "Stat3_Etch_MV_"
TICK_S = 0.2          # 기록 간격 (5 Hz, Readme.pdf 2.2)
GAP_S = 5             # 이보다 긴 간격은 기록 공백으로 본다
RF_ON_W, SF6_MIN, C4F8_MIN = 1000, 300, 150  # 구간 판정값: 설정치(약 2,800 / 600 / 300)의 절반 이하 수준
KEYS = ["experiment_key", "X_89frame", "Y_89frame"]


def align_9_points(d9, d89):
    """9점 좌표를 89점 좌표계로 180° 회전한 열을 추가한다. 원본 열은 바꾸지 않는다."""
    d9 = d9.dropna(subset=["experiment_key"]).copy()  # 웨이퍼 키가 없는 9행 제외
    d9["X_89frame"], d9["Y_89frame"] = -d9["X"], -d9["Y"]
    ref = d89.rename(columns={"X": "X_89frame", "Y": "Y_89frame", "si_etch": "si_etch_89"})
    out = d9.merge(ref[KEYS + ["si_etch_89"]], on=KEYS, how="left", validate="one_to_one")

    # 계측법 간 차이. 보정량은 해당 LOT을 제외한 나머지 LOT에서만 추정한다(누출 방지).
    diff = out["si_etch_89"] - out["si_etch"]
    out["offset_other_lots_um"] = out["lot_number"].map(
        {lot: diff[out["lot_number"] != lot].mean() for lot in out["lot_number"].unique()})
    out["si_etch_offset_corrected"] = out["si_etch"] + out["offset_other_lots_um"]
    return out


def load_decoder(data_dir=DATA):
    """uint16 코드 -> 실제 센서 수치 사전."""
    with h5py.File(data_dir / "Dictionary_process.nc", "r") as fd:
        return fd["data"][:].astype(float)


def read_wafer(f, group, decoder):
    """웨이퍼 1장의 복호화 시계열과 (상대시간, 끝에서 제외한 행 수)를 반환한다.

    일부 로그는 약 42초 공백 뒤에 1행이 더 붙어 있다. 식각 종료 후의 값이므로 공백 뒤는 제외한다.
    """
    g = f[group]
    feats = [x.decode("utf-8") if isinstance(x, bytes) else str(x) for x in g["feature"][:]]
    df = pd.DataFrame(decoder[g["data"][:]], columns=[c.replace(PREFIX, "") for c in feats])
    t = g["times"][:].astype(float)
    gap = np.flatnonzero(np.diff(t) > GAP_S)
    n = gap[0] + 1 if len(gap) else len(t)
    return df.iloc[:n], t[:n] - t[0], len(t) - n


def phase_masks(df):
    """플라즈마가 켜진 상태에서 SF6 식각 / C4F8 보호막 구간을 가스 유량으로 구분한다."""
    on = df["SourceRFLoadPower"] > RF_ON_W
    return on, on & (df["Gas5Flow"] > SF6_MIN), on & (df["Gas4Flow"] > C4F8_MIN)


def summarize_sensors(data_dir=DATA):
    """웨이퍼별 SF6·C4F8 구간의 센서 평균과 표준편차. 점화 전후 대기 구간은 제외한다."""
    decoder, rows = load_decoder(data_dir), []
    count = lambda m: int((np.diff(np.r_[0, m.astype(int)]) == 1).sum())
    with h5py.File(data_dir / "Process_data.nc", "r") as f:
        for w in sorted(f.keys()):
            m = re.match(r"Day_(\d{4})_(\d{2})_(\d{2})_Wafer_(\d{2})", w)
            if not m:
                continue
            df, t, dropped = read_wafer(f, w, decoder)
            on, sf6, c4f8 = phase_masks(df)
            row = {"experiment_key": f"{m[1]}-{m[2]}-{m[3]}_{m[4]}", "h5_group": w,
                   "n_ticks": len(df), "n_dropped_tail": dropped,
                   "n_features": df.shape[1], "rf_start_s": t[on.to_numpy().argmax()], "rf_on_s": on.sum() * TICK_S,
                   "n_sf6": count(sf6), "n_c4f8": count(c4f8), "sf6_s": sf6.sum() * TICK_S, "c4f8_s": c4f8.sum() * TICK_S}
            for name, mask in [("sf6", sf6), ("c4f8", c4f8)]:
                part = df[mask]
                row.update({f"{c}_{name}_mean": v for c, v in part.mean().items()})
                row.update({f"{c}_{name}_std": v for c, v in part.std(ddof=0).items()})
            rows.append(row)
    return pd.DataFrame(rows)


def main():
    d89 = pd.read_csv(DATA / "Si_Oxide_etch_89_points.csv")
    d9 = pd.read_csv(DATA / "Si_Oxide_etch_9_points.csv")
    aligned, sensors = align_9_points(d9, d89), summarize_sensors()
    OUT.mkdir(exist_ok=True)
    aligned.to_csv(OUT / "si_etch_9_points_aligned.csv", index=False, encoding="utf-8")
    sensors.to_csv(OUT / "sensor_wafer_phase_summary.csv", index=False, encoding="utf-8")

    p = aligned.dropna(subset=["si_etch_89"])
    print(f"9점: {len(aligned)}행, 89점과 연결 {len(p)}행 / {p.experiment_key.nunique()}장")
    print(f"정합 후 r = {p.si_etch.corr(p.si_etch_89):.4f}, 89점-9점 = {(p.si_etch_89 - p.si_etch).mean():.4f} um")
    print(f"끝행 제외: {(sensors.n_dropped_tail > 0).sum()}장, SF6 구간 수 {sensors.n_sf6.value_counts().to_dict()}")
    print(f"센서: {len(sensors)}장, 채널 수 {sensors.n_features.value_counts().to_dict()}")


if __name__ == "__main__":
    main()
