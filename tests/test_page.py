import re

import pytest

from pagecheck import SITE, css_rule, load_page

PAGE = SITE / "index.html"
SITE_URL = "https://www.phyladetroit.com/"


@pytest.fixture(scope="module")
def page():
    return load_page("index.html")


@pytest.fixture(scope="module")
def raw():
    return PAGE.read_text(encoding="utf-8")


def test_title_and_meta(page):
    assert page.title.strip() == "Phyla · City Gardens · Detroit"
    desc = page.meta("description")
    assert desc and len(desc) <= 160 and "Detroit" in desc
    assert page.meta("og:title")
    assert page.meta("og:description")
    assert page.meta("og:type") == "website"
    assert page.meta("og:image") == SITE_URL + "images/og-image.png"
    assert page.meta("og:url") == SITE_URL
    assert page.find("link", rel="canonical", href=SITE_URL)
    assert page.meta("twitter:card") == "summary_large_image"
    assert page.find("html", lang="en")
    assert page.meta("viewport")


def test_icons_linked(page):
    assert page.find("link", rel="icon", href="images/favicon.svg", type="image/svg+xml")
    assert page.find("link", rel="icon", href="images/favicon-192.png", type="image/png", sizes="192x192")
    assert page.find("link", rel="icon", href="images/favicon-32.png", type="image/png", sizes="32x32")
    assert page.find("link", rel="apple-touch-icon", href="images/apple-touch-icon.png")


def test_copy_is_exact(page):
    text = page.visible_text
    assert "City Gardens" in text
    assert "Detroit, Michigan" in text
    assert "design-build studio" not in text
    assert "Contact us" in text
    assert "coming soon" not in text.lower()


def test_name_is_real_text_and_frame_is_decorative(page, raw):
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S).group(1)
    h1_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h1)).strip()
    assert h1_text == "Phyla City Gardens"  # copies and reads as mixed case
    for selector in (r"\.lockup \.name", r"\.lockup \.sub"):
        assert re.search(r"text-transform:\s*uppercase", css_rule(page.css, selector)), selector
    assert not page.find("img"), "the leaf frame should be a CSS background, not an <img>"
    frame = css_rule(page.css, r"\.lockup \.frame")
    assert frame and re.search(r'background:[^;]*url\("images/leaf-frame\.svg"\)', frame)
    assert re.search(r"aspect-ratio:\s*118\.6\s*/\s*173\.3", frame)
    # The frame overlaps the text above and below it; it must never block selecting that text.
    assert re.search(r"pointer-events:\s*none", frame)
    assert re.search(r'font-family:\s*"Prairie Sans",\s*sans-serif', page.css)


def test_button_is_link_with_focus_style(page):
    assert ("contact.html", "Contact us") in page.link_texts
    assert re.search(r"\.contact:focus-visible\s*\{", page.css)


def test_home_page_has_no_form_link(raw):
    assert "docs.google.com/forms" not in raw and "forms.gle" not in raw


def test_uses_shared_stylesheet(page):
    assert page.find("link", rel="stylesheet", href="styles.css")


def test_no_third_party_resources(page):
    refs = [a.get(k) for _, a in page.tags for k in ("src", "href") if a.get(k)]
    refs += re.findall(r"url\(\s*['\"]?([^'\")]+)", page.css)
    external = [
        r for r in refs
        if not r.startswith(SITE_URL) and (r.startswith("//") or "://" in r)
    ]
    assert not external, external


def test_font_faces_swap_and_have_fallbacks(page):
    faces = re.findall(r"@font-face\s*\{([^}]*)\}", page.css)
    assert len(faces) == 4
    for face in faces:
        assert re.search(r"font-display:\s*swap", face)
        assert re.search(r"url\([^)]*\.woff2[^)]*\)\s*format\(['\"]woff2['\"]\)", face)
    outside_faces = re.sub(r"@font-face\s*\{[^}]*\}", "", page.css)
    families = re.findall(r"font-family:\s*([^;}]+)", outside_faces)
    assert families
    for fam in families:
        assert fam.strip().endswith("sans-serif"), fam


def test_brand_colors(page):
    css = page.css.lower()
    for color in ("#ad684e", "#ead2bb", "#f2f1e9"):
        assert color in css


def test_icon_width_is_responsive(page):
    rule = css_rule(page.css, r"\.lockup(?=\s*\{)")
    assert rule is not None
    assert re.search(r"width:\s*min\(\s*280px", rule) or (
        re.search(r"width:\s*280px", rule) and re.search(r"max-width:\s*100%", rule)
    )


def test_body_does_not_clip_tall_content(page):
    rule = css_rule(page.css, r"(?<![\w-])main")
    assert rule is not None
    assert re.search(r"min-height:\s*100(vh|dvh|svh)", rule)
    assert not re.search(r"(?<!-)\bheight:\s*100(vh|dvh|svh)", rule)
    for selector in (r"(?<![\w.-])html", r"(?<![\w.-])body", r"(?<![\w-])main"):
        layout = css_rule(page.css, selector) or ""
        assert not re.search(r"overflow:\s*hidden", layout), selector
