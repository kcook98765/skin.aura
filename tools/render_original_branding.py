"""Reproduce the new Aura artwork from hand-authored geometry and gradients.

Requires Pillow. No external images, fonts, logos, network, or source files.
The runtime package contains the output art, not this developer tool.
"""
from math import cos, exp, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]

# Vector paths, not a font. Coordinates are in a 75 x 90 monoline design grid.
A = [[(0, 89), (37, 0), (74, 89)], [(17, 55), (57, 55)]]
U = [[(0, 0), (0, 52), (3, 67), (10, 79), (22, 87), (37, 90),
      (52, 87), (64, 79), (71, 67), (74, 52), (74, 0)]]
R = [[(0, 90), (0, 0), (48, 0), (61, 4), (70, 13), (74, 26),
      (71, 38), (62, 47), (49, 51), (0, 51)], [(44, 51), (76, 90)]]
GLYPHS = [A, U, R, A]
INK = (244, 239, 234)


def background(w, h):
    """Muted atmospheric light below a dark area reserved for Kodi controls."""
    base = Image.new("RGB", (w // 4, h // 4))
    bw, bh = base.size
    px = base.load()
    for y in range(bh):
        v = y / (bh - 1)
        for x in range(bw):
            u = x / (bw - 1)
            plum = exp(-(((u - .70) / .48) ** 2 + ((v - .60) / .36) ** 2))
            rose = exp(-(((u - .76) / .26) ** 2 + ((v - .80) / .22) ** 2))
            violet = exp(-(((u - .28) / .36) ** 2 + ((v - .74) / .24) ** 2))
            grain = int(((x * 149 + y * 61 + (x ^ y) * 17) % 7) / 3)
            px[x, y] = (11 + int(28 * plum + 32 * rose + 13 * violet) + grain,
                        9 + int(16 * plum + 14 * rose + 10 * violet) + grain,
                        22 + int(44 * plum + 14 * rose + 38 * violet) + grain)
    return base.resize((w, h), Image.Resampling.BICUBIC).convert("RGBA")


def ribbons(image, *, icon=False):
    w, h = image.size
    wash = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(wash)
    tones = ((213, 143, 163), (192, 122, 197), (133, 114, 206),
             (106, 153, 205))
    for k in range(11):
        a = k / 10
        points = []
        for x in range(0, w + 4, 4):
            u = x / w
            y = (.76 - .085 * u + .090 * sin((u + .11) * 2 * pi)
                 + .04 * cos((u + .3) * 4 * pi) + .135 * a)
            if icon:
                y = .57 + (y - .57) * .76
            points.append((x, round(h * y)))
        draw.line(points, fill=(*tones[k % len(tones)], 70 + 8 * (k % 4)),
                  width=max(2, round(h * (.002 + a * .002))))
    glow = wash.filter(ImageFilter.GaussianBlur(max(3, h // 67)))
    return Image.alpha_composite(Image.alpha_composite(image, glow), wash)


def wordmark(image, *, scale, cx, cy):
    draw = ImageDraw.Draw(image)
    left = cx - 190 * scale
    for n, glyph in enumerate(GLYPHS):
        for path in glyph:
            pts = [(round(left + (n * 102 + x) * scale), round(cy + (y - 45) * scale))
                   for x, y in path]
            draw.line(pts, fill=INK, width=round(6 * scale), joint="curve")
    # Accent rule below the lettering, part of this original lockup.
    y = round(cy + 71 * scale)
    draw.line((round(cx - 30 * scale), y, round(cx + 30 * scale), y),
              fill=(229, 156, 168), width=max(2, round(2.3 * scale)))


def main():
    fanart = ribbons(background(1920, 1080))
    wordmark(fanart, scale=1.48, cx=960, cy=449)
    fanart.convert("RGB").save(ROOT / "fanart.jpg", quality=94, subsampling=0, optimize=True)
    icon = ribbons(background(1024, 1024), icon=True)
    wordmark(icon, scale=1.82, cx=512, cy=421)
    icon.convert("RGB").resize((512, 512), Image.Resampling.LANCZOS).save(ROOT / "icon.png", optimize=True)


if __name__ == "__main__":
    main()
