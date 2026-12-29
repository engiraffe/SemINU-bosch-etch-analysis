"""질의응답 16, 17, 20번의 웨이퍼 표면 그림을 원본에서 만들고, 화면에 적은 표면 편차 숫자를 다시 계산한다. 원본은 읽기만 한다. 약 10초
실행: uv run --no-project --with numpy --with pandas --with scipy --with matplotlib --with pillow python SemINU_Presentation/최종본/source/surface_map.py

출력: asset/그림/map88.webp(88장 평균), map_ok.webp(정상 67장), map_bad.webp(문제 21장), map3d.webp(비스듬히 본 88장 평균), mapbar.webp(색 막대)
지도 세 장은 같은 색 범위(40~52 μm)를 쓴다. 진할수록 깊다. 89곳 사이는 매끄럽게 이은 계산값이다.
한 곳만 튄 두 값(Lot 6의 7번째, Lot 3의 2번째)은 표면 전체의 모양이 아니므로 뺀다.
"""
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from PIL import Image
from scipy.interpolate import RBFInterpolator

HERE = Path(__file__).resolve().parent
CSV = HERE.parents[2] / "SemINU_01.BOSCH/1.dataset/01_BOSCH Plasma-Etching Dataset/Si_Oxide_etch_89_points.csv"
OUT = HERE / "asset" / "그림"
LO, HI = 40, 52
CM = LinearSegmentedColormap.from_list("deck", ["#f4f6ff", "#b9c4f2", "#6f84e0", "#1428a0", "#0a1450"])
NORM = Normalize(LO, HI)

p = pd.read_csv(CSV).pivot_table(index=["lot_number", "wafer_number"], columns=["X", "Y"], values="si_etch")
xy = np.array(p.columns.tolist()) / 1000
flag = {(r[0], r[1]): r[3] for r in json.loads((HERE / "data.json").read_text(encoding="utf-8"))["w"]}
bad = np.array([flag[k] for k in p.index]) == 1
M = p.to_numpy().copy()
assert M.shape == (88, 89) and bad.sum() == 21
for k, at in (((6, 7), (-76, -38)), ((3, 2), (95, -19))):
    M[list(p.index).index(k), np.hypot(*(xy - at).T).argmin()] = np.nan


def save(im, name):
    im.save(OUT / f"{name}.webp", "WEBP", quality=92, method=6)


def surface(z, n):
    g = np.linspace(-100, 100, n)
    X, Y = np.meshgrid(g, g)
    return X, Y, RBFInterpolator(xy, z, kernel="thin_plate_spline", smoothing=1)(np.column_stack([X.ravel(), Y.ravel()])).reshape(n, n)


def flat(z, name):
    X, Y, Z = surface(z, 140)
    f = plt.figure(figsize=(6, 6), dpi=100)
    a = f.add_axes((0, 0, 1, 1))
    a.axis("off")
    a.set(xlim=(-102, 102), ylim=(-102, 102))
    c = plt.Circle((0, 0), 100, transform=a.transData)
    a.imshow(Z, extent=(-100, 100, -100, 100), origin="lower", cmap=CM, norm=NORM, interpolation="bicubic").set_clip_path(c)
    a.add_patch(plt.Circle((0, 0), 100, fill=False, ec="#3b3f4a", lw=3))
    a.scatter(*xy.T, s=34, c="white", edgecolors="#3b3f4a", linewidths=1)
    b = io.BytesIO()
    f.savefig(b, transparent=True)
    plt.close(f)
    save(Image.open(b), name)


mean = lambda k: np.nanmean(M[k], 0)
flat(mean(slice(None)), "map88")
flat(mean(~bad), "map_ok")
flat(mean(bad), "map_bad")

# 비스듬히 본 표면. 깊을수록 아래로 내려가며 높낮이는 크게 늘렸다
r, t = np.meshgrid(np.linspace(0, 97, 50), np.linspace(0, 2 * np.pi, 121))
X, Y = r * np.cos(t), r * np.sin(t)
Z = RBFInterpolator(xy, mean(slice(None)), kernel="thin_plate_spline", smoothing=1)(np.column_stack([X.ravel(), Y.ravel()])).reshape(X.shape)
f = plt.figure(figsize=(9, 6), dpi=200)
a = f.add_subplot(projection="3d")
a.plot_surface(X, Y, -Z, facecolors=CM(NORM(Z)), rstride=1, cstride=1, linewidth=0, antialiased=True, shade=False)
for q in (24, 48, 73, 97):
    k = np.abs(r[0] - q).argmin()
    a.plot(X[:, k], Y[:, k], -Z[:, k] + .05, color="#3b3f4a", lw=1.6 if q == 97 else .7, alpha=1 if q == 97 else .45)
a.set_box_aspect((1, 1, .22), zoom=1.35)
a.view_init(28, -60)
a.axis("off")
b = io.BytesIO()
f.savefig(b, transparent=True)
im = Image.open(b)
save(im.crop(im.getbbox()), "map3d")
save(Image.fromarray((CM(np.linspace(0, 1, 400))[None].repeat(24, 0)[..., :3] * 255).astype("uint8")), "mapbar")

# 화면에 적은 숫자
R = np.hypot(*xy.T)
m = mean(slice(None))
print(f"88장 평균: 중심(반지름 40 mm 안) {m[R < 40].mean():.1f}, 가장자리(90 mm 밖) {m[R > 90].mean():.1f} μm")
nu = np.nanstd(M, axis=1, ddof=1) / np.nanmean(M, 1) * 100
print(f"표면 편차(표준편차 ÷ 평균): 정상 {nu[~bad].mean():.2f}%, 문제 {nu[bad].mean():.2f}%, 88장 {nu.min():.2f}~{nu.max():.2f}%")
D = M - np.nanmean(M, 1, keepdims=True)
s = np.nanmean(D, 0)
print("웨이퍼마다의 무늬와 평균 무늬의 상관: 가장 낮은 값", round(min(np.corrcoef(d[k], s[k])[0, 1] for d in D for k in [~np.isnan(d)]), 4))
lot, no = np.array(p.index.tolist()).T
B = np.column_stack([lot == v for v in np.unique(lot)] + [no - 1, (no - 1) ** 2, bad]).astype(float)
loss = [-np.linalg.lstsq(B[k], M[k, j], rcond=None)[0][-1] for j in range(89) for k in [~np.isnan(M[:, j])]]
print(f"위치마다 문제 웨이퍼가 더 얕은 정도(Lot·순번 영향 제외): {min(loss):.2f}~{max(loss):.2f} μm, 89곳 중 {sum(v > 0 for v in loss)}곳")
nb = np.linalg.lstsq(B, nu, rcond=None)[0][-1]
print(f"표면 편차의 차이도 같은 방법으로 보정하면 {nb:+.3f}%p")
