#!/usr/bin/env python3
"""Render the Doppio poster (1200x675 PNG) for the make.fun bounty.

Drawn entirely with Pillow in this session. The Doppio logo is rendered
from the official SVG in the kit brief (viewBox 0 0 330 100), with every
#3B2C56 swapped to #F3EEE9 because the poster background is dark, exactly
as the brief instructs. Outfit 700 (Google Fonts) is used for the logo
wordmark, as the brief requires.

Poster idea: one meeting, two languages in a single sentence. Left side
shows the messy real talk (Bangla + English, mid-sentence); right side
shows the clean note Doppio wrote from it. The joke is the contrast:
the humans ramble, Doppio keeps up.

Only facts from the brief are used: 60+ languages, mid-sentence
switching (Bangla + English), no bot, audio never stored, summary +
action items right after the meeting, Ask Doppio with timestamped
answers, free 2 hours a month with no card.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "doppio-poster.png")

W, H = 1200, 675
SS = 2  # supersample, then downscale for smooth edges

# --- palette (from the brief's logo + a dark plum backdrop) ---
CREAM = (243, 238, 233)   # #F3EEE9 — logo colour on dark backgrounds
ORANGE = (240, 102, 74)   # #F0664A
PEACH = (244, 164, 126)   # #F4A47E
PLUM_TOP = (46, 33, 72)   # #2E2148
PLUM_BOTTOM = (24, 15, 46)  # #180F2E
CARD_DARK = (58, 42, 94)  # #3A2A5E
CARD_LINE = (96, 74, 143)  # #604A8F
MUTED = (185, 168, 214)   # #B9A8D6
DARK_TEXT = (43, 30, 66)  # dark plum for text on the light card

OUTFIT = "/tmp/Outfit.ttf"  # Outfit variable font, Google Fonts
BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
BENGALI_BOLD = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"


def outfit(size, weight=700):
    f = ImageFont.truetype(OUTFIT, int(size * SS))
    f.set_variation_by_axes([weight])
    return f


def bengali(size, bold=False):
    return ImageFont.truetype(
        BENGALI_BOLD if bold else BENGALI, int(size * SS))


def text_w(draw, text, font):
    return draw.textlength(text, font=font) / SS


def draw_centered(draw, cx, y, text, font, fill):
    draw.text((cx * SS, y * SS), text, font=font, fill=fill, anchor="ma")


# ---------------------------------------------------------------- logo
def render_logo(scale=1.3):
    """Official Doppio logo, exactly as the brief's SVG, dark-bg colours.

    viewBox 0 0 330 100. Circle (42,46,r26) cream, circle (62,58,r22)
    orange, second circle (62,58,r22) peach clipped to the first circle,
    wordmark 'Doppio' in Outfit 700 at (100,68), size 50, with the
    second 'p' in orange.
    """
    s = scale * SS
    lw, lh = int(330 * s), int(100 * s)
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # big cream circle
    d.ellipse([(42 - 26) * s, (46 - 26) * s,
               (42 + 26) * s, (46 + 26) * s], fill=CREAM + (255,))
    # orange circle overlapping it
    d.ellipse([(62 - 22) * s, (58 - 22) * s,
               (62 + 22) * s, (58 + 22) * s], fill=ORANGE + (255,))
    # peach circle clipped to the cream circle: mask = peach alpha AND
    # the cream circle, so the rest of the cream circle stays cream
    peach = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    pd = ImageDraw.Draw(peach)
    pd.ellipse([(62 - 22) * s, (58 - 22) * s,
                (62 + 22) * s, (58 + 22) * s], fill=PEACH + (255,))
    cream_mask = Image.new("L", (lw, lh), 0)
    md = ImageDraw.Draw(cream_mask)
    md.ellipse([(42 - 26) * s, (46 - 26) * s,
                (42 + 26) * s, (46 + 26) * s], fill=255)
    from PIL import ImageChops
    clip = ImageChops.multiply(peach.split()[3], cream_mask)
    layer.paste(peach, (0, 0), clip)
    d = ImageDraw.Draw(layer)

    # wordmark: "Dop" cream + "p" orange + "io" cream, Outfit 700, size 50
    font = outfit(50 * scale, 700)
    x = 100 * s
    y = 68 * s
    for chunk, colour in (("Dop", CREAM), ("p", ORANGE), ("io", CREAM)):
        d.text((x, y), chunk, font=font, fill=colour + (255,),
               anchor="ls")
        x += d.textlength(chunk, font=font)
    return layer


# ---------------------------------------------------------------- poster
def main():
    img = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(img, "RGBA")

    # vertical gradient background
    for yy in range(H * SS):
        t = yy / (H * SS)
        r = int(PLUM_TOP[0] + (PLUM_BOTTOM[0] - PLUM_TOP[0]) * t)
        g = int(PLUM_TOP[1] + (PLUM_BOTTOM[1] - PLUM_TOP[1]) * t)
        b = int(PLUM_TOP[2] + (PLUM_BOTTOM[2] - PLUM_TOP[2]) * t)
        d.line([(0, yy), (W * SS, yy)], fill=(r, g, b))

    # soft decorative rings, top right
    for r, alpha in ((260, 14), (190, 18), (120, 22)):
        d.ellipse([(W - 40 - r) * SS, (-140) * SS,
                   (W - 40 + r) * SS, (-140 + 2 * r) * SS],
                  outline=ORANGE + (alpha,), width=2 * SS)
    # soft glow bottom left
    d.ellipse([(-220) * SS, (H - 120) * SS,
               (180) * SS, (H + 280) * SS], fill=ORANGE + (10,))

    # --- logo, top left ---
    logo = render_logo(scale=1.25)
    img.paste(logo, (48 * SS, 30 * SS), logo)

    # --- top-right pill ---
    pill = "AI NOTE TAKER"
    pf = outfit(17, 700)
    pw = d.textlength(pill, font=pf) / SS
    px0, py0 = W - 48 - pw - 28, 44
    d.rounded_rectangle([(px0) * SS, py0 * SS,
                         (W - 48) * SS, (py0 + 34) * SS],
                        radius=17 * SS, outline=PEACH + (255,),
                        width=2 * SS)
    d.text(((px0 + 14) * SS, (py0 + 17) * SS), pill, font=pf,
           fill=PEACH + (255,), anchor="lm")

    # --- headline ---
    hf = outfit(54, 700)
    d.text((48 * SS, 196 * SS),
           "The meeting switched languages", font=hf,
           fill=CREAM + (255,), anchor="la")
    d.text((48 * SS, 258 * SS),
           "mid-sentence. Doppio kept up.", font=hf,
           fill=PEACH + (255,), anchor="la")

    # --- left panel: what they said ---
    lx0, ly0, lx1, ly1 = 48, 336, 566, 556
    d.rounded_rectangle([lx0 * SS, ly0 * SS, lx1 * SS, ly1 * SS],
                        radius=18 * SS, fill=CARD_DARK + (255,),
                        outline=CARD_LINE + (255,), width=2 * SS)
    labelf = outfit(15, 700)
    d.text(((lx0 + 22) * SS, (ly0 + 18) * SS), "WHAT THEY SAID",
           font=labelf, fill=MUTED + (255,), anchor="la")

    bf = bengali(21)
    nf = outfit(21, 700)  # speaker names are Latin: Outfit, not Bengali
    # bubble 1 — Rina
    by = ly0 + 48
    d.text(((lx0 + 22) * SS, by * SS), "Rina:", font=nf,
           fill=PEACH + (255,), anchor="la")
    d.text(((lx0 + 22) * SS, (by + 26) * SS),
           "আমি meeting-টা reschedule করবো —", font=bf,
           fill=CREAM + (255,), anchor="la")
    d.text(((lx0 + 22) * SS, (by + 52) * SS),
           "let's do Friday 10am, okay?", font=bf,
           fill=CREAM + (255,), anchor="la")
    # bubble 2 — Arif
    by2 = by + 84
    d.text(((lx0 + 22) * SS, by2 * SS), "Arif:", font=nf,
           fill=PEACH + (255,), anchor="la")
    d.text(((lx0 + 22) * SS, (by2 + 26) * SS),
           "deck-টা পাঠিয়ে দেবো before lunch,", font=bf,
           fill=CREAM + (255,), anchor="la")
    d.text(((lx0 + 22) * SS, (by2 + 52) * SS),
           "promise.", font=bf, fill=CREAM + (255,), anchor="la")

    # --- arrow between panels ---
    af = outfit(44, 700)
    d.text((588 * SS, 446 * SS), "→", font=af, fill=ORANGE + (255,),
           anchor="mm")

    # --- right panel: what Doppio wrote ---
    rx0, ry0, rx1, ry1 = 634, 336, 1152, 556
    d.rounded_rectangle([rx0 * SS, ry0 * SS, rx1 * SS, ry1 * SS],
                        radius=18 * SS, fill=CREAM + (255,))
    d.text(((rx0 + 22) * SS, (ry0 + 18) * SS), "WHAT DOPPIO WROTE",
           font=labelf, fill=(150, 84, 62, 255), anchor="la")

    rf = outfit(21, 700)
    rfb = outfit(21, 400)
    rows = [
        ("Summary:", "Meeting moved to Friday, 10:00."),
        ("Action:", "Arif sends the deck before lunch."),
        ("Ask Doppio:", "“When's the meeting?” → 10:00 ✓"),
    ]
    ry = ry0 + 58
    for label, rest in rows:
        # small drawn orange square bullet (Outfit has no ■ glyph)
        d.rectangle([(rx0 + 22) * SS, (ry + 7) * SS,
                     (rx0 + 32) * SS, (ry + 17) * SS],
                    fill=ORANGE + (255,))
        lx = rx0 + 42
        d.text((lx * SS, ry * SS), label + " ", font=rf,
               fill=DARK_TEXT + (255,), anchor="la")
        lx += d.textlength(label + " ", font=rf) / SS
        d.text((lx * SS, ry * SS), rest, font=rfb,
               fill=DARK_TEXT + (255,), anchor="la")
        ry += 46
    # timestamp footnote on the light card
    ff = outfit(15, 400)
    d.text(((rx0 + 22) * SS, (ry0 + 184) * SS),
           "Every answer timestamped. Speaker labels on.",
           font=ff, fill=(110, 88, 130, 255), anchor="la")

    # --- bottom strip: facts + CTA ---
    sf = outfit(19, 700)
    facts = "60+ languages   •   No bot joins   •   Audio never stored   •   Free 2 hrs/mo, no card"
    d.text((48 * SS, 606 * SS), facts, font=sf,
           fill=MUTED + (255,), anchor="la")
    cf = outfit(21, 700)
    cta = "Try free: heydoppio.com"
    cw = d.textlength(cta, font=cf) / SS
    d.text(((W - 48 - cw) * SS, 604 * SS), cta, font=cf,
           fill=ORANGE + (255,), anchor="la")

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG")
    print(f"wrote {OUT} {W}x{H}")


if __name__ == "__main__":
    main()
