"""Build the landing page's web assets from the Phyla brand kit.

Reads brand-kit/ and writes site/fonts/ and site/images/. Run from anywhere:

    .venv/bin/python tools/build_assets.py
"""

import io
import re
import zipfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "brand-kit"
FONTS_OUT = ROOT / "site" / "fonts"
IMAGES_OUT = ROOT / "site" / "images"

BROWN = "#ad684e"
PEACH = "#ead2bb"

# Basic Latin, Latin-1 Supplement, and common typographic punctuation.
UNICODES = (
    list(range(0x20, 0x7F))
    + list(range(0xA0, 0x100))
    + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x00B7]
)

# (zip file, member) for fonts shipped in zips; (file, None) for loose font files.
FONTS = {
    "albert-sans-400.woff2": ("Albert_Sans.zip", "static/AlbertSans-Regular.ttf"),
    "albert-sans-500.woff2": ("Albert_Sans.zip", "static/AlbertSans-Medium.ttf"),
    "hubballi-400.woff2": ("Hubballi.zip", "Hubballi-Regular.ttf"),
    # The PHYLA lettering, made by the brand designer; no license file ships with it.
    "prairie-sans-400.woff2": ("Prairie-Sans.otf", None),
}

# Prairie Sans is only used for the name, and its hand-drawn outlines are large,
# so it keeps capitals and space only (23 KB instead of 77 KB).
CAPITALS = [0x20] + list(range(0x41, 0x5B))


# The SIL Open Font License requires the license to travel with the fonts.
LICENSES = {
    "OFL-AlbertSans.txt": "Albert_Sans.zip",
    "OFL-Hubballi.txt": "Hubballi.zip",
}


def copy_license(out_name: str, zip_name: str) -> None:
    with zipfile.ZipFile(KIT / zip_name) as zf:
        (FONTS_OUT / out_name).write_bytes(zf.read("OFL.txt"))


def build_font(out_name: str, source: str, member: str | None) -> None:
    if member is None:
        font = TTFont(KIT / source)
    else:
        with zipfile.ZipFile(KIT / source) as zf:
            font = TTFont(io.BytesIO(zf.read(member)))
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.drop_tables += ["meta"]
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=CAPITALS if out_name.startswith("prairie") else UNICODES)
    subsetter.subset(font)
    font.flavor = "woff2"
    font.recalcTimestamp = False  # keep the source font's date, so rebuilds produce identical files
    font.save(FONTS_OUT / out_name)


def svg_parts(path: Path) -> tuple[str, str]:
    """Return (viewBox, inner markup) of an Illustrator SVG, without comments."""
    text = re.sub(r"<!--.*?-->", "", path.read_text(), flags=re.S)
    view_box = re.search(r'<svg[^>]*\bviewBox="([^"]+)"', text).group(1)
    inner = re.search(r"<svg[^>]*>(.*)</svg>", text, flags=re.S).group(1).strip()
    return view_box, inner


def build_leaf_frame_svg() -> None:
    """The leaf frame without lettering; the page sets PHYLA above it as real text."""
    view_box, inner = svg_parts(KIT / "FILL_ICON.svg")
    (IMAGES_OUT / "leaf-frame.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" fill="{PEACH}">\n'
        f"{inner}\n</svg>\n"
    )


# Favicon: the P from the PHYLA lettering (Prairie Sans), peach on a brown square.
# A single bold letter stays legible at 16px, where the leaf frame turns to mush.
FAVICON_LETTER = "P"
FAVICON_INK = 0.62  # letter height as a fraction of the square


def build_favicon_svg() -> None:
    font = TTFont(KIT / "Prairie-Sans.otf")
    glyphs = font.getGlyphSet()
    glyph = glyphs[font.getBestCmap()[ord(FAVICON_LETTER)]]
    bounds = BoundsPen(glyphs)
    glyph.draw(bounds)
    x0, y0, x1, y1 = bounds.bounds
    pen = SVGPathPen(glyphs)
    glyph.draw(pen)
    scale = 100 * FAVICON_INK / (y1 - y0)
    # Font units are y-up; flip, scale, and center the letter's ink in the 100x100 square.
    tx = 50 - (x0 + x1) / 2 * scale
    ty = 50 + (y0 + y1) / 2 * scale
    (IMAGES_OUT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">\n'
        f'<rect width="100" height="100" fill="{BROWN}"/>\n'
        f'<path fill="{PEACH}" transform="matrix({scale:.5f} 0 0 {-scale:.5f} {tx:.3f} {ty:.3f})" '
        f'd="{pen.getCommands()}"/>\n</svg>\n'
    )


def favicon_image(size: int) -> Image.Image:
    """The favicon (the P, peach on brown) as a square image of the given size."""
    big = size * 8  # draw large, then shrink, for clean anti-aliasing
    font = ImageFont.truetype(str(KIT / "Prairie-Sans.otf"), 100)
    left, top, right, bottom = font.getbbox(FAVICON_LETTER)
    font = ImageFont.truetype(str(KIT / "Prairie-Sans.otf"), round(100 * big * FAVICON_INK / (bottom - top)))
    left, top, right, bottom = font.getbbox(FAVICON_LETTER)
    canvas = Image.new("RGB", (big, big), BROWN)
    ImageDraw.Draw(canvas).text(
        ((big - (right - left)) / 2 - left, (big - (bottom - top)) / 2 - top),
        FAVICON_LETTER, font=font, fill=PEACH,
    )
    return canvas.resize((size, size), Image.LANCZOS)


def build_favicon_png(size: int) -> None:
    """PNG copies of the favicon: 32px for browsers (Safari) that don't use SVG favicons,
    192px for Google's search results, which want a multiple of 48px."""
    favicon_image(size).save(IMAGES_OUT / f"favicon-{size}.png", optimize=True)


def build_favicon_ico() -> None:
    """/favicon.ico, for crawlers and tools that ask for it without reading the page."""
    favicon_image(256).save(ROOT / "site" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])


def recolored_icon(height: int) -> Image.Image:
    """The PHYLA fill icon in peach, scaled to the given height, on a transparent background."""
    src = Image.open(KIT / "PHYLA_FILL_ICON.png").convert("RGBA")
    width = round(src.width * height / src.height)
    alpha = src.getchannel("A").resize((width, height), Image.LANCZOS)
    icon = Image.new("RGBA", (width, height), PEACH)
    icon.putalpha(alpha)
    return icon


def build_png(name: str, size: tuple[int, int], icon_height: int) -> None:
    canvas = Image.new("RGBA", size, BROWN)
    icon = recolored_icon(icon_height)
    canvas.alpha_composite(icon, ((size[0] - icon.width) // 2, (size[1] - icon.height) // 2))
    canvas.convert("RGB").save(IMAGES_OUT / name, optimize=True)


def main() -> None:
    FONTS_OUT.mkdir(parents=True, exist_ok=True)
    IMAGES_OUT.mkdir(parents=True, exist_ok=True)
    for out_name, (zip_name, member) in FONTS.items():
        build_font(out_name, zip_name, member)
    for out_name, zip_name in LICENSES.items():
        copy_license(out_name, zip_name)
    (IMAGES_OUT / "phyla-icon.svg").unlink(missing_ok=True)  # replaced by leaf-frame.svg
    build_leaf_frame_svg()
    build_favicon_svg()
    build_favicon_png(32)
    build_favicon_png(192)
    build_favicon_ico()
    build_png("apple-touch-icon.png", (180, 180), 150)
    build_png("og-image.png", (1200, 630), 460)


if __name__ == "__main__":
    main()
