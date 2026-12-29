# BOSCH 식각 데이터 출처와 변경 내용

## 원본

- 제목: A Multi-Model Dataset for BOSCH Plasma-Etching: Optical Emission Spectra, Process Parameters, and Wafer Measurements for Data-Driven Plasma Modeling
- 저자: Mudassir Ali Sayyed, Tom Seifert, Stephan Zieger, Simeon Schwarzenberg, Aditya Deshmukh, Micha Haase, Jan Langer
- 배포: Zenodo, 2025, v1, <https://doi.org/10.5281/zenodo.17122442>
- 라이선스: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

CC BY 4.0은 이 데이터에만 적용된다. SemINU의 코드와 문서에는 적용되지 않는다.

## 원본 파일: `01_BOSCH Plasma-Etching Dataset/`

`Process_data.nc`, `Dictionary_process.nc`, `Si_Oxide_etch_89_points.csv`, `Si_Oxide_etch_9_points.csv`, `Lot_status.xlsx`, `Readme.pdf`, `Wafer_layout.pdf`

- 내용은 고치지 않았다. 7개 파일의 MD5가 Zenodo에 공개된 체크섬과 모두 같다.
- 광학 방출 분광(OES) 파일 `Day_*.nc`와 `Dictionary_OES.nc`는 이 저장소에 넣지 않았다.

## 가공한 파일: `02_preprocessed/`

SemINU가 원본을 바꿔 만든 파일이다.

| 파일 | 변경 내용 | 코드 |
|---|---|---|
| `si_etch_9_points_aligned.csv` | 웨이퍼 키가 없는 9행을 제외했다. 9점 좌표를 180° 회전해 89점 좌표계에 맞췄다. 회전한 좌표 2개, 같은 위치의 89점 깊이, 계측 차이 보정량, 보정한 깊이까지 5개 열을 더했다. 보정량은 해당 Lot을 뺀 나머지 Lot에서 구했다. 원본 열은 그대로다 | [bosch_preprocess.py](../2.EDA/bosch_preprocess.py) |
| `sensor_wafer_phase_summary.csv` | 저장된 코드값을 `Dictionary_process.nc`로 실제 수치로 바꿨다. 5초보다 긴 기록 공백 뒤의 행을 제외했다(69장에서 1행씩). 웨이퍼별 SF6·C4F8 구간의 평균과 표준편차를 계산했다 | [bosch_preprocess.py](../2.EDA/bosch_preprocess.py) |
| `process_variables_wafer.csv` | 위와 같이 바꾼 센서값을 C4F8, SF6(Platen 전력 높음), SF6(Platen 전력 낮음) 세 단계로 나눴다. 단계 전환 직후 0.4초를 뺀 cycle 평균을 구하고, 이를 웨이퍼별로 평균했다 | [02_process_variables.py](../3.analysis/py/02_process_variables.py) |
| `process_variables_cycle.csv` | 위의 cycle 평균 가운데 분석에서 고른 변수만 남겼다 | [02_process_variables.py](../3.analysis/py/02_process_variables.py) |

## 다른 폴더에 있는 파생 자료

- BOSCH 분석의 노트북, 결과표, 그림, 시뮬레이터와 발표자료의 BOSCH 그래프는 이 데이터를 분석해 만들었다.

## 분석 결과

분석 결과는 SemINU의 독자적인 분석이며 원저자의 공식 결과가 아니다. 원저자가 이 분석을 검토하거나 보증한 것도 아니다.
