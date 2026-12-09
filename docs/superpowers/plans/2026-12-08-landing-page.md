# Phyla Landing Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single static landing page for Phyla in `~/src/phyla/site/`, styled from the brand kit, with a "Contact us" button linking to a Google Form.

**Architecture:** A Python build script (`tools/build_assets.py`) derives web assets from `brand-kit/`: trimmed WOFF2 fonts, a peach-colored icon SVG, a favicon, and a link-preview image. `site/index.html` is hand-written HTML with inline CSS. Pytest tests check the generated assets and the page.

**Tech Stack:** HTML/CSS (no JavaScript), Python 3 with fontTools + brotli (fonts), Pillow (PNG images), pytest. A project venv lives at `.venv/`.

**Spec:** `docs/2026-12-08-landing-page-design.md`

## Global Constraints

- Colors: background `#ad684e`; icon, CITY GARDENS, and button background `#ead2bb`; body line `#f2f1e9`; button text `#ad684e`.
- Copy, exactly: `CITY GARDENS`; `Detroit, Michigan`; `Contact us`.
- No "coming soon" text, and no separate PHYLA wordmark.
- Fonts: Albert Sans Regular (400) and Medium (500), plus Hubballi Regular, as WOFF2 trimmed to Latin characters. The page loads no third-party resources: no Google Fonts and no CDNs. The form link is the only external URL.
- Form placeholder: `https://forms.gle/REPLACE-ME`, appearing exactly once in `index.html`.
- Title: `Phyla · City Gardens · Detroit`.
- `brand-kit/` and `.superpowers/` stay out of git (21 MB of source files plus mockups).

## Review Focus

1. **Phone-width screens (375px).** The 280px icon must shrink, and nothing may scroll horizontally. Pinned by `test_icon_width_is_responsive`, plus the visual check in Task 3.
2. **Short screens (a landscape phone, about 400px tall).** Content taller than the viewport must scroll instead of getting clipped. Pinned by `test_body_does_not_clip_tall_content`.
3. **Link previews in iMessage, Slack, and Facebook.** These ignore SVG, so the preview image must be a PNG, 1200×630. Pinned by `test_og_image_is_1200x630_png`.
4. **A font that fails to load or loads slowly.** The text must still appear, using a fallback font. Pinned by `test_font_faces_swap_and_have_fallbacks`.
5. **Screen readers and keyboard users.** The icon needs alt text, and the button must be a real, focusable link with a visible focus style. Pinned by `test_icon_has_alt_text` and `test_button_is_link_with_focus_style`.

---

### Task 1: Project setup and generated assets

**Files:**
- Create: `.gitignore`, `requirements.txt`, `tools/build_assets.py`, `tests/test_assets.py`
- Generated (committed): `site/fonts/albert-sans-400.woff2`, `site/fonts/albert-sans-500.woff2`, `site/fonts/hubballi-400.woff2`, `site/images/phyla-icon.svg`, `site/images/favicon.svg`, `site/images/apple-touch-icon.png`, `site/images/og-image.png`

**Interfaces:**
- Produces: the seven files above, at those exact paths, which Task 2 references. Running `python tools/build_assets.py` regenerates them all.

- [ ] **Step 1: Set up the project**

Run `git init`. Write a `.gitignore` containing `brand-kit/`, `.superpowers/`, `.venv/`, and `__pycache__/`. List `fonttools`, `brotli`, `pillow`, and `pytest` in `requirements.txt`. Create the venv and install them:

```bash
cd ~/src/phyla && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

- [ ] **Step 2: Write the failing tests** in `tests/test_assets.py`

```python
SITE = Path(__file__).parent.parent / "site"
FONTS = ["albert-sans-400.woff2", "albert-sans-500.woff2", "hubballi-400.woff2"]

def test_fonts_are_woff2_and_small():        # each starts with b"wOF2"; each < 30 KB; total < 60 KB
def test_fonts_keep_latin_and_drop_the_rest(): # cmap has "A", "é", "–", "’", "·"; has no U+0400–U+04FF Cyrillic
def test_albert_sans_weights():              # OS/2.usWeightClass == 400 and 500 respectively
def test_icon_svg_is_peach():                # phyla-icon.svg root <svg> has fill="#ead2bb"; viewBox "0 0 118.6 194.5"
def test_favicon_svg():                      # favicon.svg exists; contains "#ad684e" (background) and "#ead2bb"
def test_apple_touch_icon_is_180_png():      # PNG, size (180, 180)
def test_og_image_is_1200x630_png():         # PNG, size (1200, 630); pixel (5, 5) == (0xad, 0x68, 0x4e)
```

- [ ] **Step 3: Run the tests to confirm they fail**

Run: `.venv/bin/pytest tests/test_assets.py -v`
Expected: all fail because the files are missing.

- [ ] **Step 4: Implement `tools/build_assets.py`**

Provide a `main() -> None` that reads from `brand-kit/` and writes to `site/`:

- **Fonts:** extract `static/AlbertSans-Regular.ttf` and `static/AlbertSans-Medium.ttf` from `Albert_Sans.zip`, and `Hubballi-Regular.ttf` from `Hubballi.zip`. Subset each with `fontTools.subset` (`flavor="woff2"`, `layout_features=["*"]`) to U+0020–007E, U+00A0–00FF, and U+2013, 2014, 2018, 2019, 201C, 201D, 2022, 2026, 00B7.
- **`phyla-icon.svg`:** a copy of `PHYLA_FILL_ICON.svg` (its paths have no fill attribute) with `fill="#ead2bb"` added to the root `<svg>` and the Illustrator comment removed.
- **`favicon.svg`:** use `FILL_ICON.svg`'s viewBox, `0 0 118.6 173.3`. Draw a `#ad684e` rectangle covering it, then that file's paths (the icon without lettering) in `#ead2bb`.
- **PNGs:** recolor `PHYLA_FILL_ICON.png` with Pillow: use its alpha channel as a mask, fill with `#ead2bb`, and place it centered on `#ad684e`.
  - `apple-touch-icon.png`: 180×180, icon 150px tall.
  - `og-image.png`: 1200×630, icon 460px tall.

- [ ] **Step 5: Build, then confirm the tests pass**

Run: `.venv/bin/python tools/build_assets.py && .venv/bin/pytest tests/test_assets.py -v`
Expected: 7 passed.

- [ ] **Step 6: Commit**

```bash
git add .gitignore requirements.txt tools tests site docs && git commit -m "Add brand asset build: WOFF2 fonts, icon, favicon, preview image"
```

### Task 2: The page

**Files:**
- Create: `site/index.html`, `tests/test_page.py`

**Interfaces:**
- Consumes: the asset paths from Task 1. Reference them relatively, for example `fonts/albert-sans-400.woff2` and `images/phyla-icon.svg`.

- [ ] **Step 1: Write the failing tests** in `tests/test_page.py`

Parse `site/index.html` with `html.parser`, or with regex on the `<style>` block for CSS rules.

```python
def test_title_and_meta():          # <title> == "Phyla · City Gardens · Detroit"; meta description present, ≤ 160 chars
                                     # and mentions "Detroit"; og:title, og:description, og:type "website",
                                     # og:image "images/og-image.png" (relative until a domain exists; see note); twitter:card "summary_large_image";
                                     # <html lang="en">; meta viewport present
def test_icons_linked():            # link rel=icon href="images/favicon.svg" type="image/svg+xml";
                                     # rel=apple-touch-icon href="images/apple-touch-icon.png"
def test_copy_is_exact():           # visible text contains "CITY GARDENS", "A seasonal design-build studio
                                     # rooted in Detroit", "Contact us"; does not contain "coming soon" (any case)
def test_icon_has_alt_text():       # <img src="images/phyla-icon.svg" alt="Phyla">
def test_button_is_link_with_focus_style():  # <a> text "Contact us", href == "https://forms.gle/REPLACE-ME";
                                     # CSS has a :focus-visible rule for that link
def test_form_url_appears_once():   # "forms.gle/REPLACE-ME" occurs exactly once in the file
def test_no_third_party_resources():# every src/href except the form link is relative (no "http", no "//")
def test_font_faces_swap_and_have_fallbacks():  # 3 @font-face rules, each with font-display: swap and a
                                     # woff2 src; every font-family declaration ends in a generic family (sans-serif)
def test_brand_colors():            # CSS contains #ad684e, #ead2bb, #f2f1e9
def test_icon_width_is_responsive():# icon width rule uses min(280px, …) or max-width: 100% with width 280px
def test_body_does_not_clip_tall_content():  # layout uses min-height (not height) for the full-screen container
```

- [ ] **Step 2: Run the tests to confirm they fail**

Run: `.venv/bin/pytest tests/test_page.py -v`
Expected: all fail because `index.html` is missing.

- [ ] **Step 3: Write `site/index.html`**

Use one `<main>` with three children, in order:

1. A lockup `<h1>` containing the `<img>` icon and a `<span>` with CITY GARDENS. The page's main heading is "Phyla City Gardens".
2. A `<p>` with the body line.
3. An `<a class="contact">` button.

Use the visual spec table in the design doc for exact sizes, spacing and letter-spacing:

- **Icon:** 280px wide, scaling down on narrow screens.
- **CITY GARDENS:** no gap above it. The body line has 18px of extra space below it, so it sits closer to the lockup than to the button.
- **Layout:** 30px between the three items; a centered column with `min-height: 100vh`; 32px padding.
- **Button hover:** the button background changes to `#f2f1e9`.
- **Form link:** put a one-line HTML comment above the `<a>` marking where to paste the real Google Form link.

Hubballi on body text, Albert Sans everywhere else, each followed by `sans-serif`.

- [ ] **Step 4: Run all tests to confirm they pass**

Run: `.venv/bin/pytest -v`
Expected: 18 passed.

- [ ] **Step 5: Commit**

```bash
git add site/index.html tests/test_page.py && git commit -m "Add Phyla landing page"
```

**Note:** Link-preview tools need an absolute `og:image` URL. The page has no domain yet, so put an HTML comment next to the tag saying to replace it with `https://<domain>/images/og-image.png` when the site is hosted.

### Task 3: Review in the browser

**Files:** none, unless the review finds problems.

- [ ] **Step 1: Serve the site on the LAN**

Run: `cd ~/src/phyla/site && setsid nohup python3 -m http.server 8090 --bind 0.0.0.0 >/dev/null 2>&1 &`
Check: `curl -s -o /dev/null -w '%{http_code}' http://deep-thought:8090/` prints `200`. Also check every asset path the page references.

- [ ] **Step 2: Visual check with the user**

The user opens `http://deep-thought:8090`. Confirm it matches the approved preview in three views: desktop, a narrow phone width (375px), and a short landscape window. Check that the fonts render, that the icon is peach, and that "Contact us" opens the placeholder link.

- [ ] **Step 3: Fix any issues, re-run `.venv/bin/pytest -v`, and commit.**
