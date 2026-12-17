#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

A deterministic, flat PIL illustration: a tiny, frantic alarm clock tries
ringing, shouting, and a megaphone all at once, while an enormous orange cat
sleeps through every bit of it. No text is drawn anywhere in the image.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw

S = 2  # supersampling factor; final image is 1024x1024
W = H = 1024 * S


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def line(d, pts, fill, width=6):
    d.line([p(x, y) for x, y in pts], fill=fill, width=width * S, joint="curve")


def ellipse(d, xy, fill=None, outline=None, width=1):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=width * S)


def circle(d, cx, cy, r, fill=None, outline=None, width=1):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill, outline, width)


def rrect(d, xy, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box(*xy), radius=radius * S, fill=fill,
                        outline=outline, width=width * S)


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([p(x, y) for x, y in pts], fill=fill, outline=outline, width=width * S)


def arc(d, xy, start, end, fill, width=6):
    d.arc(box(*xy), start=start, end=end, fill=fill, width=width * S)


def star(d, cx, cy, r, fill, rot=-90):
    pts = []
    for i in range(8):
        ang = math.radians(rot + i * 45)
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(d, pts, fill=fill)


def drop(d, cx, cy, r, fill, tilt=0):
    """A sweat/tear drop leaning by `tilt` degrees."""
    pts = []
    for i in range(25):
        t = i / 24 * 2 * math.pi
        # teardrop: narrow at top, round at bottom
        x = math.sin(t) * r * (0.55 + 0.45 * (1 - math.cos(t)) / 2)
        y = -math.cos(t) * r * 1.35
        a = math.radians(tilt)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    poly(d, pts, fill=fill)


# Palette -----------------------------------------------------------------
INK = (43, 36, 64)
WALL_TOP = (38, 52, 92)
WALL_BOT = (63, 84, 138)
FLOOR = (92, 66, 92)
FLOOR_LINE = (76, 53, 78)
CREAM = (255, 243, 214)
SUN = (255, 205, 84)
RED = (232, 72, 72)
RED_DARK = (183, 44, 58)
GOLD = (255, 190, 64)
GOLD_DARK = (226, 146, 38)
ORANGE = (244, 141, 52)
ORANGE_DARK = (214, 102, 34)
ORANGE_LIGHT = (255, 190, 120)
PINK = (255, 150, 160)
TEAL = (64, 180, 178)
TEAL_DARK = (38, 138, 146)
PURPLE = (122, 96, 196)
BLUE_SOFT = (150, 205, 255)
WHITE = (255, 255, 255)


def background(d):
    # Wall: smooth vertical gradient in bands.
    for i in range(140):
        t = i / 139
        col = tuple(int(WALL_TOP[c] + (WALL_BOT[c] - WALL_TOP[c]) * t)
                    for c in range(3))
        y0 = i * 720 / 140
        d.rectangle(box(0, y0, 1024, y0 + 720 / 140 + 1), fill=col)
    # Floor.
    d.rectangle(box(0, 720, 1024, 1024), fill=FLOOR)
    for x in range(-200, 1200, 170):
        line(d, [(x, 1024), (x + 120, 720)], FLOOR_LINE, 5)
    line(d, [(0, 720), (1024, 720)], INK, 7)

    # Window with morning sun, top right: it is clearly wake-up time.
    rrect(d, (742, 62, 962, 302), 26, fill=(255, 224, 150), outline=INK, width=9)
    circle(d, 812, 138, 40, fill=SUN, outline=INK, width=7)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        line(d, [(812 + 52 * math.cos(a), 138 + 52 * math.sin(a)),
                 (812 + 68 * math.cos(a), 138 + 68 * math.sin(a))], GOLD_DARK, 8)
    # Rolling hills along the bottom of the window, clipped to the frame.
    for hcx, hrx, hry, col in [(822, 96, 60, (140, 205, 140)),
                               (922, 76, 44, (110, 190, 130))]:
        pts = [(min(954, max(750, hcx + hrx * math.cos(math.radians(a)))),
                302 - hry * math.sin(math.radians(a))) for a in range(180, -1, -10)]
        poly(d, pts, fill=col)
    line(d, [(880, 62), (880, 302)], INK, 8)
    line(d, [(742, 212), (962, 212)], INK, 8)
    # Curtains.
    poly(d, [(742, 62), (786, 62), (766, 302), (742, 302)], fill=PURPLE, outline=INK, width=6)
    poly(d, [(962, 62), (918, 62), (938, 302), (962, 302)], fill=PURPLE, outline=INK, width=6)
    rrect(d, (742, 62, 962, 302), 26, fill=None, outline=INK, width=9)

    # Framed fish picture on the wall: this is the cat's room, obviously.
    rrect(d, (452, 84, 648, 238), 14, fill=(255, 248, 230), outline=INK, width=9)
    ellipse(d, (492, 128, 596, 196), fill=TEAL, outline=INK, width=6)
    poly(d, [(590, 162), (630, 128), (630, 196)], fill=TEAL_DARK, outline=INK, width=6)
    circle(d, 522, 154, 7, fill=INK)
    arc(d, (540, 132, 584, 192), start=300, end=60, fill=INK, width=5)
    circle(d, 500, 112, 8, fill=None, outline=BLUE_SOFT, width=5)
    circle(d, 528, 104, 6, fill=None, outline=BLUE_SOFT, width=5)

    # A few quiet stars still fading on the wall.
    for cx, cy, r in [(120, 110, 16), (300, 70, 12), (520, 120, 14), (660, 66, 11)]:
        star(d, cx, cy, r, (255, 236, 170))

    # Big round rug / cushion the cat owns completely.
    ellipse(d, (300, 742, 1010, 972), fill=TEAL_DARK, outline=INK, width=8)
    ellipse(d, (338, 764, 972, 950), fill=TEAL)
    ellipse(d, (386, 788, 924, 928), fill=(92, 198, 192))


def cat(d):
    # Enormous sleeping body: a serene orange mountain.
    ellipse(d, (430, 470, 985, 880), fill=ORANGE, outline=INK, width=9)
    # Pale belly patch.
    ellipse(d, (600, 656, 892, 852), fill=ORANGE_LIGHT)
    # Back stripes.
    for x, y, ln in [(640, 505, 66), (735, 492, 74), (828, 512, 66), (905, 560, 54)]:
        line(d, [(x, y), (x - 14, y + ln)], ORANGE_DARK, 20)

    # Head resting low on the left side of the body, facing the alarm.
    # Ears first (behind head).
    poly(d, [(452, 500), (478, 402), (548, 468)], fill=ORANGE, outline=INK, width=8)
    poly(d, [(478, 482), (492, 434), (526, 472)], fill=PINK)
    poly(d, [(612, 452), (684, 392), (700, 496)], fill=ORANGE, outline=INK, width=8)
    poly(d, [(632, 460), (670, 424), (678, 482)], fill=PINK)
    circle(d, 572, 582, 138, fill=ORANGE, outline=INK, width=9)
    # Forehead stripes.
    for x in (528, 572, 616):
        line(d, [(x, 462), (x, 500)], ORANGE_DARK, 15)
    # Muzzle.
    ellipse(d, (478, 606, 666, 716), fill=ORANGE_LIGHT)
    # Closed, blissful eyes: two downward-curving arcs with sleepy lashes.
    arc(d, (470, 548, 540, 600), start=15, end=165, fill=INK, width=11)
    arc(d, (604, 548, 674, 600), start=15, end=165, fill=INK, width=11)
    for x0, y0, x1, y1 in [(486, 588, 476, 604), (524, 590, 520, 608),
                           (620, 590, 616, 608), (658, 588, 668, 604)]:
        line(d, [(x0, y0), (x1, y1)], INK, 7)
    # Tiny nose and contented mouth, tongue tip poking out in deep sleep.
    poly(d, [(556, 626), (588, 626), (572, 644)], fill=(226, 96, 110), outline=INK, width=5)
    arc(d, (540, 632, 574, 664), start=20, end=150, fill=INK, width=7)
    arc(d, (570, 632, 604, 664), start=30, end=160, fill=INK, width=7)
    ellipse(d, (558, 650, 588, 688), fill=PINK, outline=INK, width=6)
    line(d, [(573, 658), (573, 680)], (226, 96, 110), 5)
    # A slow drool drop: utterly unbothered.
    drop(d, 612, 686, 11, BLUE_SOFT, tilt=8)
    # Whiskers, perfectly still.
    for x0, y0, x1, y1 in [(486, 632, 402, 614), (488, 652, 406, 654),
                           (658, 632, 742, 614), (656, 652, 738, 654)]:
        line(d, [(x0, y0), (x1, y1)], INK, 6)
    # Rosy cheek.
    ellipse(d, (462, 614, 516, 650), fill=(255, 170, 140))

    # Front paws stretched out along the bottom edge in total comfort.
    ellipse(d, (458, 752, 632, 834), fill=ORANGE, outline=INK, width=8)
    for x in (556, 592):
        line(d, [(x, 782), (x, 818)], ORANGE_DARK, 9)
    ellipse(d, (652, 786, 832, 862), fill=ORANGE, outline=INK, width=8)
    for x in (752, 788):
        line(d, [(x, 814), (x, 846)], ORANGE_DARK, 9)

    # Tail wrapped around the front over the paws, classic curled-cat style.
    # PIL arc width grows inward from the bbox edge, so the orange band's
    # centreline sits 22px inside the bbox radii; stripes use that centreline.
    arc(d, (472, 648, 958, 918), start=16, end=164, fill=INK, width=58)
    arc(d, (472, 648, 958, 918), start=16, end=164, fill=ORANGE, width=44)
    circle(d, 496, 816, 23, fill=ORANGE, outline=INK, width=7)
    for ang in (42, 72, 102, 132):
        a = math.radians(ang)
        cx, cy = 715 + 221 * math.cos(a), 783 + 113 * math.sin(a)
        line(d, [(cx - 15 * math.cos(a), cy - 15 * math.sin(a)),
                 (cx + 15 * math.cos(a), cy + 15 * math.sin(a))], ORANGE_DARK, 13)

    # Empty sleep bubbles drifting up from the nose (no letters, ever),
    # growing larger the deeper the sleep gets.
    for cx, cy, r in [(455, 538, 15), (448, 452, 24), (442, 348, 36), (452, 238, 26)]:
        circle(d, cx, cy, r, fill=None, outline=BLUE_SOFT, width=7)
        circle(d, cx - r * 0.35, cy - r * 0.35, max(3, r * 0.18), fill=WHITE)
    star(d, 330, 316, 18, (255, 236, 170))


def alarm_clock(d):
    cx, cy, r = 214, 606, 118

    # Frantic motion arcs around the whole clock.
    for rr, a0, a1 in [(146, 118, 196), (170, 128, 190)]:
        arc(d, (cx - rr, cy - rr, cx + rr, cy + rr), start=a0, end=a1,
            fill=GOLD, width=11)

    # Jumping legs with little shoes, mid-hop.
    line(d, [(cx - 58, cy + 104), (cx - 96, cy + 168)], INK, 17)
    line(d, [(cx + 58, cy + 104), (cx + 104, cy + 150)], INK, 17)
    ellipse(d, (cx - 140, cy + 158, cx - 62, cy + 196), fill=RED_DARK, outline=INK, width=7)
    ellipse(d, (cx + 66, cy + 136, cx + 146, cy + 174), fill=RED_DARK, outline=INK, width=7)
    # Ground shadow it has jumped away from.
    ellipse(d, (cx - 122, 824, cx + 122, 862), fill=(70, 48, 72))

    # Arms: left arm flailing up, right arm reaching toward the cat.
    line(d, [(cx - 104, cy + 18), (cx - 156, cy - 62)], INK, 17)
    circle(d, cx - 160, cy - 70, 23, fill=CREAM, outline=INK, width=7)
    line(d, [(cx + 104, cy + 34), (cx + 130, cy + 44)], INK, 17)

    # A megaphone in the right hand, pressed point-blank to the cat's cheek.
    # Bells, shouting, AND amplification. Still nothing.
    poly(d, [(cx + 138, cy + 28), (cx + 234, cy - 40), (cx + 234, cy + 76),
             (cx + 138, cy + 58)], fill=GOLD, outline=INK, width=7)
    ellipse(d, (cx + 210, cy - 40, cx + 258, cy + 76), fill=GOLD_DARK,
            outline=INK, width=7)
    ellipse(d, (cx + 222, cy - 14, cx + 250, cy + 50), fill=(120, 30, 44))
    line(d, [(cx + 152, cy + 56), (cx + 144, cy + 90)], INK, 11)
    circle(d, cx + 138, cy + 44, 22, fill=CREAM, outline=INK, width=7)

    # Two huge bells, shaken violently, with a hammer between them.
    line(d, [(cx - 62, cy - 96), (cx - 100, cy - 150)], INK, 14)
    line(d, [(cx + 62, cy - 96), (cx + 100, cy - 150)], INK, 14)
    for bx, tilt in [(cx - 118, -24), (cx + 118, 24)]:
        # Bell dome as a half-ellipse-ish polygon fan.
        pts = []
        for i in range(21):
            a = math.radians(180 + i * 9)
            x = bx + 66 * math.cos(a)
            y = (cy - 150) + 56 * math.sin(a)
            ta = math.radians(tilt)
            dx, dy = x - bx, y - (cy - 150)
            pts.append((bx + dx * math.cos(ta) - dy * math.sin(ta),
                        (cy - 150) + dx * math.sin(ta) + dy * math.cos(ta)))
        poly(d, pts, fill=GOLD, outline=INK, width=8)
        circle(d, bx, cy - 134, 14, fill=GOLD_DARK, outline=INK, width=6)
    # Hammer mid-swing.
    line(d, [(cx, cy - 104), (cx + 38, cy - 188)], INK, 13)
    circle(d, cx + 44, cy - 196, 21, fill=RED, outline=INK, width=7)
    # Ringing arcs off both bells.
    arc(d, (cx - 200, cy - 240, cx - 84, cy - 124), start=122, end=212, fill=GOLD, width=10)
    arc(d, (cx + 84, cy - 240, cx + 200, cy - 124), start=328, end=58, fill=GOLD, width=10)

    # Body and face.
    circle(d, cx, cy, r, fill=RED, outline=INK, width=10)
    circle(d, cx, cy, r - 26, fill=CREAM, outline=INK, width=7)
    # Hour ticks (no numerals).
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        r0 = r - 44 if ang % 90 == 0 else r - 38
        line(d, [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                 (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], INK, 7)
    # Hands pointing at wake-up o'clock (seven sharp), clear of the eyes.
    line(d, [(cx, cy + 2), (cx - 3, cy - 58)], INK, 12)
    line(d, [(cx, cy + 2), (cx - 25, cy + 25)], INK, 12)
    circle(d, cx, cy + 2, 11, fill=RED_DARK, outline=INK, width=5)

    # Squeezed-shut screaming eyes: > <, under steeply angled panic brows.
    line(d, [(cx - 72, cy - 78), (cx - 30, cy - 58)], INK, 12)
    line(d, [(cx + 72, cy - 78), (cx + 30, cy - 58)], INK, 12)
    line(d, [(cx - 68, cy - 50), (cx - 32, cy - 34), (cx - 68, cy - 16)], INK, 13)
    line(d, [(cx + 68, cy - 50), (cx + 32, cy - 34), (cx + 68, cy - 16)], INK, 13)
    # Puffed, flushed cheeks: it has been shouting for a very long time.
    ellipse(d, (cx - 88, cy + 18, cx - 44, cy + 58), fill=(255, 150, 140))
    ellipse(d, (cx + 44, cy + 18, cx + 88, cy + 58), fill=(255, 150, 140))
    # Wide-open shouting mouth, bigger than before.
    ellipse(d, (cx - 46, cy + 22, cx + 46, cy + 96), fill=(120, 30, 44), outline=INK, width=8)
    ellipse(d, (cx - 28, cy + 64, cx + 28, cy + 94), fill=PINK)
    rrect(d, (cx - 44, cy + 22, cx + 44, cy + 44), 8, fill=WHITE, outline=INK, width=5)
    # A vein of pure frustration bulging at the temple.
    arc(d, (cx - 96, cy - 92, cx - 58, cy - 54), start=200, end=340, fill=RED_DARK, width=8)
    arc(d, (cx - 88, cy - 84, cx - 66, cy - 62), start=20, end=160, fill=RED_DARK, width=8)

    # Sweat flying off in every direction: maximum effort.
    drop(d, cx - 140, cy - 112, 16, BLUE_SOFT, tilt=-38)
    drop(d, cx + 142, cy - 96, 14, BLUE_SOFT, tilt=42)
    drop(d, cx - 152, cy + 52, 13, BLUE_SOFT, tilt=-70)
    drop(d, cx + 40, cy - 252, 13, BLUE_SOFT, tilt=18)
    drop(d, cx - 96, cy - 196, 12, BLUE_SOFT, tilt=-24)
    drop(d, cx + 118, cy + 118, 12, BLUE_SOFT, tilt=64)
    # Extra shake lines so the whole body visibly vibrates.
    for rr, a0, a1 in [(138, 150, 205), (138, -25, 30)]:
        arc(d, (cx - rr, cy - rr, cx + rr, cy + rr), start=a0, end=a1,
            fill=GOLD_DARK, width=9)

    # Sound waves blasting out of the megaphone... bouncing off the calm.
    for rr, col in [(30, GOLD), (56, GOLD), (82, GOLD_DARK)]:
        arc(d, (cx + 256 - rr, cy + 18 - rr, cx + 256 + rr, cy + 18 + rr),
            start=-50, end=50, fill=col, width=12)

    # It has clearly tried EVERYTHING: a party hat still perched crookedly
    # on the left bell from an earlier, more festive attempt.
    poly(d, [(cx - 168, cy - 196), (cx - 104, cy - 168), (cx - 196, cy - 286)],
         fill=PURPLE, outline=INK, width=7)
    circle(d, cx - 150, cy - 206, 9, fill=GOLD)
    circle(d, cx - 166, cy - 238, 7, fill=TEAL)
    circle(d, cx - 198, cy - 292, 17, fill=PINK, outline=INK, width=6)

    # A tipped-over coffee mug and its puddle on the floor: caffeine failed.
    ellipse(d, (36, 918, 236, 966), fill=(96, 58, 40))
    ellipse(d, (70, 930, 196, 958), fill=(122, 76, 50))
    # Mug lying on its side, mouth toward the puddle's right edge.
    poly(d, [(92, 892), (150, 878), (166, 928), (104, 942)],
         fill=TEAL, outline=INK, width=7)
    ellipse(d, (138, 876, 172, 930), fill=(96, 58, 40), outline=INK, width=6)
    arc(d, (66, 892, 104, 934), start=90, end=270, fill=INK, width=9)
    star(d, 118, 912, 12, CREAM)

    # And a tickling feather, dropped in defeat beside the rug: a soft
    # white vane with a centre shaft, lying flat on the floorboards.
    feather = []
    for i in range(25):
        t = i / 24
        fx = 262 + 104 * t
        fy = 950 - 44 * t
        fw = 26 * math.sin(math.pi * t) ** 0.7
        feather.append((fx - fw * 0.42, fy - fw))
    for i in range(24, -1, -1):
        t = i / 24
        fx = 262 + 104 * t
        fy = 950 - 44 * t
        fw = 26 * math.sin(math.pi * t) ** 0.7
        feather.append((fx + fw * 0.42, fy + fw * 0.55))
    poly(d, feather, fill=(255, 255, 255), outline=INK, width=5)
    line(d, [(256, 954), (372, 902)], (214, 196, 170), 6)


def main():
    img = Image.new("RGB", (W, H), WALL_TOP)
    d = ImageDraw.Draw(img)
    background(d)
    cat(d)
    alarm_clock(d)
    img = img.resize((1024, 1024), Image.LANCZOS)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
