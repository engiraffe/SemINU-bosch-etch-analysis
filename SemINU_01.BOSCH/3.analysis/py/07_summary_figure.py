"""README 첫 그림을 만든다. 21장이 같은 순서의 다른 웨이퍼보다 얕다는 것만 보여 준다. 약 2초
실행: python SemINU_01.BOSCH/3.analysis/py/07_summary_figure.py

입력: SemINU_Presentation/최종본/source/data.json (88장의 값. 04_root_cause.py와 같은 계산을 data.py가 저장한 것)
출력: png/07_shallow_wafers.png
깊이는 Lot(웨이퍼 묶음)마다 다른 기준 깊이를 뺀 뒤 전체 기준 깊이를 더한 값이다. 곡선은 처리 순서에 따른 추세이며 두 곡선의 간격이 0.355 μm다.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve()
d = json.loads((HERE.parents[3] / "SemINU_Presentation/최종본/source/data.json").read_text(encoding="utf-8"))
w = np.array([r[:5] for r in d["w"]], dtype=float)
no, bad, y = w[:, 1], w[:, 3] == 1, w[:, 4] + d["base"]
assert (len(w), bad.sum()) == (88, 21)
BLUE, ORANGE, INK, MUTE = "#3a55d9", "#d9480f", "#1f2328", "#59636e"
plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 12, "text.color": INK})

fig, ax = plt.subplots(figsize=(9, 5), dpi=160)
x = np.linspace(1, 10, 100)
trend = d["base"] + d["trend"][0] * (x - 1) + d["trend"][1] * (x - 1) ** 2
for on, gap, c, m, dx, name in ((~bad, 0, BLUE, "o", -.09, "정상 67장 (식각 100번)"), (bad, d["v"]["loss"], ORANGE, "^", .09, "얕은 21장 (식각 99번)")):
    ax.plot(x, trend - gap, color=c, lw=2, zorder=2)
    ax.scatter(no[on] + dx, y[on], s=52, color=c, marker=m, edgecolors="white", linewidths=1, zorder=3, label=name)
top = d["base"] + d["trend"][0] * 9 + d["trend"][1] * 81
ax.annotate("", (10.32, top - d["v"]["loss"]), (10.32, top), arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.3, "shrinkA": 0, "shrinkB": 0})
ax.text(10.42, top - d["v"]["loss"] / 2, f"평균\n{d['v']['loss']:.3f} μm", va="center", fontweight="bold")
ax.set(xlim=(.6, 11.3), xticks=range(1, 11))
ax.set_xlabel("Lot 안에서 처리한 순서 (웨이퍼 번호로 추정)", color=MUTE)
ax.set_ylabel("평균 식각 깊이 (μm, Lot 차이 제외)", color=MUTE)
ax.grid(axis="y", color="#e6e8ec", lw=.8)
ax.set_axisbelow(True)
ax.tick_params(colors=MUTE, length=0)
for k, s in ax.spines.items():
    s.set_visible(k == "bottom")
    s.set_color("#c9ced6")
ax.legend(frameon=False, loc="upper right", handletextpad=.3)
ax.set_title("같은 순서에 처리해도 21장은 더 얕게 깎였다", loc="left", fontsize=16, fontweight="bold", pad=14)
fig.tight_layout()
fig.savefig(HERE.parents[1] / "png/07_shallow_wafers.png")
