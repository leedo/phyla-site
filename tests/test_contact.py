import re

import pytest

from pagecheck import SITE, css_rule, load_page

URL = "https://www.phyladetroit.com/contact.html"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdc7aCzFaWhBUbpMsvMD17HZrUg7C9yT8ylBCQ4FhaJVGAtJg/viewform"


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
    assert frames[0]["src"] == FORM + "?embedded=true"
    assert frames[0].get("title")
    assert raw.count("1FAIpQLSdc7aCzFaWhBUbpMsvMD17HZrUg7C9yT8ylBCQ4FhaJVGAtJg") == 2  # embed + fallback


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
        and not r.startswith(FORM)
    ]
    assert not external, external


def test_form_panel_is_cream(page):
    rule = css_rule(page.css, r"\.form-panel(?=\s*\{)")
    assert rule and "#f2f1e9" in rule.lower()
