"""BOSCH EDA 2. NOTEBOOK/EDA2.ipynb를 스크립트로 옮긴 것이다. 표는 콘솔에, 그림은 RESULT/에 저장한다.

실행: python SemINU_01.BOSCH/2.EDA/EDA2.py   (VS Code에서는 # %% 단위로 셀 실행 가능)
"""

# %% [markdown]
# # CASE 01 — EDA 2: 공정 센서와 식각 품질
#
# **목적:** 공정 센서 로그를 복호화하고 SF6 식각 / C4F8 보호막 구간으로 나눠, 웨이퍼 평균 깊이와 비균일도(NU)와의 관계를 탐색합니다.
#
# **전처리:** `bosch_preprocess.py`를 사용합니다. 값은 `Dictionary_process.nc`로 복호화하고, 플라즈마가 꺼진 대기 구간과 기록 공백 뒤의 마지막 1행은 제외합니다.
#
# **주의:** 모든 상관은 탐색 결과이며 인과관계가 아닙니다. 웨이퍼 번호는 처리 순번으로 추정한 값입니다. 필요 라이브러리: numpy, pandas, scipy, matplotlib, h5py

# %%
from pathlib import Path
import sys
import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT, RESULT = HERE.parents[1], HERE / "RESULT"
sys.path.insert(0, str(HERE))
from bosch_preprocess import DATA, load_decoder, phase_masks, read_wafer, summarize_sensors

def display(x):
    """노트북의 display 대신 표 전체를 콘솔에 출력한다."""
    print(x.to_string() if hasattr(x, "to_string") else x)


def save(fig, name, dpi=200):
    fig.savefig(RESULT / name, dpi=dpi, bbox_inches=None)
    plt.close(fig)


plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})
proc_file = DATA / "Process_data.nc"
decoder = load_decoder()   # uint16 코드 -> 실제 센서 수치
print("Data directory:", DATA.relative_to(ROOT).as_posix(), DATA.exists())

# %% [markdown]
# ## 1. 센서 파일 구조와 기록 공백

# %%
# 그룹(웨이퍼) 구조는 모두 같으므로 한 장만 표시
with h5py.File(proc_file, "r") as f:
    wafers = sorted(f.keys())
    n_ch = pd.Series([f[w]["feature"].shape[0] for w in wafers]).value_counts().to_dict()
    print(f"웨이퍼 {len(wafers)}장: {wafers[0]} ~ {wafers[-1]} | 채널 수별 장수: {n_ch}")
    for name, obj in f[wafers[0]].items():
        print(f"  {name:8s} shape={obj.shape} dtype={obj.dtype}")
    t_all = {w: f[w]["times"][:] for w in wafers}
gaps = pd.Series({w: np.diff(t).max() for w, t in t_all.items()})
print(f"5초 초과 기록 공백: {(gaps > 5).sum()}장, 길이 {gaps[gaps > 5].min():.1f}~{gaps[gaps > 5].max():.1f}초")

# %% [markdown]
# ## 2. 구간 판정 확인
#
# 점화 전에도 C4F8 유량이 흐르므로 가스만으로 구분하면 대기 구간이 섞입니다. `SourceRFLoadPower`가 켜진 구간만 사용합니다. Gas5를 SF6, Gas4를 C4F8로 본 것은 공정 주기(4.5초/1.5초, `Readme.pdf` 1절)와 유량 패턴에 근거한 해석입니다.

# %%
# 한 장의 로그에서 구간 판정이 맞는지 확인: 점화 전후와 식각 중 일부
with h5py.File(proc_file, "r") as f:
    df, t, dropped = read_wafer(f, "Day_2024_07_02_Wafer_01", decoder)
on, sf6, c4f8 = phase_masks(df)
print(f"제외한 끝행 {dropped}개 | 로그 {t[-1]:.1f}초 중 RF 켜짐 {on.sum() * 0.2:.1f}초 (SF6 {sf6.sum() * 0.2:.1f}, C4F8 {c4f8.sum() * 0.2:.1f})")

fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), sharey=True)
for ax, (a, b), title in zip(axes, [(0, 60), (300, 324)], ["로그 시작부: 점화 전 안정화 포함", "식각 중: 6초 주기"]):
    m = (t >= a) & (t <= b)
    ax.plot(t[m], df.Gas5Flow[m], color="#6366f1", label="Gas5Flow (SF6)")
    ax.plot(t[m], df.Gas4Flow[m], color="#0f766e", label="Gas4Flow (C4F8)")
    ax.fill_between(t[m], 0, 620, where=on[m], color="#f59e0b", alpha=0.12, step="mid", label="RF 켜짐")
    ax.set(title=title, xlabel="상대 시간 (s)"); ax.grid(alpha=0.3)
axes[0].set_ylabel("Gas flow (기록 단위)"); axes[0].legend(loc="upper left", fontsize=8)
fig.tight_layout(); save(fig, "eda2_phase_check.png")

# %% [markdown]
# ## 3. 센서 특징과 평균 식각 깊이
#
# Lot 차이와 웨이퍼 번호 추세가 상관을 만들 수 있어 세 가지를 나란히 비교합니다: 전체 상관, Lot 평균을 뺀 상관, 번호의 선형 추세까지 뺀 상관.

# %%
# 1. 웨이퍼별 구간 요약 + 89점 품질 지표
df_sensor = summarize_sensors()
d89 = pd.read_csv(DATA / "Si_Oxide_etch_89_points.csv")
def calc_wm(g):
    z = pd.to_numeric(g["si_etch"], errors="coerce").dropna()
    mean = z.mean()
    return pd.Series({"mean_um": mean, "sd_um": z.std(ddof=1), "NU_pct": 100 * (z.max() - z.min()) / (2 * mean)})

wm = d89.groupby(["experiment_key", "lot_number", "wafer_number"], sort=False).apply(calc_wm, include_groups=False).reset_index()
merged = wm.merge(df_sensor, on="experiment_key", how="inner", validate="one_to_one").copy()
print(f"센서 {len(df_sensor)}장, 89점 계측과 연결 {len(merged)}장")

# 2. 비교할 특징: 88장 모두에 있고 값이 변하는 채널만 사용
feat_cols = [c for c in merged if c.endswith(("_sf6_mean", "_sf6_std", "_c4f8_mean", "_c4f8_std"))]
valid_cols = [c for c in feat_cols if merged[c].notna().all() and merged[c].std(ddof=1) > 1e-9]

# 3. Lot 평균을 뺀 값, 그리고 웨이퍼 번호의 선형 추세까지 뺀 값
def within_lot(x):
    return x - x.groupby(merged["lot_number"]).transform("mean")
order = within_lot(merged["wafer_number"].astype(float))
def detrend(x):
    x = within_lot(x)
    return x - order * (x @ order) / (order @ order)

def corr_table(target, cols, mask=slice(None)):
    y = merged[target]
    return pd.DataFrame({"전체 r": {c: merged[c][mask].corr(y[mask]) for c in cols},
                         "Lot 내 r": {c: within_lot(merged[c])[mask].corr(within_lot(y)[mask]) for c in cols},
                         "번호 추세 제거 r": {c: detrend(merged[c])[mask].corr(detrend(y)[mask]) for c in cols}})

corr_mean = corr_table("mean_um", valid_cols)
df_resid = len(merged) - merged["lot_number"].nunique() - 2
tcrit = stats.t.ppf(1 - 0.025 / len(valid_cols), df_resid)
r_crit = tcrit / np.sqrt(df_resid + tcrit ** 2)
print(f"비교 특징 {len(valid_cols)}개, 다중비교(Bonferroni) 기준 |r| > {r_crit:.3f}: {(corr_mean['번호 추세 제거 r'].abs() > r_crit).sum()}개")
print("\n=== 평균 식각 깊이: 번호 추세를 제거한 뒤에도 연관이 큰 특징 TOP 10 ===")
display(corr_mean.sort_values("번호 추세 제거 r", key=abs, ascending=False).head(10).round(3))

# %% [markdown]
# ## 4. 센서 특징과 비균일도(NU)

# %%
# NU는 웨이퍼 1장(Lot 6 Wafer 7)이 지배하므로 제외 전후를 함께 본다
keep = merged["experiment_key"] != "2024-08-01_07"
nu_all = corr_table("NU_pct", valid_cols)["Lot 내 r"]
rows = {}
sub = merged[keep]
center = lambda x: x - x.groupby(sub["lot_number"]).transform("mean")
for c in valid_cols:
    rows[c] = center(sub[c]).corr(center(sub["NU_pct"]))
corr_nu = pd.DataFrame({"88장 (Lot 내 r)": nu_all, "L6W7 제외 87장 (Lot 내 r)": pd.Series(rows)})
print(f"NU 표준편차: 88장 {merged.NU_pct.std():.3f} %, 87장 {sub.NU_pct.std():.3f} %")
display(corr_nu.sort_values("L6W7 제외 87장 (Lot 내 r)", key=abs, ascending=False).head(8).round(3))

# %% [markdown]
# ## 5. Lot 내 드리프트

# %%
# Lot 내 웨이퍼 번호 vs 식각 깊이 및 핵심 센서 (Spearman)
key_sensors = {"mean_um": "식각 깊이", "PlatenRFTuningCapacitor_sf6_mean": "TuningCap (SF6 평균)", "PlatenDcBias_sf6_mean": "DcBias (SF6 평균)"}
drift_check = pd.DataFrame([
    {"lot": int(lot), "n_wafers": len(g), **{c: g["wafer_number"].corr(g[c], method="spearman") for c in key_sensors}}
    for lot, g in merged.groupby("lot_number")])
display(drift_check.round(3))

# %% [markdown]
# ## 6. SF6 구간 수와 식각 깊이
#
# 레시피는 100 cycle이지만(`Readme.pdf` 1절) 로그에서 SF6 구간이 99회로 세어지는 웨이퍼가 있습니다. 이 차이가 깊이와 연결되는지 확인합니다.

# %%
# SF6 구간 수와 평균 깊이: 번호 추세를 뺀 뒤 비교
merged["depth_resid_um"] = detrend(merged["mean_um"])
print("SF6 구간 수별 웨이퍼 (모든 Lot에 걸쳐 있는지 확인)")
display(pd.crosstab(merged["n_sf6"], merged["lot_number"]))
display(merged.groupby("n_sf6").agg(n=("mean_um", "size"), RF_시작_s=("rf_start_s", "median"), SF6_시간_s=("sf6_s", "mean"),
                                    깊이_잔차_um=("depth_resid_um", "mean"), 잔차_표준편차=("depth_resid_um", "std")).round(3))

# 같은 Lot, 번호 추세를 함께 넣은 회귀: SF6 1회 차이의 크기
X = np.column_stack([order, within_lot(merged["n_sf6"].astype(float))]); y = within_lot(merged["mean_um"])
b, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ b
se = np.sqrt(res @ res / df_resid * np.linalg.inv(X.T @ X)[1, 1])
print(f"SF6 구간 1회당 깊이 차이: {b[1]:.3f} ± {1.96 * se:.3f} µm (95% CI) | 단순 기대값(평균 깊이/100회): {merged.mean_um.mean() / 100:.3f} µm")

# 판정 임계값을 바꿔도 구간 수가 같은지 확인
counts = {}
with h5py.File(proc_file, "r") as f:
    for w in merged["h5_group"]:
        d, _, _ = read_wafer(f, w, decoder)
        rf = d["SourceRFLoadPower"] > 1000
        counts[w] = {th: int((np.diff(np.r_[0, (rf & (d["Gas5Flow"] > th)).astype(int)]) == 1).sum()) for th in (100, 200, 300, 400, 500)}
counts = pd.DataFrame(counts).T
print("유량 임계값별 99회 웨이퍼 수:", (counts == 99).sum().to_dict(), "| 모든 임계값에서 동일:", bool((counts.nunique(axis=1) == 1).all()))

# Lot을 통째로 제외한 예측: 번호만 vs 번호 + SF6 구간 수
def lolo(cols):
    pred = np.zeros(len(merged)); A = np.column_stack([np.ones(len(merged)), merged[cols].astype(float)]); z = merged["mean_um"].to_numpy()
    for lot in merged["lot_number"].unique():
        te = (merged["lot_number"] == lot).to_numpy()
        pred[te] = A[te] @ np.linalg.lstsq(A[~te], z[~te], rcond=None)[0]
    return {"MAE_um": np.abs(z - pred).mean(), "R2": 1 - ((z - pred) ** 2).sum() / ((z - z.mean()) ** 2).sum()}
display(pd.DataFrame({"번호만": lolo(["wafer_number"]), "번호 + SF6 구간 수": lolo(["wafer_number", "n_sf6"])}).T.round(3))

fig, ax = plt.subplots(figsize=(8, 4.4))
for n, color in [(100, "#1428A0"), (99, "#c9252d")]:
    g = merged[merged["n_sf6"] == n]
    ax.scatter(g["wafer_number"], within_lot(merged["mean_um"])[g.index], color=color, alpha=0.75, label=f"SF6 {n}회 (n={len(g)})")
ax.axhline(0, color="gray", linewidth=0.8); ax.grid(alpha=0.3); ax.legend()
ax.set(xlabel="웨이퍼 번호 (처리 순번으로 추정)", ylabel="Lot 평균 대비 깊이 (µm)", title="같은 번호에서도 SF6 구간이 1회 적은 웨이퍼가 얕다")
fig.tight_layout(); save(fig, "eda2_sf6_cycle_depth.png", dpi=200)

# %% [markdown]
# ## 7. Lot 6 Wafer 7의 순간 스파이크
#
# NU가 가장 큰 웨이퍼에서 관측된 DcBias 스파이크가 이 웨이퍼만의 특징인지 전체와 비교합니다.

# %%
# 1. Lot 6 (2024_08_01) 전체 웨이퍼의 순간 스파이크 지표(min, max, p99, max_diff) 추출
target_sensors = [
    "PlatenDcBias",
    "PlatenRFReflectedPower",
    "PlatenRFTuningCapacitor",
    "Pressure",
]

rows = []
with h5py.File(proc_file, "r") as f:
    lot6_groups = sorted([k for k in f.keys() if k.startswith("Day_2024_08_01_")])
    for w in lot6_groups:
        g, _, _ = read_wafer(f, w, decoder)

        wafer_num = int(w.split("_")[-1])
        for s_name in target_sensors:
            ts = g[s_name].to_numpy()
            rows.append({
                "wafer": wafer_num,
                "sensor": s_name,
                "min": float(np.min(ts)),
                "max": float(np.max(ts)),
                "p99": float(np.percentile(ts, 99)),
                "max_jump": float(np.max(np.abs(np.diff(ts)))),  # 0.2초 간격 최대 급변폭
            })

df_spike = pd.DataFrame(rows)

# 2. Wafer 7 vs 같은 Lot 6의 나머지 웨이퍼(평균/최대/최소) 비교표 출력
num_cols = ["min", "max", "p99", "max_jump"]

for s_name in target_sensors:
    sub = df_spike[df_spike["sensor"] == s_name].set_index("wafer")
    if 7 not in sub.index:
        continue
    w7 = sub.loc[7, num_cols]
    others = sub.drop(index=7)[num_cols]

    comp = pd.DataFrame({
        "Wafer 7": w7,
        "Lot6 타 웨이퍼 평균": others.mean(),
        "Lot6 타 웨이퍼 최대": others.max(),
        "Lot6 타 웨이퍼 최소": others.min(),
    }).round(3)
    print(f"\n=== {s_name} (Wafer 7 vs Lot 6 나머지 9장) ===")
    display(comp)

# 3. 이 스파이크가 Wafer 7에만 있는지 96장 전체에서 확인
with h5py.File(proc_file, "r") as f:
    bias_max = pd.Series({w[4:]: read_wafer(f, w, decoder)[0]["PlatenDcBias"].max() for w in sorted(f)})
nu_by = merged.set_index(merged["h5_group"].str[4:])["NU_pct"]
print("\n=== PlatenDcBias 최댓값 상위 5장 (96장 중) ===")
display(pd.DataFrame({"DcBias 최댓값": bias_max, "NU_pct": nu_by}).sort_values("DcBias 최댓값", ascending=False).head(5).round(2))

# %%
with h5py.File(proc_file, "r") as f:
    l6w7, t_rel, _ = read_wafer(f, "Day_2024_08_01_Wafer_07", decoder)
bias = l6w7["PlatenDcBias"].to_numpy()
top_idx = np.argsort(bias)[-5:][::-1]
print(f"로그 길이: {t_rel[-1]:.1f}초 (총 {len(t_rel)}개 측정점)")
for idx in top_idx:
    print(f"  상대 시각: {t_rel[idx]:6.2f}초 | 인덱스: {idx:4d} | PlatenDcBias: {bias[idx]:.3f}")

# %%
mask = (t_rel >= 35.0) & (t_rel <= 60.0)
t_sub = t_rel[mask]

bias, gas4, gas5 = (l6w7[c].to_numpy()[mask] for c in ("PlatenDcBias", "Gas4Flow", "Gas5Flow"))

# 시각화 (위: PlatenDcBias / 아래: Gas4Flow & Gas5Flow)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)

# 상단: PlatenDcBias
ax1.plot(t_sub, bias, marker="o", markersize=2.8, linewidth=1.3, color="#1428A0", label="PlatenDcBias")
ax1.axvline(45.20, color="#d97706", linestyle="--", linewidth=1.4, label="45.20 s (32.838)")
ax1.axvline(51.20, color="#c9252d", linestyle="--", linewidth=1.6, label="51.20 s (113.834)")
ax1.set_ylabel("PlatenDcBias")
ax1.set_title("Lot 6 Wafer 7: PlatenDcBias vs Gas Flow (35–60 s)")
ax1.grid(True, alpha=0.3)
ax1.legend(loc="upper left")

# 하단: Gas4Flow (+ Gas5Flow)
ax2.plot(t_sub, gas4, linewidth=1.5, color="#0f766e", label="Gas4Flow (C4F8)")
ax2.plot(t_sub, gas5, linewidth=1.5, color="#6366f1", linestyle="-.", label="Gas5Flow (SF6)")
ax2.axvline(45.20, color="#d97706", linestyle="--", linewidth=1.4)
ax2.axvline(51.20, color="#c9252d", linestyle="--", linewidth=1.6)
ax2.set_xlabel("Relative Time (s)")
ax2.set_ylabel("Gas Flow")
ax2.grid(True, alpha=0.3)
ax2.legend(loc="upper left")

plt.tight_layout()
save(fig, "eda2_lot6_wafer7_bias_spike.png", dpi=100)

# 전환 시점의 실제 수치
near = np.abs(t_rel - 51.2) <= 0.6
print(pd.DataFrame({"t_s": t_rel[near].round(1), **{c: l6w7[c].to_numpy()[near].round(2) for c in ("PlatenDcBias", "Gas4Flow", "Gas5Flow")}}).to_string(index=False))

# %% [markdown]
# ## 8. 요약 그림

# %%
# Lot 내 번호와의 상관
fig, ax = plt.subplots(figsize=(11.5, 5))
x = np.arange(len(drift_check))
for k, ((col, name), color) in enumerate(zip(key_sensors.items(), ["#c9252d", "#0f766e", "#1428A0"])):
    v = drift_check[col]
    ax.bar(x + (k - 1) * 0.25, v, 0.25, color=color, alpha=0.88, label=f"{name} : 양(+) {(v > 0).sum()} / 음(-) {(v < 0).sum()}")
ax.axhline(0, color="black", linewidth=1)
ax.set_xticks(x, [f"Lot {l}\n(n={n})" for l, n in zip(drift_check["lot"], drift_check["n_wafers"])])
ax.set(ylim=(-1.12, 1.15), ylabel="Spearman 상관계수 (ρ)"); ax.grid(axis="y", linestyle="--", alpha=0.4)
fig.suptitle("Lot 내 웨이퍼 번호 vs 식각 깊이 및 핵심 센서", fontweight="bold")
fig.legend(*ax.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.94), ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.91)); save(fig, "eda2_lot_drift_spearman.png", dpi=200)

# 번호 추세 제거 전후의 센서-품질 상관 (부호 유지)
short = lambda s: s.replace("PlatenRFTuningCapacitor", "TuningCap").replace("PlatenDcBias", "DcBias").replace("PeakToPeak", "P2P").replace("ReflectedPower", "Refl")
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
panels = [(corr_mean, "번호 추세 제거 r", ["Lot 내 r", "번호 추세 제거 r"], "평균 식각 깊이 TOP 7 (88장)"),
          (corr_nu, "L6W7 제외 87장 (Lot 내 r)", list(corr_nu.columns), "비균일도 NU TOP 7")]
for ax, (tab, key, cols, title) in zip(axes, panels):
    top = tab.sort_values(key, key=abs, ascending=False).head(7)[cols].iloc[::-1]
    pos = np.arange(len(top))
    for k, (c, color) in enumerate(zip(cols, ["#cbd5e1", "#0f766e"])):
        ax.barh(pos + (k - 0.5) * -0.38, top[c], 0.38, color=color, label=c)
    ax.axvline(0, color="black", linewidth=0.8); ax.set_yticks(pos, [short(i) for i in top.index])
    ax.set(xlim=(-1, 1), xlabel="상관계수 r", title=title); ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
fig.suptitle("센서 구간 특징과 품질 지표의 연관성 (탐색적 상관)", fontweight="bold")
fig.tight_layout(); save(fig, "eda2_sensor_correlation.png", dpi=200)

# %% [markdown]
# ## 9. EDA 2 요약
#
# | 관측 | 결과 |
# |---|---|
# | SF6 구간 수 | 88장 중 21장이 99회, 10개 Lot 모두에 1장 이상 존재. 유량 임계값 100~500에서 결과 동일 |
# | 깊이와의 관계 | Lot과 번호 추세를 고려하면 1회당 0.355 ± 0.057 µm (95% CI). 단순 기대값은 0.437 µm |
# | Lot 제외 예측 | 평균 깊이 MAE: 번호만 0.183 µm → SF6 구간 수 추가 0.133 µm |
# | Lot 내 드리프트 | TuningCap(SF6 평균)은 10개 Lot 모두 증가, DcBias는 방향이 일정하지 않음 |
# | NU | Lot 6 Wafer 7 한 장이 상관을 가림. 제외하면 여러 센서가 \|r\| 0.6~0.7이나 번호 추세를 빼지 않은 값 |
# | DcBias 스파이크 | 2024-08-22 Wafer 02에도 비슷한 크기(114.1)가 있고 NU는 13.45%로 정상 범위. 국소 저점의 원인으로 볼 근거가 부족 |
#
# **가설 (미검증):** 99회 웨이퍼는 RF 시작이 약 13초 이상 늦습니다. 점화 지연이나 재시도로 첫 cycle이 빠졌을 수 있으나 장비 이벤트 기록이 없어 확정할 수 없습니다.
#
# **한계:** 센서 특징은 서로 상관되어 있어 개별 특징을 원인으로 볼 수 없습니다. 3절의 상위 특징 일부는 SF6 구간 수의 대리 지표일 수 있습니다. OES는 이 저장소에 없어 다루지 않았습니다.
#
# **다음 단계:** SF6 구간 수를 통제한 뒤 남는 깊이 변동과 TuningCap 드리프트의 관계를 `3.analysis/`에서 검증합니다.
