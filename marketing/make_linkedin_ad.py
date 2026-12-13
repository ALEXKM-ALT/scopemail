"""Render the ScopeMail LinkedIn ad (1200x627) from the shipped brand assets.

The image provider is not configured, so the visual is drawn locally: the brand gradient,
the envelope-and-scope mark redrawn as vector shapes, and Segoe UI (the closest system face
to the product's Inter) for crisp typography. Re-run after changing copy or colours.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "scopemail-linkedin-1200x627.png"
W, H = 1200, 627

NAVY = (8, 24, 52)
BLUE = (26, 86, 219)
BLUE_LIGHT = (92, 146, 255)
GREEN = (5, 150, 105)
WHITE = (255, 255, 255)
MUTED = (183, 203, 235)
CHIP = (255, 255, 255, 22)

FONT_DIR = Path(r"C:\Windows\Fonts")
REG = FONT_DIR / "segoeui.ttf"
BOLD = FONT_DIR / "segoeuib.ttf"
SEMI = FONT_DIR / "segoeuiz.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def gradient() -> Image.Image:
    base = Image.new("RGB", (W, H), NAVY)
    px = base.load()
    for y in range(H):
        for x in range(W):
            t = (x / W) * 0.75 + (y / H) * 0.25
            px[x, y] = (
                int(NAVY[0] + (BLUE[0] - NAVY[0]) * t),
                int(NAVY[1] + (BLUE[1] - NAVY[1]) * t),
                int(NAVY[2] + (BLUE[2] - NAVY[2]) * t),
            )
    return base


def glow(canvas: Image.Image, center: tuple[int, int], radius: int, colour: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for r in range(radius, 0, -4):
        alpha = int(38 * (1 - r / radius) ** 1.6)
        draw.ellipse(
            (center[0] - r, center[1] - r, center[0] + r, center[1] + r),
            fill=(*colour, alpha),
        )
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(18)))


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def envelope_card(canvas: Image.Image) -> None:
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    # The card, with a soft drop shadow.
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (748, 168, 1088, 448), radius=34, fill=(0, 0, 0, 120)
    )
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(28)))
    d.rounded_rectangle((738, 150, 1078, 430), radius=34, fill=(255, 255, 255, 255))

    # The flap, in the product blue, with rounded joints.
    d.line([(790, 214), (908, 310), (1026, 214)], fill=(*BLUE, 255), width=17, joint="curve")
    for point in ((790, 214), (908, 310), (1026, 214)):
        d.ellipse((point[0] - 8, point[1] - 8, point[0] + 8, point[1] + 8), fill=(*BLUE, 255))

    # The scope corners: four L-shaped brackets around the flap.
    bracket = 46
    inset = 26
    for x, y, sx, sy in (
        (738 + inset, 150 + inset, 1, 1),
        (1078 - inset, 150 + inset, -1, 1),
        (738 + inset, 430 - inset, 1, -1),
        (1078 - inset, 430 - inset, -1, -1),
    ):
        d.line([(x, y + sy * bracket), (x, y), (x + sx * bracket, y)], fill=(*BLUE, 210), width=7)

    # The green "protected" badge.
    bx, by = 1046, 396
    d.ellipse((bx - 46, by - 46, bx + 46, by + 46), fill=(*GREEN, 255), outline=(255, 255, 255, 255), width=6)
    d.line([(bx - 18, by + 2), (bx - 4, by + 17), (bx + 21, by - 14)], fill=WHITE, width=9, joint="curve")

    canvas.alpha_composite(card)


def orbit(canvas: Image.Image) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for rx, ry, alpha in ((330, 330, 30), (400, 400, 18), (470, 470, 10)):
        d.ellipse(
            (900 - rx, 292 - ry, 900 + rx, 292 + ry),
            outline=(255, 255, 255, alpha),
            width=2,
        )
    # Small satellites.
    for angle, radius, size in ((math.radians(-38), 400, 6), (math.radians(142), 330, 4), (math.radians(72), 470, 5)):
        x = 900 + math.cos(angle) * radius
        y = 292 + math.sin(angle) * radius
        d.ellipse((x - size, y - size, x + size, y + size), fill=(*BLUE_LIGHT, 150))
    canvas.alpha_composite(layer)


def main() -> None:
    canvas = gradient().convert("RGBA")

    # Faint engineering grid.
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, W, 60):
        gd.line([(x, 0), (x, H)], fill=(255, 255, 255, 7))
    for y in range(0, H, 60):
        gd.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    canvas.alpha_composite(grid)

    glow(canvas, (915, 290), 300, BLUE_LIGHT)
    orbit(canvas)
    envelope_card(canvas)

    d = ImageDraw.Draw(canvas)
    left = 72

    # Eyebrow.
    d.text((left, 86), "SELF-HOSTED  ·  OPEN SOURCE", font=font(SEMI, 20), fill=(*BLUE_LIGHT, 255))

    # Headline.
    d.text((left, 122), "Own your email.", font=font(BOLD, 84), fill=WHITE)

    # Subhead.
    d.text(
        (left, 236),
        "The best mail server is the one you control.",
        font=font(REG, 28),
        fill=(*MUTED, 255),
    )

    # Feature chips, two rows. Draw the translucent fills on their own layer: ImageDraw on an
    # RGBA canvas replaces alpha instead of compositing it, which would turn the chips white.
    chips = (
        ("One console", "DNS, TLS, mailboxes"),
        ("TLS + DKIM", "deliverability built in"),
        ("Spam defense", "Rspamd + threat digest"),
        ("Encrypted backups", "restore drills included"),
    )
    chip_w, chip_h = 268, 76
    chip_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chip_layer)
    for index in range(len(chips)):
        col, row = index % 2, index // 2
        x = left + col * (chip_w + 18)
        y = 314 + row * (chip_h + 16)
        rounded(
            cd,
            (x, y, x + chip_w, y + chip_h),
            16,
            fill=(255, 255, 255, 20),
            outline=(255, 255, 255, 38),
            width=1,
        )
    canvas.alpha_composite(chip_layer)
    for index, (title, note) in enumerate(chips):
        col, row = index % 2, index // 2
        x = left + col * (chip_w + 18)
        y = 314 + row * (chip_h + 16)
        d.ellipse((x + 18, y + 30, x + 34, y + 46), fill=(*GREEN, 255))
        d.text((x + 46, y + 16), title, font=font(BOLD, 21), fill=WHITE)
        d.text((x + 46, y + 44), note, font=font(REG, 16), fill=(*MUTED, 235))

    # Wordmark and address.
    mark = Image.open(ROOT.parent / "frontend" / "static" / "icons" / "scopemail-mark.png").convert("RGBA")
    mark = mark.resize((46, 46), Image.LANCZOS)
    canvas.alpha_composite(mark, (left, 540))
    d.text((left + 60, 544), "ScopeMail", font=font(BOLD, 30), fill=WHITE)
    d.text((left + 60, 578), "Open source on GitHub", font=font(REG, 17), fill=(*MUTED, 220))

    d.text((W - 72, 585), "Deploy in minutes", font=font(SEMI, 18), fill=(*BLUE_LIGHT, 255), anchor="ra")

    canvas.convert("RGB").save(OUT, "PNG", optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
