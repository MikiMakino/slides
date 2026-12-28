#!/usr/bin/env python3
"""
Terminal ASCII animation banner for:
  Congrats! なんでもCopilot 2nd Anniversary feat. CWBJ

Usage:
    python copilot_rolling_banner.py
    python copilot_rolling_banner.py --no-color
    python copilot_rolling_banner.py --speed 2.0
    python copilot_rolling_banner.py --no-animation
    python copilot_rolling_banner.py --hold 4.0
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import time
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------
# 定数と本物のレインボーカラーパレット
# ---------------------------------------------------------------
BANNER_TEXT = "Congrats! なんでもCopilot 2nd Anniversary feat. CWBJ"
RULE_CHAR = "＝"

RESET = "\033[0m"
BOLD  = "\033[1m"

# frames/ フォルダのパス（このスクリプトと同じ場所にあります）
FRAMES_DIR = Path(__file__).parent / "frames"

_ANSI_RE = re.compile(r"\033\[[^m]*m")

# avatar.png から抽出したリアルなカラーパレット
CLR_RED    = "\033[38;2;255;90;90m"     # 虹色：赤
CLR_ORANGE = "\033[38;2;255;160;60m"    # 虹色：オレンジ
CLR_YELLOW = "\033[38;2;255;240;70m"    # 虹色：黄
CLR_GREEN  = "\033[38;2;80;240;120m"    # 虹色：緑
CLR_BLUE   = "\033[38;2;80;180;255m"    # 虹色：青
CLR_PURPLE = "\033[38;2;180;100;255m"   # 虹色：紫

CLR_GLASS  = "\033[38;2;100;240;255m"   # 明るい水色のサングラス
CLR_SUIT   = "\033[38;2;40;160;140m"    # 特徴的な緑・青系のスーツ
CLR_TIE    = "\033[38;2;255;50;50m"     # 真っ赤なネクタイ
CLR_SKIN   = "\033[38;2;255;220;190m"   # 顔の肌色

CLR_CWBJ_BIG   = "\033[38;2;100;255;100m"  # CWBJ用の鮮やかグリーン
CLR_BANNER_TXT = "\033[38;2;200;255;230m"  # バナー文字

# フレームのグラデーション（レインボー順）
CHAR_COLORS = [CLR_RED, CLR_ORANGE, CLR_YELLOW, CLR_GREEN, CLR_BLUE, CLR_PURPLE]

# バナー装飾に使う色（新パレットに合わせて更新）
COLOR_RULE = CLR_BLUE
COLOR_TEXT = CLR_BANNER_TXT

# ---------------------------------------------------------------
# 新・リアルアバター ASCII アート定義（幅11マスで美しく等幅計算）
# ---------------------------------------------------------------
AVATAR_AA_PARTS = [
    # 1行目: 帽子の上の部分（レインボーグラデーション）
    [(CLR_RED, "   _"), (CLR_ORANGE, "=="), (CLR_YELLOW, "=_    ")],
    # 2行目: 帽子のつば（レインボーグラデーション）
    [(CLR_GREEN, "  /"), (CLR_BLUE, "_____"), (CLR_PURPLE, "\\   ")],
    # 3行目: カッコいい水色サングラス(■)と顔
    [(CLR_SKIN, "  ("), (CLR_GLASS, "■"), (CLR_SKIN, "_"), (CLR_GLASS, "■"), (CLR_SKIN, ")   ")],
    # 4行目: Vゾーンのスーツと赤いネクタイ(v)
    [(CLR_SUIT, "    \\"), (CLR_TIE, "v"), (CLR_SUIT, "/     ")],
    # 5行目: ビシッと決まったスーツの肩ライン
    [(CLR_SUIT, " /_______\\ ")],
]


# ---------------------------------------------------------------
# Windows で ANSI カラーを有効化する
# ---------------------------------------------------------------
def visual_len(s: str) -> int:
    """ANSI コードを除いた表示上の文字幅を返します。"""
    return len(_ANSI_RE.sub("", s))


def str_display_width(s: str) -> int:
    """文字列の端末表示幅を返します（全角・絵文字は 2 列）。"""
    total = 0
    for ch in s:
        eaw = unicodedata.east_asian_width(ch)
        total += 2 if eaw in ("W", "F") else 1
    return total


def enable_windows_ansi() -> None:
    """古い PowerShell でも ANSI カラーと UTF-8 出力が出やすくなるようにします。"""
    if os.name != "nt":
        return
    # 日本語などが文字化けしないよう stdout を UTF-8 に強制します
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)         # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
    except Exception:
        pass


# ---------------------------------------------------------------
# コマンドライン引数
# ---------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="ASCII アニメーションバナー: なんでもCopilot 2nd Anniversary feat. CWBJ",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="ANSI カラーを使わず、モノクロで表示します。",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="アニメーション速度。2.0 で速く、0.5 でゆっくり。既定値: 1.0",
    )
    parser.add_argument(
        "--no-animation",
        action="store_true",
        help="アニメーションをスキップして、最後のバナーだけ表示します。",
    )
    parser.add_argument(
        "--hold",
        type=float,
        default=2.5,
        help="最後のバナーを表示したまま待つ秒数。既定値: 2.5",
    )
    return parser.parse_args()


# ---------------------------------------------------------------
# フレームファイルの読み込み
# ---------------------------------------------------------------
def load_frames() -> list[list[str]]:
    """frames/ フォルダ内の frame_*.txt をソート順に読み込みます。
    各フレームは行のリストとして返します。"""

    frame_paths = sorted(FRAMES_DIR.glob("frame_*.txt"))
    if not frame_paths:
        raise FileNotFoundError(
            f"フレームファイルが見つかりません: {FRAMES_DIR / 'frame_*.txt'}\n"
            "先に _gen_frames.py を実行して frames/ を生成してください。"
        )

    frames: list[list[str]] = []
    for path in frame_paths:
        lines = path.read_text(encoding="utf-8").splitlines()
        # 末尾の空行だけ除去（先頭の空白行は残して高さをそろえます）
        while lines and not lines[-1].strip():
            lines.pop()
        frames.append(lines)

    return frames


# ---------------------------------------------------------------
# カラー適用
# ---------------------------------------------------------------
def colorize_lines(lines: list[str], no_color: bool, shift: int = 0) -> list[str]:
    """各行に ANSI カラーを適用します。
    shift を変えると色がずれ、アニメーション中にシマー（ちらめき）効果が出ます。"""
    if no_color:
        return lines

    n = len(CHAR_COLORS)
    result: list[str] = []
    for i, line in enumerate(lines):
        color = CHAR_COLORS[(i + shift) % n]
        result.append(f"{color}{line}{RESET}")
    return result


# ---------------------------------------------------------------
# 画面描画
# ---------------------------------------------------------------
def clear_screen() -> None:
    """WSL / PowerShell の両方で動く ANSI シーケンスで画面をクリアします。"""
    print("\033[2J\033[H", end="", flush=True)


def print_frame_at(
    lines: list[str],           # plain text（ANSI なし）
    x_offset: int,              # 左端からの文字数オフセット
    y_offset: int,              # 上端からの行数オフセット
    terminal_width: int,
    terminal_height: int,
    show_banner: bool,
    no_color: bool,
    color_shift: int = 0,       # colorize_lines に渡す色ずらし量
) -> None:
    """1 フレーム分の画面を組み立てて出力します。"""
    clear_screen()

    output: list[str] = []

    # 上マージン（ターミナルが小さくてもはみ出さないよう制限します）
    safe_y = max(0, min(y_offset, terminal_height - len(lines) - 5))
    output.extend([""] * safe_y)

    # キャラクター部分を描画
    left_pad = " " * max(0, x_offset)
    crop_left = max(0, -x_offset)          # 左にはみ出た分を切ります
    available = terminal_width - max(0, x_offset)   # 右端まで使える幅

    colored_lines = colorize_lines(lines, no_color, shift=color_shift)

    for colored_line in colored_lines:
        # no_color=True の場合は plain 文字列なので直接スライスできます
        # no_color=False の場合は ANSI コードを保持しながらスライスします
        if no_color:
            visible = colored_line[crop_left: crop_left + max(0, available)]
        else:
            visible = _crop_colored(colored_line, crop_left, available)
        output.append(left_pad + visible)

    # バナーテキスト
    if show_banner:
        rule_width = min(terminal_width, max(56, len(BANNER_TEXT) + 6))
        rule = RULE_CHAR * rule_width
        rule_pad = " " * max(0, (terminal_width - rule_width) // 2)
        text_pad = " " * max(0, (terminal_width - len(BANNER_TEXT)) // 2)

        cr = COLOR_RULE if not no_color else ""
        ct = COLOR_TEXT if not no_color else ""
        rs = RESET if not no_color else ""

        output.append("")
        output.append(f"{rule_pad}{cr}{rule}{rs}")
        output.append(f"{text_pad}{ct}{BANNER_TEXT}{rs}")
        output.append(f"{rule_pad}{cr}{rule}{rs}")

    print("\n".join(output), end="", flush=True)


def _crop_colored(colored_line: str, crop_left: int, available: int) -> str:
    """ANSI コードが付いた行を plain_line と同じ位置で切ります。
    方法: ANSI プレフィックス（\033[...m）を保持しつつ、可視文字だけを数えて切ります。"""
    # ANSI の色コードを取り出す（行頭にある前提）
    prefix = ""
    rest = colored_line
    if rest.startswith("\033["):
        end = rest.find("m")
        if end != -1:
            prefix = rest[: end + 1]
            rest = rest[end + 1:]
    # rest の末尾には RESET が付いている。取り除いてあとで再付与。
    suffix = ""
    if rest.endswith(RESET):
        rest = rest[: -len(RESET)]
        suffix = RESET

    # 可視文字としてクロップ
    visible = rest[crop_left: crop_left + max(0, available)]
    return f"{prefix}{visible}{suffix}" if visible else ""


# ---------------------------------------------------------------
# バンフレーム（幅90 ANSIカラーアート）
# ---------------------------------------------------------------
def print_bang_frame(
    bang_lines: list[str],
    no_color: bool,
    hold: float,
) -> None:
    """幅90の ANSIカラーアートを画面中央に「バン」と表示し、バナーを出します。"""
    ts = shutil.get_terminal_size(fallback=(100, 30))
    tw, th = ts.columns, ts.lines

    clear_screen()
    output: list[str] = []

    art_visual_width = max((visual_len(ln) for ln in bang_lines), default=90)
    art_height = len(bang_lines)
    x_offset = max(0, (tw - art_visual_width) // 2)
    y_offset = max(1, (th - art_height - 6) // 2)

    output.extend([""] * y_offset)

    left_pad = " " * x_offset
    for line in bang_lines:
        if no_color:
            plain = _ANSI_RE.sub("", line)
            output.append(left_pad + plain)
        else:
            output.append(left_pad + line)

    # ＝ は全角2列。rule_chars 個で rule_chars*2 列を占有する
    banner_vis = str_display_width(BANNER_TEXT)
    rule_chars = min(tw // 2, max(banner_vis // 2 + 4, 28))
    rule = RULE_CHAR * rule_chars
    rule_vis = rule_chars * 2
    rule_pad = " " * max(0, (tw - rule_vis) // 2)
    text_pad = " " * max(0, (tw - banner_vis) // 2)

    cr = COLOR_RULE if not no_color else ""
    ct = COLOR_TEXT if not no_color else ""
    rs = RESET if not no_color else ""

    output.append("")
    output.append(f"{rule_pad}{cr}{rule}{rs}")
    output.append(f"{text_pad}{ct}{BANNER_TEXT}{rs}")
    output.append(f"{rule_pad}{cr}{rule}{rs}")

    print("\n".join(output), end="", flush=True)
    time.sleep(max(0.0, hold))
    print()


# ---------------------------------------------------------------
# アニメーション本体
# ---------------------------------------------------------------
def animate(
    frames: list[list[str]],
    no_color: bool,
    speed: float,
    hold: float,
) -> None:
    """キャラクターが左から転がって中央で止まり、バンフレームを表示します。"""
    if speed <= 0:
        raise ValueError("--speed は 0 より大きい値にしてください。")

    # ローリング用フレーム（最後のバンフレームを除く）
    roll_frames = frames[:-1] if len(frames) > 1 else frames
    bang_frame  = frames[-1]

    ts = shutil.get_terminal_size(fallback=(100, 30))
    tw, th = ts.columns, ts.lines

    # ローリングフレームのサイズ（プレーン ASCII なので len()）
    art_width  = max(len(line) for frame in roll_frames for line in frame) if roll_frames else 20
    art_height = max(len(frame) for frame in roll_frames) if roll_frames else 6

    start_x = -art_width
    stop_x  = max(4, (tw - art_width) // 2 - 2)

    distance    = stop_x - start_x
    total_steps = max(len(roll_frames) * 4, distance)

    base_y = max(1, (th - art_height - 6) // 2)
    frame_delay = max(0.01, 0.055 / speed)

    for step in range(total_steps + 1):
        progress = step / total_steps
        x = int(start_x + distance * progress)

        bob = [0, -1, 0, 1][step % 4]
        y   = base_y + bob

        frame_idx = step % len(roll_frames)
        frame     = roll_frames[frame_idx]
        shift     = step % len(CHAR_COLORS)

        print_frame_at(frame, x, y, tw, th,
                       show_banner=False, no_color=no_color, color_shift=shift)
        time.sleep(frame_delay)

    # バン！ 幅90 ANSIカラーアートを中央に表示
    print_bang_frame(bang_frame, no_color=no_color, hold=hold)


# ---------------------------------------------------------------
# 静止表示（--no-animation）
# ---------------------------------------------------------------
def show_static(frames: list[list[str]], no_color: bool, hold: float = 2.5) -> None:
    """アニメーションをスキップして幅90バンフレームとバナーだけ表示します。"""
    print_bang_frame(frames[-1], no_color=no_color, hold=hold)
    print()


# ---------------------------------------------------------------
# エントリーポイント
# ---------------------------------------------------------------
def main() -> int:
    args = parse_args()
    enable_windows_ansi()

    try:
        frames = load_frames()

        if args.no_animation:
            show_static(frames, args.no_color)
        else:
            animate(frames, args.no_color, args.speed, args.hold)

    except KeyboardInterrupt:
        print(f"\n{RESET}Stopped.")
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
