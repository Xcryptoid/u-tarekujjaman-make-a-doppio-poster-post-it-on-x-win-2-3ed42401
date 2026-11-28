#!/usr/bin/env python3
"""Render the Doppio poster (1080x1350) for the make.fun bounty.

Drawn entirely with Pillow in this session. The official Doppio logo is
reproduced from the SVG in the kit's RULES.txt: two overlapping circles plus
the wordmark in Outfit 700, loaded from Google Fonts. Because the poster
sits on a dark background, every #3B2C56 in the logo becomes #F3EEE9,
exactly as the rules require. All copy uses only the facts in the brief.
"""

import hashlib
import os

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# Poster size (base) and supersampling factor for smooth edges.
W, H = 1080, 1350
SS = 2

# Palette.
BG_TOP = (36, 26, 51)      # deep plum, top of the gradient
BG_BOTTOM = (22, 15, 30)   # near-black plum, bottom of the gradient
CREAM = (243, 238, 233)    # #F3EEE9, logo cream on dark backgrounds
CORAL = (240, 102, 74)     # #F0664A
PEACH = (244, 164, 126)    # #F4A47E
CARD = (44, 33, 64)        # transcript card fill
CARD_EDGE = (74, 58, 99)   # transcript card outline
MUTED = (201, 191, 214)    # secondary text


def load_font(weight, size):
    """Load an Outfit weight at the given base size (scaled by SS)."""
    path = os.path.join(HERE, "fonts", f"Outfit-{weight}.ttf")
    return ImageFont.truetype(path, size * SS)


def vertical_gradient(w, h, top, bottom):
    """A top-to-bottom RGB gradient as a full-size image."""
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(
            int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)
        )
    return strip.resize((w, h))


def draw_logo(img, center_x, top, width):
    """Draw the official Doppio logo, dark-background variant.

    Reproduces the kit SVG (viewBox 0 0 330 100): a cream circle at
    (42, 46) r26, a coral circle at (62, 58) r22, a peach circle at the
    same spot clipped to the first circle, and the wordmark "Doppio" in
    Outfit 700 at (100, 68), size 50, cream with the "p" in coral.
    `width` is the logo width in base pixels; everything scales from it.
    """
    scale = (width * SS) / 330.0  # SS pixels per SVG unit
    ox = center_x * SS - (330 * scale) / 2  # left edge of the logo tile
    oy = top * SS

    draw = ImageDraw.Draw(img, "RGBA")
    dark = CREAM  # #3B2C56 -> #F3EEE9 on dark backgrounds

    # Cream circle.
    draw.ellipse(
        [
            ox + (42 - 26) * scale,
            oy + (46 - 26) * scale,
            ox + (42 + 26) * scale,
            oy + (46 + 26) * scale,
        ],
        fill=dark + (255,),
    )
    # Coral circle.
    draw.ellipse(
        [
            ox + (62 - 22) * scale,
            oy + (58 - 22) * scale,
            ox + (62 + 22) * scale,
            oy + (58 + 22) * scale,
        ],
        fill=CORAL + (255,),
    )
    # Peach circle, clipped to the cream circle: keep the peach layer's
    # alpha only where it overlaps the cream circle, then composite.
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(
        [
            ox + (62 - 22) * scale,
            oy + (58 - 22) * scale,
            ox + (62 + 22) * scale,
            oy + (58 + 22) * scale,
        ],
        fill=PEACH + (255,),
    )
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(
        [
            ox + (42 - 26) * scale,
            oy + (46 - 26) * scale,
            ox + (42 + 26) * scale,
            oy + (46 + 26) * scale,
        ],
        fill=255,
    )
    alpha = ImageChops.multiply(layer.getchannel("A"), mask)
    layer.putalpha(alpha)
    base = img.convert("RGBA")
    base.alpha_composite(layer)
    img.paste(base.convert("RGB"), (0, 0))

    # Wordmark: "Dop" + coral "p" + "io", Outfit 700, baseline at y=68.
    draw = ImageDraw.Draw(img, "RGBA")
    # The font must be 50 * scale pixels, the logo's own text size.
    font = ImageFont.truetype(
        os.path.join(HERE, "fonts", "Outfit-700.ttf"), int(50 * scale)
    )
    x = ox + 100 * scale
    baseline = oy + 68 * scale
    for text, color in (("Dop", dark), ("p", CORAL), ("io", dark)):
        draw.text((x, baseline), text, font=font, fill=color + (255,),
                  anchor="ls")
        x += draw.textlength(text, font=font)


def draw_check(draw, cx, cy, size, color):
    """A tick mark drawn with two strokes (Outfit has no check glyph)."""
    w = size
    draw.line(
        [(cx - w * 0.45, cy), (cx - w * 0.1, cy + w * 0.35),
         (cx + w * 0.5, cy - w * 0.4)],
        fill=color + (255,), width=int(w * 0.16), joint="curve",
    )


def centered_with_check(draw, y, text, font, fill):
    """A centered line with a coral tick drawn to its left."""
    w = draw.textlength(text, font=font)
    x = (W * SS - w) / 2
    draw_check(draw, x - 26 * SS, (y + 16) * SS, 22 * SS, CORAL)
    draw.text((x, y * SS), text, font=font, fill=fill + (255,))


def centered(draw, y, text, font, fill):
    """Draw one line of text centered on the poster at base y."""
    w = draw.textlength(text, font=font)
    draw.text(((W * SS - w) / 2, y * SS), text, font=font, fill=fill + (255,))


def waveform(draw, y_top, y_bottom, n=46):
    """A live-transcription waveform: coral-to-peach bars, fixed pattern."""
    heights = [
        18, 30, 46, 62, 78, 58, 40, 66, 88, 70, 52, 84, 96, 64, 44,
        58, 74, 92, 68, 48, 36, 56, 80, 94, 60, 42, 66, 86, 72, 50,
        38, 62, 90, 76, 54, 40, 68, 84, 60, 46, 70, 88, 64, 44, 30, 52,
    ]
    span = W * SS - 160 * SS
    step = span / n
    bar_w = step * 0.55
    mid = (y_top + y_bottom) / 2 * SS
    for i, h in enumerate(heights[:n]):
        x0 = 80 * SS + i * step + (step - bar_w) / 2
        hh = h * SS * ((y_bottom - y_top) / 100.0)
        color = CORAL if i % 3 else PEACH
        draw.rounded_rectangle(
            [x0, mid - hh / 2, x0 + bar_w, mid + hh / 2],
            radius=bar_w / 2,
            fill=color + (255,),
        )


def main():
    img = vertical_gradient(W * SS, H * SS, BG_TOP, BG_BOTTOM)
    draw = ImageDraw.Draw(img, "RGBA")

    # 1. Logo, centered, dark-background variant.
    draw_logo(img, W // 2, 84, 620)

    # 2. Headline.
    big = load_font(700, 92)
    centered(draw, 330, "Stop taking notes.", big, CREAM)
    # Second line: "Start " cream + "listening." coral.
    line2a, line2b = "Start ", "listening."
    wa = draw.textlength(line2a, font=big)
    wb = draw.textlength(line2b, font=big)
    x = (W * SS - wa - wb) / 2
    draw.text((x, 448 * SS), line2a, font=big, fill=CREAM + (255,))
    draw.text((x + wa, 448 * SS), line2b, font=big, fill=CORAL + (255,))

    # 3. Subhead: the 60+ languages fact, plain words.
    small = load_font(400, 38)
    centered(draw, 600, "Doppio takes notes in 60+ languages —", small, MUTED)
    centered(draw, 652, "even when you switch mid-sentence.", small, MUTED)

    # 4. Waveform: the meeting, being transcribed live.
    waveform(draw, 726, 826)

    # 5. Transcript card: summary, action items, speakers, Ask Doppio.
    card = [72 * SS, 872 * SS, (W - 72) * SS, 1136 * SS]
    draw.rounded_rectangle(card, radius=28 * SS, fill=CARD + (255,),
                           outline=CARD_EDGE + (255,), width=2 * SS)
    cap = load_font(700, 26)
    centered(draw, 896, "SUMMARY READY — RIGHT AFTER THE MEETING", cap, CORAL)
    body = load_font(400, 33)
    centered_with_check(draw, 946, "Summary + action items, ready after the call",
                        body, CREAM)
    centered_with_check(draw, 996, "Every speaker labelled", body, CREAM)
    centered_with_check(draw, 1046, "Ask Doppio — answers with timestamps",
                        body, CREAM)

    # 6. Footer: the no-bot / no-storage / free facts, then the address.
    foot = load_font(400, 30)
    centered(draw, 1180,
             "No bot joins  •  Audio never kept  •  Free — 2 hours a month, no card",
             foot, MUTED)
    url = load_font(700, 44)
    centered(draw, 1246, "heydoppio.com", url, CORAL)

    # Downscale to the final size and save.
    poster = img.resize((W, H), Image.LANCZOS)
    out = os.path.join(HERE, "poster.png")
    poster.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"poster.png: {poster.size[0]}x{poster.size[1]}, "
          f"{len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
