# CLIオープニング

`なんでもCopilot #82` の登壇冒頭で使用した、GitHub Copilot CLI向けのCLIプレゼンテーションです。

アニメーションバナーと2枚のCLIスライドを表示し、終了時にイベントフォルダのPowerPoint資料を開きます。

## 前提

- Windows PowerShell
- Python 3.11以降
- PowerPoint
- GitHub Copilot CLI
- GitHub Copilot CLIを利用できる認証済み環境

## セットアップ

このREADMEがあるディレクトリを作業ディレクトリにします。

```powershell
Set-Location .\demo\cli-opening
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

PowerShellの個人プロファイルは使用しません。

## フレームの再生成

`images/avatar.png`からアニメーション用フレームを生成します。

```powershell
.\.venv\Scripts\python.exe .\_gen_frames.py
```

生成先は`frames/`です。`copilot_rolling_banner.py`は同じディレクトリの`frames/`を参照します。

## バナー単体の実行

```powershell
.\.venv\Scripts\python.exe .\copilot_rolling_banner.py
```

短い確認には次を使用できます。

```powershell
.\.venv\Scripts\python.exe .\copilot_rolling_banner.py --no-animation --hold 0
```

## Copilot CLIとの実行

このディレクトリをカレントディレクトリにしてCopilot CLIを起動します。

```powershell
copilot
```

「プレゼンして」「スライドを見せて」「始めて」などと入力すると、`.github/copilot-instructions.md`から`presentation`スキルを案内し、`.github/skills/presentation/SKILL.md`の手順でCLIスライドを表示します。

終了時は、次の相対パスでPowerPointを開きます。

```powershell
..\..\slides\Makino_なんでもCopilot_featCWBJ_20260527.pptx
```

PowerPointの起動には、イベントフォルダを基準にした相対パスを使用しています。

## 構成

```text
cli-opening/
├── .github/
│   ├── copilot-instructions.md
│   └── skills/presentation/SKILL.md
├── copilot_rolling_banner.py
├── _gen_colored_art.py
├── _gen_frames.py
├── frames/
├── images/avatar.png
├── media/OIG2.5q.mp4
├── requirements.txt
└── README.md
```

## 参考資料・謝辞

- Kazuki Otaさん
- https://zenn.dev/microsoft/articles/github-copilot-cli-presentation
- https://github.com/runceel/github-copilot-dev-days2026
- https://github.com/runceel/github-copilot-cli-presentation-template
