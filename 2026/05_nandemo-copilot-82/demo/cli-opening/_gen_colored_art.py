"""avatar.png を ANSI カラー付き ASCII アートとして標準出力します。"""
from pathlib import Path
from PIL import Image

ASCII_RAMP = "  ..::--==++**##%%@@"
RESET = "\033[0m"


def img_to_ansi(img: Image.Image, width: int = 26) -> list[str]:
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

    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


with Image.open(Path(__file__).parent / "images" / "avatar.png") as img:
    lines = img_to_ansi(img, width=26)

for line in lines:
    print(line)
