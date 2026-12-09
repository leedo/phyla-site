import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

SITE = Path(__file__).parent.parent / "site"
FONTS = ["albert-sans-400.woff2", "albert-sans-500.woff2", "hubballi-400.woff2", "prairie-sans-400.woff2"]
SVG_NS = "{http://www.w3.org/2000/svg}"


def font_path(name):
    return SITE / "fonts" / name


def test_fonts_are_woff2_and_small():
    total = 0
    for name in FONTS:
        data = font_path(name).read_bytes()
        assert data[:4] == b"wOF2", f"{name} is not WOFF2"
        assert len(data) < 30 * 1024, f"{name} is {len(data)} bytes"
        total += len(data)
    assert total < 80 * 1024


def test_fonts_keep_latin_and_drop_the_rest():
    for name in FONTS[:3]:
        cmap = TTFont(font_path(name)).getBestCmap()
        for ch in "Aé–’·":
            assert ord(ch) in cmap, f"{name} is missing {ch!r}"
        cyrillic = [cp for cp in cmap if 0x0400 <= cp <= 0x04FF]
        assert not cyrillic, f"{name} still has Cyrillic"


def test_prairie_keeps_only_capitals():
    cmap = TTFont(font_path("prairie-sans-400.woff2")).getBestCmap()
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ ":
        assert ord(ch) in cmap, ch
    assert ord("a") not in cmap


def test_albert_sans_weights():
    assert TTFont(font_path("albert-sans-400.woff2"))["OS/2"].usWeightClass == 400
    assert TTFont(font_path("albert-sans-500.woff2"))["OS/2"].usWeightClass == 500


def test_leaf_frame_svg_is_peach():
    root = ET.parse(SITE / "images" / "leaf-frame.svg").getroot()
    assert root.tag == f"{SVG_NS}svg"
    assert root.get("fill") == "#ead2bb"
    assert root.get("viewBox") == "0 0 118.6 173.3"


def test_lettered_icon_svg_is_gone():
    assert not (SITE / "images" / "phyla-icon.svg").exists()


def test_favicon_svg_is_a_peach_p_on_brown_square():
    root = ET.parse(SITE / "images" / "favicon.svg").getroot()
    assert root.get("viewBox") == "0 0 100 100"
    rect = root.find(f"{SVG_NS}rect")
    assert rect.get("fill") == "#ad684e" and rect.get("width") == "100" and rect.get("height") == "100"
    paths = root.findall(f".//{SVG_NS}path")
    assert len(paths) == 1 and paths[0].get("fill") == "#ead2bb"


def test_favicon_png_is_32_px_p():
    img = Image.open(SITE / "images" / "favicon-32.png").convert("RGB")
    assert img.size == (32, 32)
    assert img.getpixel((1, 1)) == (0xAD, 0x68, 0x4E)  # brown corner
    peachish = sum(n for n, p in img.getcolors(32 * 32) if p[0] > 0xD0 and p[1] > 0xB8)
    assert 40 < peachish < 400  # a letter, not a blank square or a filled one


def test_favicon_png_192_for_google():
    # Google's search results want a square icon whose size is a multiple of 48px.
    img = Image.open(SITE / "images" / "favicon-192.png").convert("RGB")
    assert img.size == (192, 192)
    assert img.getpixel((2, 2)) == (0xAD, 0x68, 0x4E)  # brown corner
    peachish = sum(n for n, p in img.getcolors(192 * 192) if p[0] > 0xD0 and p[1] > 0xB8)
    assert 192 * 192 * 0.03 < peachish < 192 * 192 * 0.5  # a letter, not a blank square or a filled one


def test_favicon_ico_at_site_root():
    # Some crawlers and tools ask for /favicon.ico without reading the page.
    img = Image.open(SITE / "favicon.ico")
    assert img.format == "ICO"
    assert {(16, 16), (32, 32), (48, 48)} <= set(img.info["sizes"])


def test_apple_touch_icon_is_180_png():
    img = Image.open(SITE / "images" / "apple-touch-icon.png")
    assert img.format == "PNG"
    assert img.size == (180, 180)


def test_og_image_is_1200x630_png():
    img = Image.open(SITE / "images" / "og-image.png")
    assert img.format == "PNG"
    assert img.size == (1200, 630)
    assert img.convert("RGB").getpixel((5, 5)) == (0xAD, 0x68, 0x4E)


def test_font_licenses_ship_with_fonts():
    for name in ("OFL-AlbertSans.txt", "OFL-Hubballi.txt"):
        text = (SITE / "fonts" / name).read_text(encoding="utf-8")
        assert "SIL Open Font License" in text, name
        assert "Copyright" in text, name
