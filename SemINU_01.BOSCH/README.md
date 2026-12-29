# BOSCH 식각 분석

상태: `draft` (외부 검토를 받지 않은 분석)

공개된 보쉬 식각 실험의 센서 기록과 깊이 계측을 연결해, **같은 레시피로 깎은 웨이퍼의 깊이가 왜 달라지는지** 찾았다.

## 폴더

| 폴더 | 내용 |
|---|---|
| [1.dataset](1.dataset/README.md) | 원본 데이터와 전처리 결과, 열 설명 |
| [2.EDA](2.EDA) | 전처리 코드와 탐색 분석. 읽을 때는 노트북([EDA1](2.EDA/NOTEBOOK/EDA1.ipynb), [EDA2](2.EDA/NOTEBOOK/EDA2.ipynb)), 실행할 때는 `EDA1.py`, `EDA2.py`를 쓴다. 분석 내용은 같다. 그림은 `RESULT` |
| [3.analysis](3.analysis) | 본 분석. 설명은 `md`, 코드는 `py`, 수치는 `csv`, 그림은 `png` |
| [4.result](4.result/README.md) | 결과 요약과 계측 시뮬레이터 |

## 분석 목록

| 번호 | 질문 | 결론 |
|---|---|---|
| [01](3.analysis/md/01_DEPTH_DRIFT_VALIDATION.md) | 튜닝 커패시터로 깊이를 예측할 수 있나 | 채택하지 않음. 새 Lot의 예측이 나아지지 않는다 |
| [02](3.analysis/md/02_PROCESS_VARIABLES.md) | 깊이와 함께 움직이는 공정변수는 | 42개 중 10개. 9개는 설정값이 아니라 장비의 반응값이다 |
| [03](3.analysis/md/03_LOAD_CAPACITOR_VALIDATION.md) | 로드 커패시터로 깊이를 예측할 수 있나 | 채택하지 않음. 변수 선택까지 다시 하면 나아지지 않는다 |
| [04](3.analysis/md/04_ROOT_CAUSE.md) | **깊이는 왜 달라졌나** | 21장은 점화 재시도로 식각 시간이 부족했다. 서서히 얕아지는 변화의 원인은 정하지 못했다 |
| [05](3.analysis/md/05_METROLOGY_SIMULATOR.md) | 몇 곳만 재서 전체를 알 수 있나 | 기존 9곳으로도 평균 깊이 오차가 0.034 μm다. 한 점만 튄 이상은 놓친다 |
| [06](3.analysis/py/06_ignition_attempts.py) | 성공한 점화와 실패한 점화는 무엇이 달랐나 | 직전 2초의 18개 항목에서 뚜렷한 차이가 없다. 설명은 [ch.1.5.0](../SemINU_DOCS/1.가이드_BOSCH/ch.1.5.0_CASE01_BOSCH_Process_Physics_Guide.html) |

기준을 통과하지 못한 분석도 그대로 남겼다. 점화를 시도한 횟수, 재점화 횟수, 점화 실패 횟수는 모두 같은 값(RF가 켜지기 전에 반사전력이 200을 넘은 횟수)을 가리킨다.

## 다시 실행하기

저장소 최상위 폴더에서 실행한다. 전처리를 먼저 하고, 03번은 02번 다음에 한다.

```sh
pip install -r requirements.txt
python SemINU_01.BOSCH/2.EDA/bosch_preprocess.py
python SemINU_01.BOSCH/2.EDA/EDA1.py
python SemINU_01.BOSCH/2.EDA/EDA2.py
python SemINU_01.BOSCH/3.analysis/py/01_depth_drift_validation.py
python SemINU_01.BOSCH/3.analysis/py/02_process_variables.py
python SemINU_01.BOSCH/3.analysis/py/03_load_capacitor_validation.py
python SemINU_01.BOSCH/3.analysis/py/04_root_cause.py
python SemINU_01.BOSCH/3.analysis/py/05_metrology_simulator.py
python SemINU_01.BOSCH/3.analysis/py/06_ignition_attempts.py
python SemINU_01.BOSCH/3.analysis/py/07_summary_figure.py
```

- 하나에 10초에서 1분쯤 걸린다. 그림의 한글은 맑은 고딕을 쓴다.
- 원본 데이터는 읽기만 하고, 결과 파일은 덮어쓴다. 난수 시드를 고정해 다시 실행해도 같은 값이 나온다.
- 05번은 [발표용 장면 부품](../SemINU_Presentation/BOSCH_SCENE/README.md)을, 06번은 ch.1.5.0 문서의 값을 함께 고쳐 쓴다. 07번은 저장소 첫 화면의 그림을 만든다.
