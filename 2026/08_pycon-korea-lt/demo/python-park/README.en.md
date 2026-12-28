[日本語](README.md) | [한국어](README.ko.md) | [English](README.en.md)

# Make it hap.py — PYTHON PARK

![Title screen](images/title.png)

## Game overview

A pixel-art night amusement park built with Python and Pyxel. The game starts in Korean and supports English, Korean, and Japanese while the player explores four attractions.

## Why I built it

After seeing “Python Park” at PyCon Korea 2026, I thought it would be fun to bring the park to life with Pyxel.

## Features

- Pixel art using a 16-color palette
- Graphics drawn with Python code
- English, Korean, and Japanese language switching
- PyCon JP 2026 highlights presented in the roller coaster
- Fireworks when a badge is collected
- Timing controls designed for explaining highlights during a talk
- A design that helps prevent a game over from interrupting the talk

## Game screens

| Title | Roller coaster | Fireworks and PyCon JP 2026 |
| --- | --- | --- |
| ![Title screen](images/title.png) | ![Roller coaster](images/roller-coaster.png) | ![Fireworks and PyCon JP 2026](images/fireworks-pycon-jp.png) |

| Ferris wheel | Maze | Quiz |
| --- | --- | --- |
| ![Ferris wheel](images/ferris-wheel.png) | ![Maze](images/maze.png) | ![Quiz](images/quiz.png) |

## Technology and tested environment

- Python 3.14.4
- Pyxel 2.9.8
- Windows

## Installation and launch

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\hap.py
```

Run the commands from this README's directory.

```powershell
Set-Location path\to\slides\2026\08_pycon-korea-lt\demo\python-park
.\.venv\Scripts\python.exe .\hap.py
```

## Keyboard controls

- Arrow keys: move and select
- `Z` / `SPACE` / `ENTER`: confirm and act
- `ESC`: return to the park
- `L`: switch language
- `Q`: quit

## Four attractions

1. Roller coaster: jump and collect coins and badges
2. Ferris wheel: act when the Python car reaches the top
3. Maze: move through the maze and catch bugs
4. Quiz: answer Python questions

## PyCon JP 2026 presentation sequence

The roller coaster presents six PyCon JP 2026 highlights in order: dates, venue, keynotes, invited talk, speakers, and sprint. Their timing is controlled in the game so they can be explained during a Lightning Talk. The fireworks were inspired by the PyCon JP 2026 keynote trailer by Takashi Kitao.

## Directory structure

```text
python-park/
├── hap.py
├── requirements.txt
├── assets/
│   ├── Galmuri9.bdf
│   └── Galmuri-LICENSE.txt
└── README*.md
```

## Fonts

- English: Pyxel's built-in font
- Korean: `assets/Galmuri9.bdf`
- Japanese: automatically searches for Pyxel's bundled `umplus_j10r.bdf`

## License

No project-wide license has been selected. Galmuri is distributed under the SIL Open Font License 1.1; see `assets/Galmuri-LICENSE.txt`.

## Slides and related links

- [Event README (English)](../../README.en.md)
- [PowerPoint slides](../../slides/makino_Python_Park_LT.pptx)
- [Lightning Talk video](https://youtu.be/2zNPbMJLyTM)
- [PyCon JP 2026 keynote presentation](https://kitao.dev/pyconjp2026-keynote/)
- [PyCon JP 2026 keynote trailer app](https://kitao.dev/pyconjp2026-keynote/trailer/app/)
- [PyCon JP 2026 keynote GitHub repository](https://github.com/kitao/pyconjp2026-keynote)

## References and acknowledgements

Seeing the beautiful “Python Park” design at PyCon Korea 2026 made me think, “I want to bring this amusement park to life with Pyxel!” That inspiration became the starting point for this game.

My sincere thanks to the PyCon Korea 2026 design team and staff for the inspiration, and to everyone who warmly welcomed this Lightning Talk.

- [Pyxel](https://github.com/kitao/pyxel)
- [Galmuri](https://github.com/quiple/galmuri)
- [PyCon Korea 2026](https://2026.pycon.kr/)
