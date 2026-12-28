"""一度だけ実行して frames/ を生成するヘルパー。
frame_01〜04: 幅26・プレーンASCII（ローリングアニメーション用）
frame_05   : 幅90・ピクセル単位ANSI 24bit カラー（「バン」フレーム用）
"""
from pathlib import Path
from PIL import Image

ASCII_RAMP = "  ..::--==++**##%%@@"
RESET = "\033[0m"


def img_to_ascii(img: Image.Image, width: int = 26) -> list[str]:
    """プレーンASCII（カラーなし）。ローリング用フレームに使います。"""
    img = img.convert("RGBA")
    aspect = img.height / img.width
    height = max(1, int(width * aspect * 0.45))
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    lines = []
    for y in range(img.height):
        row = ""
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a < 32:
                row += " "
            else:
                brightness = int(0.2126 * r + 0.7152 * g + 0.0722 * b)
                idx = brightness * (len(ASCII_RAMP) - 1) // 255
                row += ASCII_RAMP[idx]
        lines.append(row)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def img_to_ansi(img: Image.Image, width: int = 90) -> list[str]:
    """ピクセルごとにANSI 24bitカラーを付けたASCIIアート。バンフレーム用。"""
    img = img.convert("RGBA")
    aspect = img.height / img.width
    height = max(1, int(width * aspect * 0.45))
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    lines = []
    for y in range(img.height):
        row = ""
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a < 32:
                row += " "
            else:
                brightness = int(0.2126 * r + 0.7152 * g + 0.0722 * b)
                idx = brightness * (len(ASCII_RAMP) - 1) // 255
                ch = ASCII_RAMP[idx]
                row += f"\033[38;2;{r};{g};{b}m{ch}{RESET}"
        lines.append(row)
    while lines and not lines[0].strip("\033[0m "):
        lines.pop(0)
    while lines and not lines[-1].strip("\033[0m "):
        lines.pop()
    return lines


frames_dir = Path(__file__).parent / "frames"
frames_dir.mkdir(exist_ok=True)

with Image.open(Path(__file__).parent / "images" / "avatar.png") as base:
    base = base.convert("RGBA")

    # frame_01〜04: プレーン幅26、ローリングアニメーション用
    rolling_transforms = [
        ("frame_01.txt", base.rotate(-30, expand=True, fillcolor=(0, 0, 0, 0))),
        ("frame_02.txt", base.rotate(-15, expand=True, fillcolor=(0, 0, 0, 0))),
        ("frame_03.txt", base),
        ("frame_04.txt", base.rotate(15, expand=True, fillcolor=(0, 0, 0, 0))),
    ]
    for name, img in rolling_transforms:
        lines = img_to_ascii(img, width=26)
        out = "\n".join(lines) + "\n"
        (frames_dir / name).write_text(out, encoding="utf-8")
        print(f"  wrote {name}: {len(lines)} lines, max_width={max(len(l) for l in lines)}")

    # frame_05: ANSI カラー幅90、「バン」フレーム用
    bang_lines = img_to_ansi(base, width=90)
    out = "\n".join(bang_lines) + "\n"
    (frames_dir / "frame_05.txt").write_text(out, encoding="utf-8")
    # 可視文字幅（ANSIコード除く）を計算して表示
    import re
    _re = re.compile(r"\033\[[^m]*m")
    plain_widths = [len(_re.sub("", l)) for l in bang_lines]
    print(f"  wrote frame_05.txt: {len(bang_lines)} lines, max_visible_width={max(plain_widths) if plain_widths else 0} (ANSI colored)")

print("done.")
