# 보완본 V1.0.0을 만드는 코드

HTML이 원본이고, PPT는 완성된 HTML을 읽어서 만든다. 문구나 모양은 PPT가 아니라 여기서 고친다.

## 다시 만들기

저장소 최상위 폴더에서 차례로 실행한다. 첫 명령은 Python만 있으면 된다. 둘째 명령은 Windows, Microsoft Edge와 [uv](https://docs.astral.sh/uv/)가 필요하고, 수정용 PPT의 줄 폭을 맞추려면 Microsoft GothicNeo 글꼴도 있어야 한다.

```sh
python SemINU_Presentation/보완본/source/build.py
uv run --no-project --with websocket-client --with fonttools --with brotli --with skia-pathops python SemINU_Presentation/보완본/source/ppt.py
```

| 필요할 때만 | 하는 일 |
|---|---|
| `python SemINU_Presentation/보완본/source/data.py` | 화면의 숫자를 원본 데이터에서 다시 계산 (`requirements.txt` 필요) |
| `python SemINU_Presentation/보완본/source/check_numbers.py` | 표본 88장, 식각 시간, 손실, 순열검정을 원본에서 다시 확인 (`requirements.txt` 필요) |
| `python SemINU_Presentation/보완본/source/qa_numbers.py` | 질의응답의 원인, 알람, 보충 식각, 정비 숫자를 다시 계산 |
| `uv run --no-project --with numpy --with pandas --with scipy --with matplotlib --with pillow python SemINU_Presentation/보완본/source/surface_map.py` | 웨이퍼 표면 그림과 표면 편차 숫자를 다시 만듦 |
| `uv run --no-project --with pillow python SemINU_Presentation/보완본/source/products.py` | 2쪽의 전자제품 그림을 다시 그림 |
| `uv run --no-project --with websocket-client --with av --with pillow python SemINU_Presentation/보완본/source/ppt_video.py` | 움직이는 그림을 PPT용 영상으로 만듦 |

## 고칠 때 보는 파일

| 고칠 것 | 파일 |
|---|---|
| 1~5쪽 산업·기술 | `part1.js`, `part1.css` |
| 6~8, 15~17쪽 직무·현직자 | `part2.js`, `part2.css` |
| 9~14, 22~23쪽 직무 비교와 역량, 2~21쪽의 역량 이름표 | `part6.js`, `part6.css` |
| 기업별 직무 근거 문장과 출처 | `jobs.json` |
| 18~21쪽 데이터 분석 | `part3.js`, `part3.css` |
| 24~27쪽 KSA·GAP, 마무리 | `part4.js`, `part4.css` |
| 25~26쪽의 전공과 역할 | `team.json` |
| 질의응답 35쪽 | `part5.js`, `part5.css` |
| 화면 틀, 전체 크기 | `frame.css`, `build.py`의 `ZOOM` |
| 화면 전환과 키보드 | `engine.js` |
| 공통 함수와 색 | `common.js`, `style.css` |
| PPT로 옮기는 방법 | `ppt.py`, `ppt_read.js`, `pptx_file.py` |

쪽 번호는 HTML 기준이다. PPT는 단계가 있는 화면을 나눠 본문이 37쪽이다. `part6.js`의 장면은 `at`에 적은 자리에 `build.py`가 끼워 넣는다. 그림은 `asset/그림`, 글꼴은 `asset/글꼴`, PPT에 넣는 영상은 `asset/영상`에 있다.
