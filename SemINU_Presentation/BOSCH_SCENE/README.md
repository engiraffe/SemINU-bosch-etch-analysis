# BOSCH 발표용 계측 장면

상태: `draft` · 작성일: 2026-12-24

[시뮬레이터](../../SemINU_01.BOSCH/3.analysis/md/05_METROLOGY_SIMULATOR.md)의 계산을 발표 HTML 안에서 애니메이션으로 보여주는 부품이다.

- 가져갈 파일: [BOSCH_METROLOGY_SCENE.js](BOSCH_METROLOGY_SCENE.js) **하나** (데이터 포함, 인터넷 불필요)
- 예시: [BOSCH_METROLOGY_SCENE_DEMO.html](BOSCH_METROLOGY_SCENE_DEMO.html) (위 파일과 같은 폴더에서 연다)

## 1. 넣는 방법

```html
<script src="BOSCH_METROLOGY_SCENE.js"></script>
<bosch-metrology id="sim" style="width:1600px;height:800px;aspect-ratio:auto"></bosch-metrology>
```

발표 HTML을 파일 하나로 묶을 때는 JS 내용을 `<script>` 안에 그대로 붙인다.

발표의 "다음" 키 처리에는 한 줄만 넣는다. 장면이 남아 있으면 장면을, 끝났으면 슬라이드를 넘긴다.

```js
if (!sim.next()) goNextSlide();
```

## 2. 장면 5단계 (모두 25초)

계측 위치는 기존 9점으로 고정한다.

| 이름 | 길이 | 보여주는 것 | 화면 수치 |
|---|---:|---|---|
| `scan` | 5초 | 웨이퍼가 기울며 89점 깊이가 솟는다 | 평균 43.74 µm, NU 13.7% |
| `nine` | 4초 | 9점만 남고 외곽이 사라진다 | NU 13.7 → 4.1% |
| `map` | 5초 | 다른 Lot의 89점 평균 지도가 흐리게 내려앉는다 | 평균 깊이 오차 2.087 → 0.348 µm |
| `rebuild` | 5초 | 9점에서 가까운 곳부터 추정값으로 진해진다 | 평균 깊이 오차 0.348 → 0.034 µm |
| `miss` | 6초 | 9점 밖의 한 점이 아래로 꺼진다 | 추정 44.5, 실제 28.7 µm |

수치는 적어 둔 값이 아니라 실행할 때 데이터로 계산한 값이다. 흐린 점은 그 웨이퍼의 측정값이 아니라 다른 Lot의 평균이므로 `map`의 안내 문구를 지우지 않는다.

## 3. 조작

| 하고 싶은 것 | 방법 |
|---|---|
| 일부 단계만 쓰기 | `<bosch-metrology steps="map-miss">` (처음-끝) |
| 다음 / 이전 단계 | `sim.next()` / `sim.prev()` |
| 특정 단계 | `sim.go("miss")`, 움직임 없이 `sim.go("miss",{jump:true})` |
| 이어서 재생 / 정지 / 처음 | `sim.play()` / `sim.pause()` / `sim.reset()` |
| 속도 | `sim.speed = 1.5` |
| 다른 애니메이션에 맞추기 | `sim.progress = 0~1` 또는 `sim.time = 초` |
| 질의응답에서 직접 고르기 (가상 비교) | `sim.live = true`, 웨이퍼 변경 `sim.wafer = "2024-08-01_07"` |
| 맵만 쓰고 글은 발표에서 쓰기 | `<bosch-metrology view="map">` |
| 문구 바꾸기 | `sim.copy = {map:{title:"새 제목", labels:["가","나"], note:"설명 {model:3}"}}` |
| 색 바꾸기 | CSS `--bm-accent`, `--bm-warn`, `--bm-text`, `--bm-muted` |
| 단계에 맞춰 다른 요소 움직이기 | `stepchange`, `stepend` 이벤트의 `detail.id` |

글꼴은 발표 HTML의 것을 따른다. 발표의 CSS와 키보드에는 영향을 주지 않는다.

## 4. 확인한 것

| 항목 | 결과 |
|---|---|
| Python 수치 대조 (`sim.verify()`) | 64개 일치, 최대 차이 1.8e-14 |
| 재생, 중간에 넘기기, 이전, 구간 지정, 끝 처리 | 정상 |
| 같은 시각의 화면이 항상 같은지 | 같음 |
| 숨긴 슬라이드에서 시작, 화면에서 제거 후 재사용 | 정상 |
| 발표 쪽 CSS와 충돌, 확대된 화면 안에서 사용 | 정상 |
| 한 장면을 그리는 시간 | 평균 약 2 ms (그래픽 가속 없이 측정) |
| 시험한 브라우저 | Microsoft Edge |

## 5. 고치는 방법

`SemINU_01.BOSCH/3.analysis/html/05_scene.js`를 고치고 `SemINU_01.BOSCH/3.analysis/py/05_metrology_simulator.py`를 실행하면 이 폴더의 파일이 갱신된다. 계산 코드 `05_core.js`는 시뮬레이터와 함께 쓴다. 이 폴더의 JS와 예시 HTML은 직접 고치지 않는다.
