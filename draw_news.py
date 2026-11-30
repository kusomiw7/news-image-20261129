"""The World in One Day -- Sunday 29 November 2026.

Draws a newspaper front page that sums up the world's news of
29 November 2026 and writes it to /output/entry.png.

No network, no randomness, no clock: the same input always produces
the same bytes, so two runs write identical files.

Run:  python3 draw_news.py  (writes entry.png beside itself, or to
                               $MAKEFUN_OUTPUT_DIR when that is set)
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or HERE

W, H = 1024, 1024
PAPER = (247, 243, 234)      # warm newsprint
INK = (18, 18, 18)
RED = (178, 34, 34)
GOLD = (197, 160, 40)
BLUE = (28, 68, 128)
GREY = (90, 88, 82)


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", name), size)


def serif_b(s):
    return font("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return font("DejaVuSerif.ttf", s)


def sans_b(s):
    return font("DejaVuSans-Bold.ttf", s)


def sans(s):
    return font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w.
    Explicit newlines in the text force line breaks."""
    lines = []
    for segment in text.split("\n"):
        cur = ""
        for word in segment.split(" "):
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def kicker(draw, x, y, text, color=RED):
    draw.text((x, y), text, font=sans_b(23), fill=color)
    return y + 32


def rule(draw, x, y, w, color=INK, width=2):
    draw.line([(x, y), (x + w, y)], fill=color, width=width)


def spain_flag(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    draw.rectangle([x + 2, y + 2, x + w - 2, y + h // 4], fill=(170, 21, 27))
    draw.rectangle([x + 2, y + h // 4, x + w - 2, y + 3 * h // 4],
                   fill=(241, 191, 0))
    draw.rectangle([x + 2, y + 3 * h // 4, x + w - 2, y + h - 2],
                   fill=(170, 21, 27))


def taiwan_flag(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(254, 0, 0), outline=INK, width=2)
    cw, ch = w // 2, h // 2
    draw.rectangle([x + 2, y + 2, x + cw, y + ch], fill=(0, 0, 149))
    cx, cy, r = x + cw // 2, y + ch // 2, ch // 4
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    draw.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2],
                 fill=(0, 0, 149))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -----------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=INK)
    d.text((W // 2, 26), "THE WORLD IN ONE DAY",
           font=serif_b(64), fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, 104), "SUNDAY  29  NOVEMBER  2026",
           font=sans_b(30), fill=GOLD, anchor="ma")
    d.rectangle([0, 148, W, 156], fill=RED)

    # ---- Lead story: Spain (left, x 36..636) -------------------------
    # Layout flows downward: each block returns its end y, and the next
    # band starts below the taller of the two top columns.
    x, y = 36, 174
    col_w = 600
    y = kicker(d, x, y, "SPAIN  •  SNAP ELECTION")
    y = para(d, x, y, "SPAIN SWINGS RIGHT", serif_b(44), col_w, 52)
    y = para(d, x, y + 4,
             "PP and Vox win a majority; Sánchez concedes after eight years.",
             serif(28), col_w, 38)
    y = para(d, x, y + 8,
             "The People's Party took 133 seats and Vox 52 — 185 together, "
             "past the 176 needed to govern. Turnout neared 80%, a "
             "four-decade high. Feijóo will lead the first government "
             "with the far right since democracy returned.",
             sans(24), col_w, 32, color=(40, 40, 40))
    flag_y = y + 12
    spain_flag(d, x, flag_y, 132, 70)
    d.text((x + 148, flag_y + 2), "MADRID —",
           font=sans_b(23), fill=INK)
    end1 = para(d, x + 148, flag_y + 32,
                "A snap vote fought on housing and the cost of living.",
                sans(21), col_w - 148, 29, color=GREY)
    lead_end = max(flag_y + 70, end1)

    # ---- Right column: Taiwan (x 676..988) ---------------------------
    rule(d, 656, 174, 2, color=GREY, width=2)
    rx = 676
    ry = kicker(d, rx, 174, "TAIWAN  •  REFERENDUM", color=BLUE)
    ry = para(d, rx, ry, "TAIWAN VOTES NUCLEAR BACK", serif_b(30), 312, 36)
    ry = para(d, rx, ry + 4,
              "Voters end the nuclear-free policy: 7.4m vote yes, "
              "reopening the door to atomic power.",
              serif(26), 312, 35)
    taiwan_flag(d, rx, ry + 12, 118, 66)
    taiwan_end = para(d, rx, ry + 90,
                      "DPP gains locally; KMT holds Taipei.",
                      sans(23), 312, 31, color=(40, 40, 40))

    # ---- Middle band: three stories ----------------------------------
    mid_y = max(lead_end, taiwan_end) + 18
    rule(d, 36, mid_y, 952, color=INK, width=3)
    d.text((36, mid_y + 12), "THE DAY IN BRIEF", font=sans_b(25), fill=INK)
    cols = [
        ("MIDDLE EAST", RED, "RIYADH UNDER FIRE",
         "Houthis claim a Jeddah attack; the coalition says it stopped "
         "three missiles. Pakistan sends troops."),
        ("UKRAINE WAR", RED, "DRONE WAR ESCALATES",
         "Russia says it downed 1,246 Ukrainian drones in one night; "
         "strikes kill at least 10."),
        ("MYANMAR", RED, "STRIKES KILL 70 CIVILIANS",
         "Military airstrikes kill more than 70 civilians in three days, "
         "hitting a wedding and a school."),
    ]
    cx = 36
    mid_end = mid_y
    for tag, color, head, body in cols:
        kicker(d, cx, mid_y + 44, tag, color=color)
        hy = para(d, cx, mid_y + 74, head, serif_b(24), 300, 28)
        end = para(d, cx, hy + 4, body, sans(22), 300, 27,
                   color=(40, 40, 40))
        mid_end = max(mid_end, end)
        cx += 328

    # ---- Bottom strip -------------------------------------------------
    bot_y = mid_end + 14
    rule(d, 36, bot_y, 952, color=INK, width=2)
    d.text((36, bot_y + 10), "ALSO ON 29 NOVEMBER 2026",
           font=sans_b(21), fill=INK)
    para(d, 36, bot_y + 36,
         "Switzerland eases arms-export rules  •  2,000 migrants reach "
         "Crete by boat  •  Mike Love dies at 85  •  Biggest US bank "
         "failure since 2024  •  Los Angeles quake, magnitude 5.0.",
         sans(20), 952, 26, color=GREY)
    d.text((W // 2, 1002), "—  THE WORLD IN ONE IMAGE  —",
           font=sans_b(16), fill=GREY, anchor="ma")

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "entry.png")
    img = build()
    img.save(out, format="PNG", optimize=True)
    os.chmod(out, 0o644)
    print("wrote", out, os.path.getsize(out), "bytes",
          img.size[0], "x", img.size[1])


if __name__ == "__main__":
    main()
