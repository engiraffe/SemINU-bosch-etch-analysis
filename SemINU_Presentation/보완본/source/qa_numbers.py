"""질의응답의 원인, 장비사, 알람, 보충 식각, 정비 화면의 숫자를 data.json에서 다시 구한다. 약 5초
실행: uv run --no-project --with numpy python SemINU_Presentation/보완본/source/qa_numbers.py

계측의 숫자는 SemINU_01.BOSCH/3.analysis/md/05_METROLOGY_SIMULATOR.md 2~3절에서 옮겼다.
"""
import json
from pathlib import Path

import numpy as np

d = json.loads((Path(__file__).parent / "data.json").read_text(encoding="utf-8"))
lot, seq, dep, flag, rel, res, on, sec, fail = np.array([r[:9] for r in d["w"]], dtype=float).T
for k in range(4):
    a = fail == k
    print(f"점화 실패 {k}번: {a.sum()}장, 켜진 시각 {on[a].min()}~{on[a].max()}초, 식각 시간 {sec[a].mean():.1f}초, 정상 평균보다 {d['v']['sec0'] - sec[a].mean():.1f}초 짧음, 기준선과 차이 {res[a].mean():+.3f} μm")
print("알람: 1번 이상", (fail >= 1).sum(), "장, 2번 이상", (fail >= 2).sum(), "장, 2번 이상이 얕은 21장과 같은가", bool(((fail >= 2) == (flag == 1)).all()))
gap = lambda g: res[g == 1].mean() - res[g == 0].mean()
print("Lot별 차이:", [round(float(res[(lot == v) & (flag == 1)].mean() - res[(lot == v) & (flag == 0)].mean()), 3) for v in np.unique(lot)])
rng, g, out = np.random.default_rng(20261226), flag.copy(), []
for _ in range(20000):  # 같은 Lot 안에서 문제 웨이퍼의 표시를 섞는다
    for v in np.unique(lot):
        g[lot == v] = rng.permutation(flag[lot == v])
    out.append(gap(g))
print(f"실제 차이 {gap(flag):.3f} μm, 2만 번 섞었을 때 가장 큰 차이 {min(out):.3f} μm, p = {(np.sum(np.array(out) <= gap(flag)) + 1) / 20001:.5f}")

# 알람: 깊이만 보고 고를 때, 한 Lot씩 빼고 기준을 다시 정할 때
for name, v in (("잰 깊이", dep), ("Lot와 순서의 영향을 뺀 깊이", res)):
    low = np.argsort(v)[:21]
    print(f"{name}로 가장 얕은 21장: 문제 {int(flag[low].sum())}장, 나머지의 순서 {sorted(int(x) for x in seq[low][flag[low] == 0])}")


def left(m, k):
    """Lot, 순서, 점화 실패 k번 이상 여부로 깊이를 설명하고 남은 제곱합"""
    x = np.column_stack([lot[m] == v for v in np.unique(lot[m])] + [seq[m] == v for v in np.unique(seq[m])[1:]] + [fail[m] >= k]).astype(float)
    return ((dep[m] - x @ np.linalg.lstsq(x, dep[m], rcond=None)[0]) ** 2).sum()


print("한 Lot씩 빼고 고른 실패 횟수 기준:", [1 + int(np.argmin([left(lot != v, k) for k in (1, 2, 3)])) for v in np.unique(lot)])
# 정비: Lot마다 다른 정상 기준 깊이
base = [(dep - rel)[lot == v].mean() for v in np.unique(lot)]
print("Lot별 정상 기준 깊이:", [round(float(b), 3) for b in base], f"가장 큰 차이 {max(base) - min(base):.3f} μm", "정상 장수", [int(((lot == v) & (flag == 0)).sum()) for v in np.unique(lot)])
