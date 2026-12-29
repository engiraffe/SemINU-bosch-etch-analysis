# 데이터 안내

## 원본: `01_BOSCH Plasma-Etching Dataset`

Sayyed 외, *A Multi-Model Dataset for BOSCH Plasma-Etching*, Zenodo, 2025. [doi:10.5281/zenodo.17122442](https://doi.org/10.5281/zenodo.17122442), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 내려받은 그대로이며 고치지 않는다. 저자 전체와 바꾼 내용은 [ATTRIBUTION.md](ATTRIBUTION.md)에 있다.

| 파일 | 내용 |
|---|---|
| `Process_data.nc` | 웨이퍼 96장의 센서 기록. 0.2초 간격. 값은 번호로 저장되어 있다 |
| `Dictionary_process.nc` | 위 번호를 실제 값으로 바꾸는 표 |
| `Si_Oxide_etch_89_points.csv` | 웨이퍼 88장을 89곳씩 잰 계측값, 7,832행 |
| `Si_Oxide_etch_9_points.csv` | 웨이퍼 75장을 9곳씩 손으로 잰 계측값. 684행 중 웨이퍼 번호가 없는 9행은 쓰지 않는다 |
| `Lot_status.xlsx` | 10개 Lot의 세정 조건과 상태 |
| `Readme.pdf`, `Wafer_layout.pdf` | 원저자의 설명과 계측 위치 |

깊이와 두께, 좌표의 단위는 μm다. 센서의 단위는 원본에 적혀 있지 않아 기록값 그대로 쓴다. 열과 파일을 연결하는 방법은 [데이터 기술문서](../../SemINU_DOCS/1.가이드_BOSCH/ch.1.0.1_CASE01_BOSCH_Dataset_Technical_Guide.html)에 자세히 있다.

## 전처리 결과: `02_preprocessed`

원본을 가공한 파일이다. 만든 코드를 다시 실행하면 같은 파일이 나온다.

| 파일 | 내용 | 만든 코드 |
|---|---|---|
| `si_etch_9_points_aligned.csv` | 9곳 계측의 좌표를 180° 돌려 89곳과 맞추고, 계측 방법의 차이를 다른 Lot으로 추정해 보정 | `2.EDA/bosch_preprocess.py` |
| `sensor_wafer_phase_summary.csv` | 웨이퍼별 식각·보호막 구간의 센서 요약 | `2.EDA/bosch_preprocess.py` |
| `process_variables_wafer.csv` | 웨이퍼 96장의 공정변수 | `3.analysis/py/02_process_variables.py` |
| `process_variables_cycle.csv` | 9,576개 사이클의 공정변수. 고른 변수만 담음 | `3.analysis/py/02_process_variables.py` |

## 쓸 때 조심할 것

- 센서와 89곳 계측이 모두 있는 웨이퍼는 88장이다. 계측점이 아니라 웨이퍼를 표본 하나로 센다.
- 웨이퍼 번호를 처리 순서로 본 것은 추정이다.
- 점화 실패나 불량을 알려 주는 표시는 원본에 없다. 반사전력 기록에서 팀이 직접 셌다.
- 89곳은 촘촘한 기준 계측일 뿐, 웨이퍼 전체의 참값은 아니다.
