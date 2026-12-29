"""BOSCH EDA 1. NOTEBOOK/EDA1.ipynb를 스크립트로 옮긴 것이다. 표는 콘솔에, 그림은 RESULT/에 저장한다.

실행: python SemINU_01.BOSCH/2.EDA/EDA1.py   (VS Code에서는 # %% 단위로 셀 실행 가능)
"""

# %% [markdown]
# # CASE 01 — EDA 1: 원장 구조와 웨이퍼 품질 탐색
#
# **목적:** 프로젝트 원본 데이터를 직접 읽어 공간 계측 원장, 9점 계측, Lot 상태표의 구조와 연결 가능성을 확인합니다. 89점 계측을 중심으로 품질 지표, 공간 분포, 이상 후보, 계측 방법 간 차이, Lot 내 순번에 따른 변화를 탐색합니다.
#
# **범위:** CSV와 XLSX로 확인 가능한 계측 품질을 다룹니다. 공정 센서(NetCDF)는 8절에서 구조만 확인하고 분석은 `EDA2.py`에서 수행합니다. 이 결과만으로 인과관계나 실제 공정 개선 효과를 주장하지 않습니다.
#
# **단위:** 깊이와 두께는 µm, 좌표는 µm로 기록되어 있습니다(`Readme.pdf` 2.3절, `Wafer_layout.pdf`의 격자 19 mm와 대조).
#
# **실행:** 저장소 안 어디서든 실행할 수 있습니다. 필요 라이브러리: numpy, pandas, matplotlib, openpyxl, h5py

# %%
from pathlib import Path
import hashlib
import importlib.util
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RESULT = Path(__file__).resolve().parent / "RESULT"
DATA = ROOT / "SemINU_01.BOSCH/1.dataset/01_BOSCH Plasma-Etching Dataset"
plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "figure.figsize": (8, 5), "axes.grid": True, "grid.alpha": 0.22, "figure.facecolor": "white", "axes.facecolor": "white"})
def display(x):
    """노트북의 display 대신 표 전체를 콘솔에 출력한다."""
    print(x.to_string() if hasattr(x, "to_string") else x)


def save(fig, name, dpi=200):
    fig.savefig(RESULT / name, dpi=dpi, bbox_inches=None)
    plt.close(fig)


print("Project root:", ROOT.name)
print("Data directory:", DATA.relative_to(ROOT).as_posix())
print("Python:", __import__("sys").version.split()[0])
print("Optional NetCDF libraries:", {m: bool(importlib.util.find_spec(m)) for m in ["h5py"]})

# %% [markdown]
# ## 1. 원본 파일 확인
#
# 각 원본 파일의 존재 여부, 파일 크기, SHA-256 해시를 확인합니다. 해시는 원본 파일의 변경 여부를 추적하기 위한 기록이며, 원본 내용은 수정하지 않습니다.

# %%
source_names = ["Process_data.nc", "Dictionary_process.nc", "Si_Oxide_etch_89_points.csv", "Si_Oxide_etch_9_points.csv", "Lot_status.xlsx", "Readme.pdf", "Wafer_layout.pdf"]
manifest = []
for name in source_names:
    p = DATA / name
    if p.exists():
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        manifest.append({"file": name, "bytes": p.stat().st_size, "sha256": h.hexdigest()})
    else:
        manifest.append({"file": name, "bytes": None, "sha256": None})
manifest = pd.DataFrame(manifest)
display(manifest)

# %% [markdown]
# ## 2. CSV 및 XLSX 스키마와 식별자 점검
#
# 89점 CSV는 웨이퍼별 좌표 측정값, 9점 CSV는 기존 계측 위치의 측정값으로 취급합니다. 열 이름, 행 수, 웨이퍼별 측정점 수, 누락된 키, 좌표 중복 및 Si 식각 깊이 결측을 검사합니다. Lot 상태표의 시트와 열도 읽어 후속 Join에 필요한 키가 있는지 확인합니다.
#
# 89점의 `postox_thickness`에는 측정 실패(NaN)를 IDW로 보간한 값이 섞여 있습니다(`Readme.pdf` 2.3.2절). `si_etch`는 단차와 산화막 두께로 계산되므로 보간점 수를 함께 표시합니다.

# %%
p89 = DATA / "Si_Oxide_etch_89_points.csv"
p9 = DATA / "Si_Oxide_etch_9_points.csv"
px = DATA / "Lot_status.xlsx"
d89 = pd.read_csv(p89)
d9 = pd.read_csv(p9)
print("89-point shape:", d89.shape, "unique wafers:", d89.experiment_key.nunique())
print("89-point columns:", d89.columns.tolist())
print("9-point shape:", d9.shape, "unique non-null wafer keys:", d9.experiment_key.nunique())
print("9-point columns:", d9.columns.tolist())
print("89-point duplicate (wafer, X, Y):", d89.duplicated(["experiment_key", "X", "Y"]).sum())
print("89-point missing si_etch:", d89.si_etch.isna().sum())
print("89-point rows per wafer:", d89.groupby("experiment_key").size().value_counts().sort_index().to_dict())
print("9-point rows per wafer:", d9.groupby("experiment_key").size().value_counts().sort_index().to_dict())
print("9-point missing key rows:", d9.experiment_key.isna().sum())
d9 = d9.dropna(subset=["experiment_key"]).copy()  # 키가 없는 행은 웨이퍼를 특정할 수 없어 제외
print("89-point interpolated postox points (FRT NaN):", d89.postox_thickness_nan.isna().sum(), "/", len(d89))

xls = pd.ExcelFile(px)
print("Lot workbook sheets:", xls.sheet_names)
for sheet in xls.sheet_names:
    temp = pd.read_excel(px, sheet_name=sheet)
    print(f"\n[{sheet}] shape={temp.shape}; columns={temp.columns.tolist()}")
    display(temp.head(8))

# %% [markdown]
# ## 3. 웨이퍼 단위 품질 지표
#
# 각 웨이퍼의 89개 측정점에서 평균, 중앙값, 표준편차, 최소·최대, 비균일도(NU), 변동계수(CV)를 계산합니다. NU는 `(최대−최소)/(2×평균)×100`으로 정의합니다. 요약 통계는 89점 계측 위치의 결과이며 웨이퍼 전체 표면의 절대 참값으로 간주하지 않습니다.

# %%
def wafer_metrics(g):
    z = pd.to_numeric(g["si_etch"], errors="coerce").dropna()
    mean = z.mean()
    sd = z.std(ddof=1)
    return pd.Series({
        "n_points": z.size, "mean_um": mean, "median_um": z.median(),
        "sd_um": sd, "min_um": z.min(), "max_um": z.max(),
        "NU_pct": 100 * (z.max() - z.min()) / (2 * mean) if mean else np.nan,
        "CV_pct": 100 * sd / mean if mean else np.nan,
    })
wm = d89.groupby(["experiment_key", "lot_number", "wafer_number"], sort=False).apply(wafer_metrics, include_groups=False).reset_index()
wm["lot_number"] = pd.to_numeric(wm.lot_number, errors="coerce")
wm["wafer_number"] = pd.to_numeric(wm.wafer_number, errors="coerce")
print("Wafer metric table:", wm.shape)
display(wm[["experiment_key", "lot_number", "wafer_number", "n_points", "mean_um", "sd_um", "NU_pct", "CV_pct"]].describe().round(4))
print("Median of wafer NU (%):", round(wm.NU_pct.median(), 6))
display(wm.sort_values("NU_pct", ascending=False).head(5).round(4))

# %% [markdown]
# ## 4. 공간 패턴: 평균 웨이퍼 맵과 반경별 분포
#
# 동일 좌표의 측정값을 웨이퍼 전체에서 평균해 표본 위치만 지도에 표시합니다. 좌표 사이의 값을 보간하지 않습니다. 이어서 웨이퍼별 중심·외곽 구간 평균을 먼저 계산하고, 웨이퍼 간 평균과 표준편차를 요약해 특정 웨이퍼의 반복 측정점이 통계에 과도하게 반영되지 않도록 합니다.

# %%
d89["X_mm"] = pd.to_numeric(d89.X, errors="coerce") / 1000
d89["Y_mm"] = pd.to_numeric(d89.Y, errors="coerce") / 1000
d89["radius_mm"] = np.hypot(d89.X_mm, d89.Y_mm)
map_mean = d89.groupby(["X_mm", "Y_mm"], as_index=False).si_etch.mean()
fig, ax = plt.subplots()
sc = ax.scatter(map_mean.X_mm, map_mean.Y_mm, c=map_mean.si_etch, cmap="coolwarm", s=90, edgecolor="black", linewidth=0.25)
ax.add_patch(plt.Circle((0, 0), 100, fill=False, color="black", linewidth=1))
ax.set(xlabel="X (mm)", ylabel="Y (mm)", title="Mean measured Si etch depth by sampled coordinate")
ax.set_aspect("equal"); fig.colorbar(sc, ax=ax, label="Mean Si etch depth (µm)"); save(fig, "eda1_mean_wafer_map.png")

bins = [0, 40, 60, 80, 90, 101]
labels = ["0–40", "40–60", "60–80", "80–90", "90–100"]
d89["radial_band_mm"] = pd.cut(d89.radius_mm, bins=bins, labels=labels, right=False, include_lowest=True)
radial = d89.groupby(["experiment_key", "radial_band_mm"], observed=True).si_etch.mean().groupby("radial_band_mm", observed=True).agg(["mean", "std", "count"]).reset_index()
display(radial.round(4))
fig, ax = plt.subplots()
ax.errorbar(radial.radial_band_mm.astype(str), radial["mean"], yerr=radial["std"], marker="o", capsize=4, color="#1428A0")
ax.set(xlabel="Radius band (mm)", ylabel="Mean Si etch depth (µm)", title="Radial profile across wafer-level regional means")
save(fig, "eda1_radial_profile.png")

# 중심/외곽 구간 평균을 Wafer별로 먼저 구한 뒤 Wafer 간 분포를 요약
region = d89.assign(region=np.select([d89.radius_mm <= 40, d89.radius_mm >= 90], ["center_0_40", "edge_90_100"], default="other"))
region_w = region[region.region != "other"].pivot_table(index="experiment_key", columns="region", values="si_etch", aggfunc="mean")
region_w["edge_minus_center_um"] = region_w["edge_90_100"] - region_w["center_0_40"]
print("Wafer-level edge minus center mean (µm):", region_w.edge_minus_center_um.describe().round(4).to_dict())

# %% [markdown]
# ## 5. 국부 이상 후보: Lot 6 Wafer 7
#
# Lot 6 Wafer 7의 원시 CSV 측정값과 좌표를 확인하고 가장 낮은 측정점을 표시합니다. 해당 점이 공정 이상인지 계측 이상인지는 이 데이터만으로 판정하지 않습니다.

# %%
target = d89[(pd.to_numeric(d89.lot_number, errors="coerce") == 6) & (pd.to_numeric(d89.wafer_number, errors="coerce") == 7)].copy()
print("Target rows:", len(target), "wafer keys:", target.experiment_key.unique().tolist())
if not target.empty:
    display(target.sort_values("si_etch").head(5)[["experiment_key", "X_mm", "Y_mm", "si_etch", "postox_thickness", "postox_thickness_nan", "stepheight"]])
    tx = target.iloc[target.si_etch.astype(float).argmin()]
    print("Minimum measured point:", {"x_mm": float(tx.X_mm), "y_mm": float(tx.Y_mm), "si_etch": float(tx.si_etch), "stepheight": float(tx.stepheight), "interpolated": bool(pd.isna(tx.postox_thickness_nan))})
    near = target[(np.hypot(target.X_mm - tx.X_mm, target.Y_mm - tx.Y_mm) < 27) & (target.index != tx.name)]
    same = d89[(d89.X == tx.X) & (d89.Y == tx.Y) & (d89.experiment_key != tx.experiment_key)].si_etch
    print(f"Neighbours (<27 mm) mean: {near.si_etch.mean():.3f} µm (n={len(near)}); same site on other wafers: {same.mean():.3f} ± {same.std():.3f} µm (n={len(same)})")
    print(f"NU with / without this point: {wafer_metrics(target).NU_pct:.3f}% / {wafer_metrics(target.drop(tx.name)).NU_pct:.3f}%")
    fig, ax = plt.subplots()
    sc = ax.scatter(target.X_mm, target.Y_mm, c=target.si_etch, cmap="coolwarm", s=90, edgecolor="black", linewidth=0.25)
    ax.scatter([tx.X_mm], [tx.Y_mm], marker="x", color="black", s=150, linewidth=2, label="Minimum sampled value")
    ax.set(xlabel="X (mm)", ylabel="Y (mm)", title="Lot 6 Wafer 7: sampled etch depth")
    ax.set_aspect("equal"); ax.legend(); fig.colorbar(sc, ax=ax, label="Si etch depth (µm)"); save(fig, "eda1_lot6_wafer7_map.png")
else:
    print("No matching Wafer found; do not infer absence of anomaly.")

# %% [markdown]
# ## 6. 동일 좌표에서 9점·89점 계측 비교
#
# 웨이퍼 키와 X·Y 좌표가 모두 정확히 일치하는 행만 짝지어 두 원장의 깊이 차이, 편향, 표준편차 및 평균절대오차를 계산합니다. 측정 시점과 장비 차이가 남아 있으므로 이 차이를 한 계측법의 오차나 공정 변화로 단정하지 않습니다.
#
# **좌표 정합 (수정):** 두 원장의 좌표계는 서로 180° 회전되어 있어 9점 좌표를 (X, Y) → (−X, −Y)로 바꾼 뒤 비교합니다. 9점 CSV의 좌표는 `Wafer_layout.pdf`의 위치(F2 위쪽, F10 아래쪽)와 일치합니다. 회전의 원인은 원본 문서에 설명되어 있지 않습니다.

# %%
coords = [c for c in ["X", "Y"] if c in d9.columns and c in d89.columns]
for c in coords:
    d9[c] = pd.to_numeric(d9[c], errors="coerce")
    d89[c] = pd.to_numeric(d89[c], errors="coerce")
left = d89[["experiment_key", *coords, "si_etch"]].rename(columns={"si_etch": "si_etch_89"})
# 수정: 9점 좌표를 180° 회전해 89점 좌표계에 맞춤 (원본 d9는 유지)
right = d9.assign(X=-d9["X"], Y=-d9["Y"])[["experiment_key", *coords, "si_etch"]].rename(columns={"si_etch": "si_etch_9"})
paired = left.merge(right, on=["experiment_key", *coords], how="inner", validate="one_to_one")
paired["diff_89_minus_9"] = paired.si_etch_89 - paired.si_etch_9
print("Exact wafer-coordinate pairs:", len(paired), "wafers:", paired.experiment_key.nunique())
print("Pair bias / SD / MAE:", round(paired.diff_89_minus_9.mean(), 4), round(paired.diff_89_minus_9.std(ddof=1), 4), round(paired.diff_89_minus_9.abs().mean(), 4))
print("Pair correlation r:", round(paired.si_etch_9.corr(paired.si_etch_89), 4))
display(paired.diff_89_minus_9.describe().to_frame("depth difference (µm)").round(4))
fig, ax = plt.subplots()
ax.scatter(paired.si_etch_9, paired.si_etch_89, alpha=.65, color="#1428A0")
lims = [min(paired.si_etch_9.min(), paired.si_etch_89.min()), max(paired.si_etch_9.max(), paired.si_etch_89.max())]
ax.plot(lims, lims, "--", color="gray")
ax.set(xlabel="9-point Si etch depth (µm)", ylabel="89-point Si etch depth (µm)", title="Matched wafer-coordinate measurements")
save(fig, "eda1_9pt_vs_89pt.png")

# %% [markdown]
# ## 7. Lot 내 웨이퍼 순번과 품질 변화
#
# Lot별 평균 깊이와 NU를 웨이퍼 번호 순으로 비교합니다. `Readme.pdf`는 10장을 순차 처리했다고 기록하지만 번호와 처리 순서의 대응은 명시하지 않습니다. 센서 로그의 시각도 상대값이라 확인할 수 없으므로, 번호를 처리 순번으로 **추정**합니다. Conditioning 차이와 누락 웨이퍼는 보정하지 않았습니다.

# %%
wm = wm.sort_values(["lot_number", "wafer_number"])
lot_rows = []
for lot, g in wm.groupby("lot_number"):
    g = g.dropna(subset=["wafer_number", "mean_um", "NU_pct"]).sort_values("wafer_number")
    if len(g) >= 2:
        slope = np.polyfit(g.wafer_number.astype(float), g.mean_um.astype(float), 1)[0]
        lot_rows.append({"lot": int(lot), "observed_wafers": len(g), "first_wafer_no": int(g.wafer_number.iloc[0]), "last_wafer_no": int(g.wafer_number.iloc[-1]), "mean_depth_slope_um_per_wafer_no": slope, "first_last_mean_diff_um": g.mean_um.iloc[-1] - g.mean_um.iloc[0], "NU_spearman_vs_wafer_no": g["wafer_number"].corr(g.NU_pct, method="spearman")})
lot_trend = pd.DataFrame(lot_rows)
display(lot_trend.round(4))
fig, ax = plt.subplots(figsize=(9, 5))
for lot, g in wm.groupby("lot_number"):
    ax.plot(g.wafer_number, g.mean_um, marker="o", linewidth=1, alpha=.75, label=f"Lot {int(lot)}")
ax.set(xlabel="Wafer number (assumed processing order)", ylabel="Mean Si etch depth (µm)", title="Observed within-Lot wafer mean depth")
ax.legend(ncol=2, fontsize=8); save(fig, "eda1_lot_depth_trend.png")
print("Negative mean-depth slopes:", int((lot_trend.mean_depth_slope_um_per_wafer_no < 0).sum()), "/", len(lot_trend))

# %% [markdown]
# ## 8. 계측 위치 기준선 재현 (fig4)
#
# 동일한 89점 자료에서 계측 위치만 골라 NU를 추정하고 89점 NU와의 절대차를 비교합니다. 평가 구간은 기존 보고서와 같은 후반 23장(Lot 8–10)입니다. 이는 **계측 추정오차**의 감소이며 실제 식각 균일도의 개선이 아닙니다.

# %%
old9 = [(0, 0), (76, 0), (-76, 0), (0, 76), (0, -76), (38, 38), (38, -38), (-38, 38), (-38, -38)]
axis95 = [(95, 0), (-95, 0), (0, 95), (0, -95)]
layouts = {"기존 9점\n(축 76 mm)": old9, "대안 9점\n(축 95 mm)": [old9[0], *axis95, *old9[5:]], "13점\n(축 76+95 mm)": old9 + axis95}
nu = lambda z: 100 * (z.max(axis=1) - z.min(axis=1)) / (2 * z.mean(axis=1))

M = d89.pivot(index="experiment_key", columns=["X_mm", "Y_mm"], values="si_etch")
lot_of = d89.groupby("experiment_key").lot_number.first().loc[M.index]
est = pd.DataFrame({k: nu(M[v]) for k, v in layouts.items()})
ref = nu(M)
err = est.sub(ref, axis=0).abs()
summary = pd.DataFrame({"전체 88장": err.median(), "Lot 8–10 (23장)": err[lot_of >= 8].median(), "최대 오차": err.max()})
print("NU absolute error (%p)"); display(summary.rename(index=lambda s: s.replace("\n", " ")).round(3))
l6w7 = pd.concat([est.loc["2024-08-01_07"], pd.Series({"89점\n(전체)": ref["2024-08-01_07"]})])

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.7))
colors = ["#64748b", "#1428A0", "#f59e0b", "#c9252d"]
v = summary["Lot 8–10 (23장)"]
panels = [(v, "%p", "NU 추정 절대차 중앙값 (%p)", "계측 위치별 NU 추정오차 (Lot 8–10, 23장)"),
          (l6w7, "%", "비균일도 NU (%)", "Lot 6 Wafer 7: 국소 저점은 세 배치 모두 놓침")]
for ax, (s, unit, yl, title) in zip(axes, panels):
    b = ax.bar(s.index, s.values, color=colors[:len(s)], width=0.6)
    ax.bar_label(b, fmt="%.3f " + unit.replace("%", "%%"), padding=3, fontweight="bold")
    ax.set(ylabel=yl, title=title, ylim=(0, s.max() * 1.17)); ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
fig.suptitle("계측 프로토콜 검증: 계측 위치 vs 89점 참조", fontweight="bold")
fig.tight_layout(); save(fig, "eda1_metrology_validation.png")

# %% [markdown]
# ## 9. NetCDF 센서 로그 구조 확인
#
# 센서 파일을 열어 웨이퍼 수, 채널 수와 89점 계측과의 연결 수를 확인합니다. 값은 uint16 코드로 저장되어 있어 `Dictionary_process.nc`로 복호화해야 합니다. 복호화와 분석은 `EDA2.py`에서 수행합니다.

# %%
import h5py
with h5py.File(DATA / "Process_data.nc", "r") as f:
    keys = {k[4:14].replace("_", "-") + "_" + k[-2:]: k for k in f}
    n_channels = pd.Series({e: f[k]["feature"].shape[0] for e, k in keys.items()})
    print("Sensor wafers:", len(keys), "| channels per wafer:", n_channels.value_counts().to_dict())
    print("Stored dtype:", f[next(iter(f))]["data"].dtype)
measured = set(d89.experiment_key)
print("Linked to 89-point:", len(measured & set(keys)), "| sensor only:", sorted(set(keys) - measured), "| 89-point only:", sorted(measured - set(keys)))

# %% [markdown]
# ## 10. EDA 1 요약
#
# | 항목 | 관측 결과 |
# |---|---|
# | 계측 자료 | 89점 88장, 9점 75장 (키 없는 9행 제외), 동일 좌표 비교 가능 73장 |
# | 공간 분포 | 중심 0–40 mm 평균 41.46 µm, 외곽 90–100 mm 평균 49.85 µm |
# | 9점과 89점 | 180° 정합 후 r = 0.995, 89점이 평균 1.338 µm 깊음 |
# | Lot 내 변화 | 웨이퍼 번호가 커질수록 평균 깊이가 10개 Lot 모두 감소 |
# | 계측 위치 | Lot 8–10에서 NU 추정오차 중앙값 9.138 → 0.882 %p |
# | 국소 이상 | Lot 6 Wafer 7의 (−76, −38) mm 한 점이 NU를 지배하며, 세 배치 모두 놓침 |
#
# **판단할 수 없는 것:** 국소 저점이 실제 결함인지 계측 오류인지, 9점과 89점 중 어느 쪽이 참값인지, Lot 내 감소의 원인.
#
# **다음 단계:** `EDA2.py`에서 센서 구간 특징과 평균 깊이의 관계를 확인합니다.
