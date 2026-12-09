import re

import pytest

from pagecheck import SITE, css_rule, load_page

URL = "https://www.phyladetroit.com/contact.html"
FORM_ID = (SITE.parent / "tools" / "tally-form-id.txt").read_text().strip()
FORM = f"https://tally.so/r/{FORM_ID}"
EMBED = f"https://tally.so/embed/{FORM_ID}?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1"
SCRIPT = "https://tally.so/widgets/embed.js"


@pytest.fixture(scope="module")
def page():
    return load_page("contact.html")


@pytest.fixture(scope="module")
def raw():
    return (SITE / "contact.html").read_text(encoding="utf-8")


def test_head(page):
    assert page.title.strip() == "Contact · Phyla City Gardens"
    desc = page.meta("description")
    assert desc and len(desc) <= 160 and "Detroit" in desc
    assert page.find("link", rel="canonical", href=URL)
    assert page.meta("og:url") == URL
    assert page.meta("og:image") == "https://www.phyladetroit.com/images/og-image.png"
    assert page.find("html", lang="en") and page.meta("viewport")
    assert page.find("link", rel="icon", href="images/favicon.svg", type="image/svg+xml")
    assert page.find("link", rel="icon", href="images/favicon-192.png", type="image/png", sizes="192x192")
    assert page.find("link", rel="stylesheet", href="styles.css")


def test_lockup_links_home(raw):
    link = re.search(r'<a class="lockup small" href="\./">(.*?)</a>', raw, re.S)
    assert link, "small lockup should link to the home page"
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", link.group(1))).strip()
    assert text == "Phyla City Gardens"


def test_no_intro_copy_but_a_hidden_heading(page, raw):
    assert "Tell us about your garden" not in raw
    assert "in touch." not in page.visible_text
    h1 = re.search(r'<h1 class="visually-hidden">(.*?)</h1>', raw, re.S)
    assert h1 and h1.group(1).strip() == "Contact Phyla City Gardens"
    rule = css_rule(page.css, r"\.visually-hidden(?=\s*\{)")
    assert rule and "clip" in rule and "position: absolute" in rule


def test_form_is_embedded_once(page, raw):
    frames = page.find("iframe")
    assert len(frames) == 1
    assert frames[0]["src"] == EMBED
    assert frames[0].get("title")
    assert "docs.google.com" not in raw


def test_resizing_script_loads_async(page):
    scripts = [a for t, a in page.tags if t == "script" and a.get("src")]
    assert len(scripts) == 1
    assert scripts[0]["src"] == SCRIPT
    assert "async" in scripts[0]


def test_fallback_link_opens_form_in_new_tab(page):
    links = page.find("a", href=FORM)
    assert len(links) == 1
    assert links[0].get("target") == "_blank" and "noopener" in links[0].get("rel", "")


def test_only_the_form_is_third_party(page):
    refs = [a.get(k) for _, a in page.tags for k in ("src", "href") if a.get(k)]
    external = [
        r for r in refs
        if (r.startswith("//") or "://" in r)
        and not r.startswith("https://www.phyladetroit.com/")
        and not r.startswith("https://tally.so/")
    ]
    assert not external, external


def test_page_color_shows_through_the_form(page):
    rule = css_rule(page.css, r"\.form-panel(?=\s*\{)")
    assert rule is not None and "background" not in rule
    assert "transparentBackground=1" in EMBED


def test_frame_has_a_starting_height(page):
    rule = css_rule(page.css, r"\.form-panel iframe(?=\s*\{)")
    height = re.search(r"height:\s*(\d+)px", rule or "")
    # Tall enough for the whole form (983px desktop, 1007px at 390px wide, measured)
    # if Tally's resizing script is blocked; the script resizes the frame when it runs.
    assert height and int(height.group(1)) >= 1010
    assert "1900px" not in page.css and "2400px" not in page.css
