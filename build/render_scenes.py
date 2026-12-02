#!/usr/bin/env python3
"""Render the PIL title-card scenes for the Rocket Star Dash video.
Scene 1 (video frames 0-89, 0-3s): the prompt, typed out verbatim.
Scene 2 (video frames 90-269, 3-9s): the agent working in a terminal.
Scene 4 (video frames 630-719, 21-24s): final score + call to build.
Game frames (540-899) come from real headless-Chromium screenshots.
Written by hand for this entry. Usage:
  python3 render_scenes.py <final_score> <out_dir>
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
MONO = os.path.join(FONT_DIR, "DejaVuSansMono.ttf")
MONO_B = os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

PROMPT = ("Build a tiny browser game: a little rocket dodges falling meteors "
          "and collects stars with the arrow keys, 30 seconds on the clock, "
          "score on screen.")
FINAL_SCORE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
OUT = sys.argv[2] if len(sys.argv) > 2 else "build/frames"

BG_TOP = (7, 10, 36)
BG_BOT = (28, 20, 69)
GOLD = (255, 217, 74)
INK = (255, 255, 255)
MUTED = (168, 175, 205)
GREEN = (105, 178, 94)
CYAN = (77, 208, 225)


def font(path, size):
    return ImageFont.truetype(path, size)


def bg():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(
            int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t),
            int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t),
            int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t),
        ))
    return img


def rounded_card(d, box, radius, fill, outline=None, width=3):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap_text(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def save(img, name):
    img.save(os.path.join(OUT, name), "PNG")


def draw_mini_rocket(d, cx, cy, s):
    """A small rocket drawn with PIL primitives, for the score card."""
    # flame
    d.polygon([(cx - 12 * s, cy + 34 * s), (cx, cy + (58 + 8) * s),
               (cx + 12 * s, cy + 34 * s)], fill=(255, 122, 60))
    d.polygon([(cx - 7 * s, cy + 32 * s), (cx, cy + 48 * s),
               (cx + 7 * s, cy + 32 * s)], fill=(255, 214, 90))
    # fins
    d.polygon([(cx - 15 * s, cy + 6 * s), (cx - 32 * s, cy + 32 * s),
               (cx - 13 * s, cy + 28 * s)], fill=(226, 84, 62))
    d.polygon([(cx + 15 * s, cy + 6 * s), (cx + 32 * s, cy + 32 * s),
               (cx + 13 * s, cy + 28 * s)], fill=(226, 84, 62))
    # body
    d.pieslice([cx - 18 * s, cy - 52 * s, cx + 18 * s, cy + 34 * s],
               180, 360, fill=(255, 255, 255))
    d.rectangle([cx - 18 * s, cy - 10 * s, cx + 18 * s, cy + 30 * s],
                fill=(255, 255, 255))
    d.polygon([(cx, cy - 52 * s), (cx + 11 * s, cy - 26 * s),
               (cx - 11 * s, cy - 26 * s)], fill=(226, 84, 62))
    # window
    d.ellipse([cx - 11 * s, cy - 17 * s, cx + 11 * s, cy + 5 * s],
              fill=(127, 212, 255), outline=(42, 74, 107), width=3)
    # belly stripe
    d.rectangle([cx - 18 * s, cy + 12 * s, cx + 18 * s, cy + 18 * s],
                fill=(47, 111, 208))


def draw_mini_star(d, cx, cy, r):
    pts = []
    import math
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    d.polygon(pts, fill=GOLD)


# ---------------------------------------------------------------- scene 1
def scene1():
    lines = wrap_text('"' + PROMPT + '"', font(MONO, 56), 1380)
    line_h = 82
    total_h = len(lines) * line_h
    card = (210, (H - total_h) // 2 - 150, W - 210, (H - total_h) // 2 + total_h + 150)
    flat = "".join(lines)
    total_chars = len(flat)
    for i in range(90):
        img = bg()
        d = ImageDraw.Draw(img, "RGBA")
        # label (right of the make.fun badge: badge ends x426, keep 24 px clear)
        d.text((460, 150), "THE PROMPT", font=font(MONO_B, 44), fill=GOLD)
        d.text((460, 215), "one sentence. one agent. one game.",
               font=font(MONO, 36), fill=MUTED)
        rounded_card(d, card, 28, (16, 20, 44, 255), outline=(70, 80, 130), width=3)
        shown = int(total_chars * (i + 1) / 90)
        shown = min(shown, total_chars)
        remaining = shown
        y = card[1] + 75
        for ln in lines:
            take = min(len(ln), remaining)
            d.text((280, y), ln[:take], font=font(MONO, 56), fill=INK)
            remaining -= take
            y += line_h
            if remaining <= 0:
                if (i // 10) % 2 == 0 and take < len(ln):
                    cx = 280 + font(MONO, 56).getlength(ln[:take])
                    d.rectangle([cx + 6, y - line_h + 8, cx + 18, y - 6], fill=GOLD)
                break
        d.text((210, H - 120), "make.fun  •  The agent builds a game from one prompt",
               font=font(MONO, 34), fill=MUTED)
        save(img, "s1_%04d.png" % i)


# ---------------------------------------------------------------- scene 2
TERM_LINES = [
    ("$ ", "agent build rocket-star-dash", MUTED),
    ("▸ ", "writing game/index.html ............ done", INK),
    ("▸ ", "drawing the rocket ................. done", INK),
    ("▸ ", "meteors fall, stars shine .......... done", INK),
    ("▸ ", "30s timer + score HUD .............. done", INK),
    ("▸ ", "autopilot plays a real round ....... 30 fps", INK),
    ("✓ ", "build complete — playing now", GREEN),
]

def scene2():
    f_term = font(MONO, 42)
    f_bold = font(MONO_B, 42)
    win = (160, 260, W - 160, H - 130)  # top kept below the make.fun badge (ends y224 + 24 px clear)
    plan = []  # (line_idx, start_frame, frames_to_type)
    t = 0
    for idx in range(len(TERM_LINES)):
        plan.append((idx, t, 14))
        t += 14 + 11
    for i in range(180):
        img = bg()
        d = ImageDraw.Draw(img, "RGBA")
        d.text((460, 84), "THE AGENT, AT WORK", font=font(MONO_B, 40), fill=GOLD)
        rounded_card(d, win, 24, (13, 16, 32, 255), outline=(58, 66, 105), width=3)
        d.ellipse([196, 296, 224, 324], fill=(255, 95, 86))
        d.ellipse([236, 296, 264, 324], fill=(255, 189, 46))
        d.ellipse([276, 296, 304, 324], fill=(39, 201, 63))
        d.text((330, 288), "agent — rocket-star-dash", font=font(MONO, 34), fill=MUTED)
        d.line([(196, 348), (W - 196, 348)], fill=(58, 66, 105), width=2)
        y = 390
        for idx, start, dur in plan:
            if i < start:
                break
            prefix, text, color = TERM_LINES[idx]
            typed = min(len(text), int(len(text) * (i - start + 1) / dur) + 1)
            d.text((210, y), prefix, font=f_bold, fill=color)
            px = 210 + f_bold.getlength(prefix)
            d.text((px, y), text[:typed], font=f_term, fill=color)
            if typed < len(text) and (i // 8) % 2 == 0:
                cx = px + f_term.getlength(text[:typed])
                d.rectangle([cx + 4, y + 4, cx + 16, y + 44], fill=GOLD)
            y += 76
        if i >= plan[-1][1] + plan[-1][2] and (i // 8) % 2 == 0:
            d.text((210, y), "$ ", font=f_bold, fill=MUTED)
            d.rectangle([210 + f_bold.getlength("$ ") + 4, y + 4,
                         210 + f_bold.getlength("$ ") + 16, y + 44], fill=GOLD)
        save(img, "s2_%04d.png" % i)


# ---------------------------------------------------------------- scene 4
def scene4():
    for i in range(90):
        img = bg()
        fade = min(1.0, (i + 1) / 12.0)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        draw_mini_star(d, W // 2 - 170, 250, 46)
        draw_mini_rocket(d, W // 2 + 60, 250, 1.15)
        draw_mini_star(d, W // 2 + 260, 250, 34)
        d.text((W // 2, 400), "TIME'S UP!", font=font(SANS_B, 110), fill=INK, anchor="mm")
        d.text((W // 2, 540), "FINAL SCORE", font=font(MONO_B, 52), fill=GOLD, anchor="mm")
        d.text((W // 2, 680), str(FINAL_SCORE), font=font(SANS_B, 190), fill=GOLD, anchor="mm")
        d.text((W // 2, 850), "Come build on make.fun", font=font(SANS_B, 72), fill=INK, anchor="mm")
        d.text((W // 2, 950), "One prompt. One agent. One game.",
               font=font(MONO, 36), fill=MUTED, anchor="mm")
        if fade < 1.0:
            alpha = layer.split()[3].point(lambda v: int(v * fade))
            layer.putalpha(alpha)
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
        save(img, "s4_%04d.png" % i)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    scene1()
    print("scene1 done")
    scene2()
    print("scene2 done")
    scene4()
    print("scene4 done, final score", FINAL_SCORE)
