# -*- coding: utf-8 -*-
"""
Make it hap.py  ---  PYTHON PARK
================================
ドット絵の「夜のPython遊園地」をそのまま遊べるゲームにしたもの。
外部の画像/音声ファイルは一切不要。すべてコードで描画・生成します。

  遊び方:  pip install pyxel
           python hap.py

  操作:    矢印キー = 移動 / 選択
           Z or SPACE or ENTER = 決定・アクション
           ESC = パークへ戻る
           L   = 言語切替 (ENGLISH / 한국어 / 日本語)
           Q   = 終了

  多言語表示について:
    英語は Pyxel 内蔵フォント、韓国語と日本語は BDF ビットマップフォントで描画する。
      韓国語 … assets/Galmuri9.bdf (Galmuri, SIL OFL 1.1)
                 https://github.com/quiple/galmuri
      日本語 … Pyxel に同梱の umplus_j10r.bdf を自動で探して使う
    フォントが見つからない言語はメニューに出ないだけで、ゲームはそのまま動く。
"""

import math
import os
import random

import pyxel

# ---------------------------------------------------------------- 基本設定
W, H = 256, 144          # 16:9 のレトロ解像度
FPS = 30
GROUND_Y = 118           # 地面のライン

# パレット（元絵のネオン夜景に合わせた16色）
PAL = [
    0x0B0417, 0x1D0F38, 0x341A5C, 0x4F2A8A,
    0x7B3FB5, 0xB45AC8, 0xFF6EC7, 0xFFE9C4,
    0xFF3B6B, 0xFF9E3D, 0xFFD93D, 0x4FD18B,
    0x4B8BF5, 0x24407F, 0x9D7BFF, 0xFFFFFF,
]
(C_BG, C_DK, C_PUR, C_PUR2, C_VIO, C_PINK2, C_PINK, C_CREAM,
 C_RED, C_ORG, C_YEL, C_GRN, C_BLU, C_NAVY, C_LAV, C_WHT) = range(16)

# シーン
TITLE, COASTER, WHEEL, MAZE, QUIZ, RESULT = range(6)

RIDES = [COASTER, WHEEL, MAZE, QUIZ]

# ------------------------------------------------------------ 多言語テーブル
# EN は内蔵フォント、KO/JA は BDF ビットマップフォントで描画する
LANG_ORDER = ("KO", "EN", "JA")
LANG_LABEL = {"EN": "ENGLISH", "KO": "\ud55c\uad6d\uc5b4", "JA": "\u65e5\u672c\u8a9e"}
# BDFフォントは指定座標からずれて描画されるため、基準文字で実測して補正する
REF_CHAR = {"EN": "M", "KO": "\ubc08", "JA": "\u56fd"}
LINE_H = {"EN": 8, "KO": 11, "JA": 12}
BAKE_M = 8            # ドット化するときの余白

STRINGS = {
    "EN": {
        "tagline": "LET'S MAKE IT MORE FUN WITH PYTHON",
        "tickets": "TICKETS %d", "quit": "Q:QUIT", "lang": "L:LANG",
        "press_ride": "PRESS Z TO RIDE",
        "score": "SCORE %d", "score_big": "SCORE %d",
        "best": "BEST %d", "plus": "TICKETS +%d",
        "back": "PRESS Z TO GO BACK TO PARK",
        "round": "ROUND %d/%d", "time": "TIME %d", "bugs": "BUGS %d",
        "jump": "Z / UP : JUMP",
        "wheel_hint": "PRESS Z WHEN THE PYTHON CAR IS ON TOP",
        "ready": "GET READY",
        "perfect": "PERFECT!", "good": "GOOD", "miss": "MISS", "late": "TOO LATE",
        "correct": "CORRECT!", "wrong": "WRONG...",
        "derail": "DERAILED...", "safe": "SAFE RETURN!",
        "thanks": "THANK YOU FOR RIDING", "allbugs": "ALL BUGS FIXED!",
        "rterr": "RUNTIME ERROR...", "timeup": "TIME UP",
        "greattalk": "GREAT TALK!",
        "rides": ("PYTHON COASTER", "CODE FERRIS WHEEL",
                  "BUG HUNT MAZE", "TALK SHOW"),
        "quiz": ("Which keyword defines a function?",
                 'What does len("pyxel") return?',
                 "Which literal is a list?",
                 "print(7 // 2) shows...",
                 "Which starts a comment?",
                 "This park is built with...",
                 "Which makes an infinite loop?",
                 "PyCon JP 2026 takes place in which city?",
                 "Who created Pyxel, this game's engine?",
                 "The invited talk pairs PyLadies from which two cities?"),
    },
    "KO": {
        "tagline": "\ud30c\uc774\uc36c\uc73c\ub85c \ub354 \uc990\uac81\uac8c \ub9cc\ub4e4\uc790",
        "tickets": "\ud2f0\ucf13 %d", "quit": "Q:\uc885\ub8cc", "lang": "L:\uc5b8\uc5b4",
        "press_ride": "Z\ub97c \ub204\ub974\uba74 \ud0d1\uc2b9",
        "score": "\uc810\uc218 %d", "score_big": "\uc810\uc218 %d",
        "best": "\ucd5c\uace0 %d", "plus": "\ud2f0\ucf13 +%d",
        "back": "Z\ub97c \ub204\ub974\uba74 \uacf5\uc6d0\uc73c\ub85c",
        "round": "\ub77c\uc6b4\ub4dc %d/%d", "time": "\uc2dc\uac04 %d", "bugs": "\ubc84\uadf8 %d",
        "jump": "Z / \uc704 : \uc810\ud504",
        "wheel_hint": "\ud30c\uc774\uc36c \uce78\uc774 \ub9e8 \uc704\uc5d0 \uc624\uba74 Z!",
        "ready": "\uc900\ube44!",
        "perfect": "\uc644\ubcbd!", "good": "\uc88b\uc544!", "miss": "\uc2e4\ud328",
        "late": "\ub108\ubb34 \ub2a6\uc5c8\ub2e4",
        "correct": "\uc815\ub2f5!", "wrong": "\uc624\ub2f5...",
        "derail": "\ud0c8\uc120\ud588\ub2e4...", "safe": "\ubb34\uc0ac \uadc0\ud658!",
        "thanks": "\uc774\uc6a9\ud574 \uc8fc\uc154\uc11c \uac10\uc0ac\ud569\ub2c8\ub2e4",
        "allbugs": "\ubc84\uadf8\ub97c \ubaa8\ub450 \uc7a1\uc558\ub2e4!",
        "rterr": "\ub7f0\ud0c0\uc784 \uc5d0\ub7ec...", "timeup": "\uc2dc\uac04 \uc885\ub8cc",
        "greattalk": "\uba4b\uc9c4 \ud1a0\ud06c\uc600\uc5b4!",
        "rides": ("\ud30c\uc774\uc36c \ucf54\uc2a4\ud130", "\ucf54\ub4dc \ub300\uad00\ub78c\ucc28",
                  "\ubc84\uadf8 \uc0ac\ub0e5 \ubbf8\ub85c", "\ud1a0\ud06c\uc1fc"),
        "quiz": ("\ud568\uc218\ub97c \uc815\uc758\ud558\ub294 \ud0a4\uc6cc\ub4dc\ub294?",
                 'len("pyxel")\uc758 \uacb0\uacfc\ub294?',
                 "\ub9ac\uc2a4\ud2b8 \ub9ac\ud130\ub7f4\uc740?",
                 "print(7 // 2)\uc758 \ucd9c\ub825\uc740?",
                 "\uc8fc\uc11d\uc744 \uc2dc\uc791\ud558\ub294 \uae30\ud638\ub294?",
                 "\uc774 \uacf5\uc6d0\uc744 \ub9cc\ub4e0 \ub77c\uc774\ube0c\ub7ec\ub9ac\ub294?",
                 "\ubb34\ud55c \ub8e8\ud504\ub97c \ub9cc\ub4dc\ub294 \uac83\uc740?",
                 "PyCon JP 2026\uc740 \uc5b4\ub290 \ub3c4\uc2dc\uc5d0\uc11c \uc5f4\ub9b4\uae4c\uc694?",
                 "\uc774 \uac8c\uc784\uc758 \uc5d4\uc9c4 Pyxel\uc744 \ub9cc\ub4e0 \uc0ac\ub78c\uc740?",
                 "\ucd08\uccad\uac15\uc5f0\uc740 \uc5b4\ub290 \ub450 \ub3c4\uc2dc\uc758 PyLadies\uac00 \ud568\uaed8\ud560\uae4c\uc694?"),
    },
    "JA": {
        "tagline": "\u30d1\u30a4\u30bd\u30f3\u3067\u3082\u3063\u3068\u697d\u3057\u304f\u4f5c\u308d\u3046",
        "tickets": "\u30c1\u30b1\u30c3\u30c8 %d", "quit": "Q:\u7d42\u4e86", "lang": "L:\u8a00\u8a9e",
        "press_ride": "Z\u3067\u4e57\u8eca",
        "score": "\u30b9\u30b3\u30a2 %d", "score_big": "\u30b9\u30b3\u30a2 %d",
        "best": "\u30d9\u30b9\u30c8 %d", "plus": "\u30c1\u30b1\u30c3\u30c8 +%d",
        "back": "Z\u3067\u30d1\u30fc\u30af\u306b\u623b\u308b",
        "round": "\u30e9\u30a6\u30f3\u30c9 %d/%d", "time": "\u6b8b\u308a %d", "bugs": "\u30d0\u30b0 %d",
        "jump": "Z / \u4e0a : \u30b8\u30e3\u30f3\u30d7",
        "wheel_hint": "\u30d1\u30a4\u30bd\u30f3\u306e\u30b4\u30f3\u30c9\u30e9\u304c\u9802\u70b9\u3067Z\uff01",
        "ready": "\u3088\u3046\u3044\uff01",
        "perfect": "\u30d1\u30fc\u30d5\u30a7\u30af\u30c8\uff01", "good": "\u30b0\u30c3\u30c9",
        "miss": "\u30df\u30b9", "late": "\u9045\u3059\u304e\u305f",
        "correct": "\u6b63\u89e3\uff01", "wrong": "\u4e0d\u6b63\u89e3...",
        "derail": "\u8131\u7dda\u3057\u305f...", "safe": "\u7121\u4e8b\u5e30\u9084\uff01",
        "thanks": "\u3054\u4e57\u8eca\u3042\u308a\u304c\u3068\u3046",
        "allbugs": "\u30d0\u30b0\u3092\u5168\u90e8\u9000\u6cbb\uff01",
        "rterr": "\u30e9\u30f3\u30bf\u30a4\u30e0\u30a8\u30e9\u30fc...", "timeup": "\u30bf\u30a4\u30e0\u30a2\u30c3\u30d7",
        "greattalk": "\u540d\u30c8\u30fc\u30af\u3060\u3063\u305f\uff01",
        "rides": ("\u30d1\u30a4\u30bd\u30f3\u30b3\u30fc\u30b9\u30bf\u30fc", "\u30b3\u30fc\u30c9\u89b3\u89a7\u8eca",
                  "\u30d0\u30b0\u30cf\u30f3\u30c8\u8ff7\u8def", "\u30c8\u30fc\u30af\u30b7\u30e7\u30fc"),
        "quiz": ("\u95a2\u6570\u3092\u5b9a\u7fa9\u3059\u308b\u30ad\u30fc\u30ef\u30fc\u30c9\u306f?",
                 'len("pyxel") \u306e\u7d50\u679c\u306f?',
                 "\u30ea\u30b9\u30c8\u306e\u30ea\u30c6\u30e9\u30eb\u306f?",
                 "print(7 // 2) \u306e\u51fa\u529b\u306f?",
                 "\u30b3\u30e1\u30f3\u30c8\u306e\u958b\u59cb\u8a18\u53f7\u306f?",
                 "\u3053\u306e\u516c\u5712\u3092\u4f5c\u3063\u305f\u306e\u306f?",
                 "\u7121\u9650\u30eb\u30fc\u30d7\u306b\u306a\u308b\u306e\u306f?",
                 "PyCon JP 2026\u304c\u958b\u50ac\u3055\u308c\u308b\u306e\u306f\u3069\u306e\u90fd\u5e02?",
                 "\u3053\u306e\u30b2\u30fc\u30e0\u306e\u30a8\u30f3\u30b8\u30f3Pyxel\u3092\u4f5c\u3063\u305f\u306e\u306f?",
                 "\u62db\u5f85\u8b1b\u6f14\u306f\u3069\u306e2\u90fd\u5e02\u306ePyLadies\u304c\u767b\u58c7\u3059\u308b?"),
    },
}

# ------------------------------------------------------ PyCon JP 2026 見どころ
# 公式サイト (https://2026.pycon.jp/) 記載の情報にもとづく（2026-08-15 時点で確認）。
# タイトル画面の帯と、コースターのバッジ演出の両方で使い回す。
PYCON_HIGHLIGHTS = {
    "EN": (
        "PyCon JP 2026: Aug 21-22, Hiroshima",
        "Keynote: Carol Willing & Takashi Kitao",
        "Built with Pyxel by Takashi Kitao",
        "Invited Talk: PyLadies Seoul x Tokyo",
        "Speakers: Soojin Yoon (Luna) & Maaya Ishida",
        "Sprint: Aug 23 @ Hiroshima University",
    ),
    "KO": (
        "PyCon JP 2026: 8/21~22 히로시마",
        "기조연설: Carol Willing & 기타오 다카시",
        "기타오 다카시가 만든 Pyxel로 제작",
        "초청강연: PyLadies Seoul x Tokyo",
        "발표자: Soojin Yoon(Luna) & Maaya Ishida",
        "스프린트: 8/23 히로시마대학",
    ),
    "JA": (
        "PyCon JP 2026: 8/21〜22 広島",
        "基調講演: Carol Willing & 北尾崇",
        "北尾崇さん作のPyxelで動作中",
        "招待講演: PyLadies Seoul × Tokyo",
        "登壇者: Soojin Yoon(Luna)さん・石田真彩さん",
        "スプリント: 8/23 広島大学",
    ),
}

# 拡大表示に使う文字（言語ごとに一度だけドット化する）
BIG_KEYS = ("perfect", "good", "miss", "late", "correct", "wrong", "score_big",
            "derail", "safe", "thanks", "allbugs", "rterr", "timeup",
            "greattalk", "ready")

# 効果音ID
SE_COIN, SE_JUMP, SE_HIT, SE_SEL, SE_GREAT, SE_END = 0, 1, 2, 3, 4, 5


def press_a():
    """決定ボタン"""
    return (pyxel.btnp(pyxel.KEY_Z) or pyxel.btnp(pyxel.KEY_SPACE)
            or pyxel.btnp(pyxel.KEY_RETURN))


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


# ---------------------------------------------------------------- 大きい文字
# Pyxel標準フォントを1度だけ画面から読み取って、拡大描画用のビットマップを作る
_glyphs = {}          # (lang, ch) -> (ドット座標のリスト, 送り幅)


R = BAKE_M * 3        # 読み取り範囲


def measure_font(font, ref):
    """基準文字を実際に描いて、指定座標からのズレ(dx, dy)を測る"""
    pyxel.rect(0, 0, R, R, 0)
    pyxel.text(BAKE_M, BAKE_M, ref, 15, font)
    xs, ys = [], []
    for y in range(R):
        for x in range(R):
            if pyxel.pget(x, y) == 15:
                xs.append(x)
                ys.append(y)
    pyxel.rect(0, 0, R, R, 0)
    if not xs:
        return 0, 0
    return BAKE_M - min(xs), BAKE_M - min(ys)


def bake_chars(lang, font, chars, dx=0, dy=0):
    """フォントを一度だけ画面に描いて読み取り、拡大描画用のドットに変換する"""
    for ch in chars:
        if (lang, ch) in _glyphs:
            continue
        pyxel.rect(0, 0, R, R, 0)
        pyxel.text(BAKE_M + dx, BAKE_M + dy, ch, 15, font)
        bits = []
        for y in range(R):
            for x in range(R):
                if pyxel.pget(x, y) == 15:
                    bits.append((x - BAKE_M, y - BAKE_M))
        adv = font.text_width(ch) if font else 4
        _glyphs[(lang, ch)] = (bits, adv)
    pyxel.rect(0, 0, R, R, 0)


OUTLINE_OFS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # 縁取り用の上下左右オフセット


def big_text(x, y, s, col, sc=2, lang="EN", outline=None):
    """ドットを正方形で拡大描画（ロゴ・演出用）
    outline を指定すると、賑やかな背景の上でも読めるよう縁取りを先に描く"""
    if outline is not None:
        cx = x
        for ch in s:
            bits, adv = _glyphs.get((lang, ch), ((), 4))
            for bx, by in bits:
                px, py = cx + bx * sc, y + by * sc
                for ox, oy in OUTLINE_OFS:
                    pyxel.rect(px + ox, py + oy, sc, sc, outline)
            cx += adv * sc
    cx = x
    for ch in s:
        bits, adv = _glyphs.get((lang, ch), ((), 4))
        for bx, by in bits:
            pyxel.rect(cx + bx * sc, y + by * sc, sc, sc, col)
        cx += adv * sc
    return cx


def big_width(s, sc=2, lang="EN"):
    return sum(_glyphs.get((lang, ch), ((), 4))[1] for ch in s) * sc


def draw_py_logo(x, y):
    """16x16 のPythonマーク（2匹のヘビ）"""
    for rx, ry, rw, rh in ((3, 1, 8, 5), (1, 5, 6, 5), (1, 8, 9, 3)):
        pyxel.rect(x + rx, y + ry, rw, rh, C_BLU)
    for rx, ry, rw, rh in ((5, 10, 8, 5), (9, 6, 6, 5), (6, 5, 9, 3)):
        pyxel.rect(x + rx, y + ry, rw, rh, C_YEL)
    pyxel.pset(x + 5, y + 3, C_WHT)
    pyxel.pset(x + 10, y + 12, C_WHT)


# ---------------------------------------------------------------- 花火演出
# PyCon JP 2026 キーノートトレーラー（Takashi Kitao氏 作）の打ち上げ花火を参考に、
# 筋の数を増やし・重力で尾が垂れ下がり・色が中心から外へ変化するようにした。
FW_LIFE = 34            # 1発の寿命（フレーム数）
FW_ARMS = 18            # 1発あたりの筋の数
FW_GRAVITY = 0.05
FW_TRAIL_COLS = (C_YEL, C_ORG, C_PINK, C_PINK2, C_RED)


def make_firework(x, y, rng=None):
    """花火1発ぶんの軌道（角度・速度・色）を発生時に1回だけ作る"""
    rng = rng or random
    arms = [
        (i * (2 * math.pi / FW_ARMS) + rng.uniform(-0.12, 0.12),
         rng.uniform(1.5, 2.6),
         FW_TRAIL_COLS[i % len(FW_TRAIL_COLS)])
        for i in range(FW_ARMS)
    ]
    return {"x": x, "y": y, "t": 0, "arms": arms}


def _fw_arm_pos(x0, y0, ang, spd, t):
    r = spd * t * (1 - t / (FW_LIFE * 1.6))          # 徐々に失速
    return (x0 + math.cos(ang) * r,
            y0 + math.sin(ang) * r + FW_GRAVITY * t * t)  # 重力で尾が垂れる


def draw_firework(fw):
    """打ち上げ花火：着火フラッシュ＋尾を引く筋、外側ほど暗い色に変化する"""
    x0, y0, t = fw["x"], fw["y"], fw["t"]
    if t >= FW_LIFE:
        return
    if t <= 3:                                        # 着火フラッシュ
        pyxel.circ(x0, y0, max(0, 3 - t), C_CREAM if t % 2 == 0 else C_YEL)
    for ang, spd, col in fw["arms"]:
        px, py = _fw_arm_pos(x0, y0, ang, spd, t)
        qx, qy = _fw_arm_pos(x0, y0, ang, spd, max(0, t - 2))
        pyxel.line(qx, qy, px, py, col)
        if t < FW_LIFE * 0.35:                        # 先端だけ明るく光らせる
            pyxel.pset(px, py, C_CREAM)


# ---------------------------------------------------------------- 迷路生成
def gen_maze(cols, rows, rng):
    g = [[1] * cols for _ in range(rows)]
    g[1][1] = 0
    stack = [(1, 1)]
    while stack:
        x, y = stack[-1]
        nb = []
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            nx, ny = x + dx, y + dy
            if 1 <= nx < cols - 1 and 1 <= ny < rows - 1 and g[ny][nx] == 1:
                nb.append((nx, ny, dx, dy))
        if nb:
            nx, ny, dx, dy = rng.choice(nb)
            g[y + dy // 2][x + dx // 2] = 0
            g[ny][nx] = 0
            stack.append((nx, ny))
        else:
            stack.pop()
    # 行き止まりだらけだと窮屈なので、少しだけループを作る
    for _ in range(cols * rows // 12):
        x = rng.randrange(2, cols - 2)
        y = rng.randrange(2, rows - 2)
        if g[y][x] == 1 and ((g[y][x - 1] == 0 and g[y][x + 1] == 0)
                             or (g[y - 1][x] == 0 and g[y + 1][x] == 0)):
            g[y][x] = 0
    return g


class Walker:
    """マス目移動するキャラ（プレイヤー/敵 共通）"""

    def __init__(self, cx, cy, speed):
        self.cx, self.cy = cx, cy
        self.dx, self.dy = 0, 0
        self.prog = 0.0
        self.speed = speed

    def pos(self, cell):
        return (self.cx * cell + self.dx * self.prog,
                self.cy * cell + self.dy * self.prog)

    def advance(self, cell):
        self.prog += self.speed
        if self.prog >= cell:
            self.cx += self.dx
            self.cy += self.dy
            self.prog = 0.0
            return True
        return False


# ---------------------------------------------------------------- クイズ
# 選択肢と正解番号は全言語共通（設問文だけ STRINGS["quiz"] から引く）
QUESTIONS = [
    (0, ("def", "func", "define"), 0),
    (1, ("4", "5", "6"), 1),
    (2, ("(1,2,3)", "{1:2}", "[1,2,3]"), 2),
    (3, ("3.5", "3", "4"), 1),
    (4, ("//", "--", "#"), 2),
    (5, ("pyxel", "pygame", "turtle"), 0),
    (6, ("while 1:", "loop:", "repeat:"), 0),
    (7, ("Osaka", "Hiroshima", "Sapporo"), 1),
    (8, ("Guido van Rossum", "Takashi Kitao", "Carol Willing"), 1),
    (9, ("Seoul & Tokyo", "Osaka & Busan", "Kyoto & Busan"), 0),
]


# ================================================================ 本体
class App:
    def __init__(self):
        try:
            pyxel.init(W, H, title="Make it hap.py - PYTHON PARK",
                       fps=FPS, quit_key=pyxel.KEY_Q, display_scale=4)
        except TypeError:                      # 古いPyxel向けフォールバック
            pyxel.init(W, H, caption="Make it hap.py - PYTHON PARK",
                       fps=FPS, scale=4)

        try:
            for i, c in enumerate(PAL):
                pyxel.colors[i] = c
        except Exception:
            pass

        self.setup_audio()
        self.setup_scenery()
        self.setup_fonts()

        self.baked = set()
        self.tickets = 0
        self.best = {COASTER: 0, WHEEL: 0, MAZE: 0, QUIZ: 0}
        self.cursor = 0
        self.scene = TITLE
        self.last_game = COASTER
        self.last_score = 0
        self.result_msg = "safe"
        self.shake = 0

        pyxel.run(self.update, self.draw)

    # ------------------------------------------------------------ 音
    def setup_audio(self):
        try:
            pyxel.sounds[SE_COIN].set("e3g3c4", "p", "5", "n", 7)
            pyxel.sounds[SE_JUMP].set("c3g3", "s", "4", "n", 6)
            pyxel.sounds[SE_HIT].set("c2f1c1", "n", "6", "f", 9)
            pyxel.sounds[SE_SEL].set("c4", "p", "4", "n", 6)
            pyxel.sounds[SE_GREAT].set("c4e4g4c4", "s", "5", "n", 6)
            pyxel.sounds[SE_END].set("c3e3g3c4e4", "t", "5", "n", 10)
            # BGM（メロディ + ベース）
            pyxel.sounds[8].set(
                "c3e3g3e3 a2c3e3c3 f2a2c3a2 g2b2d3b2", "t", "3", "n", 22)
            pyxel.sounds[9].set(
                "c1c1g1g1 a1a1e1e1 f1f1c1c1 g1g1g1g1", "s", "2", "n", 22)
            pyxel.musics[0].set([8], [9], [], [])
            self.has_bgm = True
        except Exception:
            self.has_bgm = False

    def bgm(self, on):
        if not self.has_bgm:
            return
        try:
            if on:
                pyxel.playm(0, loop=True)
            else:
                pyxel.stop()
        except Exception:
            pass

    def se(self, n):
        try:
            pyxel.play(3, n)
        except Exception:
            pass

    # ------------------------------------------------------------ フォント
    def setup_fonts(self):
        """BDFビットマップフォントがあれば韓国語/日本語も表示できるようにする"""
        here = os.path.dirname(os.path.abspath(__file__))
        self.fonts = {"EN": None}

        for name in ("Galmuri9.bdf", "Galmuri7.bdf", "Galmuri11.bdf"):
            for path in (os.path.join(here, "assets", name),
                         os.path.join(here, name)):
                if os.path.exists(path):
                    try:
                        self.fonts["KO"] = pyxel.Font(path)
                    except Exception:
                        pass
                    break
            if "KO" in self.fonts:
                break

        # 日本語フォントはPyxel本体に同梱されているものを使う
        cand = [os.path.join(here, "assets", "umplus_j10r.bdf"),
                os.path.join(here, "umplus_j10r.bdf"),
                os.path.join(os.path.dirname(pyxel.__file__),
                             "examples", "assets", "umplus_j10r.bdf")]
        for path in cand:
            if os.path.exists(path):
                try:
                    self.fonts["JA"] = pyxel.Font(path)
                except Exception:
                    pass
                break

        self.langs = [l for l in LANG_ORDER if l in self.fonts]
        # 韓国語表示をデフォルトにする（フォントが無い環境では利用可能な言語にフォールバック）
        self.lang = "KO" if "KO" in self.langs else (self.langs[0] if self.langs else "EN")
        self.fdx = {l: 0 for l in self.langs}
        self.fdy = {l: 0 for l in self.langs}

    # ---- テキスト描画ヘルパ（現在の言語のフォントで描く） ----
    @property
    def lh(self):
        """1行の高さ"""
        return LINE_H[self.lang]

    @property
    def hh(self):
        """画面上部のヘッダ帯の高さ"""
        return LINE_H[self.lang] + 3

    def S(self, key):
        return STRINGS[self.lang].get(key, STRINGS["EN"][key])

    def tw(self, s):
        f = self.fonts[self.lang]
        return f.text_width(s) if f else 4 * len(s)

    def tx(self, x, y, s, col):
        pyxel.text(x + self.fdx[self.lang], y + self.fdy[self.lang], s, col,
                   self.fonts[self.lang])

    def txc(self, cx, y, s, col):
        self.tx(cx - self.tw(s) // 2, y, s, col)

    def txr(self, rx, y, s, col):
        self.tx(rx - self.tw(s), y, s, col)

    def big(self, cx, y, s, col, sc=2, outline=C_BG):
        big_text(cx - big_width(s, sc, self.lang) // 2, y, s, col, sc, self.lang, outline)

    def ride_name(self, scene):
        return self.S("rides")[RIDES.index(scene)]

    def bake_lang(self, lang):
        font = self.fonts[lang]
        dx, dy = measure_font(font, REF_CHAR[lang])
        self.fdx[lang], self.fdy[lang] = dx, dy
        chars = set("0123456789 +-/:.%")
        d = STRINGS[lang]
        for k in BIG_KEYS:
            chars |= set(d[k])
        bake_chars(lang, font, sorted(chars), dx, dy)
        self.baked.add(lang)

    # ------------------------------------------------------------ 背景データ
    def setup_scenery(self):
        rng = random.Random(20260814)
        self.stars = [(rng.randrange(W), rng.randrange(0, 86),
                       rng.randrange(60)) for _ in range(110)]
        self.city = []
        x = -4
        while x < W + 8:
            bw = rng.randrange(9, 22)
            bh = rng.randrange(12, 44)
            wins = []
            for wy in range(4, bh - 2, 4):
                for wx in range(2, bw - 2, 3):
                    if rng.random() < 0.45:
                        wins.append((wx, wy, rng.randrange(90)))
            self.city.append((x, bw, bh, wins))
            x += bw + rng.randrange(1, 4)
        self.city_w = x + 4
        self.bushes = [(rng.randrange(-4, W), rng.randrange(4, 9))
                       for _ in range(26)]

    # ============================================================ UPDATE
    def update(self):
        if self.shake > 0:
            self.shake -= 1

        if self.scene == TITLE:
            self.update_title()
        elif self.scene == COASTER:
            self.update_coaster()
        elif self.scene == WHEEL:
            self.update_wheel()
        elif self.scene == MAZE:
            self.update_maze()
        elif self.scene == QUIZ:
            self.update_quiz()
        elif self.scene == RESULT:
            if press_a() or pyxel.btnp(pyxel.KEY_ESCAPE):
                self.scene = TITLE
                self.bgm(True)

    def finish(self, score, key):
        """ミニゲーム終了 → リザルトへ"""
        self.last_score = score
        self.result_msg = key
        self.tickets += max(0, score) // 10
        if score > self.best[self.last_game]:
            self.best[self.last_game] = score
        self.scene = RESULT
        self.se(SE_END)
        self.bgm(False)

    def trigger_pycon_highlight(self, state, x, y):
        """PyCon JP 2026 バッジ取得演出：花火 + 見どころバナーを出す"""
        msgs = PYCON_HIGHLIGHTS.get(self.lang, PYCON_HIGHLIGHTS["EN"])
        i = state["badge_i"] % len(msgs)
        state["banner_msg"] = msgs[i]
        state["badge_i"] = i + 1
        state["banner_t"] = FPS * 6  # LTで読み上げやすいよう表示時間を長めに
        state["fw"].append(make_firework(x, y, state["rng"]))

    # ------------------------------------------------------------ タイトル
    def update_title(self):
        if pyxel.btnp(pyxel.KEY_UP, 10, 4) or pyxel.btnp(pyxel.KEY_W, 10, 4):
            self.cursor = (self.cursor - 1) % len(RIDES)
            self.se(SE_SEL)
        if pyxel.btnp(pyxel.KEY_DOWN, 10, 4) or pyxel.btnp(pyxel.KEY_S, 10, 4):
            self.cursor = (self.cursor + 1) % len(RIDES)
            self.se(SE_SEL)
        if pyxel.btnp(pyxel.KEY_L) and len(self.langs) > 1:
            self.lang = self.langs[(self.langs.index(self.lang) + 1)
                                   % len(self.langs)]
            self.se(SE_SEL)
        if press_a():
            scene = RIDES[self.cursor]
            self.last_game = scene
            self.start_game(scene)

    def start_game(self, scene):
        self.bgm(False)
        self.se(SE_GREAT)
        self.scene = scene
        if scene == COASTER:
            self.init_coaster()
        elif scene == WHEEL:
            self.init_wheel()
        elif scene == MAZE:
            self.init_maze()
        elif scene == QUIZ:
            self.init_quiz()

    def abort_check(self):
        """ESCで途中退場"""
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.scene = TITLE
            self.bgm(True)
            return True
        return False

    # ------------------------------------------------------- 1. コースター
    def track_y(self, wx):
        return 84 + 18 * math.sin(wx / 42.0) + 7 * math.sin(wx / 15.0 + 1.1)

    def init_coaster(self):
        # LT実況で1つずつ話す時間を確保できるよう、通常より長めの尺にしてある
        limit = FPS * 60
        n_hi = len(PYCON_HIGHLIGHTS["EN"])
        self.co = {
            "x": 0.0, "spd": 1.7, "oy": 0.0, "vy": 0.0, "air": False,
            "life": 3, "score": 0, "t": 0, "limit": limit,
            "items": [], "next": 120.0, "inv": 0, "rng": random.Random(),
            "fw": [], "banner_t": 0, "banner_msg": "", "badge_i": 0,
            # LT/デモ用：PyCon JP 2026の見どころを、ライド中に必ず1回ずつ均等な間隔で出す
            "badge_sched": [int(limit * (0.5 + i) / (n_hi + 1)) for i in range(n_hi)],
            "badge_next": 0,
        }

    def update_coaster(self):
        if self.abort_check():
            return
        c = self.co
        c["t"] += 1
        c["spd"] = 1.7 + c["t"] / 900.0
        c["x"] += c["spd"]
        if c["inv"] > 0:
            c["inv"] -= 1
        if c["banner_t"] > 0:
            c["banner_t"] -= 1
        if c["fw"]:
            for f in c["fw"]:
                f["t"] += 1
            c["fw"] = [f for f in c["fw"] if f["t"] < FW_LIFE]

        # ジャンプ
        if not c["air"] and (pyxel.btnp(pyxel.KEY_Z) or pyxel.btnp(pyxel.KEY_SPACE)
                             or pyxel.btnp(pyxel.KEY_UP)):
            c["vy"] = -3.6
            c["air"] = True
            self.se(SE_JUMP)
        if c["air"]:
            c["vy"] += 0.30
            c["oy"] += c["vy"]
            if c["oy"] >= 0:
                c["oy"] = 0.0
                c["vy"] = 0.0
                c["air"] = False

        # 生成（コイン／バグ）
        rng = c["rng"]
        while c["next"] < c["x"] + W + 40:
            wx = c["next"]
            if rng.random() < 0.42:
                c["items"].append(["bug", wx, -5, False])
            else:
                for k in range(rng.randrange(1, 4)):
                    c["items"].append(["coin", wx + k * 11, -20 - (k % 2) * 6, False])
            c["next"] += rng.randrange(26, 52)

        # PyCon JP 2026 バッジは時間で確定スケジュール発生（LT本番で見逃さないように）
        while (c["badge_next"] < len(c["badge_sched"])
               and c["t"] >= c["badge_sched"][c["badge_next"]]):
            c["items"].append(["badge", c["x"] + 100, -16, False])
            c["badge_next"] += 1

        # 当たり判定（プレイヤーは画面x=64固定）
        pwx = c["x"] + 64
        py = self.track_y(pwx) - 7 + c["oy"]
        for it in c["items"]:
            if it[3]:
                continue
            ix = it[1]
            if abs(ix - pwx) > 8:
                continue
            if it[0] == "badge":
                # 見どころバッジはジャンプ操作に関係なく、通過するだけで確実に取れる
                it[3] = True
                c["score"] += 60
                self.trigger_pycon_highlight(c, ix - c["x"], self.track_y(ix) - 10)
                self.se(SE_GREAT)
                continue
            iy = self.track_y(ix) + it[2]
            if abs(iy - py) < 8:
                if it[0] == "coin":
                    it[3] = True
                    c["score"] += 20
                    self.se(SE_COIN)
                elif c["inv"] == 0:
                    it[3] = True
                    c["life"] = max(0, c["life"] - 1)
                    c["inv"] = 40
                    self.shake = 8
                    self.se(SE_HIT)
        c["items"] = [i for i in c["items"] if i[1] > c["x"] - 20]

        # LT/デモ用：バグに当たっても脱線でゲームオーバーにはせず、必ず時間切れまで完走する
        if c["t"] >= c["limit"]:
            self.finish(c["score"] + c["life"] * 100, "safe")

    # ------------------------------------------------------- 2. 観覧車
    def init_wheel(self):
        self.fw = {
            "ang": 0.0, "spd": 0.05, "dir": 1, "round": 1, "rounds": 10,
            "score": 0, "lit": 2, "msg": "ready", "msg_t": 30,
            "wait": 45, "timer": FPS * 4, "rng": random.Random(),
        }

    def gondola_angle(self, i):
        return self.fw["ang"] + i * (math.pi * 2 / 8)

    def update_wheel(self):
        if self.abort_check():
            return
        f = self.fw
        f["ang"] += f["spd"] * f["dir"]
        if f["msg_t"] > 0:
            f["msg_t"] -= 1

        if f["wait"] > 0:
            f["wait"] -= 1
            if f["wait"] == 0:
                f["timer"] = FPS * 4
            return

        judged = False
        if press_a():
            a = self.gondola_angle(f["lit"])
            d = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if d < 0.14:
                f["score"] += 200
                f["msg"] = "perfect"
                self.se(SE_GREAT)
            elif d < 0.38:
                f["score"] += 90
                f["msg"] = "good"
                self.se(SE_COIN)
            else:
                f["msg"] = "miss"
                self.se(SE_HIT)
                self.shake = 5
            judged = True
        else:
            f["timer"] -= 1
            if f["timer"] <= 0:
                f["msg"] = "late"
                self.se(SE_HIT)
                judged = True

        if judged:
            f["msg_t"] = 28
            f["round"] += 1
            if f["round"] > f["rounds"]:
                self.finish(f["score"], "thanks")
                return
            rng = f["rng"]
            f["lit"] = rng.randrange(8)
            f["spd"] = min(0.05 + f["round"] * 0.012, 0.15)
            f["dir"] = rng.choice((1, -1))
            f["wait"] = 24

    # ------------------------------------------------------- 3. バグ迷路
    def init_maze(self):
        rng = random.Random()
        cols, rows = 31, 15
        g = gen_maze(cols, rows, rng)
        opens = [(x, y) for y in range(rows) for x in range(cols)
                 if g[y][x] == 0 and (x, y) != (1, 1)]
        rng.shuffle(opens)
        self.mz = {
            "g": g, "cols": cols, "rows": rows, "cell": 8,
            "ox": 4, "oy": 0,
            "bugs": set(opens[:28]),
            "player": Walker(1, 1, 2.0),
            "ghosts": [Walker(cols - 2, rows - 2, 1.2),
                       Walker(1, rows - 2, 1.2),
                       Walker(cols - 2, 1, 1.2)],
            "want": (0, 0), "life": 3, "score": 0,
            "t": 0, "limit": FPS * 70, "inv": 0, "rng": rng, "face": 1,
        }
        for gh in self.mz["ghosts"]:
            gh.dx, gh.dy = 0, 0

    def is_wall(self, x, y):
        m = self.mz
        if 0 <= x < m["cols"] and 0 <= y < m["rows"]:
            return m["g"][y][x] == 1
        return True

    def open_cell(self, x, y):
        m = self.mz
        if 0 <= x < m["cols"] and 0 <= y < m["rows"]:
            return m["g"][y][x] == 0
        return False

    def update_maze(self):
        if self.abort_check():
            return
        m = self.mz
        m["t"] += 1
        if m["inv"] > 0:
            m["inv"] -= 1

        for key, d in ((pyxel.KEY_LEFT, (-1, 0)), (pyxel.KEY_RIGHT, (1, 0)),
                       (pyxel.KEY_UP, (0, -1)), (pyxel.KEY_DOWN, (0, 1))):
            if pyxel.btn(key):
                m["want"] = d

        p = m["player"]
        if p.prog == 0:
            wx, wy = m["want"]
            if (wx or wy) and self.open_cell(p.cx + wx, p.cy + wy):
                p.dx, p.dy = wx, wy
            if not self.open_cell(p.cx + p.dx, p.cy + p.dy):
                p.dx, p.dy = 0, 0
        if p.dx or p.dy:
            if p.dx:
                m["face"] = 1 if p.dx > 0 else -1
            p.advance(m["cell"])

        if (p.cx, p.cy) in m["bugs"]:
            m["bugs"].discard((p.cx, p.cy))
            m["score"] += 30
            self.se(SE_COIN)

        # 敵
        for gh in m["ghosts"]:
            if gh.prog == 0:
                cand = []
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not self.open_cell(gh.cx + dx, gh.cy + dy):
                        continue
                    if (dx, dy) == (-gh.dx, -gh.dy):
                        continue
                    cand.append((dx, dy))
                if not cand:
                    cand = [(-gh.dx, -gh.dy)] if (gh.dx or gh.dy) else [(0, 0)]
                if m["rng"].random() < 0.55:
                    cand.sort(key=lambda d: abs(gh.cx + d[0] - p.cx)
                              + abs(gh.cy + d[1] - p.cy))
                    gh.dx, gh.dy = cand[0]
                else:
                    gh.dx, gh.dy = m["rng"].choice(cand)
            gh.advance(m["cell"])

        px, py = p.pos(m["cell"])
        if m["inv"] == 0:
            for gh in m["ghosts"]:
                gx, gy = gh.pos(m["cell"])
                if abs(gx - px) < 6 and abs(gy - py) < 6:
                    m["life"] -= 1
                    m["inv"] = FPS
                    self.shake = 10
                    self.se(SE_HIT)
                    p.cx, p.cy, p.prog, p.dx, p.dy = 1, 1, 0.0, 0, 0
                    m["want"] = (0, 0)
                    break

        if not m["bugs"]:
            bonus = 500 + (m["limit"] - m["t"]) // 3
            self.finish(m["score"] + bonus, "allbugs")
        elif m["life"] <= 0:
            self.finish(m["score"], "rterr")
        elif m["t"] >= m["limit"]:
            self.finish(m["score"], "timeup")

    # ------------------------------------------------------- 4. トークショー
    def init_quiz(self):
        rng = random.Random()
        qs = QUESTIONS[:]
        rng.shuffle(qs)
        self.qz = {
            "qs": qs[:5], "i": 0, "sel": 0, "score": 0,
            "timer": FPS * 12, "state": "ask", "wait": 0, "ok": False,
        }

    def update_quiz(self):
        if self.abort_check():
            return
        q = self.qz
        if q["state"] == "ask":
            if pyxel.btnp(pyxel.KEY_UP, 10, 4):
                q["sel"] = (q["sel"] - 1) % 3
                self.se(SE_SEL)
            if pyxel.btnp(pyxel.KEY_DOWN, 10, 4):
                q["sel"] = (q["sel"] + 1) % 3
                self.se(SE_SEL)
            q["timer"] -= 1
            if press_a() or q["timer"] <= 0:
                ans = q["qs"][q["i"]][2]
                q["ok"] = (q["timer"] > 0 and q["sel"] == ans)
                if q["ok"]:
                    q["score"] += 150 + max(0, q["timer"]) // 3
                    self.se(SE_GREAT)
                else:
                    self.se(SE_HIT)
                    self.shake = 5
                q["sel"] = ans
                q["state"] = "show"
                q["wait"] = 50
        else:
            q["wait"] -= 1
            if q["wait"] <= 0:
                q["i"] += 1
                if q["i"] >= len(q["qs"]):
                    self.finish(q["score"], "greattalk")
                    return
                q["state"] = "ask"
                q["sel"] = 0
                q["timer"] = FPS * 12

    # ============================================================ DRAW
    def draw(self):
        if "EN" not in self.baked:
            bake_chars("EN", None, [chr(c) for c in range(32, 127)])
            self.baked.add("EN")
            for lang in self.langs:            # 各フォントのズレを実測しておく
                if lang != "EN":
                    self.fdx[lang], self.fdy[lang] = measure_font(
                        self.fonts[lang], REF_CHAR[lang])
        if self.lang not in self.baked:
            self.bake_lang(self.lang)

        pyxel.cls(C_BG)
        if self.shake > 0:
            try:
                pyxel.camera(random.randint(-2, 2), random.randint(-2, 2))
            except Exception:
                pass
        else:
            try:
                pyxel.camera(0, 0)
            except Exception:
                pass

        if self.scene == TITLE:
            self.draw_title()
        elif self.scene == COASTER:
            self.draw_coaster()
        elif self.scene == WHEEL:
            self.draw_wheel()
        elif self.scene == MAZE:
            self.draw_maze()
        elif self.scene == QUIZ:
            self.draw_quiz()
        elif self.scene == RESULT:
            self.draw_result()

    # ------------------------------------------------------------ 夜景
    def draw_sky(self):
        bands = ((0, C_BG), (24, C_DK), (48, C_PUR), (72, C_PUR2), (96, C_VIO))
        for i, (y0, col) in enumerate(bands):
            y1 = bands[i + 1][0] if i + 1 < len(bands) else GROUND_Y
            pyxel.rect(0, y0, W, y1 - y0, col)
        # バンド境目をディザリングでなじませる
        for i in range(1, len(bands)):
            y0, col = bands[i]
            for k in range(3):
                yy = y0 - 1 - k
                for x in range((k * 2) % 4, W, 3 + k):
                    pyxel.pset(x, yy, col)

        t = pyxel.frame_count
        for sx, sy, ph in self.stars:
            v = (t // 4 + ph) % 60
            if v < 34:
                pyxel.pset(sx, sy, C_WHT if v < 12 else C_LAV)
        # 月のまわりの光暈（ディザで淡くにじませる二重リング）
        mx, my = 228, 26
        for ring, col, step in ((12, C_VIO, 3), (16, C_PUR2, 5)):
            for a in range(0, 360, step):
                rad = math.radians(a)
                px, py = mx + math.cos(rad) * ring, my + math.sin(rad) * ring
                if (int(px) + int(py) + t // 20) % 2 == 0:
                    pyxel.pset(px, py, col)
        # 月（三日月）
        pyxel.circ(228, 26, 9, C_CREAM)
        pyxel.circ(224, 23, 8, C_DK)
        pyxel.circ(224, 23, 8, C_BG)

    def draw_city(self, off=0):
        off = off % self.city_w
        for bx, bw, bh, wins in self.city:
            for x in (bx - off, bx - off + self.city_w):
                if x > W or x + bw < 0:
                    continue
                pyxel.rect(x, GROUND_Y - bh, bw, bh, C_DK)
                pyxel.rect(x, GROUND_Y - bh, bw, 1, C_PUR2)
                for wx, wy, ph in wins:
                    if (pyxel.frame_count // 6 + ph) % 90 > 12:
                        pyxel.pset(x + wx, GROUND_Y - bh + wy,
                                   C_YEL if (wx + wy) % 3 else C_PINK)

    def draw_namsan(self, bx=44):
        # 丘
        for i in range(46):
            hh = int(20 * math.sin(i / 46.0 * math.pi))
            pyxel.rect(bx - 23 + i, GROUND_Y - hh, 1, hh + 2, C_PUR)
        # 塔
        pyxel.rect(bx - 1, 44, 3, GROUND_Y - 62, C_PUR2)
        for y in range(46, GROUND_Y - 20, 5):
            pyxel.line(bx - 2, y, bx + 2, y + 3, C_VIO)
            pyxel.line(bx + 2, y, bx - 2, y + 3, C_VIO)
        pyxel.rect(bx - 5, 34, 11, 7, C_RED)
        pyxel.rect(bx - 5, 36, 11, 1, C_YEL)
        pyxel.rect(bx - 3, 41, 7, 3, C_PINK)
        pyxel.rect(bx - 1, 24, 3, 10, C_PUR2)
        if (pyxel.frame_count // 10) % 2:
            pyxel.pset(bx, 23, C_RED)
        else:
            pyxel.pset(bx, 23, C_ORG)

    def draw_ground(self):
        pyxel.rect(0, GROUND_Y, W, H - GROUND_Y, C_DK)
        pyxel.rect(0, GROUND_Y, W, 1, C_PUR2)
        for bx, r in self.bushes:
            pyxel.circ(bx, GROUND_Y + 4, r // 2, C_PUR)
            pyxel.circ(bx + r // 3, GROUND_Y + 5, r // 3, C_PUR2)

    def draw_lamp(self, x, y):
        pyxel.rect(x, y, 1, 12, C_PUR2)
        pyxel.circ(x, y - 1, 2, C_YEL)
        pyxel.circ(x, y - 1, 3, C_ORG if (pyxel.frame_count // 8) % 2 else C_YEL)
        pyxel.pset(x, y - 1, C_WHT)

    def draw_ferris(self, cx, cy, r, ang):
        pyxel.line(cx - 9, cy + r - 2, cx, cy, C_PUR2)
        pyxel.line(cx + 9, cy + r - 2, cx, cy, C_PUR2)
        pyxel.circb(cx, cy, r, C_PINK)
        pyxel.circb(cx, cy, r - 3, C_VIO)
        for i in range(8):
            a = ang + i * math.pi / 4
            gx = cx + math.cos(a) * r
            gy = cy + math.sin(a) * r
            pyxel.line(cx, cy, gx, gy, C_VIO)
            col = C_RED if i % 2 else C_ORG
            pyxel.rect(gx - 2, gy - 1, 5, 4, col)
            pyxel.rect(gx - 2, gy - 1, 5, 1, C_YEL)
        pyxel.circ(cx, cy, 8, C_CREAM)
        draw_py_logo(cx - 8, cy - 8)

    def draw_coaster_track(self, x0, x1, ang):
        pts = []
        for x in range(x0, x1):
            y = 74 - 16 * math.sin((x - x0) / 17.0)
            pts.append((x, y))
        for i, (x, y) in enumerate(pts):
            if i % 9 == 0:
                pyxel.line(x, y, x, min(y + 46, GROUND_Y), C_PUR2)
        for x, y in pts:
            pyxel.pset(x, y, C_RED)
            pyxel.pset(x, y + 2, C_PINK)
        k = int((ang * 26) % max(1, len(pts)))
        cx, cy = pts[k]
        pyxel.rect(cx - 3, cy - 5, 7, 4, C_YEL)
        pyxel.pset(cx - 1, cy - 4, C_BLU)
        pyxel.text(204, 42, "<CODE>", C_CREAM)

    def draw_castle(self, x):
        pyxel.rect(x, 88, 34, 30, C_PUR2)
        for i, tx in enumerate((x - 3, x + 12, x + 27)):
            th = 26 + (i % 2) * 8
            pyxel.rect(tx, GROUND_Y - th, 8, th, C_PUR2)
            pyxel.tri(tx - 1, GROUND_Y - th, tx + 8, GROUND_Y - th,
                      tx + 3, GROUND_Y - th - 10, C_BLU)
            pyxel.pset(tx + 3, GROUND_Y - th - 11, C_RED)
            for wy in range(GROUND_Y - th + 6, GROUND_Y - 4, 7):
                pyxel.rect(tx + 3, wy, 2, 3, C_YEL)
        pyxel.rect(x + 14, 104, 6, 14, C_NAVY)
        pyxel.rect(x + 15, 106, 4, 4, C_ORG)

    def draw_carousel(self, cx, ang):
        base = GROUND_Y
        pyxel.rect(cx - 15, base - 6, 30, 6, C_PUR2)
        pyxel.rect(cx - 1, base - 24, 2, 18, C_VIO)
        for i in range(3):
            a = ang + i * math.pi * 2 / 3
            hx = cx + math.cos(a) * 11
            if math.sin(a) > -0.2:
                pyxel.rect(hx - 3, base - 14, 6, 5, C_CREAM)
                pyxel.rect(hx + 1, base - 16, 2, 3, C_CREAM)
                pyxel.rect(hx - 3, base - 9, 1, 4, C_CREAM)
                pyxel.rect(hx + 2, base - 9, 1, 4, C_CREAM)
                pyxel.pset(hx + 2, base - 15, C_RED)
        for i in range(8):
            c = C_PINK if i % 2 else C_CREAM
            pyxel.tri(cx, base - 32, cx - 17 + i * 4.4, base - 22,
                      cx - 17 + (i + 1) * 4.4, base - 22, c)
        pyxel.rect(cx - 17, base - 22, 34, 2, C_YEL)
        for i in range(-16, 17, 5):
            pyxel.pset(cx + i, base - 19,
                       C_YEL if (pyxel.frame_count // 5 + i) % 3 else C_ORG)
        draw_py_logo(cx - 8, base - 22)

    def draw_arch(self, x):
        pyxel.rect(x, GROUND_Y - 26, 4, 26, C_PUR2)
        pyxel.rect(x + 44, GROUND_Y - 26, 4, 26, C_PUR2)
        pyxel.rect(x, GROUND_Y - 32, 48, 7, C_PUR2)
        pyxel.rectb(x, GROUND_Y - 32, 48, 7, C_PINK)
        pyxel.text(x + 6, GROUND_Y - 30, "PYTHON PARK",
                   C_YEL if (pyxel.frame_count // 12) % 4 else C_CREAM)
        # チケット売り場
        bx = x + 56
        pyxel.rect(bx, GROUND_Y - 20, 26, 20, C_PUR2)
        pyxel.rect(bx, GROUND_Y - 26, 26, 6, C_PINK2)
        pyxel.rect(bx + 3, GROUND_Y - 18, 20, 5, C_RED)
        pyxel.text(bx + 5, GROUND_Y - 17, "TICKET", C_CREAM)
        for i in range(5):
            pyxel.rect(bx + 2 + i * 5, GROUND_Y - 11, 3, 11,
                       C_ORG if i % 2 else C_CREAM)
        draw_py_logo(bx + 5, GROUND_Y - 42)

    # ------------------------------------------------------------ タイトル
    def draw_title(self):
        t = pyxel.frame_count
        self.draw_sky()
        self.draw_city()
        self.draw_namsan()
        self.draw_coaster_track(140, 256, t / 26.0)
        self.draw_castle(214)
        self.draw_ground()
        self.draw_arch(10)
        self.draw_carousel(186, t / 30.0)
        self.draw_ferris(120, 86, 18, t / 40.0)
        for lx in (76, 106, 168, 208, 246):
            self.draw_lamp(lx, GROUND_Y - 12)

        # --- ロゴ ---
        pyxel.rect(84, 8, 76, 9, C_CREAM)
        pyxel.tri(84, 8, 84, 17, 79, 12, C_CREAM)
        pyxel.tri(160, 8, 160, 17, 165, 12, C_CREAM)
        pyxel.text(90, 11, "ENJOY CODING!", C_PUR2)

        big_text(63, 21, "Make it", C_PUR, 3)
        big_text(62, 20, "Make it", C_LAV, 3)
        big_text(75, 36, "hap.py", C_PUR, 3)
        big_text(74, 35, "hap.py", C_PINK, 3)
        draw_py_logo(178, 24)

        # 原画と同じく、ロゴの下に各言語のキャッチコピーを掲げる
        tag = self.S("tagline")
        tw = self.tw(tag)
        th = self.lh + 3
        x0, y0 = 126 - tw // 2, 54
        pyxel.rect(x0, y0, tw + 8, th, C_CREAM)
        pyxel.tri(x0, y0, x0, y0 + th - 1, x0 - 5, y0 + th // 2, C_CREAM)
        pyxel.tri(x0 + tw + 8, y0, x0 + tw + 8, y0 + th - 1,
                  x0 + tw + 13, y0 + th // 2, C_CREAM)
        self.tx(x0 + 4, y0 + 2, tag, C_PUR2)

        # --- メニュー看板 ---
        lh = self.lh
        bw = max(88, max(self.tw(n) for n in self.S("rides")) + 26)
        bh = 10 + 4 * lh
        bx, by = 128 - bw // 2, 142 - bh
        pyxel.rect(bx + 2, by + 2, bw, bh, C_BG)
        pyxel.rect(bx, by, bw, bh, C_DK)
        pyxel.rectb(bx, by, bw, bh, C_PINK)
        pyxel.rectb(bx + 2, by + 2, bw - 4, bh - 4, C_PUR2)
        for i, name in enumerate(self.S("rides")):
            y = by + 5 + i * lh
            sel = (i == self.cursor)
            if sel:
                pyxel.rect(bx + 4, y - 1, bw - 8, lh, C_PUR2)
            pyxel.text(bx + 6, y + (lh - 6) // 2, "->" if sel else "-",
                       C_YEL if sel else C_VIO)
            self.tx(bx + 16, y, name, C_CREAM if sel else C_LAV)

        self.tx(4, 3, self.S("tickets") % self.tickets, C_YEL)
        self.txr(W - 4, 3, self.S("quit"), C_LAV)
        # "PRESS Z TO RIDE" と PyCon JP 2026 の見どころを同じ枠でローテーション表示
        pycon = PYCON_HIGHLIGHTS.get(self.lang, PYCON_HIGHLIGHTS["EN"])
        slot = (t // 90) % (len(pycon) + 1)
        if (t // 15) % 2:
            if slot == 0:
                self.tx(4, 5 + lh, self.S("press_ride"), C_PINK)
            else:
                self.tx(4, 5 + lh, pycon[slot - 1], C_GRN)
        if len(self.langs) > 1:
            self.tx(4, H - 3 - lh, "L:%s" % LANG_LABEL[self.lang], C_LAV)

    # ------------------------------------------------------------ HUD
    def hud(self, title, right=""):
        hh = self.hh
        pyxel.rect(0, 0, W, hh, C_BG)
        pyxel.line(0, hh, W, hh, C_PUR2)
        y = (hh - self.lh) // 2 + 1
        self.tx(4, y, title, C_PINK)
        if right:
            self.txr(W - 4, y, right, C_CREAM)

    # ------------------------------------------------------------ コースター
    def draw_coaster(self):
        c = self.co
        self.draw_sky()
        self.draw_city(int(c["x"] * 0.35) % (W + 60))
        self.draw_ground()

        # レール
        for sx in range(W):
            wy = self.track_y(c["x"] + sx)
            pyxel.pset(sx, wy, C_PINK)
            pyxel.pset(sx, wy + 3, C_RED)
            if (int(c["x"]) + sx) % 12 == 0:
                pyxel.line(sx, wy + 4, sx, GROUND_Y, C_VIO)
                pyxel.line(sx - 3, wy + 12, sx + 3, wy + 12, C_VIO)

        # アイテム
        for kind, wx, off, dead in c["items"]:
            if dead:
                continue
            sx = wx - c["x"]
            if sx < -8 or sx > W + 8:
                continue
            sy = self.track_y(wx) + off
            if kind == "coin":
                pyxel.circ(sx, sy, 3, C_YEL)
                pyxel.circb(sx, sy, 3, C_ORG)
                pyxel.pset(sx - 1, sy - 1, C_WHT)
            elif kind == "badge":
                pyxel.rect(sx - 3, sy - 3, 7, 7, C_GRN)
                pyxel.rectb(sx - 3, sy - 3, 7, 7, C_CREAM)
                pyxel.pset(sx, sy - 1, C_CREAM)
                pyxel.pset(sx - 1, sy + 1, C_CREAM)
                pyxel.pset(sx + 1, sy + 1, C_CREAM)
            else:
                pyxel.rect(sx - 3, sy - 2, 6, 4, C_RED)
                pyxel.pset(sx - 4, sy - 3, C_PINK)
                pyxel.pset(sx + 4, sy - 3, C_PINK)
                pyxel.pset(sx - 1, sy - 1, C_WHT)
                pyxel.pset(sx + 1, sy - 1, C_WHT)

        for f in c["fw"]:
            draw_firework(f)

        # カート
        pwx = c["x"] + 64
        py = self.track_y(pwx) - 7 + c["oy"]
        if c["inv"] == 0 or (pyxel.frame_count // 3) % 2:
            pyxel.rect(58, py, 13, 7, C_RED)
            pyxel.rect(58, py, 13, 2, C_YEL)
            pyxel.circ(61, py + 8, 2, C_PUR2)
            pyxel.circ(68, py + 8, 2, C_PUR2)
            pyxel.rect(64, py - 5, 6, 5, C_BLU)      # ヘビの頭
            pyxel.rect(69, py - 4, 2, 2, C_YEL)
            pyxel.pset(68, py - 3, C_WHT)

        if c["banner_t"] > 0:
            msg = c["banner_msg"]
            mw = self.tw(msg)
            mh = self.lh + 4
            mx, my = 128 - mw // 2 - 4, 58
            pyxel.rect(mx, my, mw + 8, mh, C_CREAM)
            pyxel.rectb(mx, my, mw + 8, mh, C_PINK)
            self.tx(mx + 4, my + 2, msg, C_PUR2)

        self.hud(self.ride_name(COASTER), self.S("score") % c["score"])
        row = self.hh + 3
        for i in range(c["life"]):
            pyxel.circ(7 + i * 7, row + 1, 2, C_PINK)
        pyxel.rect(30, row, W - 38, 3, C_PUR)
        w = int((1 - c["t"] / c["limit"]) * (W - 38))
        pyxel.rect(30, row, max(0, w), 3, C_GRN)
        if c["t"] < FPS * 4 and (pyxel.frame_count // 8) % 2:
            self.txc(128, row + 8, self.S("jump"), C_CREAM)

    # ------------------------------------------------------------ 観覧車
    def draw_wheel(self):
        f = self.fw
        self.draw_sky()
        self.draw_city()
        self.draw_ground()

        cx, cy, r = 128, 78, 40
        pyxel.line(cx - 20, GROUND_Y, cx, cy, C_VIO)
        pyxel.line(cx + 20, GROUND_Y, cx, cy, C_VIO)
        pyxel.line(cx - 22, GROUND_Y, cx + 22, GROUND_Y, C_PUR2)
        pyxel.circb(cx, cy, r, C_PINK)
        pyxel.circb(cx, cy, r - 4, C_VIO)
        for i in range(24):                       # リムの電飾
            a = i * math.pi / 12 + f["ang"] * 0.5
            pyxel.pset(cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2),
                       C_YEL if (i + pyxel.frame_count // 4) % 3 else C_ORG)

        # ターゲット
        pyxel.tri(cx - 5, cy - r - 14, cx + 5, cy - r - 14,
                  cx, cy - r - 7, C_YEL)
        pyxel.line(cx - 9, cy - r - 5, cx + 9, cy - r - 5, C_YEL)

        for i in range(8):
            a = self.gondola_angle(i)
            gx = cx + math.cos(a) * r
            gy = cy + math.sin(a) * r
            pyxel.line(cx, cy, gx, gy, C_PUR2)
            if i == f["lit"]:
                pyxel.rect(gx - 9, gy - 9, 18, 18, C_CREAM)
                pyxel.rectb(gx - 9, gy - 9, 18, 18,
                            C_YEL if (pyxel.frame_count // 4) % 2 else C_PINK)
                draw_py_logo(gx - 8, gy - 8)
            else:
                pyxel.rect(gx - 4, gy - 3, 9, 7, C_RED if i % 2 else C_ORG)
                pyxel.rect(gx - 4, gy - 3, 9, 2, C_YEL)
        pyxel.circ(cx, cy, 6, C_CREAM)
        pyxel.circ(cx, cy, 3, C_PINK)

        self.hud(self.ride_name(WHEEL), self.S("score") % f["score"])
        self.tx(4, self.hh + 3, self.S("round") % (min(f["round"], f["rounds"]),
                                                   f["rounds"]), C_LAV)
        pyxel.rect(0, H - self.lh - 3, W, self.lh + 3, C_BG)
        self.tx(4, H - self.lh - 1, self.S("wheel_hint"), C_LAV)
        if f["wait"] > 0:
            self.txc(W // 2, H - self.lh - 14, self.S("ready"), C_YEL)
        else:
            bw = int(f["timer"] / (FPS * 4) * 60)
            pyxel.rect(W // 2 - 30, H - self.lh - 12, 60, 3, C_PUR2)
            pyxel.rect(W // 2 - 30, H - self.lh - 12, max(0, bw), 3, C_GRN)
        if f["msg_t"] > 0:
            col = C_YEL if f["msg"] in ("perfect", "good") else C_PINK
            self.big(W // 2, 100, self.S(f["msg"]), col, 2)

    # ------------------------------------------------------------ 迷路
    def draw_maze(self):
        m = self.mz
        m["oy"] = oy = self.hh + 2
        cell, ox = m["cell"], m["ox"]
        pyxel.rect(0, 0, W, H, C_BG)
        for y in range(m["rows"]):
            for x in range(m["cols"]):
                px, py = ox + x * cell, oy + y * cell
                if m["g"][y][x] == 0:
                    pyxel.rect(px, py, cell, cell, C_BG)
                    continue
                pyxel.rect(px, py, cell, cell, C_PUR)
                e = cell - 1
                if not self.is_wall(x, y - 1):
                    pyxel.line(px, py, px + e, py, C_PINK2)
                if not self.is_wall(x, y + 1):
                    pyxel.line(px, py + e, px + e, py + e, C_VIO)
                if not self.is_wall(x - 1, y):
                    pyxel.line(px, py, px, py + e, C_VIO)
                if not self.is_wall(x + 1, y):
                    pyxel.line(px + e, py, px + e, py + e, C_VIO)

        blink = (pyxel.frame_count // 6) % 2
        for (bx, by) in m["bugs"]:
            px, py = ox + bx * cell + 4, oy + by * cell + 4
            pyxel.circ(px, py, 2, C_RED)
            pyxel.pset(px - 2, py - 2, C_PINK if blink else C_ORG)
            pyxel.pset(px + 2, py - 2, C_PINK if blink else C_ORG)

        px, py = m["player"].pos(cell)
        px += ox
        py += oy
        if m["inv"] == 0 or (pyxel.frame_count // 3) % 2:
            pyxel.rect(px + 1, py + 2, 6, 5, C_BLU)
            pyxel.rect(px + 2, py + 1, 5, 3, C_BLU)
            pyxel.rect(px + 1, py + 4, 6, 3, C_YEL)
            eye = px + (5 if m["face"] > 0 else 2)
            pyxel.pset(eye, py + 2, C_WHT)

        for gh in m["ghosts"]:
            gx, gy = gh.pos(cell)
            gx += ox
            gy += oy
            pyxel.rect(gx + 1, gy + 2, 6, 5, C_PINK)
            pyxel.rect(gx + 2, gy + 1, 4, 2, C_PINK)
            pyxel.pset(gx + 2, gy + 3, C_WHT)
            pyxel.pset(gx + 5, gy + 3, C_WHT)
            pyxel.pset(gx + 1, gy + 7, C_PINK)
            pyxel.pset(gx + 4, gy + 7, C_PINK)

        name = self.ride_name(MAZE)
        self.hud(name, "%s   %s" % (self.S("bugs") % len(m["bugs"]),
                                    self.S("time") % ((m["limit"] - m["t"]) // FPS)))
        for i in range(m["life"]):
            pyxel.circ(12 + self.tw(name) + i * 7, self.hh // 2, 2, C_BLU)

    # ------------------------------------------------------------ トークショー
    def draw_quiz(self):
        q = self.qz
        pyxel.rect(0, 0, W, H, C_DK)
        # ステージ
        pyxel.rect(0, 0, W, 14, C_RED)
        for i in range(0, W, 8):
            pyxel.tri(i, 14, i + 8, 14, i + 4, 20, C_RED)
        pyxel.rect(0, H - 34, W, 34, C_PUR)
        pyxel.rect(0, H - 34, W, 1, C_PINK)
        # スポットライト
        pyxel.tri(40, 14, 4, H - 34, 76, H - 34, C_PUR2)
        pyxel.tri(216, 14, 180, H - 34, 252, H - 34, C_PUR2)

        # 司会のヘビ
        bob = int(math.sin(pyxel.frame_count / 6.0) * 2)
        hx, hy = 26, H - 30 + bob
        pyxel.rect(hx, hy, 14, 11, C_BLU)
        pyxel.rect(hx + 2, hy - 3, 11, 5, C_BLU)     # 頭
        pyxel.rect(hx + 3, hy + 8, 14, 9, C_YEL)
        pyxel.pset(hx + 10, hy - 1, C_WHT)
        pyxel.pset(hx + 12, hy - 1, C_WHT)
        pyxel.rect(hx + 16, hy + 1, 3, 3, C_CREAM)   # マイク
        pyxel.rect(hx + 17, hy + 4, 1, 6, C_PUR2)

        # 客席
        for i in range(9):
            ax = 70 + i * 20
            ab = int(math.sin(pyxel.frame_count / 7.0 + i) * 2)
            pyxel.circ(ax, H - 6 + ab, 4, C_PUR2)
            pyxel.circ(ax, H - 10 + ab, 3, C_VIO)

        lh = self.lh
        item = q["qs"][q["i"]]
        qh = lh + 12
        pyxel.rect(8, 20, W - 16, qh, C_BG)
        pyxel.rectb(8, 20, W - 16, qh, C_PINK)
        pyxel.text(12, 24, "Q%d." % (q["i"] + 1), C_YEL)
        self.tx(30, 23, self.S("quiz")[item[0]], C_CREAM)
        if q["state"] == "ask":
            bw = int(q["timer"] / (FPS * 12) * (W - 24))
            pyxel.rect(12, 20 + qh - 6, max(0, bw), 2, C_GRN)

        top = 24 + qh
        for i, ch in enumerate(item[1]):
            y = top + i * (lh + 4)
            sel = (i == q["sel"])
            correct = (i == item[2])
            box = C_PUR2
            if q["state"] == "show":
                if correct:
                    box = C_GRN
                elif sel:
                    box = C_RED
            elif sel:
                box = C_VIO
            pyxel.rect(24, y, W - 48, lh + 2, box)
            pyxel.rectb(24, y, W - 48, lh + 2, C_PINK if sel else C_PUR)
            pyxel.text(28, y + (lh - 4) // 2, "%d)" % (i + 1), C_YEL)
            self.tx(40, y + 1, ch, C_CREAM)

        if q["state"] == "show":
            self.big(W // 2, H - 2 * lh - 6,
                     self.S("correct" if q["ok"] else "wrong"),
                     C_YEL if q["ok"] else C_PINK, 2)

        self.hud(self.ride_name(QUIZ), self.S("score") % q["score"])

    # ------------------------------------------------------------ リザルト
    def draw_result(self):
        self.draw_sky()
        self.draw_city()
        self.draw_ground()
        self.draw_ferris(210, 86, 18, pyxel.frame_count / 40.0)
        self.draw_namsan(30)

        lh = self.lh
        rows = [("s", self.ride_name(self.last_game), C_LAV),
                ("b", self.S(self.result_msg), C_YEL),
                ("b", self.S("score_big") % self.last_score, C_CREAM),
                ("s", self.S("best") % self.best[self.last_game], C_PINK),
                ("s", self.S("plus") % (max(0, self.last_score) // 10), C_GRN),
                ("s", self.S("back"), C_CREAM)]
        hsum = sum((2 * lh + 4) if k == "b" else (lh + 2) for k, _, _ in rows)
        bw = max(200, max(big_width(t, 2, self.lang) if k == "b" else self.tw(t)
                          for k, t, _ in rows) + 24)
        bx, by = 128 - bw // 2, 72 - hsum // 2

        pyxel.rect(bx - 6, by - 8, bw + 12, hsum + 16, C_BG)
        pyxel.rectb(bx - 6, by - 8, bw + 12, hsum + 16, C_PINK)
        pyxel.rectb(bx - 4, by - 6, bw + 8, hsum + 12, C_PUR2)

        y = by
        for kind, text, col in rows:
            if kind == "b":
                self.big(128, y, text, col, 2)
                y += 2 * lh + 4
            else:
                if text != self.S("back") or (pyxel.frame_count // 15) % 2:
                    self.txc(128, y, text, col)
                y += lh + 2


if __name__ == "__main__":
    App()
