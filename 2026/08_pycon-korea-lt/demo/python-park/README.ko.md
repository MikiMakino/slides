[日本語](README.md) | [한국어](README.ko.md) | [English](README.en.md)

# Make it hap.py — PYTHON PARK

![타이틀 화면](images/title.png)

## 게임 개요

Python과 Pyxel로 만든 픽셀 아트의 밤 놀이공원입니다. 한국어로 시작하며 영어·한국어·일본어를 전환하면서 네 가지 어트랙션을 즐길 수 있습니다.

## 개발 계기

PyCon Korea 2026의 「Python Park」를 보고 이 놀이공원을 Pyxel로 움직여 보면 재미있겠다고 생각한 것이 제작의 계기였습니다.

## 게임 특징

- 16색 팔레트를 사용한 픽셀 아트
- Python 코드로 그리는 그래픽
- 한국어·영어·일본어 전환
- 롤러코스터에서 PyCon JP 2026 소개
- 배지 획득 시 불꽃놀이 연출
- 토크 중 볼거리를 소개하기 위한 시간 제어
- 게임 오버로 발표가 중단되지 않도록 한 설계

## 게임 화면

| 타이틀 | 롤러코스터 | 불꽃놀이·PyCon JP 2026 |
| --- | --- | --- |
| ![타이틀 화면](images/title.png) | ![롤러코스터](images/roller-coaster.png) | ![불꽃놀이와 PyCon JP 2026](images/fireworks-pycon-jp.png) |

| 관람차 | 미로 | 퀴즈 |
| --- | --- | --- |
| ![관람차](images/ferris-wheel.png) | ![미로](images/maze.png) | ![퀴즈](images/quiz.png) |

## 사용 기술 및 실행 환경

- Python 3.14.4
- Pyxel 2.9.8
- Windows

## 설치 및 실행

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\hap.py
```

README가 있는 디렉터리로 이동한 뒤 실행하세요.

```powershell
Set-Location path\to\slides\2026\08_pycon-korea-lt\demo\python-park
.\.venv\Scripts\python.exe .\hap.py
```

## 키보드 조작

- 화살표 키: 이동·선택
- `Z` / `SPACE` / `ENTER`: 결정·액션
- `ESC`: 공원으로 돌아가기
- `L`: 언어 전환
- `Q`: 종료

## 네 가지 어트랙션

1. 롤러코스터: 점프하며 코인과 배지를 모읍니다
2. 관람차: Python 자동차가 꼭대기에 왔을 때 조작합니다
3. 미로: 미로를 이동하며 버그를 잡습니다
4. 퀴즈: Python 관련 문제에 답합니다

## PyCon JP 2026 소개 연출

롤러코스터에서는 PyCon JP 2026의 개최일, 장소, 기조연설, 초청강연, 발표자, 스프린트 정보를 차례로 보여 줍니다. Lightning Talk에서 설명하기 쉽도록 게임 안에서 표시 타이밍을 제어합니다. 불꽃놀이 연출은 기타오 다카시(Takashi Kitao)님의 PyCon JP 2026 키노트 트레일러를 참고했습니다.

## 디렉터리 구성

```text
python-park/
├── hap.py
├── requirements.txt
├── assets/
│   ├── Galmuri9.bdf
│   └── Galmuri-LICENSE.txt
└── README*.md
```

## 폰트

- 영어: Pyxel 내장 폰트
- 한국어: `assets/Galmuri9.bdf`
- 일본어: Pyxel에 포함된 `umplus_j10r.bdf`를 자동으로 탐색

## 라이선스

프로젝트 전체의 라이선스는 정하지 않았습니다. Galmuri는 `assets/Galmuri-LICENSE.txt`의 SIL Open Font License 1.1을 따릅니다.

## 발표 자료 및 관련 링크

- [행사 README (한국어)](../../README.ko.md)
- [PowerPoint 자료](../../slides/makino_Python_Park_LT.pptx)
- [Lightning Talk 영상](https://youtu.be/2zNPbMJLyTM)
- [PyCon JP 2026 키노트 공식 자료](https://kitao.dev/pyconjp2026-keynote/)
- [PyCon JP 2026 키노트 트레일러 앱](https://kitao.dev/pyconjp2026-keynote/trailer/app/)
- [PyCon JP 2026 키노트 GitHub 저장소](https://github.com/kitao/pyconjp2026-keynote)

## 참고 자료 및 감사의 말

PyCon Korea 2026의 멋진 「Python Park」 디자인을 보고, “이 놀이공원을 Pyxel로 움직여 보고 싶다!”고 생각한 것이 이 게임을 만들게 된 계기였습니다.

이번 제작에 영감을 주신 PyCon Korea 2026 디자인 팀과 운영 스태프 여러분, 그리고 Lightning Talk를 따뜻하게 맞아 주신 참가자 여러분께 진심으로 감사드립니다.

- [Pyxel](https://github.com/kitao/pyxel)
- [Galmuri](https://github.com/quiple/galmuri)
- [PyCon Korea 2026](https://2026.pycon.kr/)
