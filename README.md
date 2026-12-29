# 직무분석경진대회-SemINU

2026-2학기 INU 직무분석경진대회에서 **삼성전자 DS 메모리사업부 반도체공정기술** 직무를 이해하기 위해 SemINU 팀은 공개된 보쉬(Bosch) 식각 실험 데이터로, 같은 레시피로 깎은 웨이퍼의 깊이가 왜 달라졌는지 분석했습니다.

- **문제:** 웨이퍼 88장 가운데 21장이 평균 0.355 μm 더 얕았습니다.
- **찾은 것:** 21장은 플라즈마 점화에 두 번 이상 실패해 첫 식각을 놓쳤습니다. 실제 식각 시간이 평균 3.227초 짧았습니다.
- **저장소 관리자([@engiraffe](https://github.com/engiraffe))의 역할:** 팀장. 프로젝트 총괄과 식각 데이터 분석을 맡았습니다.

![처리 순서별 식각 깊이. 정상 67장보다 21장이 평균 0.355 μm 얕다](SemINU_01.BOSCH/3.analysis/png/07_shallow_wafers.png)

## 분석 결과

| 질문                   | 답                                                                                                 |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| 어떤 웨이퍼가 다른가   | 플라즈마 점화에 두 번 이상 실패한 21장으로 10개 Lot 모두에서 나왔습니다.           |
| 왜 달라졌나            | 첫 식각을 놓쳐 100번이 아니라 99번 깎였으며 실제 식각 시간이 평균 3.227초 짧은 문제가 있었습니다. |
| 맞는지 어떻게 확인했나 | 부족한 시간으로 계산한 손실 0.329 μm가 실측 0.355 μm(95% 구간 0.286~0.406)와 맞습니다.           |
| 무엇을 바꾸면 되나     | 점화에 두 번 실패하면 알리고, 부족한 시간만큼 보충해서 깎는 방법을 제안합니다. **실제 장비로 검증하기 전입니다.**                   |

**한계:** 이미 끝난 실험의 기록을 분석한 것이라 인과를 실험으로 확인하지는 않았습니다. 점화가 실패한 이유도 이 데이터로는 알 수 없습니다. 또한 장비 한 대, 레시피 하나의 결과이며 HBM이나 삼성전자의 데이터가 아닙니다.

## 바로 보기

| 보고 싶은 것                  | 파일                                                                                                                                                                                          |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 발표 자료                     | [최종본 V1.1.9 HTML](SemINU_Presentation/최종본/SEMINU_최종본_V1.1.9_공개본.html) (`→`로 넘기고 `Q`로 질의응답을 연다), [PPT](SemINU_Presentation/최종본/SEMINU_최종본_V1.1.9_공개본.pptx) |
| 분석 결과와 코드              | [SemINU_01.BOSCH](SemINU_01.BOSCH/README.md)                                                                                                                                                   |
| 식각과 원인을 쉽게 푼 문서    | [21장은 왜 얕아졌나](SemINU_DOCS/1.가이드_BOSCH/ch.1.5.0_CASE01_BOSCH_Process_Physics_Guide.html)                                                                                              |
| 직접 조작하는 계측 시뮬레이터 | [BOSCH_METROLOGY_SIMULATOR](SemINU_01.BOSCH/4.result/BOSCH_METROLOGY_SIMULATOR.html)                                                                                                           |
| 발표 자료가 바뀌어 온 과정    | [버전 기록](SemINU_Presentation/README.md)                                                                                                                                                     |

## 팀

| 구성원                    | 맡은 일           |
| ------------------------- | ----------------- |
| 팀원 A                    | 직무 분석         |
| 팀원 B                    | 공정 이해와 해석  |
| 팀원 C (팀장, @engiraffe) | 총괄, 데이터 분석 |
| 팀원 D                    | PPT 제작          |

팀원 GitHub: [@engiraffe](https://github.com/engiraffe), [@hayeongKang](https://github.com/hayeongKang), [@heain09220922-code](https://github.com/heain09220922-code), [@jz5zc6trtw-spec](https://github.com/jz5zc6trtw-spec)

## 폴더

| 폴더                                                | 내용                                  |
| --------------------------------------------------- | ------------------------------------- |
| [SemINU_01.BOSCH](SemINU_01.BOSCH/README.md)         | 원본 데이터, 탐색 분석, 본 분석, 결과 |
| [SemINU_DOCS](SemINU_DOCS/README.md)                 | 데이터와 공정을 설명한 문서           |
| [SemINU_Presentation](SemINU_Presentation/README.md) | 최종본과 만드는 코드, 버전별 이전 판  |
| [LICENSES](LICENSES)                                 | 글꼴과 라이브러리의 사용 조건         |

## 데이터 출처 및 라이선스

이 프로젝트는 아래 데이터를 사용했습니다.

> Sayyed, M. A., Seifert, T., Zieger, S., Schwarzenberg, S., Deshmukh, A., Haase, M., & Langer, J. (2025). *A Multi-Model Dataset for BOSCH Plasma-Etching: Optical Emission Spectra, Process Parameters, and Wafer Measurements for Data-Driven Plasma Modeling* (v1) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.17122442](https://doi.org/10.5281/zenodo.17122442)

- 데이터의 라이선스는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)이며, 이 라이선스는 데이터에만 적용됩니다.
- 원본을 가공해 쓴 부분과 바꾼 내용은 [ATTRIBUTION.md](SemINU_01.BOSCH/1.dataset/ATTRIBUTION.md)에 작성했습니다.
- 분석 결과는 SemINU의 독자적인 분석이며 원저자의 공식 결과가 아닙니다. 또한 원저자가 이 분석을 검토하거나 보증한 것도 아닙니다.
- 글꼴과 라이브러리, 공개본에서 뺀 그림은 [NOTICE.md](NOTICE.md)에 작성했습니다.
