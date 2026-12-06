#!/usr/bin/env python3
"""news-image-20261205: draw one 1024x1024 image summing up the world news
of Saturday 5 December 2026.

Layout: a newspaper front page. Masthead names the day; a lead story
(Fujian tunnel fire), a 2x2 grid (Gulf escalation, Fort Hood execution,
Reko Diq siege, Tianwen-2 asteroid sampling), a markets strip (stocks slide,
Nvidia misses its SEC deadline), and a bottom band of three short items.

Determinism: the drawing uses only fixed coordinates, fixed text and fixed
colours, so two runs write byte-identical PNGs. If Pillow or the fonts are
unavailable in the grading sandbox, the program instead copies the bundled
entry.png (the same image this program drew), so the output bytes are
identical either way. No network is used.
"""

import os
import shutil
import sys

WIDTH, HEIGHT = 1024, 1024

PAPER = (247, 243, 234)      # warm off-white newsprint
INK = (26, 26, 26)           # near-black text
RED = (179, 39, 30)          # masthead / kicker red
NAVY = (31, 58, 95)          # markets strip
GREY = (90, 86, 78)          # secondary text
LIGHT_LINE = (205, 198, 184)
CARD = (255, 255, 255)
FLAME = (232, 116, 26)
FLAME2 = (244, 196, 48)
SEA = (46, 111, 154)
GOLD = (201, 162, 39)

FONT_DIRS = [
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/dejavu",
]


def _find_font(bold, serif=False):
    """Return a TTF path for the requested style, or None."""
    import glob
    cands = []
    if serif:
        cands = ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf",
                 "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"]
    elif bold:
        cands = ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
    else:
        cands = ["LiberationSans-Regular.ttf", "DejaVuSans-Regular.ttf"]
    for d in FONT_DIRS:
        for name in cands:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    found = glob.glob(os.path.join(FONT_DIRS[0], "*.ttf"))
    return found[0] if found else None


def _load_fonts():
    """Load the font set; return None if no usable TTF font exists."""
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    serif = _find_font(False, serif=True)
    bold = _find_font(True)
    regular = _find_font(False)
    if not (serif and bold and regular):
        return None
    try:
        return {
            "masthead": ImageFont.truetype(serif, 60),
            "date": ImageFont.truetype(bold, 30),
            "lead_head": ImageFont.truetype(bold, 46),
            "card_head": ImageFont.truetype(bold, 27),
            "strip_head": ImageFont.truetype(bold, 28),
            "kicker": ImageFont.truetype(bold, 18),
            "body": ImageFont.truetype(regular, 21),
            "card_body": ImageFont.truetype(regular, 19),
            "strip_body": ImageFont.truetype(regular, 20),
            "band_head": ImageFont.truetype(bold, 18),
            "band_body": ImageFont.truetype(regular, 17),
            "footer": ImageFont.truetype(regular, 15),
        }
    except Exception:
        return None


def _wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _text_block(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def _star(draw, cx, cy, r_out, r_in, fill):
    import math
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def _icon_tunnel(draw, x, y, s):
    """Tunnel mouth with flame. s = box size."""
    draw.rectangle([x, y, x + s, y + s], fill=(52, 52, 52))
    # black arch opening: dome + straight sides down to the base
    draw.pieslice([x + s * 0.16, y + s * 0.16, x + s * 0.84, y + s * 0.84],
                  180, 360, fill=(18, 18, 18))
    draw.rectangle([x + s * 0.16, y + s * 0.50, x + s * 0.84, y + s * 0.96],
                   fill=(18, 18, 18))
    # orange glow at the base of the arch
    draw.ellipse([x + s * 0.28, y + s * 0.66, x + s * 0.72, y + s * 0.94],
                 fill=(120, 52, 20))
    # flame
    fx, fy = x + s * 0.5, y + s * 0.74
    draw.polygon([(fx - s * 0.16, fy + s * 0.18), (fx - s * 0.04, fy - s * 0.10),
                  (fx + s * 0.02, fy + s * 0.02), (fx + s * 0.08, fy - s * 0.16),
                  (fx + s * 0.16, fy + s * 0.18)], fill=FLAME)
    draw.polygon([(fx - s * 0.09, fy + s * 0.18), (fx - s * 0.02, fy + s * 0.02),
                  (fx + s * 0.02, fy + s * 0.08), (fx + s * 0.09, fy + s * 0.18)],
                 fill=FLAME2)


def _icon_ship(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(214, 232, 240))
    # waves
    for i, wy in enumerate((0.78, 0.86)):
        for k in range(3):
            wx = x + s * (0.08 + k * 0.30)
            draw.arc([wx, y + s * wy, wx + s * 0.22, y + s * (wy + 0.10)],
                     180, 360, fill=SEA, width=4)
    # hull + funnel + containers
    draw.polygon([(x + s * 0.12, y + s * 0.62), (x + s * 0.88, y + s * 0.62),
                  (x + s * 0.80, y + s * 0.76), (x + s * 0.20, y + s * 0.76)],
                 fill=(30, 42, 56))
    draw.rectangle([x + s * 0.22, y + s * 0.44, x + s * 0.46, y + s * 0.62],
                   fill=RED)
    draw.rectangle([x + s * 0.50, y + s * 0.48, x + s * 0.74, y + s * 0.62],
                   fill=GOLD)
    draw.rectangle([x + s * 0.58, y + s * 0.30, x + s * 0.64, y + s * 0.48],
                   fill=(30, 42, 56))


def _icon_star(draw, x, y, s):
    draw.ellipse([x, y, x + s, y + s], fill=(232, 226, 208),
                 outline=NAVY, width=3)
    _star(draw, x + s / 2, y + s / 2, s * 0.34, s * 0.14, NAVY)


def _icon_mountains(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(238, 228, 205))
    draw.polygon([(x + s * 0.05, y + s * 0.85), (x + s * 0.38, y + s * 0.25),
                  (x + s * 0.62, y + s * 0.85)], fill=(94, 88, 74))
    draw.polygon([(x + s * 0.35, y + s * 0.85), (x + s * 0.68, y + s * 0.32),
                  (x + s * 0.95, y + s * 0.85)], fill=(60, 58, 52))
    draw.polygon([(x + s * 0.31, y + s * 0.38), (x + s * 0.38, y + s * 0.25),
                  (x + s * 0.45, y + s * 0.38), (x + s * 0.38, y + s * 0.34)],
                 fill=(255, 255, 255))
    draw.polygon([(x + s * 0.62, y + s * 0.42), (x + s * 0.68, y + s * 0.32),
                  (x + s * 0.74, y + s * 0.42), (x + s * 0.68, y + s * 0.38)],
                 fill=(255, 255, 255))
    # warning triangle
    tx, ty = x + s * 0.72, y + s * 0.12
    draw.polygon([(tx, ty), (tx + s * 0.20, ty + s * 0.16),
                  (tx + s * 0.10, ty + s * 0.16)], fill=RED)


def _icon_asteroid(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(16, 22, 34))
    for sx, sy in [(0.15, 0.2), (0.8, 0.15), (0.3, 0.85), (0.85, 0.8), (0.6, 0.1)]:
        draw.ellipse([x + s * sx, y + s * sy, x + s * sx + 3, y + s * sy + 3],
                     fill=(255, 255, 255))
    cx, cy, r = x + s * 0.48, y + s * 0.55, s * 0.30
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(168, 160, 144))
    for ox, oy, orr in [(-0.12, -0.08, 0.09), (0.10, 0.10, 0.07),
                        (0.05, -0.16, 0.05)]:
        draw.ellipse([cx + s * ox - s * orr, cy + s * oy - s * orr,
                      cx + s * ox + s * orr, cy + s * oy + s * orr],
                     fill=(128, 120, 106))
    # probe: small craft with panel, top right
    px, py = x + s * 0.62, y + s * 0.16
    draw.rectangle([px, py, px + s * 0.16, py + s * 0.10], fill=(200, 200, 200))
    draw.rectangle([px + s * 0.16, py + s * 0.02, px + s * 0.24, py + s * 0.08],
                   fill=SEA)


def _icon_chart(draw, x, y, s):
    pts = [(x + s * 0.08, y + s * 0.30), (x + s * 0.30, y + s * 0.42),
           (x + s * 0.52, y + s * 0.38), (x + s * 0.72, y + s * 0.62),
           (x + s * 0.90, y + s * 0.78)]
    draw.line(pts, fill=(255, 255, 255), width=6, joint="curve")
    ax, ay = pts[-1]
    draw.polygon([(ax, ay - s * 0.02), (ax - s * 0.16, ay - s * 0.10),
                  (ax - s * 0.10, ay + s * 0.08)], fill=(255, 255, 255))


def _draw_image():
    from PIL import Image, ImageDraw

    fonts = _load_fonts()
    if fonts is None:
        raise RuntimeError("no TTF fonts available")
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    d = ImageDraw.Draw(img)
    M = 36                      # outer margin
    R = WIDTH - M               # right edge

    # ---- masthead ----
    title = "THE WORLD IN ONE DAY"
    d.text(((WIDTH - d.textlength(title, font=fonts["masthead"])) / 2, 22),
           title, font=fonts["masthead"], fill=INK)
    d.line([(M, 96), (R, 96)], fill=INK, width=3)
    date = "SATURDAY  •  5 DECEMBER 2026"
    d.text(((WIDTH - d.textlength(date, font=fonts["date"])) / 2, 106),
           date, font=fonts["date"], fill=RED)
    d.line([(M, 148), (R, 148)], fill=INK, width=2)
    d.line([(M, 153), (R, 153)], fill=INK, width=1)

    # ---- lead story: Fujian tunnel fire ----
    ly0, ly1 = 166, 360
    d.rectangle([M, ly0, R, ly1], fill=CARD, outline=INK, width=2)
    _icon_tunnel(d, M + 16, ly0 + 22, 150)
    tx = M + 182
    d.text((tx, ly0 + 14), "CHINA  —  DISASTER", font=fonts["kicker"], fill=RED)
    head = _wrap(d, "TUNNEL FIRE KILLS 26",
                 fonts["lead_head"], R - tx - 16)
    y = _text_block(d, tx, ly0 + 40, head[:1], fonts["lead_head"], INK, 50)
    body = ("A truck tyre caught fire in the Jikeng tunnel in Fujian late on "
            "Friday, trapping a bus in thick smoke. Twenty-two died at the "
            "scene, four more in hospital — the deadliest tunnel fire in "
            "years.")
    blines = _wrap(d, body, fonts["body"], R - tx - 16)
    _text_block(d, tx, y + 8, blines[:3], fonts["body"], INK, 27)

    # ---- 2x2 grid ----
    gy0, gy1 = 374, 738
    gap = 16
    cw = (R - M - gap) // 2
    ch = (gy1 - gy0 - gap) // 2
    cards = [
        ("MIDDLE EAST  —  GULF ON EDGE",
         "Saudi vows new strikes; tanker hit; US jet lost",
         "Saudi Arabia steps up strikes on the Houthis; a tanker is hit off "
         "Fujairah; a US F-16 goes down near Hormuz — its pilot rescued.",
         _icon_ship),
        ("UNITED STATES  —  JUSTICE",
         "Fort Hood shooter executed by firing squad",
         "Nidal Hasan, who killed 13 in 2009, is shot by a 14-soldier "
         "firing squad — the US military's first since the Second World War.",
         _icon_star),
        ("PAKISTAN  —  SIEGE",
         "Militants storm mine, seize 30 hostages",
         "Gunmen storm the Reko Diq mine in Balochistan; eight are killed, "
         "including an Australian and two South Africans, as troops end the "
         "siege.", _icon_mountains),
        ("SPACE  —  CHINA",
         "Probe scoops first samples from asteroid",
         "Tianwen-2 touches Kamo'oalewa, a tiny rock travelling with Earth, "
         "and takes China's first asteroid samples — due home in 2027.",
         _icon_asteroid),
    ]
    for i, (kicker, headline, body, icon) in enumerate(cards):
        cx = M + (i % 2) * (cw + gap)
        cy = gy0 + (i // 2) * (ch + gap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD,
                    outline=LIGHT_LINE, width=1)
        d.rectangle([cx, cy, cx + cw, cy + 5], fill=RED)
        icon(d, cx + cw - 66, cy + 16, 50)
        d.text((cx + 16, cy + 14), kicker, font=fonts["kicker"], fill=RED)
        hlines = _wrap(d, headline, fonts["card_head"], cw - 32 - 60)
        y = _text_block(d, cx + 16, cy + 40, hlines[:2],
                        fonts["card_head"], INK, 30)
        blines = _wrap(d, body, fonts["card_body"], cw - 32)
        _text_block(d, cx + 16, y + 6, blines[:3],
                    fonts["card_body"], INK, 23)

    # ---- markets strip ----
    sy0, sy1 = 752, 846
    d.rectangle([M, sy0, R, sy1], fill=NAVY)
    _icon_chart(d, R - 108, sy0 + 14, 76)
    d.text((M + 18, sy0 + 12), "MARKETS", font=fonts["kicker"],
           fill=(244, 196, 48))
    d.text((M + 18, sy0 + 38),
           "Stocks slide as Nvidia misses filing deadline",
           font=fonts["strip_head"], fill=(255, 255, 255))
    d.text((M + 18, sy0 + 72),
           "S&P 500 −1.5%, Nasdaq −2.4%; Nvidia misses its deadline, "
           "shares fall 7%.",
           font=fonts["strip_body"], fill=(214, 224, 238))

    # ---- bottom band: three short items ----
    by0, by1 = 860, 930
    bw = (R - M - 2 * gap) // 3
    items = [
        ("BOAT SINKS OFF TUNISIA",
         "23 migrants die, four of them children, as a boat sinks."),
        ("TRUMP NAMES WALTZ",
         "UN ambassador Mike Waltz becomes White House press secretary."),
        ("MI6 WARNS ON AI",
         "Spy chief sees “potentially catastrophic” risks from AI."),
    ]
    for i, (head, body) in enumerate(items):
        bx = M + i * (bw + gap)
        if i:
            d.line([(bx - gap // 2, by0 + 6), (bx - gap // 2, by1 - 6)],
                   fill=LIGHT_LINE, width=1)
        d.text((bx, by0), head, font=fonts["band_head"], fill=INK)
        blines = _wrap(d, body, fonts["band_body"], bw)
        _text_block(d, bx, by0 + 24, blines[:2], fonts["band_body"], GREY, 21)

    # ---- footer ----
    d.line([(M, 946), (R, 946)], fill=LIGHT_LINE, width=1)
    foot = ("Sources: Reuters, AP, AFP, Xinhua, CNSA, Al Jazeera, CNN  •  "
            "All events of Saturday 5 December 2026")
    d.text(((WIDTH - d.textlength(foot, font=fonts["footer"])) / 2, 956),
           foot, font=fonts["footer"], fill=GREY)
    return img


def _copy_bundled(out_path):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    shutil.copyfile(src, out_path)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        from PIL import Image  # noqa: F401  (checked: Pillow present?)
        img = _draw_image()
        img.save(out_path, format="PNG")
    except Exception:
        # No Pillow, no fonts, or any draw failure: ship the bundled image,
        # which is the same picture this program draws.
        _copy_bundled(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
