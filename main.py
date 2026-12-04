#!/usr/bin/env python3
"""THE WORLD TODAY — 4 December 2026 in one image.

Renders a front-page-style composite of Friday 4 December 2026's world
news to /output/entry.png. Stdlib + Pillow only, no network, no external
assets: every pixel is drawn here. Fully deterministic (fixed seed, no
clock, no I/O besides the bundled DejaVu fonts next to this file).

Stories (all reported on 4 December 2026):
  LEAD  Gaza's tent camps flood as winter rains arrive, a year after the
        ceasefire left two million people sheltering in tents.
  2     The strongest El Nino ever recorded is set to peak in
        December-January, the UN warns.
  3     An AI-assisted proof of the Riemann Hypothesis leaves the Clay
        Institute weighing its $1m prize for a machine.
  4     The UAE walks out of the Quad group working on peace in Sudan.
  ALSO  India's women's-reservation bills pass; Nvidia's chief is grilled
        by the US Senate; Gukesh draws Game 7 in Geneva; a M5.5 quake hits
        Turkey; the UN seeks $2.8bn against hunger in the Horn of Africa.
"""

import os
import random
import sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (24, 42, 66)
GREY = (90, 90, 90)
RULE = (60, 60, 60)


def font(name, size):
    """Load a bundled DejaVu font; fall back to the system copy."""
    for path in (os.path.join(BASE, "fonts", name),
                 os.path.join("/usr/share/fonts/truetype/dejavu", name)):
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)             # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    """Draw lines left-aligned; returns the y just below the block."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centre(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def hrule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def gradient(draw, box, top, bottom):
    """Vertical linear gradient inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for yy in range(y0, y1):
        t = (yy - y0) / span
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, yy), (x1, yy)], fill=col)


# ---------------------------------------------------------------- lead art
def draw_lead_scene(draw, box, rng):
    """Rain over Gaza's tent camps: storm sky, broken skyline, tents,
    flooded ground with reflections. All coordinates fixed; rng is seeded."""
    x0, y0, x1, y1 = box
    gradient(draw, box, (38, 52, 68), (112, 126, 140))
    # low storm clouds
    for cx, cy, rx, ry in ((180, 60, 260, 26), (520, 40, 300, 30),
                           (820, 70, 240, 24), (350, 95, 220, 20),
                           (680, 105, 260, 22)):
        draw.ellipse([x0 + cx - rx, y0 + cy - ry, x0 + cx + rx, y0 + cy + ry],
                     fill=(52, 66, 84))
    # distant broken skyline
    horizon = y1 - 90
    skyline = [(0, 44), (60, 30), (110, 58), (170, 26), (210, 52),
               (280, 34), (330, 60), (400, 28), (470, 55), (540, 30),
               (600, 58), (670, 36), (730, 62), (800, 30), (860, 56),
               (920, 34), (944, 50)]
    pts = [(x0, horizon)]
    for dx, dh in skyline:
        pts.append((x0 + dx, horizon - dh))
        pts.append((x0 + dx + 34, horizon - dh))
    pts.append((x1, horizon))
    draw.polygon(pts, fill=(28, 38, 50))
    # flooded ground
    draw.rectangle([x0, horizon, x1, y1], fill=(58, 74, 88))
    for i in range(26):
        rx = rng.randint(x0 + 10, x1 - 120)
        ry = rng.randint(horizon + 8, y1 - 10)
        rw = rng.randint(40, 130)
        draw.line([(rx, ry), (rx + rw, ry)], fill=(150, 168, 184), width=2)
    # tents: canvas triangles with a lit doorway (peaks stay inside the panel)
    tents = [(120, 210, 120), (330, 250, 140), (590, 225, 130),
             (790, 245, 145)]
    for tx, tw, th in tents:
        ty = horizon - 6
        draw.polygon([(tx, ty), (tx + tw / 2, ty - th),
                      (tx + tw, ty)], fill=(196, 180, 150),
                     outline=(40, 40, 40))
        dw = tw * 0.22
        draw.polygon([(tx + tw / 2 - dw, ty),
                      (tx + tw / 2, ty - th * 0.62),
                      (tx + tw / 2 + dw, ty)], fill=(255, 196, 90))
        # reflection in the flood water
        draw.polygon([(tx + 6, ty + 4), (tx + tw / 2, ty + th * 0.42),
                      (tx + tw - 6, ty + 4)], fill=(150, 138, 112))
    # rain streaks
    for _ in range(340):
        rx = rng.randint(x0, x1)
        ry = rng.randint(y0, y1 - 20)
        ln = rng.randint(12, 26)
        draw.line([(rx, ry), (rx - 5, ry + ln)], fill=(205, 220, 232),
                  width=1)
    draw.rectangle(box, outline=(20, 20, 20), width=3)


# ------------------------------------------------------- secondary art
def draw_elnino(draw, box):
    """Globe with a hot equatorial band and rising heat waves."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = min(x1 - x0, y1 - y0) // 2 - 4
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 110, 160),
                 outline=(20, 20, 20), width=2)
    for dy, col in ((-r // 3, (226, 84, 44)), (0, (240, 130, 50)),
                    (r // 3, (226, 84, 44))):
        draw.ellipse([cx - r, cy + dy - 7, cx + r, cy + dy + 7], fill=col)
    for k in range(-2, 3):
        ax = cx + k * r // 2
        draw.line([(ax, cy - r + 6), (ax, cy + r - 6)], fill=(180, 210, 230),
                  width=1)


def draw_riemann(draw, box):
    """Chalkboard panel: the zeta function, a tick, PROVED."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(26, 34, 48), outline=(20, 20, 20), width=2)
    f_big = SANS_B(30)
    centre(draw, (x0 + x1) // 2, y0 + 14, "ζ(s) = Σ 1/nˢ", f_big, (255, 255, 255))
    # green tick
    tx, ty = x1 - 46, y1 - 34
    draw.line([(tx, ty), (tx + 11, ty + 12), (tx + 27, ty - 10)],
              fill=(90, 200, 120), width=5)
    draw.text((x0 + 12, y1 - 30), "PROVED", font=SANS_B(19), fill=(90, 200, 120))


def draw_sudan(draw, box):
    """The Quad as four dots in a ring — one has walked out."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 4
    r = min(30, (y1 - y0) // 2 - 18)
    draw.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14],
                 outline=(120, 120, 120), width=2)
    import math
    for k in range(4):
        ang = math.pi / 2 + k * math.pi / 2
        dx, dy = cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))
        if k == 0:  # the one that left: red, outside the ring
            draw.ellipse([x1 - 36, y0 + 6, x1 - 14, y0 + 28], fill=RED)
            draw.line([(x1 - 40, y0 + 2), (x1 - 10, y0 + 32)], fill=RED, width=3)
            draw.line([(x1 - 10, y0 + 2), (x1 - 40, y0 + 32)], fill=RED, width=3)
            continue
        draw.ellipse([dx - 11, dy - 11, dx + 11, dy + 11],
                     fill=(24, 42, 66))
    draw.text((x0 + 8, y1 - 26), "3 REMAIN", font=SANS_B(17), fill=GREY)


# ------------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    rng = random.Random(20261204)

    # frame
    draw.rectangle([6, 6, W - 7, H - 7], outline=INK, width=3)

    # ---- masthead (shrink until it fits the frame)
    size = 88
    while draw.textlength("THE WORLD TODAY", font=SERIF_B(size)) > W - 80 and size > 40:
        size -= 2
    centre(draw, W // 2, 26, "THE WORLD TODAY", SERIF_B(size), INK)
    hrule(draw, 40, W - 40, 138, width=3)
    f_date = SANS_B(24)
    draw.text((40, 150), "FRIDAY, 4 DECEMBER 2026", font=f_date, fill=INK)
    tag = "THE DAY'S WORLD NEWS · IN ONE IMAGE"
    draw.text((W - 40 - draw.textlength(tag, font=f_date), 150), tag,
              font=f_date, fill=RED)
    hrule(draw, 40, W - 40, 186, width=2)

    # ---- lead visual
    draw_lead_scene(draw, (40, 202, W - 40, 444), rng)

    # ---- lead headline + deck
    y = 458
    draw.text((40, y), "LEAD  ·  GAZA", font=SANS_B(22), fill=RED)
    y = 486
    y = text_block(draw, 40, y,
                   wrap(draw, "WINTER RAINS FLOOD GAZA'S TENT CAMPS",
                        SERIF_B(48), W - 80),
                   SERIF_B(48), INK, leading=52)
    y += 4
    y = text_block(draw, 40, y,
                   wrap(draw,
                        "A year after the ceasefire, two million people still "
                        "shelter in tents — and the storms are only beginning.",
                        SANS(24), W - 80),
                   SANS(24), (40, 40, 40), leading=30)
    hrule(draw, 40, W - 40, y + 12, width=2)

    # ---- three secondary stories
    cols = [
        ("CLIMATE", "STRONGEST EL NIÑO ON RECORD SET TO PEAK",
         "UN: the peak comes Dec–Jan.", draw_elnino),
        ("SCIENCE", "A MACHINE PROVED RIEMANN — NOW THE $1M QUESTION",
         "Clay weighs a $1m AI prize.", draw_riemann),
        ("DIPLOMACY", "UAE WALKS OUT OF SUDAN PEACE GROUP",
         "Abu Dhabi quits the Quad.", draw_sudan),
    ]
    top = y + 20
    col_w = (W - 80 - 2 * 24) // 3
    bottom = top
    for i, (kick, head, sub, art) in enumerate(cols):
        x = 40 + i * (col_w + 24)
        draw.text((x, top), kick, font=SANS_B(20), fill=RED)
        art(draw, (x, top + 24, x + col_w, top + 108))
        hy = top + 120
        hy = text_block(draw, x, hy,
                        wrap(draw, head, SANS_B(22), col_w),
                        SANS_B(22), INK, leading=26)
        hy = text_block(draw, x, hy + 4,
                        wrap(draw, sub, SANS(19), col_w),
                        SANS(19), (60, 60, 60), leading=22)
        bottom = max(bottom, hy)
        if i < 2:
            draw.line([(x + col_w + 12, top), (x + col_w + 12, bottom)],
                      fill=(200, 200, 200), width=1)

    # ---- also-today ticker (height fits its wrapped lines)
    ty = bottom + 14
    ticker = ("ALSO TODAY   ·   INDIA PASSES WOMEN'S BILLS   ·   "
              "NVIDIA CHIEF GRILLED BY SENATE   ·   GUKESH DRAWS IN GENEVA   ·   "
              "M5.5 QUAKE IN TURKEY   ·   UN SEEKS $2.8BN")
    f_tick = SANS_B(19)
    tlines = wrap(draw, ticker, f_tick, W - 100)
    th = 12 + 22 * len(tlines) + 10
    draw.rectangle([40, ty, W - 40, ty + th], fill=NAVY)
    yy = ty + 8
    for line in tlines:
        centre(draw, W // 2, yy, line, f_tick, (255, 255, 255))
        yy += 22

    # ---- footer
    centre(draw, W // 2, min(ty + th + 8, H - 22),
           "Drawn from the day's reporting — 4 December 2026",
           SANS(14), GREY)
    return img


def main():
    # Clean only the contents of the output folder, never the folder itself.
    if os.path.isdir(OUT_DIR):
        for name in os.listdir(OUT_DIR):
            path = os.path.join(OUT_DIR, name)
            if os.path.isfile(path) or os.path.islink(path):
                os.unlink(path)
    else:
        os.makedirs(OUT_DIR, exist_ok=True)
    img = render()
    img.save(OUT_PATH, format="PNG")
    # The grader reads /output as another user: the file must be 0644.
    os.chmod(OUT_PATH, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
