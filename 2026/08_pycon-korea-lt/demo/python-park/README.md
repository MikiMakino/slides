[日本語](README.md) | [한국어](README.ko.md) | [English](README.en.md)

# Make it hap.py — PYTHON PARK

![タイトル画面](images/title.png)

## ゲームの概要

PythonとPyxelで作った、ピクセルアートの夜の遊園地です。韓国語を初期表示とし、英語・韓国語・日本語を切り替えながら4つのアトラクションを遊べます。

## 開発のきっかけ

PyCon Korea 2026の「Python Park」を見て、この遊園地をPyxelで動かしてみたら面白そうだと思ったことが制作のきっかけです。

## ゲームの特徴

- 16色パレットによるピクセルアート
- Pythonコードによるグラフィック描画
- 韓国語・英語・日本語の切り替え
- ジェットコースターでPyCon JP 2026を紹介
- バッジ取得時の花火演出
- LT中に見どころを紹介できる時間制御
- ゲームオーバーで登壇が中断しにくい設計

## ゲーム画面

| タイトル | ジェットコースター | 花火・PyCon JP 2026 |
| --- | --- | --- |
| ![タイトル画面](images/title.png) | ![ジェットコースター](images/roller-coaster.png) | ![花火とPyCon JP 2026](images/fireworks-pycon-jp.png) |

| 観覧車 | 迷路 | クイズ |
| --- | --- | --- |
| ![観覧車](images/ferris-wheel.png) | ![迷路](images/maze.png) | ![クイズ](images/quiz.png) |

## 使用技術・動作確認環境

- Python 3.14.4
- Pyxel 2.9.8
- Windows

## インストールと起動

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\hap.py
```

READMEがあるディレクトリへ移動してから実行してください。

```powershell
Set-Location path\to\slides\2026\08_pycon-korea-lt\demo\python-park
.\.venv\Scripts\python.exe .\hap.py
```

## キーボード操作

- 矢印キー: 移動・選択
- `Z` / `SPACE` / `ENTER`: 決定・アクション
- `ESC`: パークへ戻る
- `L`: 言語切り替え
- `Q`: 終了

## アトラクション

1. ジェットコースター: ジャンプしながらコインやバッジを集めます
2. 観覧車: Pythonカーが頂上に来たタイミングで操作します
3. 迷路: 迷路を進み、バグを退治します
4. クイズ: Pythonに関する問題に答えます

## PyCon JP 2026の紹介演出

ジェットコースターでは、PyCon JP 2026の開催日、会場、基調講演、招待講演、登壇者、スプリントの6項目を順番に表示します。LTで説明しやすいよう、表示タイミングをゲーム内で制御しています。花火演出は、北尾崇（Takashi Kitao）さんのPyCon JP 2026キーノートトレーラーを参考にしました。

## ディレクトリ構成

```text
python-park/
├── hap.py
├── requirements.txt
├── assets/
│   ├── Galmuri9.bdf
│   └── Galmuri-LICENSE.txt
└── README*.md
```

## フォント

- 英語: Pyxel内蔵フォント
- 韓国語: `assets/Galmuri9.bdf`
- 日本語: Pyxelに同梱される`umplus_j10r.bdf`を自動探索

## ライセンス

プロジェクト全体のライセンスは定めていません。Galmuriについては`assets/Galmuri-LICENSE.txt`のSIL Open Font License 1.1に従います。

## 登壇資料・関連リンク

- [イベントREADME（日本語）](../../README.md)
- [PowerPoint資料](../../slides/makino_Python_Park_LT.pptx)
- [Lightning Talk動画](https://youtu.be/2zNPbMJLyTM)
- [PyCon JP 2026キーノート公式資料](https://kitao.dev/pyconjp2026-keynote/)
- [PyCon JP 2026キーノートトレーラーアプリ](https://kitao.dev/pyconjp2026-keynote/trailer/app/)
- [PyCon JP 2026キーノートGitHubリポジトリ](https://github.com/kitao/pyconjp2026-keynote)

## 参考資料・謝辞

PyCon Korea 2026の素敵な「Python Park」のデザインを見て、「この遊園地をPyxelで動かしてみたい！」と思ったことが、このゲームを制作するきっかけでした。

今回の制作のインスピレーションをくださったPyCon Korea 2026のデザインチーム、運営スタッフの皆さま、そしてLTを温かく迎えてくださった参加者の皆さまに、心より感謝いたします。

- [Pyxel](https://github.com/kitao/pyxel)
- [Galmuri](https://github.com/quiple/galmuri)
- [PyCon Korea 2026](https://2026.pycon.kr/)
