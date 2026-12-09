import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from pagecheck import load_page

SITE = Path(__file__).parent.parent / "site"
URL = "https://www.phyladetroit.com/"
SM_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def test_robots_allows_all_and_points_to_sitemap():
    text = (SITE / "robots.txt").read_text(encoding="utf-8")
    assert re.search(r"(?m)^User-agent: \*$", text)
    assert not re.search(r"(?m)^Disallow: /\s*$", text)
    assert re.search(rf"(?m)^Sitemap: {re.escape(URL)}sitemap\.xml$", text)


def test_sitemap_lists_home_page():
    root = ET.parse(SITE / "sitemap.xml").getroot()
    assert root.tag == f"{SM_NS}urlset"
    locs = [e.text for e in root.iter(f"{SM_NS}loc")]
    assert locs == [URL, URL + "contact.html"]


def structured_data():
    html = (SITE / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert len(blocks) == 1
    return json.loads(blocks[0])


def test_structured_data_describes_organization_and_website():
    data = structured_data()
    assert data["@context"] == "https://schema.org"
    by_type = {item["@type"]: item for item in data["@graph"]}
    org = by_type["Organization"]
    assert org["name"] == "Phyla"
    assert org["alternateName"] == "Phyla City Gardens"
    assert org["url"] == URL
    assert org["description"] == "A design-build studio based in Detroit, Michigan"
    assert org["areaServed"] == {"@type": "City", "name": "Detroit"}
    site = by_type["WebSite"]
    assert site["name"] == "Phyla" and site["url"] == URL
    assert site["publisher"] == {"@id": org["@id"]}


def test_structured_data_logo_is_a_published_image():
    org = next(i for i in structured_data()["@graph"] if i["@type"] == "Organization")
    assert org["logo"].startswith(URL)
    assert (SITE / org["logo"][len(URL):]).is_file()


def test_bing_site_verification():
    page = load_page("index.html")
    assert page.meta("msvalidate.01") == "494FC36D1180EB4210780936450DCA8D"
