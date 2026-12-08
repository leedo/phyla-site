"""Shared helpers for reading the site's HTML pages in tests."""

import re
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).parent.parent / "site"


class Page(HTMLParser):
    """Collects tags with attributes, visible text, title, and the <style> block."""

    def __init__(self):
        super().__init__()
        self.tags = []  # (tag, attrs dict)
        self.text = []
        self.title = ""
        self.css = ""
        self.link_texts = []  # (href, text)
        self._stack = []
        self._link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag not in ("meta", "link", "img", "br"):
            self._stack.append(tag)
        if tag == "a":
            self._link = [attrs.get("href"), ""]

    def handle_endtag(self, tag):
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()
        if tag == "a" and self._link:
            self.link_texts.append((self._link[0], self._link[1].strip()))
            self._link = None

    def handle_data(self, data):
        current = self._stack[-1] if self._stack else None
        if current == "title":
            self.title += data
        elif current == "style":
            self.css += data
        elif current != "script":
            self.text.append(data)
            if self._link is not None:
                self._link[1] += data

    def find(self, tag, **want):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in want.items())]

    def meta(self, key):
        for t, a in self.tags:
            if t == "meta" and (a.get("name") == key or a.get("property") == key):
                return a.get("content")
        return None

    @property
    def visible_text(self):
        return re.sub(r"\s+", " ", " ".join(self.text))


def load_page(name):
    """Parse site/<name>; page.css includes inline <style> plus linked local stylesheets."""
    page = Page()
    page.feed((SITE / name).read_text(encoding="utf-8"))
    for _, attrs in page.tags:
        if attrs.get("rel") == "stylesheet" and "://" not in attrs.get("href", ""):
            page.css += (SITE / attrs["href"]).read_text(encoding="utf-8")
    return page


def css_rule(css, selector_pattern):
    """Return the body of the first CSS rule whose selector matches selector_pattern."""
    m = re.search(selector_pattern + r"[^{]*\{([^}]*)\}", css)
    return m.group(1) if m else None
