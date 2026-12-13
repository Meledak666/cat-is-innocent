#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Procedurally draws a cat sitting bolt upright in a warm spotlight, eyes
serenely half-closed, a small halo floating above its ears, paws folded
like a choirboy. To its left lies the crime scene: a tipped flowerpot,
spilled soil, and a trail of pale flour pawprints marching in a clean
diagonal from the pot straight to the cat's feet -- where one front paw
is still dusted white. No caption; the evidence tells the story.
Deterministic, no network, no external assets; stdlib + Pillow.
Writes entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; scene designed in 1024-space
W = 1024

WALL = (26, 30, 52)
FLOOR = (52, 44, 66)
FLOOR_LINE = (38, 32, 50)
SPOT = (255, 214, 140)
CAT = (240, 150, 70)
CAT_DARK = (205, 112, 44)
CAT_CREAM = (252, 230, 200)
INK = (30, 24, 34)
POT = (178, 84, 52)
POT_DARK = (140, 60, 38)
SOIL = (74, 52, 38)
LEAF = (74, 160, 84)
LEAF_DARK = (48, 118, 60)
FLOUR = (250, 246, 236)
HALO = (255, 222, 110)


def c(v):
    return v * S


def box(x0, y0, x1, y1):
    return [c(x0), c(y0), c(x1), c(y1)]


def pts(seq):
    return [(c(x), c(y)) for x, y in seq]


class Scene:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rect(self, x0, y0, x1, y1, fill, radius=0):
        if radius:
            self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=c(radius),
                                     fill=fill)
        else:
            self.d.rectangle(box(x0, y0, x1, y1), fill=fill)

    def ell(self, cx, cy, rx, ry, fill, outline=None, width=1):
        self.d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
                       outline=outline, width=c(width))

    def poly(self, seq, fill):
        self.d.polygon(pts(seq), fill=fill)

    def line(self, seq, fill, width=4):
        self.d.line(pts(seq), fill=fill, width=c(width), joint="curve")
        for x, y in (seq[0], seq[-1]):
            self.ell(x, y, width / 2, width / 2, fill)

    def arc(self, cx, cy, rx, ry, start, end, fill, width=5):
        self.d.arc(box(cx - rx, cy - ry, cx + rx, cy + ry), start, end,
                   fill=fill, width=c(width))


def draw_room(sc):
    # wall + floor
    sc.rect(0, 0, 1024, 700, WALL)
    sc.rect(0, 700, 1024, 1024, FLOOR)
    sc.rect(0, 692, 1024, 706, FLOOR_LINE)
    # floorboards
    for x in range(60, 1024, 150):
        sc.line([(x, 706), (x - 70, 1024)], FLOOR_LINE, 4)
    # rug under the cat
    sc.ell(700, 905, 300, 72, (96, 52, 74))
    sc.ell(700, 905, 258, 56, (118, 64, 90))
    # picture frame on wall, slightly crooked (another clue)
    sc.poly([(120, 130), (330, 108), (342, 268), (132, 292)], (210, 180, 110))
    sc.poly([(140, 146), (314, 126), (324, 252), (150, 274)], (70, 96, 140))
    sc.ell(232, 196, 44, 44, (250, 226, 150))          # sun in painting
    sc.poly([(150, 274), (324, 252), (318, 214), (240, 240), (176, 226)],
            (84, 140, 96))                              # hills
    # moon window top right
    sc.rect(838, 84, 972, 252, (16, 22, 44), radius=10)
    sc.rect(838, 84, 972, 252, (0, 0, 0, 0), radius=10)
    sc.ell(928, 140, 30, 30, (246, 238, 200))
    sc.ell(914, 132, 26, 26, (16, 22, 44))
    for sx, sy in [(866, 120), (886, 196), (852, 224), (946, 216)]:
        sc.ell(sx, sy, 4, 4, (240, 240, 220))
    sc.line([(905, 84), (905, 252)], (90, 70, 60), 8)
    sc.line([(838, 168), (972, 168)], (90, 70, 60), 8)


def draw_spotlight(sc):
    # warm cone over the cat, drawn on overlay then blurred
    over = Image.new("RGBA", sc.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    od.polygon(pts([(700, -40), (430, 940), (980, 940)]),
               fill=SPOT + (52,))
    od.ellipse(box(430, 830, 980, 980), fill=SPOT + (66,))
    over = over.filter(ImageFilter.GaussianBlur(c(26)))
    sc.img.paste(Image.alpha_composite(sc.img.convert("RGBA"), over)
                 .convert("RGB"), (0, 0))
    sc.d = ImageDraw.Draw(sc.img, "RGBA")


def pawprint(sc, cx, cy, angle, scale=1.0, alpha=235):
    """One flour pawprint: main pad + four toes, rotated by angle (deg)."""
    col = FLOUR + (alpha,)
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return (cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale)

    px, py = rot(0, 8)
    sc.ell(px, py, 16 * scale, 12 * scale, col)
    for dx, dy, r in [(-20, -10, 6.5), (-7, -18, 7), (7, -18, 7),
                      (20, -10, 6.5)]:
        tx, ty = rot(dx, dy)
        sc.ell(tx, ty, r * scale, r * 1.3 * scale, col)


def draw_crime_scene(sc):
    # flour sack, knocked on its side, mouth open toward the cat
    sc.poly([(52, 780), (196, 764), (228, 858), (66, 886)], (204, 176, 132))
    sc.poly([(52, 780), (196, 764), (204, 800), (58, 818)], (186, 156, 112))
    sc.rect(88, 820, 168, 856, (176, 92, 70))            # label stripe
    sc.ell(214, 812, 34, 46, (150, 122, 88))             # sack mouth
    sc.ell(220, 812, 24, 36, FLOUR)                      # flour inside
    sc.ell(272, 856, 80, 28, FLOUR + (225,))             # spill pool
    sc.ell(330, 838, 44, 17, FLOUR + (205,))
    for sx, sy, r in [(120, 884, 10), (196, 892, 8), (262, 886, 7),
                      (90, 856, 6)]:
        sc.ell(sx, sy, r, r * 0.6, FLOUR + (170,))
    # tipped flowerpot beside the sack, soil + plant spilled
    sc.poly([(352, 792), (452, 828), (428, 892), (338, 856)], POT)
    sc.poly([(338, 856), (428, 892), (420, 912), (332, 876)], POT_DARK)
    sc.ell(398, 886, 96, 26, SOIL)                       # soil spill
    for sx, sy, r in [(340, 900, 12), (452, 898, 10), (398, 908, 14)]:
        sc.ell(sx, sy, r, r * 0.55, SOIL)
    # plant leaves flopped out of the pot
    for ang, ln in [(-38, 92), (-8, 108), (24, 88), (52, 70)]:
        a = math.radians(ang)
        x0, y0 = 392, 818
        x1, y1 = x0 + ln * math.sin(a), y0 - ln * math.cos(a)
        mx, my = (x0 + x1) / 2 + 16 * math.cos(a), (y0 + y1) / 2
        sc.poly([(x0, y0), (mx, my), (x1, y1)], LEAF)
        sc.line([(x0, y0), (x1, y1)], LEAF_DARK, 3)


def draw_trail(sc):
    # pawprints: from the flour spill, diagonal to the cat's feet.
    # alternating left/right, fading slightly, last one at the paw.
    # toes point toward the cat (direction of travel, +x): angle ~90
    steps = [
        (352, 872, 96, 1.15), (420, 908, 84, 1.15), (486, 874, 96, 1.2),
        (550, 910, 84, 1.2), (608, 876, 94, 1.25), (652, 912, 86, 1.3),
    ]
    for i, (x, y, ang, sc_) in enumerate(steps):
        pawprint(sc, x, y, ang, sc_, alpha=248 - i * 3)


def draw_cat(sc):
    cx = 712
    # tail curled neatly around the side, tip cream
    sc.arc(cx + 128, 838, 108, 66, -30, 205, CAT, 34)
    sc.ell(cx + 222, 796, 22, 22, CAT_CREAM)
    # haunches + upright body
    sc.ell(cx, 856, 142, 84, CAT)
    sc.poly([(cx - 108, 880), (cx - 78, 560), (cx + 78, 560), (cx + 108, 880)],
            CAT)
    sc.ell(cx, 566, 80, 42, CAT)
    # cream chest
    sc.ell(cx, 690, 56, 118, CAT_CREAM)
    # front legs straight down, paws together (choirboy)
    sc.rect(cx - 44, 720, cx - 8, 884, CAT, radius=16)
    sc.rect(cx + 8, 720, cx + 44, 884, CAT, radius=16)
    # left paw clean cream; right paw dusted in flour (the tell)
    sc.ell(cx - 26, 894, 30, 17, CAT_CREAM)
    sc.ell(cx + 26, 894, 30, 17, FLOUR)
    for dx in (-12, 0, 12):
        sc.line([(cx - 26 + dx, 884), (cx - 26 + dx, 898)], CAT_DARK, 3)
        sc.line([(cx + 26 + dx, 884), (cx + 26 + dx, 898)], (214, 206, 190), 3)
    # flour dusting up the guilty leg
    for sx, sy, r in [(cx + 18, 862, 9), (cx + 34, 840, 7), (cx + 22, 818, 5)]:
        sc.ell(sx, sy, r, r * 0.8, FLOUR + (215,))
    # head
    hy = 452
    # ears
    sc.poly([(cx - 92, hy - 52), (cx - 108, hy - 158), (cx - 28, hy - 96)], CAT)
    sc.poly([(cx + 92, hy - 52), (cx + 108, hy - 158), (cx + 28, hy - 96)], CAT)
    sc.poly([(cx - 84, hy - 74), (cx - 94, hy - 134), (cx - 44, hy - 94)],
            (248, 178, 178))
    sc.poly([(cx + 84, hy - 74), (cx + 94, hy - 134), (cx + 44, hy - 94)],
            (248, 178, 178))
    sc.ell(cx, hy, 112, 98, CAT)
    # forehead stripes
    for dx in (-34, 0, 34):
        sc.line([(cx + dx, hy - 92), (cx + dx, hy - 62)], CAT_DARK, 8)
    # cream muzzle
    sc.ell(cx, hy + 44, 58, 40, CAT_CREAM)
    # serene half-closed eyes: calm downward arcs
    sc.arc(cx - 46, hy - 6, 24, 18, 15, 165, INK, 7)
    sc.arc(cx + 46, hy - 6, 24, 18, 15, 165, INK, 7)
    # tiny nose + smug little smile
    sc.poly([(cx - 11, hy + 26), (cx + 11, hy + 26), (cx, hy + 40)],
            (232, 120, 130))
    sc.arc(cx - 14, hy + 36, 15, 12, 10, 150, INK, 5)
    sc.arc(cx + 14, hy + 36, 15, 12, 30, 170, INK, 5)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in [(30, -8), (44, 2), (58, 12)]:
            sc.line([(cx + sgn * 52, hy + dy),
                     (cx + sgn * 138, hy + dy + tilt)],
                    (250, 244, 230, 220), 4)
    # blush of innocence
    sc.ell(cx - 76, hy + 34, 18, 11, (248, 160, 150, 150))
    sc.ell(cx + 76, hy + 34, 18, 11, (248, 160, 150, 150))
    # halo, floating, glowing
    halo = Image.new("RGBA", sc.img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(cx - 74, hy - 196, cx + 74, hy - 156),
               outline=HALO + (255,), width=c(13))
    glow = halo.filter(ImageFilter.GaussianBlur(c(10)))
    sc.img.paste(Image.alpha_composite(
        Image.alpha_composite(sc.img.convert("RGBA"), glow), halo)
        .convert("RGB"), (0, 0))
    sc.d = ImageDraw.Draw(sc.img, "RGBA")


def vignette(img):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-W * S * 0.30, -W * S * 0.30, W * S * 1.30, W * S * 1.30],
               fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(W * S * 0.09))
    dark = Image.new("RGB", img.size, (8, 8, 20))
    return Image.composite(img, dark, mask)


def render():
    sc = Scene()
    draw_room(sc)
    draw_spotlight(sc)
    draw_crime_scene(sc)
    draw_trail(sc)
    draw_cat(sc)
    img = vignette(sc.img)
    return img.resize((W, W), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = render()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    size = os.path.getsize(path)
    assert img.size == (1024, 1024), img.size
    assert size <= 1024 * 1024, size
    print(f"wrote {path}: {img.size[0]}x{img.size[1]} PNG, {size} bytes")


if __name__ == "__main__":
    main()
