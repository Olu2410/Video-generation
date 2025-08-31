
# INEC_CVR_Explainer_full.py
# Generates an MP4 explainer animation with dialogue in Pidgin + English subtitles

from moviepy.editor import (
    ColorClip, ImageClip, CompositeVideoClip, concatenate_videoclips,
    AudioClip
)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os

# ---------- SETTINGS ----------
W, H = 720, 720        # video resolution
FPS = 24               # frame rate
FONT_PATH = None       # will auto-detect a font
OUT_FILE = "INEC_CVR_Explainer.mp4"


# ---------- FONT HELPERS ----------
def font_path():
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",  # Windows fallback
    ]:
        if os.path.exists(p):
            return p
    return None


FONT_PATH = font_path()


def render_text_img(text, size, fontsize=28, color=(20, 20, 20)):
    """Renders multiline text into an RGBA image of given size."""
    w, h = size
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, fontsize) if FONT_PATH else ImageFont.load_default()

    # Word wrap
    words = text.split()
    lines, line = [], ""
    for wd in words:
        test = (line + " " + wd).strip()
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] <= w - 12:
            line = test
        else:
            lines.append(line)
            line = wd
    if line:
        lines.append(line)

    # Draw centered
    total_h = sum(draw.textbbox((0, 0), ln, font=font)[3] for ln in lines) + (len(lines) - 1) * 6
    y = (h - total_h) // 2
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw, th = bb[2], bb[3]
        x = (w - tw) // 2
        draw.text((x, y), ln, font=font, fill=color)
        y += th + 6
    return img


def speech_bubble(text, tail="left", fontsize=26):
    """Creates a speech bubble clip."""
    w, h = 500, 160
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    dr = ImageDraw.Draw(img)

    # bubble body
    dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=20, fill=(230, 245, 235, 255))

    # tail
    if tail == "left":
        dr.polygon([(0, h // 2 - 12), (-20, h // 2), (0, h // 2 + 12)], fill=(230, 245, 235, 255))
    else:
        dr.polygon([(w - 1, h // 2 - 12), (w + 20, h // 2), (w - 1, h // 2 + 12)], fill=(230, 245, 235, 255))

    # text inside
    ti = render_text_img(text, (w - 20, h - 20), fontsize=fontsize, color=(20, 20, 20))
    img.alpha_composite(ti, dest=(10, 10))

    return ImageClip(np.array(img))


def subtitle_bar(text):
    """Creates subtitle bar at bottom."""
    hbar = 60
    base = Image.new("RGBA", (W, hbar), (255, 255, 255, 230))
    ti = render_text_img(text, (W - 20, hbar - 10), fontsize=24, color=(0, 0, 0))
    base.alpha_composite(ti, dest=(10, 5))
    return ImageClip(np.array(base)).set_position(("center", H - hbar - 4))


# ---------- SCRIPT (Pidgin + English) ----------
dialogue = [
    ("Amaka, abeg, I gats go queue for INEC registration?", 
     "Amaka, do I need to queue at an INEC registration center?", "left"),
    ("No wahala! You no need queue again. Just go cvr.inecnigeria.org register online.", 
     "No worries! You don’t need to queue anymore. Visit cvr.inecnigeria.org to register online.", "right"),
    ("Okay, after online wetin next?", 
     "Okay, after registering online, what next?", "left"),
    ("You go choose appointment date, then go INEC office confirm am and capture.", 
     "You’ll choose an appointment date, then visit INEC office to confirm and capture.", "right"),
    ("Na free abi?", 
     "Is it free?", "left"),
    ("Yes na! Registration dey free. Abeg tell your people make dem no miss am.", 
     "Of course! Registration is free. Please tell your friends and family not to miss it.", "right"),
]


# ---------- VIDEO BUILD ----------
clips = []

# Intro
intro = CompositeVideoClip([
    ColorClip((W, H), color=(255, 255, 255)).set_duration(2),
    ImageClip(np.array(render_text_img("INEC Continuous Voter Registration", (W, 100), fontsize=36, color=(0, 120, 60))))
        .set_duration(2)
        .set_position(("center", "center"))
])
clips.append(intro)

# Dialogue scenes
for pidgin, english, side in dialogue:
    bg = ColorClip((W, H), color=(248, 251, 249)).set_duration(4)
    bubble = speech_bubble(pidgin, tail=side).set_position(("center", "center")).set_duration(4)
    sub = subtitle_bar(english).set_duration(4)
    clips.append(CompositeVideoClip([bg, bubble, sub]))

# Outro
outro = CompositeVideoClip([
    ColorClip((W, H), color=(255, 255, 255)).set_duration(3),
    ImageClip(np.array(render_text_img("Register today at cvr.inecnigeria.org", (W, 100), fontsize=34, color=(0, 120, 60))))
        .set_duration(3)
        .set_position(("center", "center"))
])
clips.append(outro)

final = concatenate_videoclips(clips, method="compose")

# ---------- BACKGROUND MUSIC ----------
def music(t):
    base = 0.3 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 1.0 * t) > 0).astype(float)
    pad = 0.1 * (np.sin(2 * np.pi * 360 * t) + np.sin(2 * np.pi * 540 * t))
    mono = (base + pad) * 0.7
    return np.column_stack([mono, mono])


sr = 22050
audio = AudioClip(lambda tt: music(tt), duration=final.duration + 0.1, fps=sr).volumex(0.3)
final = final.set_audio(audio)

# ---------- EXPORT ----------
final.write_videofile(OUT_FILE, fps=FPS, codec="libx264", audio_codec="aac", bitrate="1800k")

print("✅ Video generated:", OUT_FILE)
